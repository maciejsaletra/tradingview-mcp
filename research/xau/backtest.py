"""Candidate generation and trade simulation.

Entry: close of the breakout candle. Exits are evaluated from the next bar on.
Within one bar the stop is always checked first (worst case), and TP2 is never credited
on the bar that fills TP1.
"""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from . import indicators as ind
from .config import cost_per_side
from .filters import add_features, filter_masks, score
from .patterns import CANONICAL_SIDES, detect_breakouts

SIM_COLS = ["sl", "tp1", "tp2", "r_price", "exit_bar", "outcome", "gross_r", "mkt_exit_frac", "bars_held"]


def simulate_trade(
    t: int, side: int, line: float, opp_line: float, move: float, a: float,
    o: np.ndarray, h: np.ndarray, l: np.ndarray, c: np.ndarray, cfg: dict[str, Any],
) -> dict[str, Any] | None:
    """Simulate one trade. Returns None if the stop distance is outside the allowed band."""
    ex = cfg["exits"]
    entry = c[t]
    opp_sl = opp_line - side * cfg["entry"]["buffer_atr"] * a
    atr_sl = entry - side * ex["sl_atr_mult"] * a
    sl = max(opp_sl, atr_sl) if side > 0 else min(opp_sl, atr_sl)  # whichever is closer
    r = side * (entry - sl)
    if r < ex["min_sl_atr"] * a or r > ex["max_sl_atr"] * a + 1e-9:
        return None
    tp1 = entry + side * ex["tp1_r"] * r
    tp2 = line + side * move
    if side * (tp2 - tp1) <= 0:
        tp2 = tp1  # measured move shorter than 1R: whole position exits at TP1
    frac1 = ex["tp1_fraction"] if tp2 != tp1 else 1.0
    stop, remaining, realized, mkt = sl, 1.0, 0.0, 0.0
    last = min(t + ex["time_stop_bars"], len(c) - 1)
    outcome, j = "timeout", t
    for j in range(t + 1, last + 1):
        hit_stop = l[j] <= stop if side > 0 else h[j] >= stop
        if hit_stop:
            fill = min(stop, o[j]) if side > 0 else max(stop, o[j])  # gaps fill at the open
            realized += remaining * side * (fill - entry) / r
            mkt += remaining
            outcome, remaining = ("sl" if remaining == 1.0 else "breakeven"), 0.0
            break
        if remaining == 1.0 and (h[j] >= tp1 if side > 0 else l[j] <= tp1):
            realized += frac1 * ex["tp1_r"]
            remaining -= frac1
            if remaining <= 0:
                outcome = "tp2"
                break
            stop = entry
            continue
        if remaining < 1.0 and (h[j] >= tp2 if side > 0 else l[j] <= tp2):
            realized += remaining * side * (tp2 - entry) / r
            outcome, remaining = "tp2", 0.0
            break
    if remaining > 0:  # time stop (or end of data): close at market
        realized += remaining * side * (c[j] - entry) / r
        mkt += remaining
        outcome = "timeout" if remaining == 1.0 else "tp1_timeout"
    return {"sl": sl, "tp1": tp1, "tp2": tp2, "r_price": r, "exit_bar": j, "outcome": outcome,
            "gross_r": realized, "mkt_exit_frac": mkt, "bars_held": j - t}


def simulate(cands: pd.DataFrame, df: pd.DataFrame, cfg: dict[str, Any]) -> pd.DataFrame:
    """(Re)simulate every candidate; rows whose stop is out of band are dropped."""
    o, h, l, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
    base = cands.drop(columns=[x for x in SIM_COLS + ["net_r", "net_r_stress", "exit_time"] if x in cands.columns])
    sims = [simulate_trade(r.bar, r.side, r.line, r.opp_line, r.move, r.atr, o, h, l, c, cfg) for r in base.itertuples()]
    keep = [i for i, s in enumerate(sims) if s is not None]
    out = pd.concat([base.iloc[keep].reset_index(drop=True), pd.DataFrame([sims[i] for i in keep], columns=SIM_COLS)], axis=1)
    bar = df.index[1] - df.index[0] if len(df) > 1 else pd.Timedelta(0)
    out["exit_time"] = df.index[out["exit_bar"].to_numpy(dtype=int)] + bar if len(out) else pd.Series(dtype="datetime64[ns, UTC]")
    for col, stress in (("net_r", False), ("net_r_stress", True)):
        fill, commission = cost_per_side(cfg, stress)
        # entry is a market fill; TP fills are limits (no spread/slippage); every side pays commission
        cost = fill * (1.0 + out["mkt_exit_frac"]) + 2.0 * commission
        out[col] = out["gross_r"] - cost / out["r_price"]
    return out


def build_candidates(df: pd.DataFrame, tf: str, cfg: dict[str, Any], events: np.ndarray) -> pd.DataFrame:
    """Detect breakouts on `df`, attach features, score and simulated outcomes."""
    o, h, l, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
    atr = ind.atr(df, cfg["entry"]["atr_len"]).to_numpy()
    recs = detect_breakouts(o, h, l, c, atr, cfg, "triangle")
    if cfg["flag"]["enabled"]:
        recs += detect_breakouts(o, h, l, c, atr, cfg, "flag")
    if not recs:
        return pd.DataFrame()
    cands = pd.DataFrame(recs).sort_values("bar").reset_index(drop=True)
    cands = add_features(cands, df, tf, cfg, events)
    cands["canonical"] = [s in CANONICAL_SIDES[p] for p, s in zip(cands["pattern"], cands["side"])]
    if cfg["pattern"]["skip_roll_patterns"]:
        cands = cands[~cands["roll_in_pattern"]].reset_index(drop=True)
    cands["score"] = score(cands, filter_masks(cands, cfg)) if len(cands) else []
    return simulate(cands, df, cfg)


def take_trades(c: pd.DataFrame, mask: np.ndarray) -> pd.DataFrame:
    """Apply a filter mask, then enforce one open position at a time (no overlapping trades)."""
    sub = c[mask].sort_values("bar")
    keep, busy_until = [], -1
    for idx, bar, exit_bar in zip(sub.index, sub["bar"], sub["exit_bar"]):
        if bar > busy_until:
            keep.append(idx)
            busy_until = exit_bar
    return sub.loc[keep]
