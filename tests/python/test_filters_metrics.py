import numpy as np
import pandas as pd
import pytest

from research_testutils import CFG
from synth import random_walk
from xau.data import load_csv, resample, split_holdout
from xau.filters import COMBOS, filter_masks, news_mask, session_mask
from xau.metrics import bootstrap_ci, bootstrap_diff_ci, breakeven_win_rate, max_drawdown, summarize
from xau.walkforward import folds, walk_forward


def test_news_mask_blocks_bars_overlapping_the_window():
    idx = pd.date_range("2024-01-05 12:00", periods=12, freq="15min", tz="UTC")  # 12:00 .. 14:45
    events = np.array(["2024-01-05T13:30:00"], dtype="datetime64[ns]")
    blocked = news_mask(idx, pd.Timedelta("15min"), events, 30)
    # window 13:00-14:00: bars opening 13:00 .. 13:45 overlap it; 12:45 ends at 13:00 (no overlap)
    assert list(idx[blocked].strftime("%H:%M")) == ["13:00", "13:15", "13:30", "13:45"]
    assert not news_mask(idx, pd.Timedelta("15min"), np.array([], dtype="datetime64[ns]"), 30).any()


def test_session_mask_follows_daylight_saving():
    closes = pd.DatetimeIndex(["2024-01-10 07:30", "2024-01-10 08:00", "2024-07-10 07:00", "2024-07-10 06:45",
                               "2024-01-10 21:30", "2024-01-10 22:30", "2024-01-13 12:00"], tz="UTC")
    ok = session_mask(closes, CFG["sessions"])
    # winter: London opens 08:00 UTC; summer: 07:00 UTC; NY closes 22:00 UTC in winter; Saturday is out
    assert list(ok) == [False, True, True, False, True, False, False]


def test_volume_filter_needs_spike_negative_slope_and_minimum_bars():
    base = {"pattern": "falling_wedge", "side": 1, "chop_mean": 60.0, "chop_falling": True, "cvd_proxy_delta": 5.0,
            "htf_trend": 1, "in_session": True, "news_block": False, "vp_block": False}
    rows = [dict(base, vol_ratio=2.0, vol_slope=-1.0, pat_bars=30),   # passes
            dict(base, vol_ratio=1.4, vol_slope=-1.0, pat_bars=30),   # no spike
            dict(base, vol_ratio=2.0, vol_slope=+1.0, pat_bars=30),   # volume rising in the pattern
            dict(base, vol_ratio=2.0, vol_slope=-1.0, pat_bars=10)]   # pattern too short to judge a decline
    m = filter_masks(pd.DataFrame(rows), CFG)
    assert list(m["volume"]) == [True, False, False, False]
    assert m["cvd_proxy"].all() and m["htf"].all() and m["news"].all() and m["vp"].all()
    assert list(m["vol_spike"]) == [True, False, True, True] and list(m["vol_decline"]) == [True, True, False, False]
    assert "cvd_proxy" not in COMBOS["core"] and "cvd_proxy" in COMBOS["core+cvd_proxy"]
    assert "session" not in COMBOS["core"] and "news" not in COMBOS["core"]  # toggles, OFF this round


def test_metrics_breakeven_and_bootstrap():
    assert max_drawdown(np.array([1, -1, -1, 2.0]), 0.01) == pytest.approx(1 - 0.99 * 0.99)
    t = pd.DataFrame({"net_r": [1.0, -1.0, 2.0, -0.5], "gross_r": [1.2, -0.9, 2.2, -0.4],
                      "exit_time": pd.date_range("2024-01-01", periods=4, freq="D", tz="UTC")})
    s = summarize(t, 0.01)
    assert s["trades"] == 4 and s["win_rate"] == 0.5 and s["profit_factor"] == pytest.approx(2.0)
    assert s["expectancy"] == pytest.approx(0.375) and s["avg_r_gross"] == pytest.approx(0.525)
    # avg win 1.5, avg loss 0.75 -> break-even win rate 0.75 / 2.25
    assert s["breakeven_wr"] == pytest.approx(1 / 3) == breakeven_win_rate(t["net_r"].to_numpy())
    assert s["ci_lo"] < s["expectancy"] < s["ci_hi"]
    rng = np.random.default_rng(0)
    r = rng.normal(0.2, 1.0, 400)
    lo, hi = bootstrap_ci(r)
    assert lo < r.mean() < hi and hi - lo == pytest.approx(4 * 1.0 / 20, rel=0.25)  # about +-2 standard errors
    assert bootstrap_ci(r) == bootstrap_ci(r)  # seeded: reproducible
    dlo, dhi = bootstrap_diff_ci(r + 1.0, r)
    assert dlo > 0 and dlo < 1.0 < dhi
    assert np.isnan(bootstrap_ci(np.array([1.0]))[0])


def test_walk_forward_trades_only_out_of_sample_and_only_after_a_good_in_sample():
    start, end = pd.Timestamp("2015-01-01", tz="UTC"), pd.Timestamp("2019-01-01", tz="UTC")
    fs = folds(start, end, 24, 6)
    assert [f[1] for f in fs] == list(pd.date_range("2017-01-01", periods=4, freq="6MS", tz="UTC"))
    times = pd.date_range(start, end, periods=400, tz="UTC")[:-1]
    good = pd.DataFrame({"time": times, "net_r": 0.3, "gross_r": 0.4})
    bad = pd.DataFrame({"time": times, "net_r": -0.3, "gross_r": -0.2})
    wf = {"in_sample_months": 24, "out_sample_months": 6, "min_is_trades": 30}
    res = walk_forward({"a": bad, "b": good}, start, end, wf)
    assert set(res["chosen"]) == {"b"} and res["oos"]["time"].min() >= fs[0][1]
    assert res["is_expectancy"] == pytest.approx(0.3)
    flat = walk_forward({"a": bad}, start, end, wf)
    assert len(flat["oos"]) == 0 and flat["folds_traded"] == 0


def test_holdout_is_the_final_part_and_csv_roundtrip(tmp_path):
    df = random_walk(n=2000)
    dev, hold = split_holdout(df, 0.2)
    assert dev.index[-1] < hold.index[0] and len(dev) + len(hold) == len(df)
    assert len(hold) == pytest.approx(0.2 * len(df), abs=2)
    out = df.reset_index().rename(columns={"time": "Timestamp"})
    out["Timestamp"] = out["Timestamp"].dt.tz_localize(None)  # naive stamps are read in the configured zone
    out.to_csv(tmp_path / "x.csv", index=False)
    back = load_csv(tmp_path / "x.csv", "UTC")
    pd.testing.assert_index_equal(back.index, df.index, check_names=False, exact=False)
    h = resample(back, "1h")
    assert h["high"].iloc[0] == df["high"].iloc[:4].max() and h["volume"].iloc[0] == df["volume"].iloc[:4].sum()
