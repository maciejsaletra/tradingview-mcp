"""Run 2 (confluence zones): zone building, sweep tracking, no lookahead."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from research.fibo import engine as E
from research.fibo2 import engine as E2
from test_fibo_engine import _random_walk


def test_fib_levels_use_only_legs_in_direction():
    seq = [("L", 100.0, 0), ("H", 110.0, 1), ("L", 104.0, 2), ("H", 120.0, 3), ("L", 112.0, 4)]
    lv = E2.fib_levels(seq, 1)
    assert lv == pytest.approx([105.0, 103.82, 112.72, 116.18, 112.0, 110.112, 124.352, 129.888])
    assert len(E2.fib_levels(seq, -1)) == 8              # two down-legs


def test_zone_needs_two_source_types_and_is_nearest():
    elems = [(99.0, 99.0, "F"), (98.5, 98.5, "F"), (95.0, 95.0, "P"), (93.0, 94.0, "G"), (80.0, 80.0, "P"), (79.0, 79.0, "S")]
    z = E2.build_zone(elems, 100.0, 1)
    assert (z["zone_lo"], z["zone_hi"], z["sources"]) == (93.0, 95.0, "G+P")
    assert E2.build_zone(elems[:2], 100.0, 1) is None
    assert E2.build_zone([(101.0, 101.0, "F"), (102.0, 102.0, "P")], 100.0, 1) is None   # not below price


def test_zone_short_is_mirror_and_width_capped():
    z = E2.build_zone([(105.0, 105.0, "P"), (106.0, 107.0, "G")], 100.0, -1)
    assert (z["zone_lo"], z["zone_hi"]) == (105.0, 107.0)
    assert E2.build_zone([(95.0, 95.0, "P"), (88.5, 92.5, "G")], 100.0, 1) is None        # would be 6.5 wide


def test_sweep_requires_overshoot_and_reclaim():
    s = E2.Sweep()
    s.set_level(100.0)
    s.update(0, 1, 101, 99.5, 100.5)                     # 0.5 below: a touch, not a sweep
    assert not s.active(0)
    s.update(1, 1, 100.5, 98.8, 99.2)                    # breached, not yet reclaimed
    assert not s.active(1)
    s.update(2, 1, 100.6, 99.0, 100.4)                   # closes back above
    assert s.active(2) and s.active(14) and not s.active(15)
    t = E2.Sweep()
    t.set_level(100.0)
    t.update(0, 1, 100, 98, 98.5)
    for i in range(1, 9):
        t.update(i, 1, 99, 98, 98.5)
    t.update(9, 1, 101, 99, 100.5)                       # too late: a break, not a sweep
    assert not t.active(9)


def test_no_lookahead_returns_unchanged_by_future_bars():
    df = _random_walk(6000, 3)
    cut = 4200
    for liq in ("L1", "L2"):
        full = E2.find_returns(E.make_ctx(df), liq)
        part = E2.find_returns(E.make_ctx(df.iloc[:cut].reset_index(drop=True)), liq)
        assert len(part) > 0
        assert part == [r for r in full if r["r"] < cut]


def test_triggers_do_not_use_bars_after_the_trigger():
    df = _random_walk(6000, 5)
    ctx = E.make_ctx(df)
    rets = E2.find_returns(ctx)
    hits = [(r, E2.price_trigger(ctx, r)) for r in rets]
    hits = [(r, t) for r, t in hits if t]
    assert hits
    r, (k, kind) = hits[0]
    short = E.make_ctx(df.iloc[:k + 1].reset_index(drop=True))
    assert E2.price_trigger(short, r) == (k, kind)
    assert E2.plan(short, r, k) == pytest.approx(E2.plan(ctx, r, k), nan_ok=True)


def test_plan_b_tp1_is_first_level_at_or_beyond_1r_and_no_lookahead():
    df = _random_walk(6000, 5)
    ctx = E.make_ctx(df)
    seen = 0
    for r in E2.find_returns(ctx, "L1", end_min=E2.END_2B):
        k = r["r"]
        pl = E2.plan_b(ctx, r, k)
        short = E.make_ctx(df.iloc[:k + 1].reset_index(drop=True))
        assert E2.plan_b(short, r, k) == pytest.approx(pl, nan_ok=True)
        if not pl["skip"]:
            seen += 1
            assert abs(pl["tp1"] - pl["entry"]) >= pl["dist"] - 1e-9
            assert 3.0 <= pl["dist"] <= 15.0
            if pl["near_level"] == pl["near_level"]:
                assert abs(pl["near_level"] - pl["entry"]) < pl["dist"]
    assert seen > 0


def test_subwindows_cover_0800_to_2030():
    ts = pd.date_range("2026-10-05 06:50", periods=170, freq="5min", tz="UTC")   # UK = UTC+1
    df = pd.DataFrame(dict(timestamp=ts, open=100.0, high=100.5, low=99.5, close=100.0, volume=1.0))
    ctx = E.make_ctx(df)
    lab = {ctx.uk_close[i].strftime("%H:%M"): E2.subwindow(ctx, i) for i in range(len(df))}
    assert lab["07:55"] == "" and lab["08:00"] == "08:00-11:30" and lab["11:30"] == "08:00-11:30"
    assert lab["11:35"] == "11:30-13:20" and lab["13:25"] == "13:20-17:00" and lab["17:05"] == "17:00-20:30"
    assert lab["20:30"] == "17:00-20:30" and lab["20:35"] == ""


def test_control_zones_match_width_and_use_no_future():
    from research.run_fibo2_step2 import control_returns
    df = _random_walk(6000, 5)
    ctx = E.make_ctx(df)
    real = E2.find_returns(ctx, "L1", end_min=E2.END_2B)[:10]
    ctrl = control_returns(ctx, real, np.random.default_rng(1), need_fp=False)
    widths = {round(r["zone_hi"] - r["zone_lo"], 6) for r in real}
    assert ctrl and all(round(c["zone_hi"] - c["zone_lo"], 6) in widths for c in ctrl)
    assert all(c["sources"] == "control" for c in ctrl)
