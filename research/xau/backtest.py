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

SIM_COLS = ["entry_bar", "entry_px", "sl", "tp1", "tp2", "r_price", "exit_bar", "outcome", "gross_r", "mkt_exit_frac", "bars_held"]
OUTCOME_COLS = SIM_COLS + ["entry_time", "exit_time", "cost_frac_r", "net_r", "net_r_stress"]


def session_last_bar(index: pd.DatetimeIndex, tz: str = "America/New_York", close_hour: int = 17) -> np.ndarray:
    """For every bar, the index of the last bar of its trading day.

    The trading day ends at the CME daily close (17:00 New York); bars opening from 18:00
    belong to the next day. Used to flatten positions so nothing is held overnight.
    """
    local = index.tz_convert(tz) + pd.Timedelta(hours=24 - close_hour - 1)
    day = local.normalize().asi8
    last = np.arange(len(index))
    for i in range(len(index) - 2, -1, -1):
        if day[i] == day[i + 1]:
            last[i] = last[i + 1]
    return last


def find_retest(
    t: int, side: int, a: float, b: float, atr_t: float, last: int,
    l: np.ndarray, h: np.ndarray, c: np.ndarray, cfg: dict[str, Any],
) -> int | None:
    """Bar at whose CLOSE a retest entry is taken, or None.

    After the breakout bar t, wait up to retest_max_bars for a bar that trades back to the
    broken line (within retest_tol_atr) and closes beyond it again. A close back inside the
    pattern (beyond the buffer) cancels the setup.
    """
    en = cfg["entry"]
    tol, buf = en.get("retest_tol_atr", 0.1) * atr_t, en["buffer_atr"] * atr_t
    for e in range(t + 1, min(t + en.get("retest_max_bars", 6), last, len(c) - 1) + 1):
        line = a + b * e
        if side * (c[e] - line) < -buf:
            return None
        touched = l[e] <= line + tol if side > 0 else h[e] >= line - tol
        if touched and side * (c[e] - line) > 0:
            return e
    return None


def simulate_trade(
    t: int, side: int, line: float, opp_line: float, move: float, a: float,
    o: np.ndarray, h: np.ndarray, l: np.ndarray, c: np.ndarray, cfg: dict[str, Any], last_bar: int | None = None,
) -> dict[str, Any] | None:
    """Simulate one trade entered at the close of bar t.

    Returns None if the stop distance is outside the allowed band or no bar is left to
    trade. `last_bar` caps the holding period (end of the trading day).
    exits.sl_mode: "closer" (default: closer of opposite line and ATR stop), "opposite", "atr".
    """
    ex = cfg["exits"]
    entry = c[t]
    opp_sl = opp_line - side * cfg["entry"]["buffer_atr"] * a
    atr_sl = entry - side * ex["sl_atr_mult"] * a
    mode = ex.get("sl_mode", "closer")
    if mode == "opposite":
        sl = opp_sl
    elif mode == "atr":
        sl = atr_sl
    else:
        sl = max(opp_sl, atr_sl) if side > 0 else min(opp_sl, atr_sl)  # whichever is closer
    r = side * (entry - sl)
    if r < ex["min_sl_atr"] * a or r > ex["max_sl_atr"] * a + 1e-9:
        return None
    tp1 = entry + side * ex["tp1_r"] * r
    tp2 = line + side * move
    if side * (tp2 - tp1) <= 0:
        tp2 = tp1  # measured move shorter than TP1: whole position exits at TP1
    frac1 = ex["tp1_fraction"] if tp2 != tp1 else 1.0
    stop, remaining, realized, mkt = sl, 1.0, 0.0, 0.0
    last = min(t + ex["time_stop_bars"], len(c) - 1)
    forced = last_bar is not None and last_bar < last
    if forced:
        last = last_bar
    if last <= t:
        return None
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
            if remaining <= 1e-12:
                outcome, remaining = "tp1_full", 0.0
                break
            if ex.get("be_after_tp1", True):
                stop = entry
            continue
        if remaining < 1.0 and (h[j] >= tp2 if side > 0 else l[j] <= tp2):
            realized += remaining * side * (tp2 - entry) / r
            outcome, remaining = "tp2", 0.0
            break
    if remaining > 0:  # time stop, end of the trading day or end of data: close at market
        realized += remaining * side * (c[j] - entry) / r
        mkt += remaining
        outcome = ("session_end" if forced else "timeout") if remaining == 1.0 else "tp1_timeout"
    return {"entry_bar": t, "entry_px": entry, "sl": sl, "tp1": tp1, "tp2": tp2, "r_price": r, "exit_bar": j,
            "outcome": outcome, "gross_r": realized, "mkt_exit_frac": mkt, "bars_held": j - t}


def simulate(cands: pd.DataFrame, df: pd.DataFrame, cfg: dict[str, Any]) -> pd.DataFrame:
    """(Re)simulate every candidate under cfg's entry / exit / cost rules.

    Dropped rows: stop out of band, no retest (entry.mode = "retest"), no bar left in the
    trading day, or round-trip cost above costs.max_cost_frac_r of 1R.
    """
    o, h, l, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
    base = cands.drop(columns=[x for x in OUTCOME_COLS if x in cands.columns])
    ends = session_last_bar(df.index) if cfg["exits"].get("flat_end_of_day", False) else None
    retest = cfg["entry"].get("mode", "immediate") == "retest"
    sims: list[dict[str, Any] | None] = []
    for r in base.itertuples():
        t, line, opp = r.bar, r.line, r.opp_line
        last = int(ends[t]) if ends is not None else None
        if retest:
            a_, b_ = (r.up_a, r.up_b) if r.side > 0 else (r.lo_a, r.lo_b)
            e = find_retest(t, r.side, a_, b_, r.atr, last if last is not None else len(c) - 1, l, h, c, cfg)
            if e is None:
                sims.append(None)
                continue
            oa, ob = (r.lo_a, r.lo_b) if r.side > 0 else (r.up_a, r.up_b)
            t, line, opp = e, a_ + b_ * e, oa + ob * e
        sims.append(simulate_trade(t, r.side, line, opp, r.move, r.atr, o, h, l, c, cfg, last))
    keep = [i for i, s in enumerate(sims) if s is not None]
    out = pd.concat([base.iloc[keep].reset_index(drop=True), pd.DataFrame([sims[i] for i in keep], columns=SIM_COLS)], axis=1)
    bar = df.index[1] - df.index[0] if len(df) > 1 else pd.Timedelta(0)
    empty = pd.Series(dtype="datetime64[ns, UTC]")
    out["entry_time"] = df.index[out["entry_bar"].to_numpy(dtype=int)] + bar if len(out) else empty
    out["exit_time"] = df.index[out["exit_bar"].to_numpy(dtype=int)] + bar if len(out) else empty
    fill0, comm0 = cost_per_side(cfg)
    out["cost_frac_r"] = 2.0 * (fill0 + comm0) / out["r_price"]  # full market round trip as a share of 1R
    for col, stress in (("net_r", False), ("net_r_stress", True)):
        fill, commission = cost_per_side(cfg, stress)
        # entry is a market fill; TP fills are limits (no spread/slippage); every side pays commission
        cost = fill * (1.0 + out["mkt_exit_frac"]) + 2.0 * commission
        out[col] = out["gross_r"] - cost / out["r_price"]
    cap = cfg["costs"].get("max_cost_frac_r")
    if cap is not None and len(out):
        out = out[out["cost_frac_r"] <= cap].reset_index(drop=True)
    return out


def build_candidates(df: pd.DataFrame, tf: str, cfg: dict[str, Any], events: np.ndarray,
                     patterns_out: list[dict[str, Any]] | None = None) -> pd.DataFrame:
    """Detect breakouts on `df`, attach features, score and simulated outcomes.

    If `patterns_out` is given it receives every formed pattern with its fate.
    """
    o, h, l, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
    atr = ind.atr(df, cfg["entry"]["atr_len"]).to_numpy()
    weak = cfg["entry"].get("record_weak_body", False)
    recs = detect_breakouts(o, h, l, c, atr, cfg, "triangle", patterns_out, weak)
    if cfg["flag"]["enabled"]:
        recs += detect_breakouts(o, h, l, c, atr, cfg, "flag", patterns_out, weak)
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
    col = "entry_bar" if "entry_bar" in c.columns else "bar"
    sub = c[mask].sort_values(col)
    keep, busy_until = [], -1
    for idx, bar, exit_bar in zip(sub.index, sub[col], sub["exit_bar"]):
        if bar > busy_until:
            keep.append(idx)
            busy_until = exit_bar
    return sub.loc[keep]
