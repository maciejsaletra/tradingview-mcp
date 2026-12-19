"""Strategy refinement study: fixed, predefined rule variants compared one factor at a time.

Nothing here is optimised. Every variant below is listed explicitly and evaluated once on
all available data. With one sample and many comparisons, differences are descriptive
evidence, not proof - the bootstrap intervals show how wide the uncertainty is.
"""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from .backtest import build_candidates, simulate, take_trades
from .config import with_overrides
from .filters import filter_masks, role
from .metrics import bootstrap_diff_ci, summarize

# ---- the complete list of variants -------------------------------------------------
STRICT = {"pattern.min_pivots": 5, "pattern.max_apex_frac": 0.85, "pattern.max_slope_atr": 0.25, "pattern.max_outside_frac": 0.05}
DETECTION: dict[str, dict[str, Any]] = {
    "D0_base (pivots 5/5, >=4 touches)": {},
    "D1_fast (pivots 3/3)": {"pivots.left": 3, "pivots.right": 3},
    "D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean)": dict(STRICT),
    "D3_fast_strict (3/3 + strict gates)": {"pivots.left": 3, "pivots.right": 3, **STRICT},
}
BUFFERS: dict[str, dict[str, Any]] = {
    "buffer 0.00 ATR": {"entry.buffer_atr": 0.0},
    "buffer 0.15 ATR (base)": {},
    "buffer 0.30 ATR": {"entry.buffer_atr": 0.30},
}
# filter name -> masks that must all pass (on top of the base body rule)
FILTERS: dict[str, tuple[str, ...]] = {
    "vol_spike (vol > 1.5x SMA20)": ("vol_spike",),
    "vol_decline (slope<0, min bars)": ("vol_decline",),
    "volume (spike + decline)": ("volume",),
    "chop_high (CI mean > 55 in pattern)": ("chop_high",),
    "chop_falling (CI falling at breakout)": ("chop_falling",),
    "chop (high + falling)": ("chop",),
    "cvd_proxy aligned": ("cvd_proxy",),
    "htf trend (EMA200, closed HTF bars)": ("htf",),
    "body >= 0.7 of range": ("body_strong",),
    "COMBINED volume + chop + htf": ("volume", "chop", "htf"),
    "COMBINED volume + chop + htf + cvd_proxy": ("volume", "chop", "htf", "cvd_proxy"),
    "COMBINED vol_spike + htf": ("vol_spike", "htf"),
    "COMBINED vol_spike + chop_falling + htf": ("vol_spike", "chop_falling", "htf"),
}
ENTRIES: dict[str, dict[str, Any]] = {
    "E1_immediate (close of breakout bar)": {},
    "E2_retest (touch of broken line within 6 bars, close beyond)": {"entry.mode": "retest"},
}
EXITS: dict[str, dict[str, Any]] = {
    "X1_base (SL closer of line/1.5ATR, TP1 1.0R 50% -> BE, TP2 move, 12 bars)": {},
    "X2 (TP1 0.8R)": {"exits.tp1_r": 0.8},
    "X3 (TP1 0.8R, time stop 8 bars)": {"exits.tp1_r": 0.8, "exits.time_stop_bars": 8},
    "X4 (SL opposite side of pattern only, cap 3 ATR)": {"exits.sl_mode": "opposite", "exits.max_sl_atr": 3.0},
    "X5 (SL 1.5 ATR only)": {"exits.sl_mode": "atr"},
    "X6 (single target: all out at 1.0R)": {"exits.tp1_fraction": 1.0},
    "X7 (no move to breakeven after TP1)": {"exits.be_after_tp1": False},
}
MAIN_GROUPS = ("all", "pooled_long", "pooled_short")
COLS = ["trades", "win_rate", "breakeven_wr", "avg_r_gross", "expectancy", "ci_lo", "ci_hi", "expectancy_stress", "profit_factor", "max_dd"]


def prepare(c: pd.DataFrame, cfg: dict[str, Any]) -> pd.DataFrame:
    """Add role and the pattern_side label; keep canonical-direction breakouts only."""
    if c.empty:
        return c
    c = c[c["canonical"]].reset_index(drop=True)
    c["role"] = role(c)
    c["setup"] = c["pattern"] + np.where(c["side"] > 0, "_long", "_short")
    return c


def group_masks(c: pd.DataFrame) -> dict[str, np.ndarray]:
    g: dict[str, np.ndarray] = {
        "all": np.ones(len(c), dtype=bool),
        "pooled_long": (c["side"] > 0).to_numpy(),
        "pooled_short": (c["side"] < 0).to_numpy(),
    }
    for r in ("continuation", "reversal", "neutral"):
        g[f"role:{r}"] = (c["role"] == r).to_numpy()
    for s in sorted(c["setup"].unique()):
        g[s] = (c["setup"] == s).to_numpy()
    return g


def all_masks(c: pd.DataFrame, cfg: dict[str, Any]) -> dict[str, np.ndarray]:
    m = filter_masks(c, cfg)
    m["body_ok"] = c["body_ok"].to_numpy(dtype=bool)
    m["body_strong"] = (c["body_frac"] >= 0.7).to_numpy()
    return m


def stats(c: pd.DataFrame, mask: np.ndarray, cfg: dict[str, Any]) -> dict[str, Any]:
    """Metrics of the trades taken under `mask` (one position at a time)."""
    t = take_trades(c, mask) if len(c) else c
    return {k: v for k, v in summarize(t, cfg["risk"]["risk_per_trade"], boot=cfg["bootstrap"]).items() if k in COLS}


def group_table(c: pd.DataFrame, base: np.ndarray, cfg: dict[str, Any], groups: tuple[str, ...] | None = None) -> pd.DataFrame:
    gm = group_masks(c)
    return pd.DataFrame([{"group": g, **stats(c, base & gm[g], cfg)} for g in (groups or gm)])


def detection_tables(df: pd.DataFrame, tf: str, cfg: dict[str, Any], events: np.ndarray) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Pattern counts by fate, and performance, for every detection variant."""
    counts, perf, keep = [], [], {}
    for name, ov in DETECTION.items():
        v = with_overrides(cfg, **ov)
        log: list[dict[str, Any]] = []
        c = prepare(build_candidates(df, tf, v, events, log), v)
        keep[name] = (c, log, v)
        pl = pd.DataFrame(log)
        for pat, sub in (pl.groupby("pattern") if len(pl) else []):
            f = sub["fate"].value_counts()
            brk = int(f.get("breakout_long", 0) + f.get("breakout_short", 0))
            counts.append({"variant": name, "pattern": pat, "detected": len(sub), "valid_breakout": brk,
                           "breakout_rate": brk / len(sub), "weak_body": int(f.get("weak_body", 0)),
                           "wrong_side": int(f.get("wrong_side", 0)), "replaced": int(f.get("replaced", 0)),
                           "expired_or_apex": int(f.get("expired", 0) + f.get("apex", 0) + f.get("open", 0))})
        if len(pl):
            f = pl["fate"].value_counts()
            brk = int(f.get("breakout_long", 0) + f.get("breakout_short", 0))
            counts.append({"variant": name, "pattern": "TOTAL", "detected": len(pl), "valid_breakout": brk, "breakout_rate": brk / len(pl),
                           "weak_body": int(f.get("weak_body", 0)), "wrong_side": int(f.get("wrong_side", 0)), "replaced": int(f.get("replaced", 0)),
                           "expired_or_apex": int(f.get("expired", 0) + f.get("apex", 0) + f.get("open", 0))})
        if len(c):
            gm, base = group_masks(c), c["body_ok"].to_numpy(dtype=bool)
            perf += [{"variant": name, "group": g, **stats(c, base & gm[g], v)} for g in MAIN_GROUPS]
    return pd.DataFrame(counts), pd.DataFrame(perf), keep


def filter_table(c: pd.DataFrame, cfg: dict[str, Any]) -> pd.DataFrame:
    """Ablation: each filter alone and the combined sets, against the unfiltered baseline.

    'kept_minus_removed' is the difference in mean net R between breakouts the filter keeps
    and those it removes, with a bootstrap 95% CI; the verdict is 'helps' / 'hurts' only when
    that interval excludes zero.
    """
    m, gm = all_masks(c, cfg), group_masks(c)
    rows = []
    for g in MAIN_GROUPS:
        base = m["body_ok"] & gm[g]
        b = stats(c, base, cfg)
        rows.append({"group": g, "filter": "(none: baseline)", "removed": 0.0, **b, "d_win_rate": 0.0, "d_expectancy": 0.0,
                     "kept_minus_removed": np.nan, "diff_lo": np.nan, "diff_hi": np.nan, "verdict": "-"})
        for name, parts in FILTERS.items():
            f = np.logical_and.reduce([m[p] for p in parts])
            s = stats(c, base & f, cfg)
            kept, gone = c.loc[base & f, "net_r"].to_numpy(), c.loc[base & ~f, "net_r"].to_numpy()
            lo, hi = bootstrap_diff_ci(kept, gone, **cfg["bootstrap"])
            verdict = "too few trades" if min(len(kept), len(gone)) < 20 else ("helps" if lo > 0 else "hurts" if hi < 0 else "no clear effect")
            rows.append({"group": g, "filter": name, "removed": 1.0 - (base & f).sum() / max(base.sum(), 1), **s,
                         "d_win_rate": s["win_rate"] - b["win_rate"], "d_expectancy": s["expectancy"] - b["expectancy"],
                         "kept_minus_removed": (kept.mean() - gone.mean()) if len(kept) and len(gone) else np.nan,
                         "diff_lo": lo, "diff_hi": hi, "verdict": verdict})
        # the base body rule itself: compare with weak-body breakouts allowed
        weak = gm[g] & ~m["body_ok"]
        s = stats(c, gm[g], cfg)
        kept, gone = c.loc[base, "net_r"].to_numpy(), c.loc[weak, "net_r"].to_numpy()
        lo, hi = bootstrap_diff_ci(kept, gone, **cfg["bootstrap"])
        rows.append({"group": g, "filter": "body rule OFF (weak-body breakouts allowed)", "removed": -weak.sum() / max(base.sum(), 1), **s,
                     "d_win_rate": s["win_rate"] - b["win_rate"], "d_expectancy": s["expectancy"] - b["expectancy"],
                     "kept_minus_removed": (kept.mean() - gone.mean()) if len(kept) and len(gone) else np.nan, "diff_lo": lo, "diff_hi": hi,
                     "verdict": "too few trades" if min(len(kept), len(gone)) < 20 else ("body>=0.5 helps" if lo > 0 else "body>=0.5 hurts" if hi < 0 else "no clear effect")})
    return pd.DataFrame(rows)


def variant_table(variants: dict[str, dict[str, Any]], df: pd.DataFrame, tf: str, cfg: dict[str, Any], events: np.ndarray,
                  base_cands: pd.DataFrame | None) -> pd.DataFrame:
    """Performance of entry / exit / buffer variants. Re-simulates when `base_cands` is given
    (entry and exit rules), re-detects otherwise (buffer changes which bar breaks out)."""
    rows = []
    for name, ov in variants.items():
        v = with_overrides(cfg, **ov)
        c = prepare(simulate(base_cands, df, v), v) if base_cands is not None else prepare(build_candidates(df, tf, v, events), v)
        if c.empty:
            continue
        gm, base = group_masks(c), c["body_ok"].to_numpy(dtype=bool)
        rows += [{"variant": name, "group": g, **stats(c, base & gm[g], v)} for g in MAIN_GROUPS]
    return pd.DataFrame(rows)


def recommended(spec: dict[str, str], df: pd.DataFrame, tf: str, cfg: dict[str, Any], events: np.ndarray) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Evaluate one combined rule set, e.g. {"det": "D2", "entry": "E1", "exit": "X2", "filters": "htf,vol_spike", "groups": "..."}."""
    def pick(variants: dict[str, dict[str, Any]], key: str) -> dict[str, Any]:
        return next(ov for name, ov in variants.items() if name.startswith(spec[key])) if spec.get(key) else {}
    ov = {**pick(DETECTION, "det"), **pick(ENTRIES, "entry"), **pick(EXITS, "exit")}
    if spec.get("buffer"):
        ov["entry.buffer_atr"] = float(spec["buffer"])
    v = with_overrides(cfg, **ov)
    c = prepare(build_candidates(df, tf, v, events), v)
    m = all_masks(c, v)
    mask = m["body_ok"].copy()
    for part in filter(None, spec.get("filters", "").split(",")):
        mask &= m[part]
    if spec.get("roles"):
        mask &= c["role"].isin(spec["roles"].split(",")).to_numpy()
    if spec.get("setups"):
        mask &= c["setup"].isin(spec["setups"].split(",")).to_numpy()
    if spec.get("side"):
        mask &= (c["side"] == (1 if spec["side"] == "long" else -1)).to_numpy()
    return group_table(c, mask, v), take_trades(c, mask), v
