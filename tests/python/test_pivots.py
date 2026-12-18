import numpy as np

import research_testutils  # noqa: F401
from xau.pivots import find_pivots


def test_pivots_found_at_turning_points():
    high = np.array([1, 2, 3, 4, 5, 9, 5, 4, 3, 2, 1, 2, 3, 4, 5, 6, 7], dtype=float)
    low = high - 1
    is_high, is_low = find_pivots(high, low, 3, 3)
    assert list(np.flatnonzero(is_high)) == [5]
    assert list(np.flatnonzero(is_low)) == [10]


def test_pivot_needs_right_bars_and_ignores_later_data():
    rng = np.random.default_rng(1)
    high = rng.normal(0, 1, 400).cumsum() + 100
    low = high - 1
    left = right = 5
    full_h, full_l = find_pivots(high, low, left, right)
    for cut in (50, 137, 399):
        part_h, part_l = find_pivots(high[:cut], low[:cut], left, right)
        # nothing in the last `right` bars can be a pivot yet
        assert not part_h[cut - right:].any() and not part_l[cut - right:].any()
        # pivots that are confirmed inside the truncated data match the full run
        assert (part_h[:cut - right] == full_h[:cut - right]).all()
        assert (part_l[:cut - right] == full_l[:cut - right]).all()
