"""Rolling walk-forward: pick the filter set in-sample, trade it out-of-sample."""
from __future__ import annotations

from collections import Counter
from typing import Any

import numpy as np
import pandas as pd


def folds(start: pd.Timestamp, end: pd.Timestamp, is_months: int, oos_months: int) -> list[tuple[pd.Timestamp, pd.Timestamp, pd.Timestamp]]:
    """(is_start, oos_start, oos_end) windows rolling forward by the OOS length."""
    out = []
    a = start
    while True:
        b = a + pd.DateOffset(months=is_months)
        c = b + pd.DateOffset(months=oos_months)
        if b >= end:
            break
        out.append((a, b, min(c, end)))
        if c >= end:
            break
        a = a + pd.DateOffset(months=oos_months)
    return out


def walk_forward(
    taken: dict[str, pd.DataFrame], start: pd.Timestamp, end: pd.Timestamp, wf: dict[str, Any],
) -> dict[str, Any]:
    """`taken[combo]` = trades taken under that filter set over the whole development sample.

    Per fold the combo with the best in-sample net expectancy (at least min_is_trades and
    a positive expectancy, otherwise the fold is not traded) is traded in the following out-of-sample window. Returns stitched OOS trades, the
    trade-weighted in-sample expectancy of the selected combos, and the choices made.
    """
    oos_parts: list[pd.DataFrame] = []
    is_sum, is_n = 0.0, 0
    chosen: list[str] = []
    fs = folds(start, end, wf["in_sample_months"], wf["out_sample_months"])
    for a, b, c in fs:
        best, best_exp, best_is = None, -np.inf, None
        for combo, t in taken.items():
            ins = t[(t["time"] >= a) & (t["time"] < b)]
            if len(ins) >= wf["min_is_trades"] and ins["net_r"].mean() > best_exp:
                best, best_exp, best_is = combo, ins["net_r"].mean(), ins
        if best is None or best_exp <= 0:  # nothing worth trading in-sample: stay flat this fold
            chosen.append("-")
            continue
        chosen.append(best)
        is_sum += best_is["net_r"].sum()
        is_n += len(best_is)
        t = taken[best]
        oos_parts.append(t[(t["time"] >= b) & (t["time"] < c)])
    oos = pd.concat(oos_parts) if oos_parts else next(iter(taken.values())).iloc[0:0]
    picks = Counter(x for x in chosen if x != "-")
    return {
        "oos": oos,
        "is_expectancy": is_sum / is_n if is_n else np.nan,
        "folds": len(fs),
        "folds_traded": len(oos_parts),
        "chosen": chosen,
        "modal_combo": picks.most_common(1)[0][0] if picks else "core",
    }
