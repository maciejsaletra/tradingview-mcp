"""Webhook payload schema (pydantic v2)."""

from __future__ import annotations

from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

Pattern = Literal[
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
Side = Literal["long", "short"]
Event = Literal["open", "tp1", "tp2", "sl", "timeout"]

UPDATE_EVENTS: frozenset[str] = frozenset({"tp1", "tp2", "sl", "timeout"})

Price = Annotated[float, Field(gt=0, allow_inf_nan=False)]


class Alert(BaseModel):
    """One TradingView alert. Unknown fields are rejected.

    Validation is strict: numbers must be JSON numbers (not quoted strings)
    and of_flag must be a JSON boolean or null.
    """

    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)

    secret: str = Field(repr=False)
    symbol: str = Field(min_length=1, max_length=32, pattern=r"^[A-Za-z0-9_.:!\-]+$")
    tf: str = Field(min_length=1, max_length=8, pattern=r"^[A-Za-z0-9]+$")
    pattern: Pattern
    side: Side
    entry: Price
    sl: Price
    tp1: Price
    tp2: Price
    score: Annotated[float, Field(ge=0, le=100, allow_inf_nan=False)]
    id: str = Field(min_length=1, max_length=128, pattern=r"^[A-Za-z0-9_.:\-]+$")
    event: Event
    of_flag: bool | None = None
    price: Price | None = None

    @model_validator(mode="after")
    def _check_geometry(self) -> Self:
        if self.event != "open":
            return self
        if self.side == "long":
            ok = self.sl < self.entry < self.tp1 <= self.tp2
            rule = "sl < entry < tp1 <= tp2"
        else:
            ok = self.sl > self.entry > self.tp1 >= self.tp2
            rule = "sl > entry > tp1 >= tp2"
        if not ok:
            raise ValueError(f"invalid price geometry: a {self.side} open needs {rule}")
        return self


def public_errors(exc: ValidationError) -> list[dict[str, object]]:
    """Validation errors safe to return to the caller: no input values echoed."""
    return [
        {"loc": list(err["loc"]), "msg": err["msg"], "type": err["type"]}
        for err in exc.errors(include_url=False, include_context=False, include_input=False)
    ]


def error_summary(exc: ValidationError) -> list[str]:
    """Compact 'field: error_type' strings for logs (no input values)."""
    return [
        f"{'.'.join(str(part) for part in err['loc']) or 'body'}: {err['type']}"
        for err in exc.errors(include_url=False, include_context=False, include_input=False)
    ]
