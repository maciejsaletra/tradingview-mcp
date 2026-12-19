"""Zone-logger events through the relay (Telegram mocked)."""
from __future__ import annotations

from typing import Any

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from relay.app.main import create_app
from relay.app.schema import ZoneEvent
from relay_testutils import FAKE_SECRET, THREAD_ID, FakeTelegram, make_settings


def zone_open(**over: Any) -> dict[str, Any]:
    body: dict[str, Any] = {
        "secret": FAKE_SECRET, "kind": "zone", "symbol": "COMEX:GC1!", "tf": "5", "id": "zl-1765000000-L",
        "event": "open", "side": "long", "variant": "Z2", "sources": "G+P", "levels": "P 3690.5; G 3688.1-3689.9",
        "window": "13:20-17:00", "zone_lo": 3688.1, "zone_hi": 3690.5, "entry": 3691.2, "sl": 3687.1,
        "tp1": 3699.5, "tp2": None, "status": "ok", "trigger": "none", "fp_delta": 120, "fp_ratio": 0.31,
        "fp_with": 2, "fp_against": 0, "fp_opp_stack": 1, "fp_vol": 1.4, "fp_poc": "inside", "fp_abs": "none",
        "fp_pass": True,
    }
    body.update(over)
    return body


def zone_result(**over: Any) -> dict[str, Any]:
    body: dict[str, Any] = {"secret": FAKE_SECRET, "kind": "zone", "symbol": "COMEX:GC1!", "tf": "5",
                            "id": "zl-1765000000-L", "event": "result", "side": "long", "exit": 3687.1,
                            "reason": "stop", "r_net": -1.29}
    body.update(over)
    return body


def run(bodies: list[dict[str, Any]], **settings: Any) -> tuple[list[int], FakeTelegram]:
    tg = FakeTelegram()
    app = create_app(make_settings(**settings), transport=tg.transport)
    with TestClient(app) as client:
        codes = [client.post("/tv-webhook", json=b).status_code for b in bodies]
    return codes, tg


def test_zone_open_and_result_are_delivered_to_the_topic_with_paper_prefix() -> None:
    codes, tg = run([zone_open(), zone_result()], paper_trade=True)
    assert codes == [202, 202]
    assert len(tg.requests) == 2
    first, second = tg.requests
    assert first["message_thread_id"] == THREAD_ID
    assert first["text"].startswith("<b>[PAPER] ")
    assert "zone return Z2 [G+P]" in first["text"] and "rule pass" in first["text"]
    assert "Hyp. entry 3691.2 | SL 3687.1 | TP1 3699.5 | TP2 -" in first["text"]
    assert "RESULT -1.29R after costs" in second["text"]
    assert second.get("reply_to_message_id") or second.get("reply_parameters")
    assert FAKE_SECRET not in first["text"] + second["text"]


def test_zone_event_without_footprint_says_no_data() -> None:
    body = zone_open()
    for k in [k for k in body if k.startswith("fp_")]:
        del body[k]
    codes, tg = run([body])
    assert codes == [202] and "Footprint: no data" in tg.requests[0]["text"]


def test_zone_duplicate_and_bad_secret() -> None:
    codes, tg = run([zone_open(), zone_open(), zone_open(secret="wrong", id="zl-2")])
    assert codes == [202, 200, 401] and len(tg.requests) == 1


@pytest.mark.parametrize("change", [
    {"sources": "X+Y"}, {"extra": 1}, {"entry": "3691.2"}, {"zone_lo": 3700.0}, {"sl": None},
    {"levels": "<b>x</b>"}, {"side": "buy"},
])
def test_zone_open_schema_rejects(change: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        ZoneEvent.model_validate(zone_open(**change))
    codes, tg = run([zone_open(**change)])
    assert codes == [422] and not tg.requests


def test_zone_result_needs_reason_and_r() -> None:
    with pytest.raises(ValidationError):
        ZoneEvent.model_validate(zone_result(r_net=None))
    ZoneEvent.model_validate(zone_result())


def test_pattern_alerts_still_work_alongside_zone_events() -> None:
    from relay_testutils import payload
    codes, tg = run([payload(), zone_open()])
    assert codes == [202, 202] and "breakout" in tg.requests[0]["text"]
