"""TelegramClient against a mocked Bot API (httpx.MockTransport). No network."""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Callable
from typing import Any

import httpx
import pytest
from relay_testutils import (
    CHAT_ID,
    FAKE_SECRET,
    FAKE_TOKEN,
    FIXED_NOW,
    THREAD_ID,
    FakeTelegram,
    SleepRecorder,
    error_response,
    ok_response,
    payload,
)

from relay.app.config import TelegramConfig
from relay.app.formatting import format_alert, format_test_message
from relay.app.logging_setup import JsonFormatter, configure_logging
from relay.app.schema import Alert
from relay.app.telegram import SendResult, TelegramClient, backoff_delay

CONFIG = TelegramConfig(
    api_base="https://telegram.invalid",
    max_attempts=4,
    backoff_base_s=1.0,
    backoff_cap_s=3.0,
    max_retry_after_s=60.0,
)


def send(
    fake: FakeTelegram,
    sleeper: SleepRecorder,
    rand: Callable[[], float] = lambda: 1.0,
    **kwargs: Any,
) -> SendResult:
    async def go() -> SendResult:
        async with httpx.AsyncClient(transport=fake.transport) as http:
            client = TelegramClient(FAKE_TOKEN, CONFIG, http, sleep=sleeper, rand=rand)
            return await client.send_message(CHAT_ID, "<b>hi</b>", **kwargs)

    return asyncio.run(go())


def test_send_payload_shape() -> None:
    fake, sleeper = FakeTelegram([ok_response(555)]), SleepRecorder()
    result = send(fake, sleeper, thread_id=THREAD_ID)
    assert result == SendResult(True, 1, "delivered", message_id=555, status_code=200)
    assert fake.urls == [f"https://telegram.invalid/bot{FAKE_TOKEN}/sendMessage"]
    assert fake.requests == [
        {
            "chat_id": CHAT_ID,
            "text": "<b>hi</b>",
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
            "message_thread_id": THREAD_ID,
        }
    ]
    assert isinstance(fake.requests[0]["message_thread_id"], int)
    assert sleeper.delays == []


def test_reply_fields() -> None:
    fake = FakeTelegram()
    send(fake, SleepRecorder(), thread_id=THREAD_ID, reply_to_message_id=9)
    assert fake.requests[0]["reply_to_message_id"] == 9
    assert fake.requests[0]["allow_sending_without_reply"] is True


def test_retry_then_success() -> None:
    fake = FakeTelegram(
        [error_response(502, "Bad Gateway"), httpx.ReadTimeout("slow"), ok_response(7)]
    )
    sleeper = SleepRecorder()
    result = send(fake, sleeper)
    assert result.ok and result.attempts == 3 and result.message_id == 7
    assert len(fake.requests) == 3
    assert sleeper.delays == [1.0, 2.0]  # exponential; rand=1.0 -> full step


def test_backoff_is_capped_and_jittered() -> None:
    assert backoff_delay(1, 1.0, 30.0, lambda: 0.0) == 0.5
    assert backoff_delay(3, 1.0, 30.0, lambda: 1.0) == 4.0
    assert backoff_delay(10, 1.0, 30.0, lambda: 1.0) == 30.0
    fake = FakeTelegram([error_response(500)] * 4)
    sleeper = SleepRecorder()
    result = send(fake, sleeper, rand=lambda: 0.0)
    assert not result.ok and result.attempts == 4
    assert sleeper.delays == [0.5, 1.0, 1.5]  # 50% of min(cap=3, 1/2/4)


def test_429_retry_after_honoured() -> None:
    fake = FakeTelegram([error_response(429, "Too Many Requests", retry_after=7), ok_response()])
    sleeper = SleepRecorder()
    result = send(fake, sleeper)
    assert result.ok and result.attempts == 2
    assert sleeper.delays == [7.0]


def test_429_retry_after_is_capped() -> None:
    fake = FakeTelegram([error_response(429, "flood", retry_after=9999), ok_response()])
    sleeper = SleepRecorder()
    assert send(fake, sleeper).ok
    assert sleeper.delays == [60.0]


@pytest.mark.parametrize("status", [400, 401, 403, 404])
def test_no_retry_on_other_4xx(status: int) -> None:
    fake = FakeTelegram([error_response(status, "Bad Request: chat not found")])
    sleeper = SleepRecorder()
    result = send(fake, sleeper)
    assert not result.ok and result.attempts == 1 and result.status_code == status
    assert "chat not found" in result.detail
    assert len(fake.requests) == 1 and sleeper.delays == []


def test_gives_up_after_max_attempts() -> None:
    fake = FakeTelegram([httpx.ConnectError("down")] * 10)
    sleeper = SleepRecorder()
    result = send(fake, sleeper)
    assert not result.ok and result.attempts == 4
    assert len(fake.requests) == 4 and len(sleeper.delays) == 3


def test_single_attempt_override() -> None:
    fake = FakeTelegram([error_response(500)] * 3)
    result = send(fake, SleepRecorder(), max_attempts=1)
    assert not result.ok and result.attempts == 1 and len(fake.requests) == 1


def test_token_never_leaks_on_network_error(caplog: pytest.LogCaptureFixture) -> None:
    configure_logging("DEBUG", (FAKE_TOKEN, FAKE_SECRET))

    def boom(request: httpx.Request) -> httpx.Response:
        # Worst case: the exception text itself carries the URL (and so the token).
        raise httpx.ConnectError(f"connection failed for {request.url}", request=request)

    def leaky(request: httpx.Request) -> httpx.Response:
        return httpx.Response(500, json={"ok": False, "description": f"upstream {request.url}"})

    fake = FakeTelegram([boom, leaky, boom, boom])
    with caplog.at_level(logging.DEBUG):
        result = send(fake, SleepRecorder())

    assert not result.ok and result.attempts == 4
    assert FAKE_TOKEN in fake.urls[0]  # the token really was in the request URL
    assert FAKE_TOKEN not in result.detail
    assert result.detail == "network error: ConnectError"
    assert caplog.records, "expected retry log lines"
    formatter = JsonFormatter()
    for record in caplog.records:
        assert FAKE_TOKEN not in record.getMessage()
        assert FAKE_TOKEN not in formatter.format(record)
        assert FAKE_TOKEN not in repr(record.__dict__)
    assert FAKE_TOKEN not in caplog.text
    # The leaky Telegram description was scrubbed, not silently dropped.
    assert any("upstream" in repr(r.__dict__) and "[REDACTED]" in repr(r.__dict__) for r in caplog.records)


def test_non_http_client_error_is_contained() -> None:
    fake = FakeTelegram([RuntimeError(f"weird failure https://x/bot{FAKE_TOKEN}/sendMessage")])
    result = send(fake, SleepRecorder())
    assert not result.ok and result.detail == "client error: RuntimeError"


# --- message formatting -----------------------------------------------------


def test_open_message_format() -> None:
    alert = Alert.model_validate(payload(of_flag=True))
    text = format_alert(alert, "XAU", paper=False, received_at=FIXED_NOW)
    assert text.splitlines() == [
        "<b>XAU | 1h | LONG | Falling wedge breakout</b>",
        "Entry 2345.6 | SL 2338.1 | TP1 2353.1 | TP2 2361.0",
        "R:R 1:1.0 / 1:2.05 | Score 72/100",
        "Symbol: MGC1!",
        "Time (UTC): 2026-12-18 14:00 | ID: <code>xau-60-20261218-1400</code>",
        "Order-flow flag: yes (forward-test only)",
        "<i>Not financial advice. Trading involves risk of loss.</i>",
    ]


def test_paper_prefix_and_no_flag_line() -> None:
    alert = Alert.model_validate(payload())
    paper = format_alert(alert, "XAU", paper=True, received_at=FIXED_NOW)
    live = format_alert(alert, "XAU", paper=False, received_at=FIXED_NOW)
    assert paper.startswith("<b>[PAPER] XAU | 1h | LONG | ")
    assert "[PAPER]" not in live
    assert "Order-flow" not in paper


def test_short_open_and_flag_no() -> None:
    alert = Alert.model_validate(
        payload(
            side="short", pattern="bear_flag", tf="15", of_flag=False,
            entry=2345.6, sl=2353.1, tp1=2338.1, tp2=2330.6,
        )
    )
    lines = format_alert(alert, "XAU", paper=False, received_at=FIXED_NOW).splitlines()
    assert lines[0] == "<b>XAU | 15m | SHORT | Bear flag breakout</b>"
    assert lines[2] == "R:R 1:1.0 / 1:2.0 | Score 72/100"
    assert "Order-flow flag: no (forward-test only)" in lines


@pytest.mark.parametrize(
    ("event", "expected"),
    [
        ("tp1", "TP1 HIT (50% closed, stop to breakeven)"),
        ("tp2", "TP2 HIT (trade closed)"),
        ("sl", "STOPPED OUT"),
        ("timeout", "TIME STOP (closed at market)"),
    ],
)
def test_update_message_format(event: str, expected: str) -> None:
    alert = Alert.model_validate(payload(event=event, price=2353.1))
    lines = format_alert(alert, "XAU", paper=False, received_at=FIXED_NOW).splitlines()
    assert lines == [
        f"<b>XAU | 1h | LONG | Falling wedge - {expected}</b>",
        "Price 2353.1",
        "Symbol: MGC1!",
        "Time (UTC): 2026-12-18 14:00 | ID: <code>xau-60-20261218-1400</code>",
        "<i>Not financial advice. Trading involves risk of loss.</i>",
    ]


def test_update_without_price_omits_price_line() -> None:
    alert = Alert.model_validate(payload(event="timeout"))
    assert "Price" not in format_alert(alert, "XAU", paper=True, received_at=FIXED_NOW)


def test_user_fields_are_html_escaped() -> None:
    # The schema already restricts charsets; construct directly to prove the
    # formatter escapes on its own as well.
    alert = Alert.model_construct(
        **{**payload(), "symbol": "<b>&MGC", "id": "<i>x</i>", "tf": "<1h>", "of_flag": None, "price": None}
    )
    text = format_alert(alert, "X<AU>", paper=False, received_at=FIXED_NOW)
    assert "X&lt;AU&gt;" in text and "&lt;1h&gt;" in text
    assert "Symbol: &lt;b&gt;&amp;MGC" in text
    assert "<code>&lt;i&gt;x&lt;/i&gt;</code>" in text


def test_test_message_is_clearly_marked() -> None:
    text = format_test_message("XAU", paper=True, now=FIXED_NOW)
    assert "TEST MESSAGE - not a signal" in text
