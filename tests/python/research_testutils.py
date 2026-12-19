"""Shared helpers for the research tests."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for p in (ROOT / "research", Path(__file__).resolve().parent):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from xau.config import load_config  # noqa: E402

# Mechanics tests use fixed settings that do not move when study defaults change.
CFG = load_config()
CFG["exits"].update(time_stop_bars=20, flat_end_of_day=False)
CFG["costs"].pop("max_cost_frac_r", None)
