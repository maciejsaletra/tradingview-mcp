"""Nothing known at bar t may change when later bars are added or altered."""
import numpy as np
import pandas as pd
import pytest

from research_testutils import CFG
from synth import bars_from_closes, random_walk
from xau import indicators as ind
from xau.backtest import SIM_COLS, build_candidates
from xau.data import htf_trend, resample

NO_NEWS = np.array([], dtype="datetime64[ns]")
OUTCOME_COLS = SIM_COLS + ["net_r", "net_r_stress", "exit_time"]  # these legitimately depend on later bars


@pytest.fixture(scope="module")
def walk():
    return random_walk(n=5000, seed=11)


@pytest.mark.parametrize("cut", [1500, 2750, 4100])
def test_candidates_identical_on_truncated_data(walk, cut):
    full = build_candidates(walk, "15min", CFG, NO_NEWS)
    part = build_candidates(walk.iloc[:cut], "15min", CFG, NO_NEWS)
    assert len(part) > 0
    known = full[full["bar"] < cut].drop(columns=OUTCOME_COLS).reset_index(drop=True)
    pd.testing.assert_frame_equal(known, part.drop(columns=OUTCOME_COLS).reset_index(drop=True))


def test_entry_is_the_close_of_the_breakout_bar(walk):
    c = build_candidates(walk, "15min", CFG, NO_NEWS)
    assert (c["entry"].to_numpy() == walk["close"].to_numpy()[c["bar"].to_numpy()]).all()
    assert (c["formed"] < c["bar"]).all() and (c["exit_bar"] > c["bar"]).all()
    assert (c["time"] == walk.index[c["bar"].to_numpy()] + pd.Timedelta("15min")).all()


def test_indicators_do_not_use_future_bars(walk):
    cut = 3000
    for fn in (lambda d: ind.atr(d, 14), lambda d: ind.choppiness(d, 14), ind.cvd_proxy, lambda d: ind.sma(d["volume"], 20)):
        a, b = fn(walk).iloc[:cut], fn(walk.iloc[:cut])
        np.testing.assert_allclose(a.to_numpy(), b.to_numpy(), equal_nan=True)


def test_htf_trend_uses_only_closed_higher_timeframe_bars():
    # 1h bars from 00:00. Price sits at 100, then jumps to 200 in the 4h bar that opens at 08:00.
    closes = np.r_[np.full(8, 100.0), np.full(8, 200.0)]
    df = bars_from_closes(closes, wick=0.0, start="2021-03-01 00:00")
    df.iloc[:4, df.columns.get_loc("close")] = [100.0, 101.0, 101.0, 101.0]  # 4h closes 101, 100, 200: trend -1 then +1
    trend = htf_trend(df, "1h", "4h", ema_len=2)
    h4 = resample(df, "4h")
    ema = h4["close"].ewm(span=2, adjust=False, min_periods=2).mean()
    sign = np.sign(h4["close"] - ema).fillna(0).astype(int).to_numpy()
    # base bars 08:00-10:00 close before the 08:00 4h bar does: they still see the 04:00 bar
    assert list(trend[8:11]) == [sign[1]] * 3
    # the 11:00 bar closes at 12:00, exactly when the 08:00 4h bar closes: now it is visible
    assert trend[11] == sign[2] == 1
    assert sign[1] != sign[2]


def test_htf_trend_unchanged_by_future_or_unfinished_bars(walk):
    hourly = resample(walk, "1h")
    full = htf_trend(hourly, "1h", "4h", 50)
    for cut in (403, 1001, 1198):  # cuts that fall inside a 4h bar
        part = htf_trend(hourly.iloc[:cut], "1h", "4h", 50)
        np.testing.assert_array_equal(full[:cut], part)
    # corrupt everything after bar 800: values up to 800 must not move
    mutated = hourly.copy()
    mutated.iloc[801:, :4] *= 3.0
    np.testing.assert_array_equal(full[:801], htf_trend(mutated, "1h", "4h", 50)[:801])
