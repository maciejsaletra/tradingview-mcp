"""Pivot highs/lows. A pivot at bar i is only KNOWN at bar i + right (its confirmation)."""
from __future__ import annotations

import numpy as np
import pandas as pd


def find_pivots(high: np.ndarray, low: np.ndarray, left: int, right: int) -> tuple[np.ndarray, np.ndarray]:
    """Return boolean arrays (is_pivot_high, is_pivot_low) indexed by the pivot bar itself.

    Pivot high: high[i] >= every high in the `left` bars before and > every high in the
    `right` bars after. Pivot low mirrored. Callers must not use is_pivot[i] before bar
    i + right.
    """
    h, l = pd.Series(high), pd.Series(low)
    left_max = h.shift(1).rolling(left, min_periods=left).max()
    right_max = h[::-1].shift(1).rolling(right, min_periods=right).max()[::-1]
    left_min = l.shift(1).rolling(left, min_periods=left).min()
    right_min = l[::-1].shift(1).rolling(right, min_periods=right).min()[::-1]
    is_high = ((h >= left_max) & (h > right_max)).to_numpy()
    is_low = ((l <= left_min) & (l < right_min)).to_numpy()
    return is_high, is_low
