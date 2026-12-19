"""Visual sanity check: a contact sheet of detected patterns (whether or not they broke out)."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

UP, DOWN, LINE = "#2a9d8f", "#c44536", "#1d3557"


def sample_patterns(log: list[dict[str, Any]], n: int, seed: int) -> list[dict[str, Any]]:
    """Seeded sample spread across pattern types (round-robin), so every type is shown."""
    rng = np.random.default_rng(seed)
    by_kind: dict[str, list[dict[str, Any]]] = {}
    for p in log:
        by_kind.setdefault(p["pattern"], []).append(p)
    pools = [list(rng.permutation(len(v))) for v in by_kind.values()]
    kinds, out = list(by_kind), []
    while len(out) < n and any(pools):
        for k, pool in zip(kinds, pools):
            if pool and len(out) < n:
                out.append(by_kind[k][pool.pop()])
    return out


def draw_pattern(ax: Any, df: pd.DataFrame, p: dict[str, Any], pad: int = 12) -> None:
    a, b = max(p["start"] - pad, 0), min(p["end"] + pad, len(df) - 1)
    o, h, l, c = (df[k].to_numpy()[a:b + 1] for k in ("open", "high", "low", "close"))
    x = np.arange(a, b + 1)
    col = np.where(c >= o, UP, DOWN)
    ax.vlines(x, l, h, color=col, lw=0.7)
    ax.bar(x, np.abs(c - o) + 1e-9, bottom=np.minimum(o, c), color=col, width=0.7)
    xs = np.array([p["start"], p["end"]])
    ax.plot(xs, p["up_a"] + p["up_b"] * xs, color=LINE, lw=1.3)
    ax.plot(xs, p["lo_a"] + p["lo_b"] * xs, color=LINE, lw=1.3)
    ax.axvline(p["formed"], color="grey", ls=":", lw=0.9)  # bar at which the pattern became known
    if p["fate"].startswith("breakout") or p["fate"] in ("weak_body", "wrong_side"):
        ax.axvline(p["end"], color="#e9a100", lw=1.1)       # breakout candle
    ax.set_title(f"{p['pattern']} | {p['fate']} | {df.index[p['formed']]:%Y-%m-%d %H:%M}", fontsize=8)
    ax.tick_params(labelsize=6)
    ax.set_xticks([])


def contact_sheet(df: pd.DataFrame, log: list[dict[str, Any]], path: Path, title: str, n: int = 12, seed: int = 7) -> None:
    picks = sample_patterns(log, n, seed)
    if not picks:
        return
    cols = 4
    rows = int(np.ceil(len(picks) / cols))
    fig, axes = plt.subplots(rows, cols, figsize=(4.6 * cols, 3.1 * rows), squeeze=False)
    for ax, p in zip(axes.ravel(), picks):
        draw_pattern(ax, df, p)
    for ax in axes.ravel()[len(picks):]:
        ax.axis("off")
    fig.suptitle(f"{title} - dotted: pattern known; orange: breakout candle; lines end where the pattern ended", fontsize=10)
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=110)
    plt.close(fig)
