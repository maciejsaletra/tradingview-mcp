"""Telegram Bot API client: sendMessage with retries and token-safe errors.

The bot token is part of the request URL, and httpx exception messages and
request reprs include that URL. Nothing here ever logs or returns ``str(exc)``
or a URL: failures are reported by exception class name or by Telegram's own
``description`` field, and every outgoing detail string is passed through
``redact`` as a second line of defence.
"""

from __future__ import annotations

import asyncio
import random
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any

import httpx

from .config import TelegramConfig
from .logging_setup import get_logger, redact

log = get_logger()

_MAX_DETAIL_LEN = 200


@dataclass(frozen=True)
class SendResult:
    ok: bool
    attempts: int
    detail: str
    message_id: int | None = None
    status_code: int | None = None


def backoff_delay(attempt: int, base_s: float, cap_s: float, rand: Callable[[], float]) -> float:
    """Exponential backoff with equal jitter: between 50% and 100% of the step."""
    step = min(cap_s, base_s * float(2 ** (attempt - 1)))
    return step * (0.5 + 0.5 * rand())


class TelegramClient:
    def __init__(
        self,
        token: str,
        config: TelegramConfig,
        http: httpx.AsyncClient,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
        rand: Callable[[], float] = random.random,
    ) -> None:
        self._token = token
        self._config = config
        self._http = http
        self._sleep = sleep
        self._rand = rand
        self._url = f"{config.api_base.rstrip('/')}/bot{token}/sendMessage"

    def _safe(self, text: str) -> str:
        return redact(text, (self._token,))[:_MAX_DETAIL_LEN]

    async def send_message(
        self,
        chat_id: int | str,
        text: str,
        *,
        thread_id: int | None = None,
        reply_to_message_id: int | None = None,
        max_attempts: int | None = None,
    ) -> SendResult:
        """Send one HTML message. Never raises for HTTP/network problems."""
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        }
        if thread_id is not None:
            payload["message_thread_id"] = int(thread_id)
        if reply_to_message_id is not None:
            payload["reply_to_message_id"] = int(reply_to_message_id)
            payload["allow_sending_without_reply"] = True

        attempts_allowed = max(1, max_attempts or self._config.max_attempts)
        detail = "not attempted"
        status_code: int | None = None

        for attempt in range(1, attempts_allowed + 1):
            retry_after: float | None = None
            status_code = None
            try:
                response = await self._http.post(self._url, json=payload)
            except httpx.HTTPError as exc:
                # Class name only: str(exc) and exc.request contain the URL (token).
                detail = self._safe(f"network error: {type(exc).__name__}")
            except Exception as exc:  # noqa: BLE001 - e.g. httpx.InvalidURL; text may hold the URL
                detail = self._safe(f"client error: {type(exc).__name__}")
                log.error(
                    "telegram_send_error",
                    extra={"fields": {"attempt": attempt, "detail": detail}},
                )
                return SendResult(False, attempt, detail)
            else:
                status_code = response.status_code
                body = _json_object(response)
                if response.status_code == 200 and body.get("ok") is True:
                    result = body.get("result")
                    message_id = result.get("message_id") if isinstance(result, dict) else None
                    return SendResult(
                        ok=True,
                        attempts=attempt,
                        detail="delivered",
                        message_id=message_id if isinstance(message_id, int) else None,
                        status_code=200,
                    )
                description = body.get("description")
                detail = self._safe(
                    f"telegram HTTP {response.status_code}"
                    + (f": {description}" if isinstance(description, str) else "")
                )
                if response.status_code == 429:
                    retry_after = _retry_after(response, body)
                elif response.status_code < 500:
                    # Other 4xx (bad chat, bad HTML, unauthorized): retrying cannot help.
                    log.error(
                        "telegram_send_rejected",
                        extra={"fields": {"attempt": attempt, "detail": detail}},
                    )
                    return SendResult(False, attempt, detail, status_code=status_code)

            if attempt >= attempts_allowed:
                break
            if retry_after is not None:
                delay = min(retry_after, self._config.max_retry_after_s)
            else:
                delay = backoff_delay(
                    attempt, self._config.backoff_base_s, self._config.backoff_cap_s, self._rand
                )
            log.warning(
                "telegram_send_retry",
                extra={
                    "fields": {
                        "attempt": attempt,
                        "max_attempts": attempts_allowed,
                        "delay_s": round(delay, 3),
                        "detail": detail,
                    }
                },
            )
            await self._sleep(delay)

        return SendResult(False, attempts_allowed, detail, status_code=status_code)


def _json_object(response: httpx.Response) -> dict[str, Any]:
    try:
        body = response.json()
    except ValueError:
        return {}
    return body if isinstance(body, dict) else {}


def _retry_after(response: httpx.Response, body: dict[str, Any]) -> float:
    """Seconds Telegram asked us to wait: parameters.retry_after, else Retry-After."""
    parameters = body.get("parameters")
    candidates: list[Any] = []
    if isinstance(parameters, dict):
        candidates.append(parameters.get("retry_after"))
    candidates.append(response.headers.get("retry-after"))
    for candidate in candidates:
        try:
            value = float(candidate)
        except (TypeError, ValueError):
            continue
        if value >= 0:
            return value
    return 1.0
