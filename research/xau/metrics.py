"""Performance metrics on per-trade R multiples."""
from __future__ import annotations

import math
from typing import Any

import numpy as np
import pandas as pd



def equity_curve(r: np.ndarray, risk: float) -> np.ndarray:
    """Compounded equity (start 1.0) risking `risk` of equity per trade."""
    return np.cumprod(1.0 + risk * np.asarray(r, dtype=float))


def max_drawdown(r: np.ndarray, risk: float) -> float:
    if len(r) == 0:
        return 0.0
    eq = np.concatenate([[1.0], equity_curve(r, risk)])
    return float((1.0 - eq / np.maximum.accumulate(eq)).max())


def trade_sharpe(r: np.ndarray) -> float:
    """Per-trade (not annualised) Sharpe ratio."""
    r = np.asarray(r, dtype=float)
    sd = r.std(ddof=1) if len(r) > 1 else 0.0
    return float(r.mean() / sd) if sd > 0 else 0.0


def annual_sharpe(r: np.ndarray, exit_time: pd.Series, risk: float) -> float:
    """Annualised Sharpe of daily returns (business days, flat days included)."""
    if len(r) < 2:
        return 0.0
    days = pd.DatetimeIndex(exit_time).tz_convert("UTC").normalize()
    daily = pd.Series(risk * np.asarray(r, dtype=float), index=days).groupby(level=0).sum()
    daily = daily.reindex(pd.bdate_range(days.min(), days.max(), tz="UTC"), fill_value=0.0)
    sd = daily.std(ddof=1)
    return float(daily.mean() / sd * math.sqrt(252)) if sd > 0 else 0.0


def summarize(t: pd.DataFrame, risk: float, col: str = "net_r", boot: dict[str, Any] | None = None) -> dict[str, Any]:
    """Metrics for a set of taken trades. Win rate, expectancy, PF and drawdown are NET of
    costs; avg_r_gross is before costs; ci_lo/ci_hi is the 95% bootstrap CI of net expectancy."""
    n = len(t)
    if n == 0:
        return {"trades": 0, "win_rate": np.nan, "breakeven_wr": np.nan, "avg_r_gross": np.nan, "expectancy": np.nan,
                "ci_lo": np.nan, "ci_hi": np.nan, "expectancy_stress": np.nan, "profit_factor": np.nan,
                "max_dd": np.nan, "sharpe": np.nan}
    r = t[col].to_numpy()
    gains, losses = r[r > 0].sum(), -r[r < 0].sum()
    lo, hi = bootstrap_ci(r, **(boot or {}))
    return {
        "trades": n,
        "win_rate": float((r > 0).mean()),
        "breakeven_wr": breakeven_win_rate(r),
        "avg_r_gross": float(t["gross_r"].mean()),
        "expectancy": float(r.mean()),
        "ci_lo": lo, "ci_hi": hi,
        "expectancy_stress": float(t["net_r_stress"].mean()) if "net_r_stress" in t.columns else np.nan,
        "profit_factor": float(gains / losses) if losses > 0 else np.inf,
        "max_dd": max_drawdown(r, risk),
        "sharpe": annual_sharpe(r, t["exit_time"], risk),
    }


def breakeven_win_rate(r: np.ndarray) -> float:
    """Win rate at which this average win / average loss profile breaks even."""
    r = np.asarray(r, dtype=float)
    wins, losses = r[r > 0], -r[r < 0]
    if len(losses) == 0:
        return 0.0
    if len(wins) == 0:
        return 1.0
    return float(losses.mean() / (wins.mean() + losses.mean()))


def bootstrap_ci(r: np.ndarray, resamples: int = 5000, seed: int = 12345, alpha: float = 0.05) -> tuple[float, float]:
    """Percentile bootstrap confidence interval of the mean R (trades resampled with replacement)."""
    r = np.asarray(r, dtype=float)
    if len(r) < 2:
        return float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    means = r[rng.integers(0, len(r), (resamples, len(r)))].mean(axis=1)
    lo, hi = np.quantile(means, [alpha / 2, 1 - alpha / 2])
    return float(lo), float(hi)


def bootstrap_diff_ci(a: np.ndarray, b: np.ndarray, resamples: int = 5000, seed: int = 12345, alpha: float = 0.05) -> tuple[float, float]:
    """Bootstrap CI of mean(a) - mean(b) for two independent groups of trades."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    if len(a) < 2 or len(b) < 2:
        return float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    d = a[rng.integers(0, len(a), (resamples, len(a)))].mean(axis=1) - b[rng.integers(0, len(b), (resamples, len(b)))].mean(axis=1)
    lo, hi = np.quantile(d, [alpha / 2, 1 - alpha / 2])
    return float(lo), float(hi)
