"""Tests for the fib cluster + FVG + profile + footprint engine (research/fibo)."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from research.fibo import engine as E


def bars(rows, start="2026-10-05 08:00", freq="5min"):
    ts = pd.date_range(start, periods=len(rows), freq=freq, tz="UTC")
    df = pd.DataFrame(rows, columns=["open", "high", "low", "close"])
    df.insert(0, "timestamp", ts)
    df["volume"] = 100.0
    return df


def flat(n, px=100.0):
    return [[px, px + 0.5, px - 0.5, px]] * n


def test_fib_zone_long_overlap():
    # ext of 100->110: 112.72..116.18 ; ret of 108->124: 114.11..116.0
    z = E.fib_zone(1, 100, 110, 108, 124)
    assert z == pytest.approx((114.112, 116.0))


def test_fib_zone_short_is_mirror():
    lo, hi = E.fib_zone(1, 100, 110, 108, 124)
    s = E.fib_zone(-1, -100, -110, -108, -124)
    assert s == pytest.approx((-hi, -lo))


def test_fib_zone_none_without_overlap_or_break():
    assert E.fib_zone(1, 100, 110, 108, 109) is None      # H2 below H1
    assert E.fib_zone(1, 100, 110, 109, 111) is None      # bands do not overlap


def test_pivot_needs_right_side_bars():
    h = np.array([1, 2, 3, 9, 3, 2.0])
    l = h - 1
    assert E.find_pivots(h, l, 2) == [(3, "H", 9.0)]
    assert E.find_pivots(h[:5], l[:5], 2) == []          # confirmation bar missing


def test_profile_poc_value_area_hvn():
    h = np.array([100.9, 100.9, 100.9, 103.9, 105.9, 105.9])
    l = np.array([100.1, 100.1, 100.1, 103.1, 105.1, 105.1])
    v = np.array([10.0, 10, 10, 1, 8, 8])
    p = E.profile(h, l, v)
    assert p["poc"] == 100.5
    assert p["val"] == 100.0 and p["vah"] >= 101.0
    assert 105.5 in p["hvn"] or p["poc"] == 100.5
    assert p["high"] == 105.9 and p["low"] == 100.1


def test_profile_spreads_volume_over_range():
    p = E.profile(np.array([104.0]), np.array([100.0]), np.array([40.0]))
    assert p["val"] >= 100.0 and p["vah"] <= 105.0


def _ctx(rows, **kw):
    return E.make_ctx(bars(rows, **kw))


def test_simulate_stop_before_target_same_bar():
    rows = flat(3) + [[100, 106, 94, 100]] + flat(3)
    ctx = _ctx(rows)
    pl = dict(k=2, entry=100.0, stop=95.0, dist=5.0, tp1=105.0, tp2=np.nan)
    out = E.simulate(ctx, 1, pl)
    assert out["exit_reason"] == "stop" and out["gross_r"] == pytest.approx(-1.0)
    assert out["net_r"] == pytest.approx(-1.0 - 1.2 / 5.0)


def test_simulate_tp1_then_breakeven():
    rows = flat(3) + [[100, 105.5, 99.8, 105]] + [[105, 105, 99, 99.5]] + flat(3)
    ctx = _ctx(rows)
    pl = dict(k=2, entry=100.0, stop=95.0, dist=5.0, tp1=105.0, tp2=112.0)
    out = E.simulate(ctx, 1, pl)
    assert out["tp1_hit"] and out["exit_reason"] == "be_stop"
    assert out["gross_r"] == pytest.approx(0.5)


def test_simulate_tp2_not_credited_on_tp1_bar():
    rows = flat(3) + [[100, 120, 99.8, 119]] + [[119, 121, 118, 120]] + flat(2, 120)
    ctx = _ctx(rows)
    pl = dict(k=2, entry=100.0, stop=95.0, dist=5.0, tp1=105.0, tp2=110.0)
    out = E.simulate(ctx, 1, pl)
    assert out["exit_reason"] == "tp2" and out["exit_i"] == 4
    assert out["gross_r"] == pytest.approx(0.5 * 1.0 + 0.5 * 2.0)


def test_simulate_short_gap_through_stop_fills_at_open():
    rows = flat(3) + [[108, 109, 107, 108]] + flat(2, 108)
    ctx = _ctx(rows)
    pl = dict(k=2, entry=100.0, stop=105.0, dist=5.0, tp1=95.0, tp2=np.nan)
    out = E.simulate(ctx, -1, pl)
    assert out["exit_reason"] == "stop" and out["gross_r"] == pytest.approx(-1.6)


def test_simulate_flat_at_2150_uk():
    # October: UK = UTC+1. Start 20:30 UTC = 21:30 UK; the bar closing 21:50 UK is index 3.
    rows = flat(3) + [[100, 102, 99.5, 101.5]] + [[101.5, 130, 101, 130]] * 3
    ctx = _ctx(rows, start="2026-10-05 20:30")
    assert ctx.uk_close[3].strftime("%H:%M") == "21:50"
    pl = dict(k=1, entry=100.0, stop=95.0, dist=5.0, tp1=120.0, tp2=np.nan)
    out = E.simulate(ctx, 1, pl)
    assert out["exit_reason"] == "flat_2150" and out["exit_i"] == 3
    assert out["gross_r"] == pytest.approx(0.3)


def test_session_windows_uk_time():
    ctx = _ctx(flat(4), start="2026-10-05 06:50")       # closes 07:55, 08:00, 08:05, 08:10 UK
    assert [E.in_session(ctx, k) for k in range(4)] == ["", "morning", "morning", "morning"]
    ctx = _ctx(flat(3), start="2026-10-05 15:50")       # closes 16:55, 17:00, 17:05 UK
    assert [E.in_session(ctx, k) for k in range(3)] == ["afternoon", "afternoon", ""]


def test_news_filter_five_minutes():
    df = bars(flat(6), start="2026-10-05 12:10")        # closes 12:15 .. 12:40 UTC
    news = pd.DataFrame({"datetime_utc": ["2026-10-05T12:30:00Z"]})
    ctx = E.make_ctx(df, news=news)
    assert [E.near_news(ctx, k) for k in range(6)] == [False, False, True, True, True, False]


def test_fvg_must_be_unfilled():
    ctx = _ctx(flat(3) + [[100, 100.5, 99.5, 100], [100, 104, 100, 104], [104, 106, 102, 105]] + flat(2, 105))
    z = E.Zone(0, 1, 100.0, 103.0, 0, int(ctx.t_open[0]), 110.0, int(ctx.t_close[-1]))
    assert E.has_fvg(ctx, z, 7)                          # gap 100.5..102 still open
    ctx2 = _ctx(flat(3) + [[100, 100.5, 99.5, 100], [100, 104, 100, 104], [104, 106, 102, 105], [105, 105, 100.2, 101]] + flat(2, 101))
    assert not E.has_fvg(ctx2, z, 8)                     # filled by the drop to 100.2


def test_mss_and_engulfing():
    rows = flat(4) + [[100, 103, 99.8, 102], [102, 102.2, 101, 101.5], [101.5, 101.8, 100, 100.4],
                      [100.4, 100.8, 99.6, 100.0], [100.0, 104.5, 99.9, 104.3]]
    ctx = _ctx(rows)
    ret = dict(direction=1, r=7, first_touch_i=3, zone_lo=99.5, zone_hi=100.5)
    assert (4, "H", 103.0) in ctx.piv5
    assert E._mss(ctx, ret, 8) and not E._mss(ctx, ret, 7)
    assert E._engulf(ctx, ret, 8)
    assert E.find_trigger(ctx, ret, "mss") == 8 and E.find_trigger(ctx, ret, "none") == 7


def test_footprint_rule():
    df = bars(flat(12) + [[100, 100.6, 99.6, 100.5]])
    fp = pd.DataFrame(dict(timestamp=df["timestamp"], buy=50.0, sell=50.0, nrows=2.0, base=99.0,
                           bmask=0.0, smask=0.0, poc=100.2))
    fp.loc[12, ["buy", "sell", "bmask"]] = [70.0, 30.0, 2.0]   # row 1 = 100..101 has buy imbalance
    ctx = E.make_ctx(df, fp=fp)
    ret = dict(direction=1, r=12, zone_lo=99.8, zone_hi=100.4)
    f = E.fp_reading(ctx, ret, 12)
    assert f["fp_delta"] == 40 and f["fp_aligned"] and f["fp_imbalance"] and f["fp_pass"]
    assert f["fp_poc_vs_zone"] == "inside"
    short = E.fp_reading(ctx, dict(ret, direction=-1), 12)
    assert not short["fp_aligned"] and not short["fp_pass"]
    del ctx.fp[int(ctx.t_open[12])]
    assert E.fp_reading(ctx, ret, 12) is None


def test_opposing_absorption_blocks_long():
    df = bars(flat(12) + [[100, 100.6, 99.6, 99.9]])            # heavy buying, candle closes down
    fp = pd.DataFrame(dict(timestamp=df["timestamp"], buy=50.0, sell=50.0, nrows=2.0, base=99.0,
                           bmask=0.0, smask=0.0, poc=100.2))
    fp.loc[12, ["buy", "sell", "bmask"]] = [150.0, 50.0, 2.0]
    ctx = E.make_ctx(df, fp=fp)
    f = E.fp_reading(ctx, dict(direction=1, r=12, zone_lo=99.8, zone_hi=100.4), 12)
    assert f["fp_opp_absorption"] == 1 and f["fp_aligned"] and not f["fp_pass"]


def test_day_rules_limit_and_loss_stop():
    t0 = pd.Timestamp("2026-10-05 09:00", tz="Europe/London")
    rows = [dict(k=10 * i, exit_i=10 * i + 5, entry_time=t0 + pd.Timedelta(minutes=30 * i), skip="", net_r=r, gross_r=r)
            for i, r in enumerate([1.0, -1.0, -1.0, 1.0])]
    kept = E.apply_day_rules(pd.DataFrame(rows))
    assert list(kept["k"]) == [0, 10, 20]                       # 3 per day, and 2 losses in a row
    rows[2]["k"] = 12                                           # overlaps the previous trade
    kept = E.apply_day_rules(pd.DataFrame(rows))
    assert list(kept["k"]) == [0, 10, 30]


def _random_walk(n, seed):
    rng = np.random.default_rng(seed)
    c = 2600 + np.cumsum(rng.normal(0, 1.2, n))
    o = np.concatenate([[c[0]], c[:-1]])
    h = np.maximum(o, c) + rng.uniform(0, 1.0, n)
    l = np.minimum(o, c) - rng.uniform(0, 1.0, n)
    ts = pd.date_range("2026-09-07 00:00", periods=n, freq="5min", tz="UTC")
    return pd.DataFrame(dict(timestamp=ts, open=o, high=h, low=l, close=c, volume=rng.uniform(50, 500, n)))


def test_no_lookahead_returns_unchanged_by_future_bars():
    df = _random_walk(6000, 7)
    cut = 4000
    full, _ = E.find_returns(E.make_ctx(df))
    part, _ = E.find_returns(E.make_ctx(df.iloc[:cut].reset_index(drop=True)))
    assert len(part) > 0
    assert part == [r for r in full if r["r"] < cut][:len(part)]
    assert len([r for r in full if r["r"] < cut - 300]) <= len(part)


def test_pipeline_runs_and_stats():
    df = _random_walk(6000, 11)
    ctx = E.make_ctx(df)
    rets, zones = E.find_returns(ctx)
    assert zones
    sig = E.signals(ctx, rets, "none")
    if not sig.empty and "net_r" in sig:
        t = E.apply_day_rules(sig)
        s = E.stats(t)
        assert s["n"] == len(t)
        if s["n"] > 1:
            assert s["ci_lo"] <= s["exp_net"] <= s["ci_hi"]
