"""Load the TOML configuration."""
from __future__ import annotations

import copy
import tomllib
from pathlib import Path
from typing import Any

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "config.toml"

Config = dict[str, Any]


def load_config(path: str | Path | None = None) -> Config:
    with open(path or DEFAULT_PATH, "rb") as fh:
        return tomllib.load(fh)


def with_overrides(cfg: Config, **overrides: Any) -> Config:
    """Return a copy with dotted-key overrides, e.g. ``**{"entry.buffer_atr": 0.2}``."""
    out = copy.deepcopy(cfg)
    for key, value in overrides.items():
        section, name = key.split(".", 1)
        out[section][name] = value
    return out


def cost_per_side(cfg: Config, stress: bool = False) -> tuple[float, float]:
    """Return (market-fill cost, commission) per side in price units (USD/oz)."""
    c = cfg["costs_stress" if stress else "costs"]
    tick = cfg["instrument"]["tick_size"]
    fill = (c["spread_ticks"] / 2.0 + c["slippage_ticks"]) * tick
    commission = c["commission_per_contract"] / cfg["instrument"]["contract_multiplier"]
    return fill, commission
