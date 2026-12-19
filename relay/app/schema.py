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


# --- Zone logger events (forward paper logging of confluence-zone returns) ---

ZoneEventKind = Literal["open", "result"]
_SHORT = Field(default=None, max_length=40, pattern=r"^[A-Za-z0-9 _.:+\-]*$")
Num = Annotated[float, Field(allow_inf_nan=False)]


class ZoneEvent(BaseModel):
    """One logged return into a confluence zone ("open") or its simulated outcome ("result").

    Paper logging only. Unknown fields are rejected; numbers must be JSON numbers.
    """

    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)

    secret: str = Field(repr=False)
    kind: Literal["zone"]
    symbol: str = Field(min_length=1, max_length=32, pattern=r"^[A-Za-z0-9_.:!\-]+$")
    tf: str = Field(min_length=1, max_length=8, pattern=r"^[A-Za-z0-9]+$")
    id: str = Field(min_length=1, max_length=128, pattern=r"^[A-Za-z0-9_.:\-]+$")
    event: ZoneEventKind
    side: Side
    variant: Literal["Z2", "Z3", "other"] | None = None
    sources: str | None = Field(default=None, max_length=16, pattern=r"^[FGPS+]+$")
    levels: str | None = Field(default=None, max_length=240, pattern=r"^[A-Za-z0-9 _.:;,+\-]*$")
    window: str | None = _SHORT
    zone_lo: Price | None = None
    zone_hi: Price | None = None
    entry: Price | None = None
    sl: Price | None = None
    tp1: Price | None = None
    tp2: Price | None = None
    status: str | None = _SHORT
    trigger: str | None = _SHORT
    fp_delta: Num | None = None
    fp_ratio: Num | None = None
    fp_with: Num | None = None
    fp_against: Num | None = None
    fp_opp_stack: Num | None = None
    fp_vol: Num | None = None
    fp_poc: str | None = _SHORT
    fp_abs: str | None = _SHORT
    fp_pass: bool | None = None
    exit: Price | None = None
    reason: str | None = _SHORT
    r_net: Num | None = None

    @model_validator(mode="after")
    def _check_required(self) -> Self:
        if self.event == "open":
            missing = [n for n in ("sources", "zone_lo", "zone_hi", "entry", "sl") if getattr(self, n) is None]
        else:
            missing = [n for n in ("reason", "r_net") if getattr(self, n) is None]
        if missing:
            raise ValueError(f"a zone {self.event} event needs: {', '.join(missing)}")
        if self.event == "open" and self.zone_lo is not None and self.zone_hi is not None and self.zone_lo > self.zone_hi:
            raise ValueError("zone_lo must not exceed zone_hi")
        return self
