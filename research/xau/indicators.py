"""Indicators. Every value at bar i uses bars <= i only."""
from __future__ import annotations

import numpy as np
import pandas as pd


def true_range(df: pd.DataFrame) -> pd.Series:
    prev = df["close"].shift(1)
    tr = pd.concat([df["high"] - df["low"], (df["high"] - prev).abs(), (df["low"] - prev).abs()], axis=1).max(axis=1)
    return tr


def atr(df: pd.DataFrame, n: int = 14) -> pd.Series:
    """Wilder ATR (RMA), same as Pine ta.atr."""
    return true_range(df).ewm(alpha=1.0 / n, adjust=False, min_periods=n).mean()


def sma(s: pd.Series, n: int) -> pd.Series:
    return s.rolling(n, min_periods=n).mean()


def choppiness(df: pd.DataFrame, n: int = 14) -> pd.Series:
    """Choppiness Index: 100 * log10(sum(TR, n) / (max high - min low)) / log10(n)."""
    tr_sum = true_range(df).rolling(n, min_periods=n).sum()
    rng = df["high"].rolling(n, min_periods=n).max() - df["low"].rolling(n, min_periods=n).min()
    return 100.0 * np.log10(tr_sum / rng.replace(0.0, np.nan)) / np.log10(n)


def cvd_proxy(df: pd.DataFrame) -> pd.Series:
    """Cumulative volume delta PROXY from OHLCV only.

    Bar delta = volume * ((close - low) - (high - close)) / (high - low). This is an
    estimate from the close location, not true bid/ask order flow.
    """
    rng = (df["high"] - df["low"]).replace(0.0, np.nan)
    delta = df["volume"] * ((df["close"] - df["low"]) - (df["high"] - df["close"])) / rng
    return delta.fillna(0.0).cumsum()


def volume_profile_block(
    high: np.ndarray, low: np.ndarray, volume: np.ndarray, start: int, end: int,
    entry: float, side: int, atr_value: float, bin_atr: float, zone_atr: float, hvn_mult: float,
) -> bool:
    """True if the POC or a dense node sits just beyond the entry in the trade direction.

    Profile is built from bars [start, end] (end = breakout bar), each bar's volume spread
    evenly over the bins its range touches.
    """
    width = bin_atr * atr_value
    if width <= 0 or end <= start:
        return False
    lo_all, hi_all = low[start:end + 1].min(), high[start:end + 1].max()
    nbins = int(np.ceil((hi_all - lo_all) / width)) + 1
    prof = np.zeros(nbins)
    for i in range(start, end + 1):
        a = int((low[i] - lo_all) / width)
        b = int((high[i] - lo_all) / width)
        prof[a:b + 1] += volume[i] / (b - a + 1)
    if prof.sum() <= 0:
        return False
    z0, z1 = (entry, entry + zone_atr * atr_value) if side > 0 else (entry - zone_atr * atr_value, entry)
    a = max(int((z0 - lo_all) / width), 0)
    b = min(int((z1 - lo_all) / width), nbins - 1)
    if z1 < lo_all or z0 > hi_all or a > b:
        return False
    zone = prof[a:b + 1]
    poc = int(prof.argmax())
    return bool(a <= poc <= b or (zone > hvn_mult * prof[prof > 0].mean()).any())
