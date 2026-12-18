import copy

import numpy as np
import pandas as pd
import pytest

from research_testutils import CFG
from xau.backtest import simulate_trade, take_trades
from xau.config import cost_per_side


def sim(path, cfg=CFG, side=1, opp_line=None):
    """path: list of (open, high, low, close) after an entry bar closing at 100. ATR = 2."""
    bars = np.array([(100, 100, 100, 100), *path], dtype=float)
    o, h, l, c = bars.T
    opp = opp_line if opp_line is not None else (90.0 if side > 0 else 110.0)
    return simulate_trade(0, side, 100.0, opp, 8.0, 2.0, o, h, l, c, cfg)


def test_stop_is_the_closer_of_opposite_line_and_atr():
    far = sim([(100, 100, 100, 100)])                      # opposite line far: 1.5 ATR = 3 wins
    assert far["sl"] == pytest.approx(97.0) and far["r_price"] == pytest.approx(3.0)
    near = sim([(100, 100, 100, 100)], opp_line=98.5)      # opposite line - buffer(0.3) is closer
    assert near["sl"] == pytest.approx(98.2)


def test_stop_too_tight_is_skipped():
    assert sim([(100, 100, 100, 100)], opp_line=99.9) is None  # 0.4 away < 0.3 ATR = 0.6


def test_full_stop_loss():
    r = sim([(100, 100.5, 96.5, 97)])
    assert r["outcome"] == "sl" and r["gross_r"] == pytest.approx(-1.0) and r["mkt_exit_frac"] == 1.0


def test_gap_through_stop_fills_at_open():
    r = sim([(95, 95.5, 94, 95)])
    assert r["gross_r"] == pytest.approx(-5.0 / 3.0)


def test_stop_checked_before_target_in_the_same_bar():
    r = sim([(100, 104, 96, 103)])  # touches both TP1 (103) and SL (97)
    assert r["outcome"] == "sl" and r["gross_r"] == pytest.approx(-1.0)


def test_tp1_then_breakeven():
    r = sim([(100, 103.5, 99.5, 103), (103, 103.2, 99.9, 100)])
    assert r["outcome"] == "breakeven" and r["gross_r"] == pytest.approx(0.5) and r["mkt_exit_frac"] == 0.5


def test_tp2_not_credited_on_the_tp1_bar_then_hit_later():
    r = sim([(100, 109, 99.5, 108.5), (108.5, 109, 107, 108.5)])  # TP2 = 100 + 8 = 108
    assert r["outcome"] == "tp2" and r["exit_bar"] == 2
    assert r["gross_r"] == pytest.approx(0.5 * 1.0 + 0.5 * 8.0 / 3.0) and r["mkt_exit_frac"] == 0.0


def test_time_stop_closes_at_market():
    cfg = copy.deepcopy(CFG)
    cfg["exits"]["time_stop_bars"] = 3
    r = sim([(100, 101, 99, 100.5)] * 6, cfg)
    assert r["outcome"] == "timeout" and r["bars_held"] == 3 and r["gross_r"] == pytest.approx(0.5 / 3.0)


def test_short_is_the_mirror():
    r = sim([(100, 100.5, 96.5, 97), (97, 100.1, 96, 99)], side=-1)
    assert r["sl"] == pytest.approx(103.0) and r["outcome"] == "breakeven" and r["gross_r"] == pytest.approx(0.5)


def test_costs_base_and_stress():
    fill, commission = cost_per_side(CFG)
    assert fill == pytest.approx(0.15) and commission == pytest.approx(0.10)  # (0.5 + 1) ticks, $1 / 10 oz
    assert cost_per_side(CFG, stress=True)[0] == pytest.approx(0.35)          # (0.5 + 3) ticks


def test_only_one_position_at_a_time():
    c = pd.DataFrame({"bar": [10, 15, 31, 40], "exit_bar": [30, 20, 35, 60]})
    taken = take_trades(c, np.array([True, True, True, True]))
    assert list(taken["bar"]) == [10, 31, 40]
