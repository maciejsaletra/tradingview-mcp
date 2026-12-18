#!/usr/bin/env python3
"""XAU breakout strategy refinement study (fixed rule variants, no optimisation).

  python research/run_study.py --data research/data/gc1_15m.csv --tf 15m --describe-only
  python research/run_study.py --data research/data/gc1_15m.csv --tf 15m
  python research/run_study.py --data research/data/gc1_1h.csv --tf 1h --tag 1h
  python research/run_study.py --data ... --recommend "det=D0;exit=X2;filters=htf,vol_spike"

Session and news filters stay in the code as toggles and are OFF in this round.
"""
from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

from xau import indicators as ind  # noqa: E402
from xau import study  # noqa: E402
from xau.config import load_config, with_overrides  # noqa: E402
from xau.data import describe, load_csv, mark_gaps, normalize_tf, resample  # noqa: E402
from xau.debug_charts import contact_sheet  # noqa: E402
from xau.filters import load_news  # noqa: E402
from xau.report import to_markdown  # noqa: E402

log = logging.getLogger("xau.study")


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {"ts": self.formatTime(record), "level": record.levelname, "msg": record.getMessage()}
        payload.update(getattr(record, "data", {}))
        return json.dumps(payload, default=str)


def info(msg: str, **data: object) -> None:
    log.info(msg, extra={"data": data})


def coverage(df: pd.DataFrame) -> dict[str, object]:
    step = df.index.to_series().diff().dropna()
    mode = step.mode().iloc[0]
    hours = step.dt.total_seconds() / 3600
    cov = describe(df)
    cov.update({
        "regular_steps": int((step == mode).sum()),
        "daily_breaks_(<=3h)": int(((step > mode) & (hours <= 3)).sum()),
        "holiday_or_intraday_holes_(3h-40h)": int(((hours > 3) & (hours <= 40)).sum()),
        "weekends_(>40h)": int((hours > 40).sum()),
        "longest_gap_hours": round(float(hours.max()), 2),
        "gap_bars_flagged_(roll_or_jump)": int(df["roll"].sum()),
        "median_atr14": round(float(ind.atr(df, 14).median()), 2),
    })
    return cov


def section(title: str, table: pd.DataFrame, note: str = "") -> str:
    return f"\n## {title}\n\n{note + chr(10) + chr(10) if note else ''}{to_markdown(table) if len(table) else '_no rows_'}\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", required=True, help="OHLCV CSV (see research/xau/data.py for the columns)")
    ap.add_argument("--config", default=None)
    ap.add_argument("--tf", default="15m")
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent / "output"))
    ap.add_argument("--tag", default=None, help="suffix for output files (default: the timeframe)")
    ap.add_argument("--from", dest="date_from", default=None, help="use bars from this UTC date on")
    ap.add_argument("--until", default=None, help="use bars before this UTC date")
    ap.add_argument("--describe-only", action="store_true", help="print data coverage and stop")
    ap.add_argument("--recommend", default=None, help='combined rule set, e.g. "det=D0;exit=X2;filters=htf,vol_spike;roles=continuation"')
    ap.add_argument("--full", action="store_true", help="with --recommend: also run the full variant study")
    args = ap.parse_args()

    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    logging.basicConfig(level=logging.INFO, handlers=[handler])
    logging.getLogger("matplotlib").setLevel(logging.WARNING)

    cfg = load_config(args.config)
    tf = normalize_tf(args.tf)
    tag = args.tag or args.tf
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    df = resample(load_csv(args.data, cfg["data"]["timezone"]), tf)
    if args.date_from:
        df = df[df.index >= pd.Timestamp(args.date_from, tz="UTC")]
    if args.until:
        df = df[df.index < pd.Timestamp(args.until, tz="UTC")]
    df = mark_gaps(df, ind.atr(df, cfg["entry"]["atr_len"]))
    cov = coverage(df)
    (out / f"coverage_{tag}.json").write_text(json.dumps(cov, indent=2))
    print(json.dumps(cov, indent=2))
    if args.describe_only:
        return 0
    events = load_news(None)  # news blackout is a toggle, OFF in this round
    cfg = with_overrides(cfg, **{"entry.record_weak_body": True})
    md = [f"# XAU breakout refinement - {tag}\n",
          f"Data: {cov['first_bar']} to {cov['last_bar']}, {cov['bars']} bars of {tf}. All metrics are net of base costs unless a column says gross; "
          "expectancy_stress uses 3 ticks slippage; ci_lo/ci_hi is the 95% bootstrap interval of net expectancy (R). "
          "One position at a time within each row's group. Research output, not evidence of future profitability.\n"]

    if args.recommend:
        spec = dict(kv.split("=", 1) for kv in args.recommend.split(";") if kv)
        table, trades, _ = study.recommended(spec, df, tf, cfg, events)
        trades.to_csv(out / f"recommended_trades_{tag}.csv", index=False)
        md.append(section(f"Combined rule set: {args.recommend}", table))
        if len(trades):
            md.append(section("Combined rule set: exits", trades["outcome"].value_counts().rename_axis("outcome").reset_index(name="trades")))
        (out / f"recommended_{tag}.md").write_text("".join(md))
        print("".join(md))
        if not args.full:
            return 0

    info("detection variants", tf=tf)
    counts, det_perf, keep = study.detection_tables(df, tf, cfg, events)
    names = list(study.DETECTION)
    base_c, base_log, base_cfg = keep[names[0]]
    base_c.to_csv(out / f"candidates_{tag}.csv", index=False)
    for name in (names[0], names[2]):
        contact_sheet(df, keep[name][1], out / "debug" / f"patterns_{tag}_{name.split(' ')[0]}.png", f"{name} | {tag}")
    md.append(section("1. Pattern detection: detected vs broke out", counts,
                      "valid_breakout = close beyond the line + buffer with body >= 50% in the tradable direction. "
                      "replaced = a new pivot redrew the pattern before any breakout."))
    md.append(section("1b. Detection variants: performance (baseline entry, exit, no filters)", det_perf))
    base_mask = base_c["body_ok"].to_numpy(dtype=bool)
    md.append(section("2. Baseline by pattern, direction and role", study.group_table(base_c, base_mask, base_cfg),
                      "Baseline = D0 detection, buffer 0.15 ATR, body >= 50%, immediate entry, exit X1, no filters. "
                      "role: continuation = breakout in the direction of the move that led into the pattern (>= 1 ATR over 30 bars; flags/pennants always)."))
    info("filters", tf=tf)
    filt = study.filter_table(base_c, base_cfg)
    md.append(section("3. Filter ablation (one at a time, then combined)", filt,
                      "removed = share of baseline breakouts the filter rejects. d_* = change vs baseline. kept_minus_removed = mean net R of kept "
                      "breakouts minus removed ones, with bootstrap CI diff_lo..diff_hi; verdict says helps/hurts only if that interval excludes 0."))
    buf = study.variant_table(study.BUFFERS, df, tf, cfg, events, None)
    md.append(section("3b. Breakout buffer", buf))
    info("entries and exits", tf=tf)
    raw = base_c.drop(columns=["role", "setup"])
    ent = study.variant_table(study.ENTRIES, df, tf, cfg, events, raw)
    md.append(section("4. Entry: immediate vs retest", ent, "Retest entries that never come are missed trades (compare the trade counts)."))
    exi = study.variant_table(study.EXITS, df, tf, cfg, events, raw)
    md.append(section("5. Exit variants", exi))
    parts = [t[t["group"] == "all"].assign(factor=f) for f, t in (("detection", det_perf), ("buffer", buf), ("entry", ent), ("exit", exi))]
    parts.append(filt[filt["group"] == "all"].rename(columns={"filter": "variant"}).assign(factor="filter"))
    rank = pd.concat(parts)[["factor", "variant", "trades", "win_rate", "breakeven_wr", "expectancy", "ci_lo", "ci_hi", "profit_factor"]]
    rank = rank.sort_values(["expectancy", "win_rate"], ascending=False).reset_index(drop=True)
    rank.insert(0, "rank_exp", rank.index + 1)
    rank.insert(1, "rank_win", rank["win_rate"].rank(ascending=False, method="min").astype(int))
    md.append(section("6. Ranking of every single-factor variant (all patterns pooled)", rank,
                      "Sorted by net expectancy; rank_win is the rank by win rate. Each row changes ONE factor against the baseline. "
                      "Rows with few trades rank high or low by chance - read the interval, not the rank."))
    (out / f"report_{tag}.md").write_text("".join(md))
    print("".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
