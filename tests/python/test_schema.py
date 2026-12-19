from __future__ import annotations

from typing import Any

import pytest
from pydantic import ValidationError
from relay_testutils import FAKE_SECRET, payload

from relay.app.schema import Alert, public_errors

PATTERNS = [
    "ascending_triangle",
    "descending_triangle",
    "symmetrical_triangle",
    "rising_wedge",
    "falling_wedge",
    "bull_flag",
    "bear_flag",
    "bull_pennant",
    "bear_pennant",
]
SHORT = {"side": "short", "entry": 2345.6, "sl": 2353.1, "tp1": 2338.1, "tp2": 2330.0}


def test_valid_long_open() -> None:
    alert = Alert.model_validate(payload())
    assert alert.side == "long" and alert.event == "open"
    assert alert.of_flag is None and alert.price is None


def test_valid_short_open() -> None:
    assert Alert.model_validate(payload(**SHORT)).side == "short"


@pytest.mark.parametrize("pattern", PATTERNS)
def test_all_patterns_accepted(pattern: str) -> None:
    assert Alert.model_validate(payload(pattern=pattern)).pattern == pattern


@pytest.mark.parametrize("event", ["tp1", "tp2", "sl", "timeout"])
def test_update_events_accept_price(event: str) -> None:
    alert = Alert.model_validate(payload(event=event, price=2353.1))
    assert alert.price == 2353.1


@pytest.mark.parametrize("of_flag", [True, False, None])
def test_of_flag_optional(of_flag: bool | None) -> None:
    assert Alert.model_validate(payload(of_flag=of_flag)).of_flag is of_flag


def test_tp1_equal_tp2_allowed() -> None:
    Alert.model_validate(payload(tp1=2353.1, tp2=2353.1))


@pytest.mark.parametrize(
    "overrides",
    [
        {"pattern": "head_and_shoulders"},
        {"side": "buy"},
        {"event": "close"},
        {"unexpected": 1},
        {"entry": 0},
        {"entry": -1.0},
        {"sl": "2338.1"},
        {"score": 101},
        {"score": -1},
        {"score": True},
        {"id": ""},
        {"id": "x" * 129},
        {"id": "bad id <b>"},
        {"symbol": "<script>"},
        {"tf": "1 h"},
        {"of_flag": "yes"},
        {"price": 0},
    ],
)
def test_rejected_fields(overrides: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        Alert.model_validate(payload(**overrides))


@pytest.mark.parametrize("missing", ["secret", "symbol", "entry", "id", "event", "score"])
def test_missing_required_field(missing: str) -> None:
    body = payload()
    del body[missing]
    with pytest.raises(ValidationError):
        Alert.model_validate(body)


@pytest.mark.parametrize(
    "overrides",
    [
        {"sl": 2346.0},  # long: sl above entry
        {"tp1": 2345.0},  # long: tp1 below entry
        {"tp2": 2350.0},  # long: tp2 below tp1
        {"sl": 2345.6},  # long: sl == entry
        {**SHORT, "sl": 2340.0},  # short: sl below entry
        {**SHORT, "tp1": 2350.0},  # short: tp1 above entry
        {**SHORT, "tp2": 2340.0},  # short: tp2 above tp1
    ],
)
def test_open_bad_geometry_rejected(overrides: dict[str, Any]) -> None:
    with pytest.raises(ValidationError, match="geometry"):
        Alert.model_validate(payload(**overrides))


def test_geometry_only_checked_on_open() -> None:
    # After TP1 the Pine script may report a breakeven stop: sl == entry.
    Alert.model_validate(payload(event="tp2", sl=2345.6))


def test_public_errors_do_not_echo_input() -> None:
    with pytest.raises(ValidationError) as info:
        Alert.model_validate(payload(sl=2346.0, pattern="nope"))
    errors = public_errors(info.value)
    assert errors and all(set(e) == {"loc", "msg", "type"} for e in errors)
    assert FAKE_SECRET not in repr(errors)


def test_secret_not_in_repr() -> None:
    assert FAKE_SECRET not in repr(Alert.model_validate(payload()))
