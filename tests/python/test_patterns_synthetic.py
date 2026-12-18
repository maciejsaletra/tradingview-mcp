import numpy as np
import pytest

from research_testutils import CFG
from synth import bars_from_closes, zigzag
from xau import indicators as ind
from xau.backtest import build_candidates
from xau.patterns import detect_breakouts

# turning points (bar, close) of textbook shapes that break out upward on bar 48
SHAPES = {
    "ascending_triangle": [(0, 100), (10, 110), (20, 102), (30, 110), (40, 105), (47, 109.5), (48, 112.5), (70, 130)],
    "falling_wedge": [(0, 110), (10, 120), (20, 106), (30, 112), (40, 104), (47, 104.5), (48, 107.5), (70, 125)],
    "symmetrical_triangle": [(0, 110), (10, 120), (20, 104), (30, 115), (40, 108), (47, 111), (48, 114.5), (70, 130)],
}
MIRROR = {"ascending_triangle": "descending_triangle", "falling_wedge": "rising_wedge", "symmetrical_triangle": "symmetrical_triangle"}


def run(closes, mode="triangle"):
    df = bars_from_closes(closes)
    atr = ind.atr(df, 14).to_numpy()
    o, h, l, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
    return df, detect_breakouts(o, h, l, c, atr, CFG, mode)


@pytest.mark.parametrize("kind", list(SHAPES))
def test_upward_breakout_detected(kind):
    _, recs = run(zigzag(SHAPES[kind]))
    assert [(r["pattern"], r["side"], r["bar"]) for r in recs] == [(kind, 1, 48)]
    r = recs[0]
    # known only once its newest pivot is confirmed (pivot bar + right), and before the breakout
    assert r["formed"] == r["last_pivot"] + CFG["pivots"]["right"] < r["bar"]
    assert r["entry"] > r["line"] > r["opp_line"]


@pytest.mark.parametrize("kind", list(SHAPES))
def test_mirrored_shape_breaks_down(kind):
    _, recs = run(220.0 - zigzag(SHAPES[kind]))
    assert [(r["pattern"], r["side"], r["bar"]) for r in recs] == [(MIRROR[kind], -1, 48)]


def test_no_pattern_without_breakout_close():
    pts = SHAPES["ascending_triangle"][:5] + [(70, 108)]  # drifts under the flat top, never closes above
    _, recs = run(zigzag(pts))
    assert recs == []


def test_weak_body_candle_is_not_an_entry_and_consumes_the_pattern():
    closes = zigzag(SHAPES["ascending_triangle"])
    df = bars_from_closes(closes)
    df.iloc[48, df.columns.get_loc("high")] += 10.0  # huge upper wick: body < 50% of range
    atr = ind.atr(df, 14).to_numpy()
    o, h, l, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
    assert detect_breakouts(o, h, l, c, atr, CFG, "triangle") == []


def test_bull_flag_and_mirror():
    pts = [(0, 100), (20, 100), (30, 120), (34, 116), (38, 118.5), (42, 114.5), (46, 117), (49, 116), (50, 119.5), (70, 140)]
    _, recs = run(zigzag(pts), mode="flag")
    assert [(r["pattern"], r["side"], r["bar"]) for r in recs] == [("bull_flag", 1, 50)]
    assert recs[0]["move"] == pytest.approx(20.4, abs=0.5)  # measured move = pole height
    _, recs = run(220.0 - zigzag(pts), mode="flag")
    assert [(r["pattern"], r["side"], r["bar"]) for r in recs] == [("bear_flag", -1, 50)]


def test_full_candidate_has_trade_levels_and_score():
    df = bars_from_closes(zigzag(SHAPES["falling_wedge"]))
    c = build_candidates(df, "1h", CFG, np.array([], dtype="datetime64[ns]"))
    row = c[c["pattern"] == "falling_wedge"].iloc[0]
    assert row["sl"] < row["entry"] < row["tp1"] <= row["tp2"]
    assert row["entry"] - row["sl"] <= CFG["exits"]["sl_atr_mult"] * row["atr"] + 1e-9
    assert 0 <= row["score"] <= 100
    assert row["outcome"] == "tp2" and row["gross_r"] > 1.0 > 0 and row["net_r"] < row["gross_r"]
