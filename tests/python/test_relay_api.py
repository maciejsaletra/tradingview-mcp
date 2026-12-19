"""End-to-end tests of the FastAPI app with fake settings and mocked Telegram."""

from __future__ import annotations

import json
import logging
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import httpx
import pytest
from fastapi.testclient import TestClient
from relay_testutils import (
    ADMIN_CHAT_ID,
    CHAT_ID,
    FAKE_SECRET,
    FAKE_TOKEN,
    FIXED_NOW,
    THREAD_ID,
    FakeTelegram,
    ManualClock,
    SleepRecorder,
    error_response,
    make_settings,
    ok_response,
    payload,
    wait_until,
)

from relay.app.config import ConfigError, RateLimitConfig, load_settings
from relay.app.main import build_app, create_app


@contextmanager
def relay(
    fake: FakeTelegram | None = None, clock: ManualClock | None = None, **overrides: Any
) -> Iterator[tuple[TestClient, FakeTelegram, SleepRecorder]]:
    fake = fake or FakeTelegram()
    sleeper = SleepRecorder()
    kwargs: dict[str, Any] = {"sleep": sleeper, "now": lambda: FIXED_NOW, "rand": lambda: 1.0}
    if clock is not None:
        kwargs["monotonic"] = clock
    app = create_app(make_settings(**overrides), transport=fake.transport, **kwargs)
    with TestClient(app) as client:
        yield client, fake, sleeper


def settled(client: TestClient, n: int) -> bool:
    """Wait until n deliveries have finished (delivered or failed)."""
    stats = client.app.state.stats  # type: ignore[attr-defined]
    return wait_until(lambda: stats.delivered + stats.failed >= n)


# --- happy path ---------------------------------------------------------------


def test_open_alert_accepted_and_delivered() -> None:
    with relay() as (client, fake, _):
        response = client.post("/tv-webhook", json=payload())
        assert response.status_code == 202
        assert response.json() == {"status": "accepted", "id": "xau-60-20261218-1400"}
        assert settled(client, 1)
    sent = fake.requests[0]
    assert sent["chat_id"] == CHAT_ID and sent["message_thread_id"] == THREAD_ID
    assert sent["parse_mode"] == "HTML" and sent["disable_web_page_preview"] is True
    assert "reply_to_message_id" not in sent
    assert sent["text"].startswith("<b>XAU | 1h | LONG | Falling wedge breakout</b>")
    assert "Time (UTC): 2026-12-18 14:00" in sent["text"]


def test_text_plain_body_is_parsed_as_json() -> None:
    with relay() as (client, fake, _):
        response = client.post(
            "/tv-webhook",
            content=json.dumps(payload()),
            headers={"content-type": "text/plain; charset=utf-8"},
        )
        assert response.status_code == 202
        assert settled(client, 1)
    assert len(fake.requests) == 1


def test_paper_prefix_when_flag_on() -> None:
    with relay(paper_trade=True) as (client, fake, _):
        client.post("/tv-webhook", json=payload())
        client.post("/tv-webhook", json=payload(event="sl", price=2338.1))
        assert settled(client, 2)
    assert fake.requests[0]["text"].startswith("<b>[PAPER] XAU | 1h | LONG | ")
    assert fake.requests[1]["text"].startswith("<b>[PAPER] XAU | 1h | LONG | Falling wedge - STOPPED OUT")


def test_webhook_returns_before_slow_telegram_finishes() -> None:
    fake = FakeTelegram()
    fake.gate = threading.Event()  # Telegram "hangs" until released
    try:
        with relay(fake) as (client, _, _):
            response = client.post("/tv-webhook", json=payload())
            assert response.status_code == 202
            assert response.elapsed.total_seconds() < 1.0
            assert wait_until(lambda: len(fake.requests) == 1)  # send is in flight...
            assert fake.finished == 0  # ...and has not completed
            assert client.get("/health").json()["counters"]["delivered"] == 0
            fake.gate.set()
            assert settled(client, 1)
            assert client.get("/health").json()["counters"]["delivered"] == 1
    finally:
        fake.gate.set()


# --- rejections, in order of checks ---------------------------------------------


def test_body_too_large_413() -> None:
    with relay() as (client, fake, _):
        big = json.dumps(payload(id="x" * 100) | {"pad": "y" * 9000})
        assert client.post("/tv-webhook", content=big).status_code == 413
    assert fake.requests == []


def test_rate_limit_429_per_ip() -> None:
    clock = ManualClock()
    limits = RateLimitConfig(window_s=60.0, per_ip_max=3, global_max=100)
    with relay(clock=clock, rate_limit=limits) as (client, _, _):
        codes = [
            client.post("/tv-webhook", json=payload(id=f"t{i}")).status_code for i in range(5)
        ]
        assert codes == [202, 202, 202, 429, 429]
        limited = client.post("/tv-webhook", json=payload(id="t9"))
        assert limited.status_code == 429 and "retry-after" in limited.headers
        clock.advance(61)
        assert client.post("/tv-webhook", json=payload(id="t10")).status_code == 202


def test_rate_limit_applies_before_auth() -> None:
    limits = RateLimitConfig(window_s=60.0, per_ip_max=100, global_max=2)
    with relay(rate_limit=limits) as (client, _, _):
        bad = payload(secret="wrong")
        codes = [client.post("/tv-webhook", json=bad).status_code for _ in range(4)]
        assert codes == [401, 401, 429, 429]


def test_invalid_json_400() -> None:
    with relay() as (client, fake, _):
        assert client.post("/tv-webhook", content="not json {").status_code == 400
        assert client.post("/tv-webhook", content=b"\xff\xfe").status_code == 400
        assert client.post("/tv-webhook", content='{"entry": NaN}').status_code == 400
    assert fake.requests == []


def test_wrong_and_missing_secret_are_indistinguishable_401() -> None:
    with relay() as (client, fake, _):
        wrong = client.post("/tv-webhook", json=payload(secret="wrong"))
        missing_body = payload()
        del missing_body["secret"]
        missing = client.post("/tv-webhook", json=missing_body)
        non_string = client.post("/tv-webhook", json=payload(secret=12345))
        not_object = client.post("/tv-webhook", json=[1, 2, 3])
        # A wrong secret on an otherwise invalid body is still 401, not 422.
        invalid_too = client.post("/tv-webhook", json={"secret": "wrong", "junk": True})
        responses = [wrong, missing, non_string, not_object, invalid_too]
        assert [r.status_code for r in responses] == [401] * 5
        assert len({r.text for r in responses}) == 1
        assert FAKE_SECRET not in wrong.text
    assert fake.requests == []


@pytest.mark.parametrize(
    "overrides",
    [
        {"pattern": "cup_and_handle"},
        {"extra_field": "nope"},
        {"sl": 2350.0},  # long with sl above entry
        {"side": "short"},  # long geometry sent as short
        {"score": 150},
        {"id": "has spaces"},
    ],
)
def test_schema_violation_422(overrides: dict[str, Any]) -> None:
    with relay() as (client, fake, _):
        response = client.post("/tv-webhook", json=payload(**overrides))
        assert response.status_code == 422
        assert FAKE_SECRET not in response.text
        assert all(set(e) == {"loc", "msg", "type"} for e in response.json()["detail"])
    assert fake.requests == []


# --- dedupe -------------------------------------------------------------------


def test_duplicate_id_event_sent_once() -> None:
    with relay() as (client, fake, _):
        first = client.post("/tv-webhook", json=payload())
        second = client.post("/tv-webhook", json=payload())
        assert first.status_code == 202
        assert second.status_code == 200
        assert second.json() == {"status": "duplicate", "id": "xau-60-20261218-1400"}
        assert settled(client, 1)
        counters = client.get("/health").json()["counters"]
        assert counters["duplicates"] == 1 and counters["accepted"] == 1
    assert len(fake.requests) == 1


def test_dedupe_survives_restart_with_sqlite(tmp_path: Path) -> None:
    from relay.app.config import DedupeConfig

    cfg = DedupeConfig(ttl_s=3600.0, sqlite_path=str(tmp_path / "seen.sqlite3"))
    with relay(dedupe=cfg) as (client, fake, _):
        assert client.post("/tv-webhook", json=payload()).status_code == 202
        assert settled(client, 1)
    with relay(dedupe=cfg) as (client, fake2, _):
        assert client.post("/tv-webhook", json=payload()).json()["status"] == "duplicate"
    assert len(fake.requests) == 1 and fake2.requests == []


# --- updates ------------------------------------------------------------------


def test_update_replies_to_open_message_and_contains_id() -> None:
    fake = FakeTelegram([ok_response(4321)])
    with relay(fake) as (client, _, _):
        assert client.post("/tv-webhook", json=payload()).status_code == 202
        update = payload(event="tp1", price=2353.1)
        assert client.post("/tv-webhook", json=update).status_code == 202
        assert settled(client, 2)
    assert len(fake.requests) == 2
    sent = fake.requests[1]
    assert sent["reply_to_message_id"] == 4321
    assert sent["allow_sending_without_reply"] is True
    assert sent["message_thread_id"] == THREAD_ID
    assert "<code>xau-60-20261218-1400</code>" in sent["text"]
    assert "TP1 HIT (50% closed, stop to breakeven)" in sent["text"]
    assert "Price 2353.1" in sent["text"]


def test_update_without_known_open_is_sent_with_warning(
    caplog: pytest.LogCaptureFixture,
) -> None:
    with caplog.at_level(logging.INFO, logger="relay"):
        with relay() as (client, fake, _):
            response = client.post("/tv-webhook", json=payload(event="tp2", id="orphan-1"))
            assert response.status_code == 202
            assert settled(client, 1)
    assert "reply_to_message_id" not in fake.requests[0]
    assert "TP2 HIT (trade closed)" in fake.requests[0]["text"]
    warnings = [r for r in caplog.records if r.getMessage() == "update_without_known_open"]
    assert len(warnings) == 1 and warnings[0].levelno == logging.WARNING
    assert warnings[0].fields["id"] == "orphan-1"  # type: ignore[attr-defined]


# --- failures -----------------------------------------------------------------


def test_retry_then_success_through_app() -> None:
    fake = FakeTelegram([error_response(500), error_response(429, "flood", retry_after=5)])
    with relay(fake) as (client, _, sleeper):
        client.post("/tv-webhook", json=payload())
        assert settled(client, 1)
        counters = client.get("/health").json()["counters"]
    assert counters["delivered"] == 1 and counters["failed"] == 0
    assert len(fake.requests) == 3
    assert sleeper.delays == [1.0, 5.0]


def test_final_failure_triggers_admin_notice() -> None:
    fake = FakeTelegram([error_response(500, "Internal Server Error")] * 3)
    with relay(fake, telegram_admin_chat_id=ADMIN_CHAT_ID) as (client, _, _):
        client.post("/tv-webhook", json=payload())
        assert settled(client, 1)
        assert wait_until(lambda: len(fake.requests) == 4)
        counters = client.get("/health").json()["counters"]
        assert counters["failed"] == 1 and counters["delivered"] == 0
        assert wait_until(lambda: client.get("/health").json()["counters"]["admin_notices"] == 1)
        # The failed pair was released, so the same alert may be sent again.
        assert client.post("/tv-webhook", json=payload()).status_code == 202
        assert settled(client, 2)
    assert [r["chat_id"] for r in fake.requests[:4]] == [CHAT_ID] * 3 + [ADMIN_CHAT_ID]
    notice = fake.requests[3]
    assert "message_thread_id" not in notice
    assert "FAILED" in notice["text"] and "xau-60-20261218-1400" in notice["text"]
    assert FAKE_TOKEN not in notice["text"]


def test_failed_admin_notice_is_single_attempt() -> None:
    fake = FakeTelegram([error_response(500)] * 10)
    with relay(fake, telegram_admin_chat_id=ADMIN_CHAT_ID) as (client, _, _):
        client.post("/tv-webhook", json=payload())
        assert settled(client, 1)
        assert wait_until(lambda: fake.finished == 4)
    assert len(fake.requests) == 4  # 3 tries + exactly one admin attempt


def test_no_admin_notice_when_admin_chat_unset() -> None:
    fake = FakeTelegram([error_response(400, "Bad Request: chat not found")])
    with relay(fake) as (client, _, _):
        client.post("/tv-webhook", json=payload())
        assert settled(client, 1)
    assert len(fake.requests) == 1


def test_token_and_secret_never_leak_through_app(
    caplog: pytest.LogCaptureFixture, capsys: pytest.CaptureFixture[str]
) -> None:
    def boom(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError(f"cannot reach {request.url}", request=request)

    fake = FakeTelegram([boom] * 3 + [boom] + [boom] * 3)
    with caplog.at_level(logging.DEBUG):
        with relay(fake, telegram_admin_chat_id=ADMIN_CHAT_ID) as (client, _, _):
            client.post("/tv-webhook", json=payload())
            assert settled(client, 1)
            test_response = client.post("/test", headers={"X-Webhook-Secret": FAKE_SECRET})
            health = client.get("/health")
    assert test_response.status_code == 502
    body = test_response.json()
    assert body["delivered"] is False and body["detail"] == "network error: ConnectError"
    stderr = capsys.readouterr().err
    assert "delivery_failed" in stderr  # JSON lines were really emitted
    for blob in (test_response.text, health.text, caplog.text, stderr):
        assert FAKE_TOKEN not in blob
        assert FAKE_SECRET not in blob
    for record in caplog.records:
        assert FAKE_TOKEN not in repr(record.__dict__)
        assert FAKE_SECRET not in repr(record.__dict__)
    for line in stderr.splitlines():
        json.loads(line)  # every log line is valid JSON


# --- /health and /test ----------------------------------------------------------


def test_health() -> None:
    clock = ManualClock()
    with relay(clock=clock, paper_trade=True) as (client, _, _):
        clock.advance(12.5)
        response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok" and body["paper"] is True
    assert body["uptime_s"] == 12.5 and body["queue_depth"] == 0
    assert set(body["counters"]) >= {"accepted", "delivered", "failed", "duplicates"}
    assert FAKE_TOKEN not in response.text and FAKE_SECRET not in response.text
    assert str(CHAT_ID) not in response.text


def test_test_endpoint_requires_secret_header() -> None:
    with relay() as (client, fake, _):
        assert client.post("/test").status_code == 401
        assert client.post("/test", headers={"X-Webhook-Secret": "wrong"}).status_code == 401
    assert fake.requests == []


def test_test_endpoint_waits_and_reports_delivery() -> None:
    fake = FakeTelegram([error_response(503), ok_response(99)])
    with relay(fake) as (client, _, sleeper):
        response = client.post("/test", headers={"X-Webhook-Secret": FAKE_SECRET})
    assert response.status_code == 200
    assert response.json() == {
        "delivered": True, "detail": "delivered", "attempts": 2, "message_id": 99,
    }
    assert sleeper.delays == [1.0]
    sent = fake.requests[-1]
    assert "TEST MESSAGE - not a signal" in sent["text"]
    assert sent["chat_id"] == CHAT_ID and sent["message_thread_id"] == THREAD_ID


def test_test_endpoint_reports_failure_detail() -> None:
    fake = FakeTelegram([error_response(400, "Bad Request: message thread not found")])
    with relay(fake) as (client, _, _):
        response = client.post("/test", headers={"X-Webhook-Secret": FAKE_SECRET})
    assert response.status_code == 502
    body = response.json()
    assert body["delivered"] is False
    assert "message thread not found" in body["detail"]


# --- configuration --------------------------------------------------------------

FULL_ENV = {
    "TELEGRAM_BOT_TOKEN": FAKE_TOKEN,
    "TELEGRAM_CHAT_ID": str(CHAT_ID),
    "TELEGRAM_THREAD_ID": "42",
    "WEBHOOK_SECRET": FAKE_SECRET,
}


def test_missing_env_names_every_missing_variable() -> None:
    with pytest.raises(ConfigError) as info:
        load_settings(env={"TELEGRAM_CHAT_ID": str(CHAT_ID)})
    message = str(info.value)
    assert "TELEGRAM_BOT_TOKEN" in message
    assert "TELEGRAM_THREAD_ID" in message and "TELEGRAM_THREAD_XAU" in message
    assert "WEBHOOK_SECRET" in message
    assert "TELEGRAM_CHAT_ID" not in message  # present, so not reported
    assert str(CHAT_ID) not in message


def test_missing_env_error_names_only_what_is_missing() -> None:
    env = {k: v for k, v in FULL_ENV.items() if k != "WEBHOOK_SECRET"}
    with pytest.raises(ConfigError) as info:
        load_settings(env=env)
    assert str(info.value) == "Missing required environment variables: WEBHOOK_SECRET"
    assert FAKE_TOKEN not in str(info.value)


def test_app_startup_fails_without_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in (*FULL_ENV, "TELEGRAM_THREAD_XAU"):
        monkeypatch.delenv(name, raising=False)
    with pytest.raises(ConfigError, match="TELEGRAM_BOT_TOKEN.*TELEGRAM_CHAT_ID.*WEBHOOK_SECRET"):
        build_app()


def test_settings_from_env_and_config_toml() -> None:
    settings = load_settings(env=FULL_ENV)
    assert settings.telegram_chat_id == CHAT_ID and settings.telegram_thread_id == 42
    assert settings.display_symbol == "XAU"
    assert settings.paper_trade is True  # config.toml default
    assert settings.telegram_admin_chat_id is None
    assert settings.dedupe.sqlite_path is None
    assert FAKE_TOKEN not in repr(settings) and FAKE_SECRET not in repr(settings)


def test_thread_id_falls_back_to_thread_xau() -> None:
    env = {k: v for k, v in FULL_ENV.items() if k != "TELEGRAM_THREAD_ID"}
    assert load_settings(env={**env, "TELEGRAM_THREAD_XAU": "77"}).telegram_thread_id == 77
    both = load_settings(env={**FULL_ENV, "TELEGRAM_THREAD_XAU": "77"})
    assert both.telegram_thread_id == 42  # TELEGRAM_THREAD_ID wins when set


def test_optional_env_overrides() -> None:
    settings = load_settings(
        env={**FULL_ENV, "PAPER_TRADE": "false", "TELEGRAM_ADMIN_CHAT_ID": str(ADMIN_CHAT_ID)}
    )
    assert settings.paper_trade is False and settings.telegram_admin_chat_id == ADMIN_CHAT_ID
    with pytest.raises(ConfigError, match="PAPER_TRADE"):
        load_settings(env={**FULL_ENV, "PAPER_TRADE": "maybe"})
    with pytest.raises(ConfigError) as info:
        load_settings(env={**FULL_ENV, "TELEGRAM_THREAD_ID": "not-a-number"})
    assert "TELEGRAM_THREAD_ID" in str(info.value) and "not-a-number" not in str(info.value)
