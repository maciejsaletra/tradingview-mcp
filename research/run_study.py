#!/usr/bin/env python3
"""XAU breakout study.

  python research/run_study.py --data path/to/gc_15m.csv --describe-only
  python research/run_study.py --data path/to/gc_15m.csv --news research/data/news_events.csv
  python research/run_study.py --data ... --holdout --setup falling_wedge_long --combo core --tf 1h

The final `holdout_fraction` of the data is never touched by the study. `--holdout`
evaluates ONE chosen setup on it, once; a marker file blocks a second run.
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

from xau import report  # noqa: E402
from xau.backtest import build_candidates, take_trades  # noqa: E402
from xau.config import load_config  # noqa: E402
from xau.data import describe, load_csv, normalize_tf, resample, split_holdout  # noqa: E402
from xau.filters import COMBOS, combo_mask, filter_masks, load_news  # noqa: E402
from xau.metrics import summarize  # noqa: E402
from xau.study import SETUPS, evaluate_tf, pass_fail_row, sensitivity, setup_rows  # noqa: E402

log = logging.getLogger("xau.study")


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {"ts": self.formatTime(record), "level": record.levelname, "msg": record.getMessage()}
        payload.update(getattr(record, "data", {}))
        return json.dumps(payload, default=str)


def info(msg: str, **data: object) -> None:
    log.info(msg, extra={"data": data})


def run_holdout(args: argparse.Namespace, cfg: dict, df: pd.DataFrame, events: np.ndarray, out: Path) -> int:
    marker = out / "HOLDOUT_USED.json"
    if marker.exists():
        print(f"REFUSED: the holdout was already used ({marker}). It may be used once.", file=sys.stderr)
        return 2
    if not args.setup or args.setup not in SETUPS or args.combo not in COMBOS or len(args.tf) != 1:
        print("--holdout needs exactly one --tf, a --setup from the study and a --combo", file=sys.stderr)
        return 2
    tf = normalize_tf(args.tf[0])
    dev, hold = split_holdout(df, cfg["data"]["holdout_fraction"])
    cut = hold.index[0]
    cands = build_candidates(resample(df, tf), tf, cfg, events)  # full history so indicators are warm
    sub = setup_rows(cands, args.setup)
    taken = take_trades(sub, combo_mask(filter_masks(sub, cfg), args.combo)) if len(sub) else sub
    res = {"setup": args.setup, "combo": args.combo, "tf": tf, "holdout_from": str(cut), "holdout_to": str(df.index[-1])}
    for name, part in (("development", taken[taken["time"] < cut]), ("holdout", taken[taken["time"] >= cut])):
        res[name] = summarize(part, cfg["risk"]["risk_per_trade"]) if len(taken) else {"trades": 0}
    marker.write_text(json.dumps(res, indent=2, default=str))
    print(json.dumps(res, indent=2, default=str))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", required=True, help="OHLCV CSV (see research/xau/data.py for the columns)")
    ap.add_argument("--config", default=None)
    ap.add_argument("--news", default=None, help="CSV with a datetime_utc column; omit to disable the news filter")
    ap.add_argument("--tf", nargs="+", default=["15m", "1h", "4h"])
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent / "output"))
    ap.add_argument("--describe-only", action="store_true", help="print data coverage and stop")
    ap.add_argument("--no-sensitivity", action="store_true")
    ap.add_argument("--holdout", action="store_true")
    ap.add_argument("--setup", default=None)
    ap.add_argument("--combo", default="core")
    args = ap.parse_args()

    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    logging.basicConfig(level=logging.INFO, handlers=[handler])
    logging.getLogger("matplotlib").setLevel(logging.WARNING)

    cfg = load_config(args.config)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    df = load_csv(args.data, cfg["data"]["timezone"])
    dev, hold = split_holdout(df, cfg["data"]["holdout_fraction"])
    cov = {"all": describe(df), "development": describe(dev), "holdout_untouched": describe(hold)}
    (out / "coverage.json").write_text(json.dumps(cov, indent=2))
    print(json.dumps(cov, indent=2))
    if args.describe_only:
        return 0
    events = load_news(args.news)
    info("news events loaded", count=len(events), enabled=bool(args.news))
    if args.holdout:
        return run_holdout(args, cfg, df, events, out)

    risk = cfg["risk"]["risk_per_trade"]
    per_tf: dict[str, dict] = {}
    combo_rows: list[dict] = []
    trial_sharpes: list[float] = []
    for raw_tf in args.tf:
        tf = normalize_tf(raw_tf)
        bars = resample(dev, tf)
        info("detecting", tf=tf, bars=len(bars))
        cands = build_candidates(bars, tf, cfg, events)
        cands.to_csv(out / f"candidates_{tf}.csv", index=False)
        info("candidates", tf=tf, breakouts=len(cands))
        ev = evaluate_tf(cands, cfg, bars.index[0], bars.index[-1])
        combo_rows += [{"tf": tf, **r} for r in ev["combo_rows"]]
        trial_sharpes += ev["trial_sharpes"]
        grids = None
        if not args.no_sensitivity and len(cands):
            info("sensitivity", tf=tf)
            grids = sensitivity(bars, tf, cfg, events, cands, {k: v["wf"]["modal_combo"] for k, v in ev["setups"].items()})
        per_tf[tf] = {"ev": ev, "grids": grids}

    rows = []
    sens_rows = []
    for tf, d in per_tf.items():
        for setup, res in d["ev"]["setups"].items():
            g = d["grids"][setup] if d["grids"] else None
            rows.append(pass_fail_row(tf, setup, res, np.array(trial_sharpes), g["neighbourhood"] if g else np.nan, cfg))
            report.write_equity(out / "equity", tf, setup, res["taken"]["core"], res["wf"]["oos"], risk)
            if g and len(res["taken"]["none"]) >= 50:
                report.write_heatmaps(out / "heatmaps", tf, setup, g, cfg["sensitivity"])
            if g:
                for key, nkey in (("A", "nA"), ("B", "nB"), ("C", "nC")):
                    for idx in np.ndindex(g[key].shape):
                        sens_rows.append({"tf": tf, "setup": setup, "grid": key, "cell": str(idx), "expectancy_net": g[key][idx], "trades": int(g[nkey][idx])})
    table = pd.DataFrame(rows)
    notes = [
        "Thresholds are applied to the stitched walk-forward OUT-OF-SAMPLE trades of the development sample; the holdout is untouched.",
        f"Development sample: {cov['development']['first_bar']} to {cov['development']['last_bar']}.",
        "expectancy_net / profit_factor / max_dd / sharpe are net of base costs; expectancy_stress uses 3 ticks slippage.",
        f"deflated_sharpe corrects for {len(trial_sharpes)} evaluated configurations; neighbourhood = share of sensitivity cells with positive net expectancy and >= 20 trades.",
        "A PASS here is a research result, not evidence of future profitability.",
    ]
    report.write_table(table, out / "pass_fail", "PASS/FAIL - XAU breakout setups", notes)
    report.write_table(pd.DataFrame(combo_rows), out / "filter_study", "Filter study (development sample, net of costs)",
                       ["One row per setup x timeframe x filter set. 'core' = volume + chop + htf + session + news."])
    pd.DataFrame(sens_rows).to_csv(out / "sensitivity.csv", index=False)
    print((out / "pass_fail.md").read_text())
    passed = table[table["result"] == "PASS"]
    print(f"{len(passed)} of {len(table)} setup x timeframe rows PASS." if len(passed) else "NO setup passes every threshold.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
