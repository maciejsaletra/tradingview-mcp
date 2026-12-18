"""Run the fib cluster + FVG + profile + footprint test (see research/fibo/SPEC.md).

    python -m research.run_fibo --counts-only     # signal funnel, no outcomes
    python -m research.run_fibo                   # full run, writes research/reports/fibo/
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from research.fibo import engine as E

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "reports" / "fibo"
KINDS = {"a_mss": "mss", "b_engulfing": "engulf", "c_no_confirmation": "none"}
TRADE_COLS = ["entry_time", "direction", "session", "zone_lo", "zone_hi", "entry", "stop", "tp1", "tp2",
              "exit_time", "exit", "exit_reason", "tp1_hit", "gross_r", "net_r", "fp_data"]
FP_COLS = ["fp_delta", "fp_delta_ratio", "fp_cum_delta", "fp_buy_imb_rows", "fp_sell_imb_rows", "fp_buy_stack",
           "fp_sell_stack", "fp_opp_absorption", "fp_sup_absorption", "fp_poc_vs_zone", "fp_vol_ratio",
           "fp_aligned", "fp_imbalance", "fp_no_opp_abs", "fp_pass"]


def md(df: pd.DataFrame) -> str:
    def f(x):
        if isinstance(x, (float, np.floating)):
            return "" if np.isnan(x) else f"{x:.2f}"
        return str(x)
    lines = ["| " + " | ".join(df.columns) + " |", "|" + "---|" * len(df.columns)]
    lines += ["| " + " | ".join(f(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join(lines)


def stat_row(name: str, t: pd.DataFrame) -> dict:
    s = E.stats(t)
    if s["n"] == 0:
        return dict(set=name, n=0)
    return dict(set=name, n=s["n"], win_rate=f"{s['win_rate']:.0%}", avg_r_gross=s["avg_r_gross"], exp_net=s["exp_net"],
                ci95=f"{s['ci_lo']:+.2f} .. {s['ci_hi']:+.2f}", profit_factor=s["profit_factor"],
                max_dd_r=s["max_dd_r"], lose_streak=s["max_losing_streak"], total_r=s["total_r"])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--counts-only", action="store_true")
    a = ap.parse_args()
    df = E.load_bars(str(ROOT / "data" / "gc1_5m.csv"))
    fp = pd.read_csv(ROOT / "data" / "gc1_fp_5m.csv")
    news = pd.read_csv(ROOT / "data" / "news_events.csv")
    ctx = E.make_ctx(df, news=news, fp=fp)
    rets, zones = E.find_returns(ctx)
    fp_t = sorted(ctx.fp)
    q = [r for r in rets if r["bias"] == r["direction"] and r["fvg"] and r["profile"]]
    funnel = [
        ("5m bars", len(df)), ("first bar (UTC)", df["timestamp"].iloc[0]), ("last bar (UTC)", df["timestamp"].iloc[-1]),
        ("15m bars (built from 5m)", len(E.resample(df, "15min"))), ("1h bars (built from 5m)", len(E.resample(df, "1h"))),
        ("5m bars with footprint", len(fp_t)), ("first footprint bar (UTC)", pd.to_datetime(fp_t[0], utc=True)),
        ("news events inside the data window", int(((ctx.news_ns >= ctx.t_open[0]) & (ctx.news_ns <= ctx.t_close[-1])).sum())),
        ("fib cluster zones (long / short)", f"{sum(z.direction == 1 for z in zones)} / {sum(z.direction == -1 for z in zones)}"),
        ("returns to a zone after an impulse", len(rets)),
        ("... with matching 1h bias", sum(r["bias"] == r["direction"] for r in rets)),
        ("... with unfilled FVG in zone", sum(r["fvg"] for r in rets)),
        ("... near a profile level", sum(r["profile"] for r in rets)),
        ("qualified returns (all three)", len(q)),
    ]
    sigs = {name: E.signals(ctx, rets, kind) for name, kind in {**KINDS, "fp_only": "fp"}.items()}
    for s in sigs.values():
        if len(s):
            s["fp_pass"] = (s["fp_pass"] if "fp_pass" in s else pd.Series(False, index=s.index)).fillna(False).astype(bool)
    for name, s in sigs.items():
        funnel.append((f"{name}: triggers", len(s)))
        if len(s):
            for why, n in s["skip"].replace("", "tradable").value_counts().items():
                funnel.append((f"{name}: {why}", int(n)))
            funnel.append((f"{name}: tradable with footprint data", int(((s["skip"] == "") & s["fp_data"]).sum())))
    fun = pd.DataFrame(funnel, columns=["item", "value"])
    print(fun.to_string(index=False))
    if a.counts_only:
        return

    OUT.mkdir(parents=True, exist_ok=True)
    fun.to_csv(OUT / "funnel.csv", index=False)
    rows, parts = [], []
    for name in KINDS:
        s = sigs[name]
        t = E.apply_day_rules(s) if len(s) else s
        if len(t):
            t = t.assign(variant=name)
            t[["variant"] + [c for c in TRADE_COLS if c in t]].to_csv(OUT / f"trades_{name}.csv", index=False)
            parts.append(t)
        rows.append(stat_row(f"{name} | all", t))
        if len(t):
            for d in ("long", "short"):
                rows.append(stat_row(f"{name} | {d}", t[t["direction"] == d]))
            for w in ("morning", "afternoon"):
                rows.append(stat_row(f"{name} | {w}", t[t["session"] == w]))
            rows.append(stat_row(f"{name} | NO footprint data", t[~t["fp_data"]]))
            rows.append(stat_row(f"{name} | footprint window", t[t["fp_data"]]))
    metrics = pd.DataFrame(rows)
    metrics.to_csv(OUT / "metrics.csv", index=False)

    # Footprint tests: every signal simulated on its own, footprint window only.
    mss = sigs["a_mss"]
    A = mss[(mss["skip"] == "") & mss["fp_data"]] if len(mss) else mss
    B = A[A["fp_pass"]] if len(A) else A
    fo = sigs["fp_only"]
    C = fo[(fo["skip"] == "") & fo["fp_data"]] if len(fo) else fo
    nc = sigs["c_no_confirmation"]
    N = nc[(nc["skip"] == "") & nc["fp_data"]] if len(nc) else nc
    fpt = pd.DataFrame([stat_row("A: MSS only", A), stat_row("B: MSS + footprint", B),
                        stat_row("C: footprint only", C), stat_row("ref: no confirmation (same window)", N),
                        stat_row("ref: no confirmation, footprint pass on return bar", N[N["fp_pass"]] if len(N) else N),
                        stat_row("ref: no confirmation, footprint fail on return bar", N[~N["fp_pass"]] if len(N) else N)])
    fpt.to_csv(OUT / "footprint_tests.csv", index=False)

    # Footprint readings for every signal inside the footprint window (all trigger kinds).
    allsig = pd.concat([s.assign(trigger=n) for n, s in sigs.items() if len(s)], ignore_index=True) if any(len(s) for s in sigs.values()) else pd.DataFrame()
    if len(allsig):
        keep = ["trigger", "entry_time", "direction", "zone_lo", "zone_hi", "entry", "stop", "tp1", "tp2", "skip"] + \
               [c for c in FP_COLS if c in allsig] + [c for c in ("exit_reason", "gross_r", "net_r") if c in allsig]
        allsig[allsig["fp_data"]][keep].to_csv(OUT / "footprint_readings.csv", index=False)
        allsig[~allsig["fp_data"]][[c for c in keep if not c.startswith("fp_")]].assign(note="NO footprint data") \
            .to_csv(OUT / "signals_no_footprint.csv", index=False)
    if parts:
        pd.concat(parts)[["variant"] + TRADE_COLS].to_csv(OUT / "trades_all_variants.csv", index=False)
    print("\n== variants (day rules applied) ==\n" + metrics.to_string(index=False))
    print("\n== footprint tests (per signal, footprint window) ==\n" + fpt.to_string(index=False))
    (OUT / "tables.md").write_text("## Funnel\n\n" + md(fun.astype(str)) + "\n\n## Variants\n\n" + md(metrics.fillna("")) +
                                   "\n\n## Footprint tests\n\n" + md(fpt.fillna("")) + "\n")


if __name__ == "__main__":
    main()
