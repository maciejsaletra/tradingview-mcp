"""Tests for the refinement-round logic: quality gates, pattern log, retest entry,
exit variants, no-overnight rule, cost-share skip, gap flags and the variant study."""
import copy

import numpy as np
import pandas as pd
import pytest

from research_testutils import CFG
from synth import bars_from_closes, random_walk, zigzag
from test_patterns_synthetic import SHAPES
from xau import indicators as ind
from xau import study
from xau.backtest import build_candidates, find_retest, session_last_bar, simulate, simulate_trade
from xau.config import with_overrides
from xau.data import mark_gaps
from xau.filters import role
from xau.patterns import detect_breakouts

NO_NEWS = np.array([], dtype="datetime64[ns]")


def detect(df, cfg, **kw):
    atr = ind.atr(df, 14).to_numpy()
    o, h, l, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
    return detect_breakouts(o, h, l, c, atr, cfg, "triangle", **kw)


def test_pattern_log_records_every_formed_pattern_and_its_fate():
    df = bars_from_closes(zigzag(SHAPES["ascending_triangle"]))
    log = []
    recs = detect(df, CFG, patterns_out=log)
    assert [p["fate"] for p in log] == ["breakout_long"] and log[0]["end"] == recs[0]["bar"] == 48
    assert log[0]["formed"] < log[0]["end"] and log[0]["up_b"] == pytest.approx(0.0, abs=1e-9)


def test_min_touches_gate_rejects_a_four_pivot_pattern():
    df = bars_from_closes(zigzag(SHAPES["ascending_triangle"]))
    log = []
    assert detect(df, with_overrides(CFG, **{"pattern.min_pivots": 5}), patterns_out=log) == [] and log == []


def test_apex_gate_drops_breakouts_too_close_to_the_apex():
    df = bars_from_closes(zigzag(SHAPES["symmetrical_triangle"]))
    frac = detect(df, CFG)[0]["apex_frac"]
    assert 0 < frac < 1
    log = []
    assert detect(df, with_overrides(CFG, **{"pattern.max_apex_frac": frac - 0.05}), patterns_out=log) == []
    assert [p["fate"] for p in log] in (["apex"], [])  # rejected at formation or expired at the apex gate
    assert len(detect(df, with_overrides(CFG, **{"pattern.max_apex_frac": frac + 0.05}))) == 1


def test_slope_cap_rejects_steep_lines():
    df = bars_from_closes(zigzag(SHAPES["falling_wedge"]))
    assert len(detect(df, CFG)) == 1
    assert detect(df, with_overrides(CFG, **{"pattern.max_slope_atr": 0.05})) == []


def test_weak_body_breakout_is_recorded_only_on_request():
    df = bars_from_closes(zigzag(SHAPES["ascending_triangle"]))
    df.iloc[48, df.columns.get_loc("high")] += 10.0
    log = []
    assert detect(df, CFG, patterns_out=log) == [] and [p["fate"] for p in log] == ["weak_body"]
    weak = detect(df, CFG, record_weak=True)
    assert len(weak) == 1 and weak[0]["body_ok"] is False


def arrays(path):
    bars = np.array(path, dtype=float)
    return bars[:, 0], bars[:, 1], bars[:, 2], bars[:, 3]


def test_retest_entry_needs_a_touch_and_a_close_back_beyond_the_line():
    cfg = with_overrides(CFG, **{"entry.mode": "retest"})
    # line flat at 100, ATR 2 -> tolerance 0.2, buffer 0.3. Bar 0 is the breakout bar.
    o, h, l, c = arrays([(99, 102, 99, 102), (102, 103, 101, 102.5), (102.5, 102.6, 100.1, 101), (101, 104, 101, 104)])
    assert find_retest(0, 1, 100.0, 0.0, 2.0, 3, l, h, c, cfg) == 2          # low 100.1 touches, close 101 > line
    o, h, l, c = arrays([(99, 102, 99, 102), (102, 103, 101, 102.5), (102.5, 104, 102, 104), (104, 105, 103, 105)])
    assert find_retest(0, 1, 100.0, 0.0, 2.0, 3, l, h, c, cfg) is None       # never comes back: missed trade
    o, h, l, c = arrays([(99, 102, 99, 102), (102, 102, 99, 99.5), (99.5, 101, 99, 100.5), (100.5, 101, 100, 101)])
    assert find_retest(0, 1, 100.0, 0.0, 2.0, 3, l, h, c, cfg) is None       # closed back inside: cancelled
    o, h, l, c = arrays([(101, 101, 98, 98), (98, 99.95, 97, 99), (99, 99, 96, 96)])
    assert find_retest(0, -1, 100.0, 0.0, 2.0, 2, l, h, c, cfg) == 1         # short mirror: high 99.95 touches


def sim(path, **ov):
    bars = np.array([(100, 100, 100, 100), *path], dtype=float)
    o, h, l, c = bars.T
    last = ov.pop("last_bar", None)
    return simulate_trade(0, 1, 100.0, ov.pop("opp", 90.0), 8.0, 2.0, o, h, l, c, with_overrides(CFG, **ov), last)


def test_stop_modes():
    flat = [(100, 100, 100, 100)]
    assert sim(flat, opp=98.5)["sl"] == pytest.approx(98.2)                                    # closer: line - buffer
    assert sim(flat, opp=98.5, **{"exits.sl_mode": "atr"})["sl"] == pytest.approx(97.0)        # always 1.5 ATR
    assert sim(flat, opp=96.0, **{"exits.sl_mode": "opposite", "exits.max_sl_atr": 3.0})["sl"] == pytest.approx(95.7)
    assert sim(flat, opp=90.0, **{"exits.sl_mode": "opposite", "exits.max_sl_atr": 3.0}) is None  # 10.3 away > 3 ATR


def test_exit_variants_tp1_size_single_target_and_no_breakeven():
    path = [(100, 103.5, 99.5, 103), (103, 103.2, 99.9, 100), (100, 100.5, 96, 97)]
    assert sim(path)["outcome"] == "breakeven" and sim(path)["gross_r"] == pytest.approx(0.5)
    one = sim(path, **{"exits.tp1_fraction": 1.0})
    assert one["outcome"] == "tp1_full" and one["gross_r"] == pytest.approx(1.0) and one["exit_bar"] == 1
    no_be = sim(path, **{"exits.be_after_tp1": False})
    assert no_be["outcome"] == "breakeven" and no_be["exit_bar"] == 3 and no_be["gross_r"] == pytest.approx(0.0)  # +0.5R then -0.5R
    early = sim([(100, 102.5, 99.5, 102)] * 3, **{"exits.tp1_r": 0.8})
    assert early["tp1"] == pytest.approx(102.4) and early["gross_r"] > 0


def test_position_is_closed_at_the_end_of_the_trading_day():
    r = sim([(100, 101, 99, 100.6)] * 6, last_bar=2)
    assert r["outcome"] == "session_end" and r["exit_bar"] == 2 and r["gross_r"] == pytest.approx(0.2)
    assert sim([(100, 101, 99, 100.6)] * 6, last_bar=0) is None  # breakout on the day's last bar: no entry


def test_session_last_bar_follows_the_cme_close_with_dst():
    idx = pd.DatetimeIndex(["2026-01-14 21:30", "2026-01-14 21:45", "2026-01-14 23:00", "2026-01-15 21:45",
                            "2026-07-15 20:45", "2026-07-15 22:00"], tz="UTC")
    # winter: 17:00 New York = 22:00 UTC, so 21:45 is the last 15m bar; summer: 21:00 UTC -> 20:45
    assert list(session_last_bar(idx)) == [1, 1, 3, 3, 4, 5]


def test_cost_share_cap_skips_trades_with_small_stops():
    df = random_walk(n=4000, seed=5)
    loose = build_candidates(df, "15min", CFG, NO_NEWS)
    capped = build_candidates(df, "15min", with_overrides(CFG, **{"costs.max_cost_frac_r": 0.30}), NO_NEWS)
    assert 0 < len(capped) < len(loose)
    assert capped["cost_frac_r"].max() <= 0.30 < loose["cost_frac_r"].max()
    assert capped["cost_frac_r"].iloc[0] == pytest.approx(0.5 / capped["r_price"].iloc[0])  # $0.50 round trip


def test_retest_simulation_enters_later_at_a_different_price():
    df = random_walk(n=6000, seed=5)
    base = build_candidates(df, "15min", CFG, NO_NEWS)
    re = simulate(base, df, with_overrides(CFG, **{"entry.mode": "retest"}))
    assert 0 < len(re) < len(base)
    assert (re["entry_bar"] > re["bar"]).all() and (re["entry_bar"] - re["bar"] <= CFG["entry"]["retest_max_bars"]).all()
    assert (re["entry_px"].to_numpy() == df["close"].to_numpy()[re["entry_bar"].to_numpy()]).all()  # closed candle only


def test_gap_bars_are_flagged_without_lookahead():
    df = bars_from_closes(np.r_[np.full(40, 100.0), np.full(40, 130.0)], freq="15min")
    df.index = df.index[:40].append(df.index[40:] + pd.Timedelta(hours=1))  # session break before the jump
    df.iloc[40, df.columns.get_loc("open")] = 130.0  # the new session opens 30 higher (a contract roll)
    atr = ind.atr(df, 14)
    flagged = mark_gaps(df, atr)
    assert list(np.flatnonzero(flagged["roll"])) == [40]
    assert not mark_gaps(df.iloc[:40], atr.iloc[:40])["roll"].any()


def test_role_continuation_vs_reversal():
    c = pd.DataFrame({"pattern": ["falling_wedge", "falling_wedge", "falling_wedge", "bull_flag"],
                      "side": [1, 1, 1, 1], "prior_move_atr": [3.0, -3.0, 0.2, -3.0]})
    assert list(role(c)) == ["continuation", "reversal", "neutral", "continuation"]


def test_variant_lists_are_fixed_and_study_tables_build():
    assert len(study.DETECTION) == 4 and len(study.ENTRIES) == 2 and len(study.EXITS) == 7 and len(study.BUFFERS) == 3
    cfg = copy.deepcopy(CFG)
    cfg["entry"]["record_weak_body"] = True
    df = random_walk(n=6000, seed=9)
    counts, perf, keep = study.detection_tables(df, "15min", cfg, NO_NEWS)
    total = counts[counts["pattern"] == "TOTAL"].set_index("variant")
    assert (total["valid_breakout"] <= total["detected"]).all()
    strict, base = [n for n in keep if n.startswith("D2")][0], [n for n in keep if n.startswith("D0")][0]
    assert total.loc[strict, "detected"] < total.loc[base, "detected"]
    c = keep[base][0]
    ft = study.filter_table(c, keep[base][2])
    assert set(ft["verdict"]) <= {"-", "helps", "hurts", "no clear effect", "too few trades", "body>=0.5 helps", "body>=0.5 hurts"}
    assert ((ft["removed"] <= 1) & ft["trades"].ge(0)).all()
    exits = study.variant_table(study.EXITS, df, "15min", cfg, NO_NEWS, c.drop(columns=["role", "setup"]))
    assert set(exits["group"]) == set(study.MAIN_GROUPS) and exits["variant"].nunique() == 7
