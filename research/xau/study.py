"""Study orchestration: setups, filter study, walk-forward, sensitivity, PASS/FAIL."""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from .backtest import build_candidates, simulate, take_trades
from .config import with_overrides
from .filters import COMBOS, combo_mask, filter_masks
from .metrics import deflated_sharpe, summarize, trade_sharpe
from .walkforward import walk_forward

# name -> (patterns, side). Pooled rows combine the canonical single-direction setups.
SETUPS: dict[str, tuple[tuple[str, ...], int]] = {
    "falling_wedge_long": (("falling_wedge",), 1),
    "ascending_triangle_long": (("ascending_triangle",), 1),
    "descending_triangle_short": (("descending_triangle",), -1),
    "rising_wedge_short": (("rising_wedge",), -1),
    "bull_flag_long": (("bull_flag",), 1),
    "bull_pennant_long": (("bull_pennant",), 1),
    "bear_flag_short": (("bear_flag",), -1),
    "bear_pennant_short": (("bear_pennant",), -1),
    "symmetrical_triangle_long": (("symmetrical_triangle",), 1),
    "symmetrical_triangle_short": (("symmetrical_triangle",), -1),
    "pooled_long": (("falling_wedge", "ascending_triangle", "bull_flag", "bull_pennant"), 1),
    "pooled_short": (("rising_wedge", "descending_triangle", "bear_flag", "bear_pennant"), -1),
}
MIN_CELL_TRADES = 20  # a sensitivity cell with fewer trades counts as "not positive"


def setup_rows(cands: pd.DataFrame, setup: str) -> pd.DataFrame:
    patterns, side = SETUPS[setup]
    if cands.empty:
        return cands
    return cands[cands["pattern"].isin(patterns) & (cands["side"] == side)]


def taken_by_combo(cands: pd.DataFrame, setup: str, cfg: dict[str, Any]) -> dict[str, pd.DataFrame]:
    sub = setup_rows(cands, setup)
    if sub.empty:
        return {combo: sub for combo in COMBOS}
    masks = filter_masks(sub, cfg)
    return {combo: take_trades(sub, combo_mask(masks, combo)) for combo in COMBOS}


def evaluate_tf(cands: pd.DataFrame, cfg: dict[str, Any], start: pd.Timestamp, end: pd.Timestamp) -> dict[str, Any]:
    """Filter study + walk-forward for every setup on one timeframe."""
    risk = cfg["risk"]["risk_per_trade"]
    combo_rows: list[dict[str, Any]] = []
    setups: dict[str, dict[str, Any]] = {}
    trial_sharpes: list[float] = []
    for setup in SETUPS:
        taken = taken_by_combo(cands, setup, cfg)
        for combo, t in taken.items():
            combo_rows.append({"setup": setup, "combo": combo, **summarize(t, risk),
                               "expectancy_stress": float(t["net_r_stress"].mean()) if len(t) else np.nan})
            if len(t) >= 10:
                trial_sharpes.append(trade_sharpe(t["net_r"].to_numpy()))
        wf = walk_forward(taken, start, end, cfg["walkforward"]) if not cands.empty else {
            "oos": cands, "is_expectancy": np.nan, "folds": 0, "folds_traded": 0, "chosen": [], "modal_combo": "core"}
        setups[setup] = {"taken": taken, "wf": wf}
    return {"combo_rows": combo_rows, "setups": setups, "trial_sharpes": trial_sharpes}


def _cell(cands: pd.DataFrame, setup: str, combo: str, cfg: dict[str, Any]) -> tuple[float, int]:
    sub = setup_rows(cands, setup)
    if sub.empty:
        return np.nan, 0
    t = take_trades(sub, combo_mask(filter_masks(sub, cfg), combo))
    return (float(t["net_r"].mean()) if len(t) else np.nan), len(t)


def sensitivity(df: pd.DataFrame, tf: str, cfg: dict[str, Any], events: np.ndarray, base: pd.DataFrame,
                combos: dict[str, str]) -> dict[str, dict[str, Any]]:
    """Net expectancy on parameter grids around the defaults, per setup.

    A: entry buffer x volume multiple (detection re-run per buffer)
    B: stop ATR multiple x time stop (re-simulation only)
    C: pivot left=right (detection re-run)
    """
    s = cfg["sensitivity"]
    grids: dict[str, dict[str, Any]] = {k: {
        "A": np.full((len(s["buffer_atr"]), len(s["vol_mult"])), np.nan),
        "B": np.full((len(s["sl_atr_mult"]), len(s["time_stop_bars"])), np.nan),
        "C": np.full(len(s["pivot_lr"]), np.nan),
        "nA": np.zeros((len(s["buffer_atr"]), len(s["vol_mult"])), int),
        "nB": np.zeros((len(s["sl_atr_mult"]), len(s["time_stop_bars"])), int),
        "nC": np.zeros(len(s["pivot_lr"]), int)} for k in SETUPS}
    for i, buf in enumerate(s["buffer_atr"]):
        cb = base if buf == cfg["entry"]["buffer_atr"] else build_candidates(df, tf, with_overrides(cfg, **{"entry.buffer_atr": buf}), events)
        for j, vm in enumerate(s["vol_mult"]):
            cv = with_overrides(cfg, **{"filters.vol_mult": vm})
            for k in SETUPS:
                grids[k]["A"][i, j], grids[k]["nA"][i, j] = _cell(cb, k, combos[k], cv)
    for i, sl in enumerate(s["sl_atr_mult"]):
        for j, ts in enumerate(s["time_stop_bars"]):
            cx = with_overrides(cfg, **{"exits.sl_atr_mult": sl, "exits.max_sl_atr": max(sl, cfg["exits"]["max_sl_atr"]), "exits.time_stop_bars": ts})
            sim = simulate(base, df, cx) if not base.empty else base
            for k in SETUPS:
                grids[k]["B"][i, j], grids[k]["nB"][i, j] = _cell(sim, k, combos[k], cx)
    for i, lr in enumerate(s["pivot_lr"]):
        cp = base if lr == cfg["pivots"]["left"] == cfg["pivots"]["right"] else build_candidates(
            df, tf, with_overrides(cfg, **{"pivots.left": lr, "pivots.right": lr}), events)
        for k in SETUPS:
            grids[k]["C"][i], grids[k]["nC"][i] = _cell(cp, k, combos[k], cfg)
    for k, g in grids.items():
        exp = np.concatenate([g["A"].ravel(), g["B"].ravel(), g["C"].ravel()])
        n = np.concatenate([g["nA"].ravel(), g["nB"].ravel(), g["nC"].ravel()])
        g["neighbourhood"] = float(((exp > 0) & (n >= MIN_CELL_TRADES)).mean())
    return grids


def pass_fail_row(tf: str, setup: str, res: dict[str, Any], trial_sharpes: np.ndarray, neighbourhood: float,
                  cfg: dict[str, Any]) -> dict[str, Any]:
    """One PASS/FAIL row. Thresholds are applied to the stitched walk-forward OOS trades."""
    th, risk = cfg["thresholds"], cfg["risk"]["risk_per_trade"]
    wf, taken = res["wf"], res["taken"]
    oos = wf["oos"]
    m = summarize(oos, risk)
    is_exp = wf["is_expectancy"]
    ratio = m["expectancy"] / is_exp if m["trades"] and np.isfinite(is_exp) and is_exp > 0 else np.nan
    dsr = deflated_sharpe(oos["net_r"].to_numpy(), trial_sharpes) if m["trades"] else np.nan
    checks = {
        f"trades<{th['min_trades']}": m["trades"] >= th["min_trades"],
        f"PF<={th['min_profit_factor']}": bool(m["profit_factor"] > th["min_profit_factor"]),
        f"exp<={th['min_expectancy_r']}R": bool(m["expectancy"] > th["min_expectancy_r"]),
        f"DD>={th['max_drawdown']:.0%}": bool(m["max_dd"] < th["max_drawdown"]),
        "OOS<<IS": bool(ratio >= th["min_oos_is_ratio"]),
        f"DSR<{th['min_deflated_sharpe']}": bool(dsr >= th["min_deflated_sharpe"]),
        f"neighbourhood<{th['min_neighbourhood']}": bool(neighbourhood >= th["min_neighbourhood"]),
    }
    failed = [k for k, ok in checks.items() if not ok]
    if m["trades"] == 0:
        failed = [f"trades<{th['min_trades']}", "no setup qualified in-sample in any walk-forward fold"]
    return {
        "tf": tf, "setup": setup,
        "dev_trades_unfiltered": len(taken["none"]), "dev_trades_core": len(taken["core"]),
        "wf_combo": wf["modal_combo"] if wf["folds_traded"] else "-",
        "wf_folds": f"{wf['folds_traded']}/{wf['folds']}",
        "oos_trades": m["trades"], "win_rate": m["win_rate"], "avg_r_gross": m["avg_r_gross"],
        "expectancy_net": m["expectancy"],
        "expectancy_stress": float(oos["net_r_stress"].mean()) if m["trades"] else np.nan,
        "profit_factor": m["profit_factor"], "max_dd": m["max_dd"], "sharpe": m["sharpe"],
        "is_expectancy": is_exp, "oos_is_ratio": ratio, "deflated_sharpe": dsr, "neighbourhood": neighbourhood,
        "result": "PASS" if not failed else "FAIL", "failed_checks": "; ".join(failed),
    }
