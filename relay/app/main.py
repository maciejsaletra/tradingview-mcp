"""FastAPI app factory for the TradingView -> Telegram relay.

Run with:  uvicorn relay.app.main:build_app --factory --host 0.0.0.0 --port 8080
"""

from __future__ import annotations

import asyncio
import hmac
import json
import random
import time
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager, suppress
from datetime import UTC, datetime
from typing import Any

import httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from .config import Settings, load_settings
from .dedupe import DedupeStore
from .delivery import DeliveryService, Job, Stats, alert_fields
from .formatting import format_test_message
from .logging_setup import configure_logging
from .ratelimit import RequestRateLimiter
from .schema import UPDATE_EVENTS, Alert, ZoneEvent, error_summary, public_errors
from .telegram import TelegramClient

_UNAUTHORIZED = {"detail": "unauthorized"}


def _utc_now() -> datetime:
    return datetime.now(UTC)


def _secret_matches(candidate: object, expected: str) -> bool:
    """Constant-time comparison; a missing or non-string secret simply fails."""
    if not isinstance(candidate, str):
        candidate = ""
    return hmac.compare_digest(candidate.encode("utf-8"), expected.encode("utf-8"))


def _reject_constant(name: str) -> float:
    raise ValueError(f"non-finite number: {name}")


async def _read_body(request: Request, limit: int) -> bytes | None:
    """Read the raw body, or return None as soon as it exceeds ``limit`` bytes."""
    declared = request.headers.get("content-length")
    if declared is not None and declared.isdigit() and int(declared) > limit:
        return None
    chunks: list[bytes] = []
    size = 0
    async for chunk in request.stream():
        size += len(chunk)
        if size > limit:
            return None
        chunks.append(chunk)
    return b"".join(chunks)


def create_app(
    settings: Settings,
    transport: httpx.AsyncBaseTransport | None = None,
    *,
    sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    monotonic: Callable[[], float] = time.monotonic,
    now: Callable[[], datetime] = _utc_now,
    rand: Callable[[], float] = random.random,
) -> FastAPI:
    """Build the app. ``transport`` replaces the network (tests pass a MockTransport)."""
    log = configure_logging(settings.log_level, settings.secret_values())
    if len(settings.webhook_secret) < 16:
        log.warning("webhook_secret_short", extra={"fields": {"min_recommended_len": 16}})

    http = httpx.AsyncClient(
        transport=transport, timeout=httpx.Timeout(settings.telegram.timeout_s)
    )
    client = TelegramClient(
        settings.telegram_bot_token, settings.telegram, http, sleep=sleep, rand=rand
    )
    dedupe = DedupeStore(
        settings.dedupe.ttl_s,
        clock=lambda: now().timestamp(),
        sqlite_path=settings.dedupe.sqlite_path,
    )
    limiter = RequestRateLimiter(
        settings.rate_limit.per_ip_max,
        settings.rate_limit.global_max,
        settings.rate_limit.window_s,
        clock=monotonic,
    )
    stats = Stats()
    delivery = DeliveryService(settings, client, dedupe, stats)
    started_at = monotonic()

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        worker = asyncio.create_task(delivery.run(), name="relay-delivery")
        log.info(
            "relay_started",
            extra={"fields": {"paper": settings.paper_trade, "symbol": settings.display_symbol}},
        )
        try:
            yield
        finally:
            drained = await delivery.drain(settings.shutdown_drain_s)
            worker.cancel()
            with suppress(asyncio.CancelledError):
                await worker
            await http.aclose()
            dedupe.close()
            log.info("relay_stopped", extra={"fields": {"drained": drained}})

    app = FastAPI(
        title="TradingView -> Telegram relay",
        lifespan=lifespan,
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )
    app.state.stats = stats
    app.state.delivery = delivery
    app.state.dedupe = dedupe

    def client_ip(request: Request) -> str:
        if settings.client_ip_header:
            forwarded = request.headers.get(settings.client_ip_header)
            if forwarded:
                return forwarded.split(",")[0].strip()[:64]
        return request.client.host if request.client else "unknown"

    def rate_limited(request: Request) -> JSONResponse | None:
        if limiter.allow(client_ip(request)):
            return None
        stats.rate_limited += 1
        log.warning("rate_limited", extra={"fields": {"path": request.url.path}})
        return JSONResponse(
            {"detail": "rate limit exceeded"},
            status_code=429,
            headers={"Retry-After": str(max(1, int(settings.rate_limit.window_s)))},
        )

    def reject(status_code: int, reason: str, content: dict[str, Any]) -> JSONResponse:
        stats.rejected += 1
        log.warning("webhook_rejected", extra={"fields": {"status": status_code, "reason": reason}})
        return JSONResponse(content, status_code=status_code)

    @app.post("/tv-webhook")
    async def tv_webhook(request: Request) -> JSONResponse:
        stats.received += 1

        # 1. Body size.
        raw = await _read_body(request, settings.max_body_bytes)
        if raw is None:
            return reject(413, "body_too_large", {"detail": "body too large"})

        # 2. Rate limit (per client IP + global).
        limited = rate_limited(request)
        if limited is not None:
            return limited

        # 3. JSON, whatever the content-type (TradingView often sends text/plain).
        try:
            data = json.loads(raw, parse_constant=_reject_constant)
        except (ValueError, RecursionError):
            return reject(400, "invalid_json", {"detail": "body is not valid JSON"})

        # 4. Shared secret. Missing, non-string and wrong all look identical.
        candidate = data.get("secret") if isinstance(data, dict) else None
        if not _secret_matches(candidate, settings.webhook_secret):
            return reject(401, "unauthorized", _UNAUTHORIZED)

        # 5. Schema (errors are returned without echoing input values).
        try:
            alert: Alert | ZoneEvent
            if data.get("kind") == "zone":
                alert = ZoneEvent.model_validate(data)
            else:
                alert = Alert.model_validate(data)
        except ValidationError as exc:
            errors = public_errors(exc)
            stats.rejected += 1
            log.warning(
                "webhook_rejected",
                extra={
                    "fields": {
                        "status": 422,
                        "reason": "schema",
                        "errors": error_summary(exc),
                    }
                },
            )
            return JSONResponse({"detail": errors}, status_code=422)

        fields = alert_fields(alert)

        # 6. Duplicate (id, event): 200 so TradingView does not see a retry as an error.
        if not dedupe.check_and_add(alert.id, alert.event):
            stats.duplicates += 1
            log.info("webhook_duplicate", extra={"fields": {**fields, "status": "duplicate"}})
            return JSONResponse({"status": "duplicate", "id": alert.id})

        # Soft check only: the relay may have restarted since the open.
        if alert.event in UPDATE_EVENTS | {"result"} and not dedupe.contains(alert.id, "open"):
            log.warning("update_without_known_open", extra={"fields": fields})

        # 7. Hand over to the background worker and answer immediately.
        if not delivery.enqueue(Job(alert=alert, received_at=now())):
            dedupe.discard(alert.id, alert.event)
            stats.rejected += 1
            log.error("queue_full", extra={"fields": {**fields, "status": "rejected"}})
            return JSONResponse({"detail": "delivery queue full"}, status_code=503)

        stats.accepted += 1
        log.info("webhook_accepted", extra={"fields": {**fields, "status": "accepted"}})
        return JSONResponse({"status": "accepted", "id": alert.id}, status_code=202)

    @app.get("/health")
    async def health() -> dict[str, Any]:
        return {
            "status": "ok",
            "paper": settings.paper_trade,
            "symbol": settings.display_symbol,
            "uptime_s": round(monotonic() - started_at, 1),
            "queue_depth": delivery.queue_depth,
            "dedupe_entries": len(dedupe),
            "counters": stats.as_dict(),
        }

    @app.post("/test")
    async def send_test(request: Request) -> JSONResponse:
        limited = rate_limited(request)
        if limited is not None:
            return limited
        if not _secret_matches(request.headers.get("x-webhook-secret"), settings.webhook_secret):
            log.warning("test_rejected", extra={"fields": {"status": 401}})
            return JSONResponse(_UNAUTHORIZED, status_code=401)

        text = format_test_message(settings.display_symbol, settings.paper_trade, now())
        result = await client.send_message(
            settings.telegram_chat_id, text, thread_id=settings.telegram_thread_id
        )
        log.log(
            20 if result.ok else 40,
            "test_message",
            extra={
                "fields": {
                    "status": "delivered" if result.ok else "failed",
                    "attempts": result.attempts,
                    "detail": result.detail,
                }
            },
        )
        return JSONResponse(
            {
                "delivered": result.ok,
                "detail": result.detail,
                "attempts": result.attempts,
                "message_id": result.message_id,
            },
            status_code=200 if result.ok else 502,
        )

    return app


def build_app() -> FastAPI:
    """uvicorn --factory entry point: settings from the environment + config.toml.

    Raises ConfigError naming any missing variables, so startup fails loudly.
    """
    return create_app(load_settings())
