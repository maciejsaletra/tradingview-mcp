"""Run 2, step 1: signal counts only. No outcome is computed here.

    python -m research.run_fibo2_counts
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from research.fibo import engine as E
from research.fibo2 import engine as E2

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "reports" / "fibo_run2"


def md(df: pd.DataFrame) -> str:
    out = ["| " + " | ".join(map(str, df.columns)) + " |", "|" + "---|" * len(df.columns)]
    return "\n".join(out + ["| " + " | ".join(str(v) for v in r) + " |" for r in df.itertuples(index=False)])


def collect(ctx: E.Ctx, liq: str) -> pd.DataFrame:
    rows = []
    for ret in E2.find_returns(ctx, liq):
        base = dict(liq=liq, return_time=ctx.uk_close[ret["r"]], direction="long" if ret["direction"] == 1 else "short",
                    sources=ret["sources"], n_sources=ret["n_sources"], has_P="P" in ret["sources"],
                    zone_lo=round(ret["zone_lo"], 2), zone_hi=round(ret["zone_hi"], 2),
                    fp_window=int(ctx.t_open[ret["r"]]) in ctx.fp)
        pt = E2.price_trigger(ctx, ret)
        ft = E2.fp_trigger(ctx, ret)
        for name, k, kind in (("price", pt[0] if pt else None, pt[1] if pt else ""), ("footprint", ft, "fp")):
            row = dict(base, trigger=name, trigger_kind=kind, triggered=k is not None)
            if k is not None:
                pl = E2.plan(ctx, ret, k)
                row.update(entry_time=ctx.uk_close[k], session=pl["session"], skip=pl["skip"], tradable=pl["skip"] == "")
            rows.append(row)
    return pd.DataFrame(rows)


def main() -> None:
    df = E.load_bars(str(ROOT / "data" / "gc1_5m.csv"))
    ctx = E.make_ctx(df, news=pd.read_csv(ROOT / "data" / "news_events.csv"), fp=pd.read_csv(ROOT / "data" / "gc1_fp_5m.csv"))
    allr = pd.concat([collect(ctx, liq) for liq in ("L1", "L2")], ignore_index=True)
    allr["tradable"] = allr["tradable"].fillna(False).astype(bool) if "tradable" in allr else False
    OUT.mkdir(parents=True, exist_ok=True)
    allr.to_csv(OUT / "step1_signals.csv", index=False)
    lines = ["# Run 2, step 1 - signal counts (no outcomes computed)", "",
             f"5m bars {len(df)}: {df['timestamp'].iloc[0]} -> {df['timestamp'].iloc[-1]} (UTC); "
             f"15m {len(E.resample(df, '15min'))}, 1h {len(E.resample(df, '1h'))} (built from 5m); "
             f"5m footprint bars {len(ctx.fp)} from {pd.to_datetime(min(ctx.fp), utc=True)}.", ""]
    for liq in ("L1", "L2"):
        a = allr[allr["liq"] == liq]
        pr, fpz = a[a["trigger"] == "price"], a[a["trigger"] == "footprint"]
        lines += [f"## S = {liq}", "", "### Returns into a zone, by source combination", ""]
        t = pr.groupby("sources").agg(returns=("triggered", "size"), in_fp_window=("fp_window", "sum"),
                                      price_trigger=("triggered", "sum"), price_tradable=("tradable", "sum")).reset_index()
        f = fpz.groupby("sources").agg(fp_trigger=("triggered", "sum"), fp_tradable=("tradable", "sum")).reset_index()
        t = t.merge(f, on="sources", how="left")
        lines += [md(t), "", "### Variants", ""]
        rows = []
        for name, sel, trg in (("Z2", pr[pr["has_P"]], "price"), ("Z3", pr[pr["has_P"] & (pr["n_sources"] >= 3)], "price"),
                               ("Z2F", fpz[fpz["has_P"] & fpz["fp_window"]], "footprint")):
            tr = sel[sel["tradable"]]
            row = dict(variant=f"{name}-{liq}", returns=len(sel), triggers=int(sel["triggered"].sum()), tradable=len(tr),
                       long=int((tr["direction"] == "long").sum()), short=int((tr["direction"] == "short").sum()),
                       morning=int((tr["session"] == "morning").sum()), afternoon=int((tr["session"] == "afternoon").sum()),
                       sep_oct=int((tr["entry_time"].dt.month <= 10).sum()) if len(tr) else 0,
                       nov_dec=int((tr["entry_time"].dt.month >= 11).sum()) if len(tr) else 0,
                       in_fp_window=int(tr["fp_window"].sum()))
            sk = sel[sel["triggered"] & ~sel["tradable"]]["skip"].value_counts().to_dict()
            row["skipped"] = ", ".join(f"{k} {v}" for k, v in sk.items())
            rows.append(row)
        lines += [md(pd.DataFrame(rows)), ""]
    lines += ["`tradable` = signals that pass session, news, stop-distance and TP1 >= 1R checks, before the",
              "daily limits (max 3 per day, stop after 2 losses, one position), which depend on outcomes."]
    (OUT / "STEP1_COUNTS.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
