"""Performance metrics on per-trade R multiples."""
from __future__ import annotations

import math
from statistics import NormalDist
from typing import Any

import numpy as np
import pandas as pd

_N = NormalDist()
EULER = 0.5772156649015329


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


def summarize(t: pd.DataFrame, risk: float, col: str = "net_r") -> dict[str, Any]:
    """Metrics for a set of taken trades. Net of costs unless col='gross_r'."""
    n = len(t)
    if n == 0:
        return {"trades": 0, "win_rate": np.nan, "avg_r_gross": np.nan, "expectancy": np.nan,
                "profit_factor": np.nan, "max_dd": np.nan, "sharpe": np.nan}
    r = t[col].to_numpy()
    gains, losses = r[r > 0].sum(), -r[r < 0].sum()
    return {
        "trades": n,
        "win_rate": float((r > 0).mean()),
        "avg_r_gross": float(t["gross_r"].mean()),
        "expectancy": float(r.mean()),
        "profit_factor": float(gains / losses) if losses > 0 else np.inf,
        "max_dd": max_drawdown(r, risk),
        "sharpe": annual_sharpe(r, t["exit_time"], risk),
    }


def deflated_sharpe(r: np.ndarray, trial_sharpes: np.ndarray) -> float:
    """Deflated Sharpe Ratio (Bailey & Lopez de Prado, 2014) on per-trade returns.

    Probability that the true Sharpe is > 0 after allowing for the best-of-N selection
    among `trial_sharpes` (per-trade Sharpe of every configuration that was evaluated).
    """
    r = np.asarray(r, dtype=float)
    n_obs, trials = len(r), np.asarray(trial_sharpes, dtype=float)
    trials = trials[np.isfinite(trials)]
    if n_obs < 3 or r.std(ddof=1) == 0 or len(trials) < 2:
        return float("nan")
    sr = trade_sharpe(r)
    n = len(trials)
    sr0 = trials.std(ddof=1) * ((1 - EULER) * _N.inv_cdf(1 - 1.0 / n) + EULER * _N.inv_cdf(1 - 1.0 / (n * math.e)))
    z = (r - r.mean()) / r.std(ddof=0)
    skew, kurt = float((z ** 3).mean()), float((z ** 4).mean())
    denom = 1.0 - skew * sr + (kurt - 1.0) / 4.0 * sr * sr
    if denom <= 0:
        return float("nan")
    return float(_N.cdf((sr - sr0) * math.sqrt(n_obs - 1) / math.sqrt(denom)))
