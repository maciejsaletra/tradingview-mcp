"""CSV loading, validation, resampling and lookahead-free higher-timeframe alignment.

Required CSV columns (case-insensitive): timestamp (or time/datetime/date), open, high,
low, close, volume. Optional: roll (1/true on the first bar of a new contract).
Timestamps mark the bar OPEN. Naive timestamps are read in ``data.timezone``; everything
is converted to UTC.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

TIME_ALIASES = ("timestamp", "time", "datetime", "date")
OHLCV = ["open", "high", "low", "close", "volume"]
TF_ALIASES = {"15m": "15min", "15min": "15min", "1h": "1h", "60": "1h", "4h": "4h", "240": "4h", "1d": "1D", "1D": "1D"}


def normalize_tf(tf: str) -> str:
    if tf not in TF_ALIASES:
        raise ValueError(f"unsupported timeframe {tf!r}; use one of {sorted(set(TF_ALIASES))}")
    return TF_ALIASES[tf]


def load_csv(path: str | Path, timezone: str = "UTC") -> pd.DataFrame:
    raw = pd.read_csv(path)
    raw.columns = [c.strip().lower() for c in raw.columns]
    tcol = next((c for c in TIME_ALIASES if c in raw.columns), None)
    if tcol is None:
        raise ValueError(f"CSV needs a time column, one of {TIME_ALIASES}")
    missing = [c for c in OHLCV if c not in raw.columns]
    if missing:
        raise ValueError(f"CSV is missing columns: {missing}")
    if pd.api.types.is_numeric_dtype(raw[tcol]):
        unit = "ms" if raw[tcol].iloc[0] > 1e11 else "s"
        ts = pd.to_datetime(raw[tcol], unit=unit, utc=True)
    else:
        ts = pd.to_datetime(raw[tcol])
        ts = ts.dt.tz_localize(timezone) if ts.dt.tz is None else ts
        ts = ts.dt.tz_convert("UTC")
    df = raw[OHLCV].astype(float)
    df["roll"] = _to_bool(raw["roll"]) if "roll" in raw.columns else False
    df.index = pd.DatetimeIndex(ts, name="time")
    df = df[~df.index.duplicated(keep="last")].sort_index()
    validate(df)
    return df


def _to_bool(s: pd.Series) -> pd.Series:
    if s.dtype == bool:
        return s
    return s.astype(str).str.strip().str.lower().isin({"1", "1.0", "true", "yes", "y", "roll"})


def validate(df: pd.DataFrame) -> None:
    if df[OHLCV].isna().any().any():
        raise ValueError("OHLCV contains NaN values")
    bad = (df["high"] < df[["open", "close", "low"]].max(axis=1)) | (df["low"] > df[["open", "close"]].min(axis=1))
    if bad.any():
        raise ValueError(f"{int(bad.sum())} bars violate high/low bounds, first at {df.index[bad][0]}")
    if (df["volume"] < 0).any():
        raise ValueError("negative volume")


def describe(df: pd.DataFrame) -> dict[str, object]:
    """Coverage summary to report before any study is run."""
    diffs = df.index.to_series().diff().dropna()
    step = diffs.mode().iloc[0] if len(diffs) else pd.Timedelta(0)
    return {
        "first_bar": str(df.index[0]),
        "last_bar": str(df.index[-1]),
        "bars": int(len(df)),
        "bar_interval": str(step),
        "years": round((df.index[-1] - df.index[0]).days / 365.25, 2),
        "zero_volume_bars": int((df["volume"] == 0).sum()),
        "roll_bars_marked": int(df["roll"].sum()),
        "long_gaps": int((diffs > pd.Timedelta(days=4)).sum()),
        "price_min": float(df["low"].min()),
        "price_max": float(df["high"].max()),
    }


def mark_gaps(df: pd.DataFrame, atr: pd.Series, max_gap_atr: float = 2.5) -> pd.DataFrame:
    """Flag session-reopen bars whose open jumps more than `max_gap_atr` ATR from the prior close.

    Unadjusted continuous futures jump at contract rolls (and on weekend news). Those bars
    are OR-ed into the `roll` column so patterns drawn across them can be dropped. Uses only
    the previous bar's ATR, so the flag is known at the bar itself.
    """
    step = df.index.to_series().diff()
    reopen = step > step.mode().iloc[0]
    jump = (df["open"] - df["close"].shift(1)).abs() > max_gap_atr * atr.shift(1)
    out = df.copy()
    out["roll"] = out["roll"] | (reopen & jump).to_numpy()
    return out


def resample(df: pd.DataFrame, tf: str) -> pd.DataFrame:
    """Aggregate to a coarser timeframe. Bars are labelled by their open time."""
    tf = normalize_tf(tf)
    step = df.index.to_series().diff().mode().iloc[0]
    if pd.Timedelta(tf) < step:
        raise ValueError(f"cannot build {tf} bars from {step} data")
    if pd.Timedelta(tf) == step:
        return df.copy()
    agg = {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum", "roll": "max"}
    out = df.resample(tf, label="left", closed="left").agg(agg).dropna(subset=["open"])
    out["roll"] = out["roll"].astype(bool)
    return out


def split_holdout(df: pd.DataFrame, fraction: float) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split by time into (development, holdout). The cut is on the calendar, not bar count."""
    cut = df.index[0] + (df.index[-1] - df.index[0]) * (1.0 - fraction)
    return df[df.index < cut], df[df.index >= cut]


def htf_trend(df: pd.DataFrame, base_tf: str, htf: str, ema_len: int) -> np.ndarray:
    """+1 / -1 / 0 trend per base bar from price vs EMA on the higher timeframe.

    Only FULLY CLOSED higher-timeframe bars are used: an HTF bar opening at T is visible
    to a base bar only if T + htf <= base bar close time. 0 = not enough history.
    """
    base_tf, htf = normalize_tf(base_tf), normalize_tf(htf)
    h = resample(df, htf)
    ema = h["close"].ewm(span=ema_len, adjust=False, min_periods=ema_len).mean()
    trend = np.sign(h["close"] - ema).fillna(0.0)
    closed = pd.DataFrame({"t": h.index + pd.Timedelta(htf), "trend": trend.to_numpy()})
    base = pd.DataFrame({"t": df.index + pd.Timedelta(base_tf)})
    # match resolutions for merge_asof
    closed["t"] = closed["t"].astype(base["t"].dtype)
    merged = pd.merge_asof(base, closed, on="t", direction="backward")
    return merged["trend"].fillna(0.0).to_numpy().astype(int)
