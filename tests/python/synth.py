"""Synthetic OHLCV builders for tests. Never used as market evidence."""
from __future__ import annotations

import numpy as np
import pandas as pd


def random_walk(n: int = 6000, seed: int = 7, freq: str = "15min", start: str = "2020-01-01") -> pd.DataFrame:
    """Random-walk bars with volume. Timestamps are bar opens, UTC."""
    rng = np.random.default_rng(seed)
    steps = rng.normal(0, 1.0, (n, 4)).cumsum(axis=1) * 0.5
    opens = 1800 + np.concatenate([[0], steps[:-1, 3]]).cumsum() * 0 + np.concatenate([[0.0], np.cumsum(steps[:-1, 3])])
    path = opens[:, None] + steps
    df = pd.DataFrame({
        "open": opens, "high": np.maximum(path.max(axis=1), opens), "low": np.minimum(path.min(axis=1), opens),
        "close": path[:, 3], "volume": rng.integers(200, 2000, n).astype(float), "roll": False,
    }, index=pd.date_range(start, periods=n, freq=freq, tz="UTC", name="time"))
    return df


def bars_from_closes(closes: np.ndarray, wick: float = 0.2, volume: np.ndarray | None = None,
                     freq: str = "1h", start: str = "2021-03-01") -> pd.DataFrame:
    """Deterministic bars: open = previous close, small symmetric wicks."""
    closes = np.asarray(closes, dtype=float)
    opens = np.concatenate([[closes[0]], closes[:-1]])
    df = pd.DataFrame({
        "open": opens, "high": np.maximum(opens, closes) + wick, "low": np.minimum(opens, closes) - wick,
        "close": closes, "volume": volume if volume is not None else np.full(len(closes), 1000.0), "roll": False,
    }, index=pd.date_range(start, periods=len(closes), freq=freq, tz="UTC", name="time"))
    return df


def zigzag(points: list[tuple[int, float]]) -> np.ndarray:
    """Piecewise-linear closes through (bar, price) turning points."""
    xs, ys = zip(*points)
    return np.interp(np.arange(xs[0], xs[-1] + 1), xs, ys)
