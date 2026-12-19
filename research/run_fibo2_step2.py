"""Run 2b, step 2: outcomes, control levels, footprint table (research/fibo2/SPEC.md).

    python -m research.run_fibo2_step2
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from research.fibo import engine as E
from research.fibo2 import engine as E2
from research.run_fibo2_counts import md

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "reports" / "fibo_run2"
SEED, N_CTRL, CTRL_LIFE = 12345, 5, 48
FP_COLS = ["fp_delta", "fp_delta_ratio", "fp_cum_delta", "fp_with_imb_rows", "fp_against_imb_rows", "fp_opp_stack",
           "fp_absorption", "fp_poc_vs_zone", "fp_vol_ratio", "fp_aligned", "fp_imbalance", "fp_no_opp_stack", "fp_pass"]


def window_of(ctx: E.Ctx, i: int) -> str:
    return E2.subwindow(ctx, i) or ("07:00-08:00" if 420 <= E2._minute(ctx, i) < 480 else "")


def evaluate(ctx: E.Ctx, ret: dict[str, Any], trigger: str) -> dict[str, Any] | None:
    """Trigger, plan and (if tradable) simulated outcome for one return. None if no trigger."""
    if trigger == "price":
        pt = E2.price_trigger(ctx, ret)
        k, kind = pt if pt else (None, "")
    else:
        k, kind = E2.fp_trigger(ctx, ret), "fp"
    if k is None:
        return None
    pl = E2.plan_b(ctx, ret, k)
    row = dict(direction="long" if ret["direction"] == 1 else "short", sources=ret["sources"], n_sources=ret.get("n_sources", 0),
               zone_lo=round(ret["zone_lo"], 2), zone_hi=round(ret["zone_hi"], 2), return_time=ctx.uk_close[ret["r"]],
               entry_time=ctx.uk_close[k], trigger=kind, **pl)
    f = E2.fp_reading(ctx, ret, k)
    row["fp_data"] = f is not None
    if f:
        row.update(f)
    if not pl["skip"]:
        row.update(E.simulate(ctx, ret["direction"], pl))
    return row


def frame(rows: list[dict[str, Any]]) -> pd.DataFrame:
    df = pd.DataFrame(rows)
    if len(df) and "net_r" not in df:
        df["net_r"], df["gross_r"] = np.nan, np.nan
    return df


def control_returns(ctx: E.Ctx, real: list[dict[str, Any]], rng: np.random.Generator, need_fp: bool) -> list[dict[str, Any]]:
    """Random control zones matched to each real return on sub-window, width and distance."""
    wins = np.array([window_of(ctx, i) for i in range(len(ctx.c))])
    bias = np.array([E.bias_at(ctx, int(t)) for t in ctx.t_close])
    has_fp = np.array([int(t) in ctx.fp for t in ctx.t_open])
    out = []
    for ret in real:
        w = window_of(ctx, ret["r"])
        pool = np.flatnonzero((wins == w) & (bias != 0) & (has_fp if need_fp else True))
        width, dist = ret["zone_hi"] - ret["zone_lo"], ret["dist_prev_close"]
        for i in rng.choice(pool, size=N_CTRL, replace=False):
            d = int(bias[i])
            hi = ctx.c[i] - dist if d == 1 else ctx.c[i] + dist + width
            z = dict(direction=d, zone_lo=hi - width, zone_hi=hi, sources="control", n_sources=0)
            day = ctx.uk_close[i].date()
            for j in range(i + 1, min(i + 1 + CTRL_LIFE, len(ctx.c))):
                if ctx.uk_close[j].date() != day or E2._minute(ctx, j) > E2.END_2B:
                    break
                if (ctx.l[j] <= z["zone_hi"]) if d == 1 else (ctx.h[j] >= z["zone_lo"]):
                    a = max(0, j - E2.Q["impulse_bars"])
                    away = ctx.h[a:j].max() - z["zone_hi"] if d == 1 else z["zone_lo"] - ctx.l[a:j].min()
                    if away >= E2.Q["impulse"]:
                        out.append(dict(z, r=j, first_touch_i=j - E2.Q["mss_lookback"]))
                    break
    return out


def diff_ci(a: np.ndarray, b: np.ndarray) -> tuple[float, float, float]:
    if len(a) < 2 or len(b) < 2:
        return (np.nan, np.nan, np.nan)
    rng = np.random.default_rng(SEED)
    da = rng.choice(a, size=(5000, len(a))).mean(axis=1) - rng.choice(b, size=(5000, len(b))).mean(axis=1)
    return float(a.mean() - b.mean()), float(np.percentile(da, 2.5)), float(np.percentile(da, 97.5))


def srow(name: str, t: pd.DataFrame) -> dict[str, Any]:
    s = E.stats(t)
    if s["n"] == 0:
        return dict(set=name, n=0)
    return dict(set=name, n=s["n"], win_rate=f"{s['win_rate']:.0%}", avg_r_gross=round(s["avg_r_gross"], 2),
                exp_net=round(s["exp_net"], 2), ci95=f"{s['ci_lo']:+.2f} .. {s['ci_hi']:+.2f}",
                profit_factor=round(s["profit_factor"], 2), max_dd_r=round(s["max_dd_r"], 2),
                lose_streak=s["max_losing_streak"], total_r=round(s["total_r"], 2))


def verdict(s: dict[str, Any], dlo: float) -> str:
    if s["n"] == 0:
        return "inconclusive"
    if s["n"] >= 50 and s["ci_lo"] > 0 and dlo > 0:
        return "edge supported"
    if s["ci_hi"] < 0 or (s["n"] >= 50 and s["exp_net"] <= 0):
        return "no edge"
    return "inconclusive"


def main() -> None:
    df = E.load_bars(str(ROOT / "data" / "gc1_5m.csv"))
    ctx = E.make_ctx(df, news=pd.read_csv(ROOT / "data" / "news_events.csv"), fp=pd.read_csv(ROOT / "data" / "gc1_fp_5m.csv"))
    summary, detail, ctrl_rows, trades_all, fp_tables = [], [], [], [], []
    for liq in ("L1", "L2"):
        rets = E2.find_returns(ctx, liq, end_min=E2.END_2B)
        sets = {
            "Z2": ([r for r in rets if "P" in r["sources"]], "price"),
            "Z3": ([r for r in rets if "P" in r["sources"] and r["n_sources"] >= 3], "price"),
            "Z2F": ([r for r in rets if "P" in r["sources"] and int(ctx.t_open[r["r"]]) in ctx.fp], "fp"),
        }
        for vname, (zs, trig) in sets.items():
            name = f"{vname}-{liq}"
            sig = frame([x for x in (evaluate(ctx, r, trig) for r in zs) if x])
            if vname == "Z2F" and len(sig):
                sig = sig[sig["fp_data"]]
            own = sig[sig["skip"] == ""] if len(sig) else sig
            t = E.apply_day_rules(sig) if len(sig) else sig
            if len(t):
                trades_all.append(t.assign(variant=name))
            s = E.stats(t)
            rng = np.random.default_rng(SEED)
            csig = frame([x for x in (evaluate(ctx, r, trig) for r in control_returns(ctx, zs, rng, vname == "Z2F")) if x])
            if vname == "Z2F" and len(csig):
                csig = csig[csig["fp_data"]]
            cown = csig[csig["skip"] == ""] if len(csig) else csig
            a = own["net_r"].to_numpy(float) if len(own) else np.array([])
            b = cown["net_r"].to_numpy(float) if len(cown) else np.array([])
            dm, dlo, dhi = diff_ci(a, b)
            label = "DESCRIPTIVE" if (vname == "Z3" or s["n"] < 30) else ""
            summary.append(dict(srow(name, t), signals=len(own), label=label, verdict=verdict(s, dlo)))
            ctrl_rows.append(dict(variant=name, zone_signals=len(a), zone_exp_net=round(float(a.mean()), 2) if len(a) else np.nan,
                                  control_zones=len(zs) * N_CTRL, control_signals=len(b),
                                  control_exp_net=round(float(b.mean()), 2) if len(b) else np.nan,
                                  control_win_rate=f"{(b > 0).mean():.0%}" if len(b) else "",
                                  diff=round(dm, 2), diff_ci95=f"{dlo:+.2f} .. {dhi:+.2f}"))
            if len(t):
                for col, vals in (("direction", ("long", "short")), ("session", [w[0] for w in E2.SUBWINDOWS]),
                                  ("sources", sorted(t["sources"].unique()))):
                    for v in vals:
                        detail.append(dict(srow(f"{name} | {v}", t[t[col] == v])))
                mth = t["entry_time"].dt.month
                detail.append(srow(f"{name} | Sep-Oct", t[mth <= 10]))
                detail.append(srow(f"{name} | Nov-Dec", t[mth >= 11]))
            if len(sig) and vname in ("Z2", "Z2F"):
                f = sig[sig["fp_data"]].copy()
                f["variant"] = name
                f["taken_after_daily_limits"] = f.index.isin(t.index) if len(t) else False
                fp_tables.append(f)
            if len(csig):
                csig.assign(variant=name).to_csv(OUT / f"step2_control_{name}.csv", index=False)
    S, D, C = pd.DataFrame(summary), pd.DataFrame(detail), pd.DataFrame(ctrl_rows)
    tcols = ["variant", "entry_time", "direction", "session", "sources", "trigger", "zone_lo", "zone_hi", "entry", "stop",
             "near_level", "tp1", "tp1_type", "tp2", "tp2_type", "exit_time", "exit", "exit_reason", "tp1_hit", "gross_r", "net_r"]
    T = pd.concat(trades_all, ignore_index=True)[tcols] if trades_all else pd.DataFrame(columns=tcols)
    F = pd.concat(fp_tables, ignore_index=True) if fp_tables else pd.DataFrame()
    fcols = ["variant", "entry_time", "direction", "session", "sources", "trigger", "zone_lo", "zone_hi", "entry", "stop",
             "tp1", "tp1_type", "tp2", "tp2_type", "skip"] + FP_COLS + ["exit_reason", "net_r", "taken_after_daily_limits"]
    F = F[[c for c in fcols if c in F]] if len(F) else F
    S.to_csv(OUT / "step2_summary.csv", index=False)
    D.to_csv(OUT / "step2_breakdowns.csv", index=False)
    C.to_csv(OUT / "step2_control.csv", index=False)
    T.to_csv(OUT / "step2_trades.csv", index=False)
    F.to_csv(OUT / "step2_footprint_signals.csv", index=False)
    txt = ["## Variants (after daily limits)", "", md(S.fillna("")), "", "## Zones vs control levels (each signal on its own)", "",
           md(C.fillna("")), "", "## Breakdowns (descriptive only)", "", md(D.fillna("")), ""]
    (OUT / "step2_tables.md").write_text("\n".join(txt))
    print("\n".join(txt[:8]))
    print(D.to_string(index=False))


if __name__ == "__main__":
    main()
