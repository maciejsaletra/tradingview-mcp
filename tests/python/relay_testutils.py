"""Shared helpers for the relay tests. Telegram is always mocked; nothing here
talks to the network and every credential below is an obvious fake."""

from __future__ import annotations

import dataclasses
import json
import threading
import time
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any

import httpx

from relay.app.config import DedupeConfig, RateLimitConfig, Settings, TelegramConfig

FAKE_TOKEN = "000000:FAKE-TEST-TOKEN-not-a-real-bot"
FAKE_SECRET = "fake-webhook-secret-for-tests-only"
CHAT_ID = -1001234567890
THREAD_ID = 42
ADMIN_CHAT_ID = 777
FIXED_NOW = datetime(2026, 12, 18, 14, 0, 30, tzinfo=UTC)


def make_settings(**overrides: Any) -> Settings:
    base = Settings(
        telegram_bot_token=FAKE_TOKEN,
        telegram_chat_id=CHAT_ID,
        telegram_thread_id=THREAD_ID,
        webhook_secret=FAKE_SECRET,
        paper_trade=False,
        rate_limit=RateLimitConfig(window_s=60.0, per_ip_max=1000, global_max=1000),
        telegram=TelegramConfig(
            api_base="https://telegram.invalid",
            max_attempts=3,
            backoff_base_s=1.0,
            backoff_cap_s=8.0,
        ),
        dedupe=DedupeConfig(ttl_s=3600.0),
        shutdown_drain_s=2.0,
    )
    return dataclasses.replace(base, **overrides)


def payload(**overrides: Any) -> dict[str, Any]:
    body: dict[str, Any] = {
        "secret": FAKE_SECRET,
        "symbol": "MGC1!",
        "tf": "60",
        "pattern": "falling_wedge",
        "side": "long",
        "entry": 2345.6,
        "sl": 2338.1,
        "tp1": 2353.1,
        "tp2": 2361.0,
        "score": 72,
        "id": "xau-60-20261218-1400",
        "event": "open",
    }
    body.update(overrides)
    return body


def ok_response(message_id: int = 1001) -> httpx.Response:
    return httpx.Response(200, json={"ok": True, "result": {"message_id": message_id}})


def error_response(status: int, description: str = "error", **parameters: Any) -> httpx.Response:
    body: dict[str, Any] = {"ok": False, "error_code": status, "description": description}
    if parameters:
        body["parameters"] = parameters
    return httpx.Response(status, json=body)


Step = httpx.Response | Exception | Callable[[httpx.Request], httpx.Response]


class FakeTelegram:
    """Scripted Bot API. Records every sendMessage payload it receives."""

    def __init__(self, script: list[Step] | None = None) -> None:
        self.script: list[Step] = list(script or [])
        self.requests: list[dict[str, Any]] = []
        self.urls: list[str] = []
        self.finished = 0
        self.gate: threading.Event | None = None  # set to block responses until released
        self._next_message_id = 1000

    async def _handle(self, request: httpx.Request) -> httpx.Response:
        import asyncio

        self.urls.append(str(request.url))
        self.requests.append(json.loads(request.content))
        while self.gate is not None and not self.gate.is_set():
            await asyncio.sleep(0.005)
        try:
            step: Step | None = self.script.pop(0) if self.script else None
            if step is None:
                self._next_message_id += 1
                return ok_response(self._next_message_id)
            if isinstance(step, Exception):
                raise step
            if callable(step):
                return step(request)
            return step
        finally:
            self.finished += 1

    @property
    def transport(self) -> httpx.MockTransport:
        return httpx.MockTransport(self._handle)


class SleepRecorder:
    """Stand-in for asyncio.sleep that returns immediately and records delays."""

    def __init__(self) -> None:
        self.delays: list[float] = []

    async def __call__(self, delay: float) -> None:
        self.delays.append(delay)


class ManualClock:
    def __init__(self, start: float = 1000.0) -> None:
        self.t = start

    def __call__(self) -> float:
        return self.t

    def advance(self, seconds: float) -> None:
        self.t += seconds


def wait_until(predicate: Callable[[], bool], timeout: float = 3.0) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return True
        time.sleep(0.005)
    return predicate()
