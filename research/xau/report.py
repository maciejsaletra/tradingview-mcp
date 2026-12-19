"""Write tables, equity curves and sensitivity heatmaps."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from .metrics import equity_curve  # noqa: E402

PCT = {"win_rate", "max_dd", "breakeven_wr", "removed", "breakout_rate", "d_win_rate", "fill_rate"}
INT = {"trades", "detected", "valid_breakout", "weak_body", "wrong_side", "replaced", "expired_or_apex"}


def _fmt(col: str, v: Any) -> str:
    if col in INT and v == v:
        return str(int(v))
    if isinstance(v, (float, np.floating)):
        if not np.isfinite(v):
            return "inf" if v == np.inf else "-"
        return f"{v:.1%}" if col in PCT else f"{v:.2f}"
    return str(v)


def to_markdown(df: pd.DataFrame) -> str:
    head = "| " + " | ".join(df.columns) + " |\n|" + "---|" * len(df.columns)
    body = ["| " + " | ".join(_fmt(c, v) for c, v in row.items()) + " |" for row in df.to_dict("records")]
    return "\n".join([head, *body])


def write_table(df: pd.DataFrame, path: Path, title: str, notes: list[str]) -> None:
    df.to_csv(path.with_suffix(".csv"), index=False)
    path.with_suffix(".md").write_text(f"# {title}\n\n" + "\n".join(f"- {n}" for n in notes) + "\n\n" + to_markdown(df) + "\n")


def write_equity(out: Path, tf: str, setup: str, core: pd.DataFrame, oos: pd.DataFrame, risk: float) -> None:
    """Equity CSV + PNG: fixed 'core' filter set on the development sample and stitched WF OOS."""
    out.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(9, 4))
    frames = []
    for label, t in (("core_dev", core), ("wf_oos", oos)):
        if len(t) == 0:
            continue
        t = t.sort_values("exit_time")
        eq = equity_curve(t["net_r"].to_numpy(), risk)
        frames.append(pd.DataFrame({"series": label, "exit_time": t["exit_time"].to_numpy(), "pattern": t["pattern"].to_numpy(),
                                    "gross_r": t["gross_r"].to_numpy(), "net_r": t["net_r"].to_numpy(), "equity": eq}))
        ax.step(t["exit_time"], eq, where="post", label=f"{label} ({len(t)} trades)")
    if not frames:
        plt.close(fig)
        return
    pd.concat(frames).to_csv(out / f"{tf}_{setup}.csv", index=False)
    ax.axhline(1.0, color="grey", lw=0.8)
    ax.set_title(f"{setup} | {tf} | net of costs, {risk:.0%} risk per trade")
    ax.set_ylabel("equity (start = 1.0)")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(out / f"{tf}_{setup}.png", dpi=110)
    plt.close(fig)


def write_heatmaps(out: Path, tf: str, setup: str, g: dict[str, Any], sens: dict[str, Any]) -> None:
    """Sensitivity heatmaps of net expectancy (R). Blank cells have too few trades to show."""
    out.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.2), gridspec_kw={"width_ratios": [1, 1, 0.8]})
    panels = (("A", "nA", sens["buffer_atr"], sens["vol_mult"], "entry buffer (ATR)", "volume multiple"),
              ("B", "nB", sens["sl_atr_mult"], sens["time_stop_bars"], "stop (ATR)", "time stop (bars)"))
    lim = max(0.05, float(np.nanmax(np.abs(np.concatenate([g["A"].ravel(), g["B"].ravel(), g["C"].ravel()])))) if np.isfinite(g["A"]).any() or np.isfinite(g["B"]).any() or np.isfinite(g["C"]).any() else 0.05)
    for ax, (key, nkey, ys, xs, ylab, xlab) in zip(axes, panels):
        im = ax.imshow(g[key], cmap="RdBu", vmin=-lim, vmax=lim, aspect="auto")
        ax.set_xticks(range(len(xs)), [str(x) for x in xs])
        ax.set_yticks(range(len(ys)), [str(y) for y in ys])
        ax.set_xlabel(xlab)
        ax.set_ylabel(ylab)
        for i in range(len(ys)):
            for j in range(len(xs)):
                if np.isfinite(g[key][i, j]):
                    ax.text(j, i, f"{g[key][i, j]:+.2f}\nn={g[nkey][i, j]}", ha="center", va="center", fontsize=7)
        fig.colorbar(im, ax=ax, label="net expectancy (R)")
    axes[2].bar([str(x) for x in sens["pivot_lr"]], np.nan_to_num(g["C"]), color=["#2166ac" if v > 0 else "#b2182b" for v in np.nan_to_num(g["C"])])
    for i, n in enumerate(g["nC"]):
        axes[2].text(i, 0, f"n={n}", ha="center", va="bottom", fontsize=7)
    axes[2].axhline(0, color="grey", lw=0.8)
    axes[2].set_xlabel("pivot left = right")
    axes[2].set_ylabel("net expectancy (R)")
    fig.suptitle(f"{setup} | {tf} | parameter sensitivity (positive-cell share {g['neighbourhood']:.0%})")
    fig.tight_layout()
    fig.savefig(out / f"{tf}_{setup}.png", dpi=110)
    plt.close(fig)
