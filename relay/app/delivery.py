"""Background delivery of accepted alerts to Telegram, in arrival order."""

from __future__ import annotations

import asyncio
from collections import OrderedDict
from dataclasses import asdict, dataclass
from datetime import datetime

from .config import Settings
from .dedupe import DedupeStore
from .formatting import format_admin_notice, format_alert
from .logging_setup import get_logger
from .schema import Alert, ZoneEvent
from .telegram import SendResult, TelegramClient

log = get_logger()


@dataclass
class Stats:
    """Per-app counters exposed on /health."""

    received: int = 0
    accepted: int = 0
    duplicates: int = 0
    rejected: int = 0
    rate_limited: int = 0
    delivered: int = 0
    failed: int = 0
    admin_notices: int = 0

    def as_dict(self) -> dict[str, int]:
        return asdict(self)


@dataclass(frozen=True)
class Job:
    alert: Alert | ZoneEvent
    received_at: datetime


def alert_fields(alert: Alert | ZoneEvent) -> dict[str, object]:
    """Log-safe summary of an alert (never the secret or raw body)."""
    if isinstance(alert, ZoneEvent):
        return {
            "id": alert.id,
            "event": alert.event,
            "pattern": "zone",
            "side": alert.side,
            "tf": alert.tf,
            "symbol": alert.symbol,
            "of_flag": alert.fp_pass,
        }
    return {
        "id": alert.id,
        "event": alert.event,
        "pattern": alert.pattern,
        "side": alert.side,
        "tf": alert.tf,
        "symbol": alert.symbol,
        "of_flag": alert.of_flag,
    }


class DeliveryService:
    """Single-worker queue so an 'open' is always sent before its updates."""

    def __init__(
        self,
        settings: Settings,
        client: TelegramClient,
        dedupe: DedupeStore,
        stats: Stats,
    ) -> None:
        self._settings = settings
        self._client = client
        self._dedupe = dedupe
        self._stats = stats
        self._queue: asyncio.Queue[Job] = asyncio.Queue(maxsize=settings.queue_max_size)
        self._open_message_ids: OrderedDict[str, int] = OrderedDict()

    @property
    def queue_depth(self) -> int:
        return self._queue.qsize()

    def enqueue(self, job: Job) -> bool:
        try:
            self._queue.put_nowait(job)
        except asyncio.QueueFull:
            return False
        return True

    async def run(self) -> None:
        """Worker loop; cancelled on shutdown."""
        while True:
            job = await self._queue.get()
            try:
                await self.process(job)
            except asyncio.CancelledError:
                raise
            except Exception as exc:  # noqa: BLE001 - worker must survive; never log exc text
                self._stats.failed += 1
                log.error(
                    "delivery_crashed",
                    extra={
                        "fields": {**alert_fields(job.alert), "error": type(exc).__name__}
                    },
                )
            finally:
                self._queue.task_done()

    async def drain(self, timeout_s: float) -> bool:
        """Wait for queued jobs to finish. Returns False on timeout."""
        try:
            await asyncio.wait_for(self._queue.join(), timeout=timeout_s)
        except TimeoutError:
            return False
        return True

    async def process(self, job: Job) -> SendResult:
        alert = job.alert
        settings = self._settings
        text = format_alert(alert, settings.display_symbol, settings.paper_trade, job.received_at)
        reply_to = None if alert.event == "open" else self._open_message_ids.get(alert.id)
        result = await self._client.send_message(
            settings.telegram_chat_id,
            text,
            thread_id=settings.telegram_thread_id,
            reply_to_message_id=reply_to,
        )
        fields = {
            **alert_fields(alert),
            "attempts": result.attempts,
            "replied": reply_to is not None,
        }
        if result.ok:
            self._stats.delivered += 1
            if alert.event == "open" and result.message_id is not None:
                self._remember_open(alert.id, result.message_id)
            log.info("delivered", extra={"fields": {**fields, "status": "delivered"}})
            return result

        self._stats.failed += 1
        # Forget the pair so the same alert can be re-sent once Telegram recovers.
        self._dedupe.discard(alert.id, alert.event)
        log.error(
            "delivery_failed",
            extra={"fields": {**fields, "status": "failed", "detail": result.detail}},
        )
        await self._notify_admin(alert, result)
        return result

    def _remember_open(self, alert_id: str, message_id: int) -> None:
        self._open_message_ids[alert_id] = message_id
        self._open_message_ids.move_to_end(alert_id)
        while len(self._open_message_ids) > self._settings.telegram.open_message_cache:
            self._open_message_ids.popitem(last=False)

    async def _notify_admin(self, alert: Alert | ZoneEvent, result: SendResult) -> None:
        admin_chat = self._settings.telegram_admin_chat_id
        if admin_chat is None:
            return
        notice = format_admin_notice(alert.id, alert.event, result.attempts, result.detail)
        sent = await self._client.send_message(admin_chat, notice, max_attempts=1)
        if sent.ok:
            self._stats.admin_notices += 1
        log.log(
            20 if sent.ok else 40,
            "admin_notice",
            extra={
                "fields": {
                    "id": alert.id,
                    "event": alert.event,
                    "status": "sent" if sent.ok else "failed",
                    "detail": sent.detail,
                }
            },
        )
