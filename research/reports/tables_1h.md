# XAU breakout refinement - 1h
Data: 2023-01-02 23:00:00+00:00 to 2026-12-18 20:00:00+00:00, 23463 bars of 1h. All metrics are net of base costs unless a column says gross; expectancy_stress uses 3 ticks slippage; ci_lo/ci_hi is the 95% bootstrap interval of net expectancy (R). One position at a time within each row's group. Research output, not evidence of future profitability.

## 1. Pattern detection: detected vs broke out

valid_breakout = close beyond the line + buffer with body >= 50% in the tradable direction. replaced = a new pivot redrew the pattern before any breakout.

| variant | pattern | detected | valid_breakout | breakout_rate | weak_body | wrong_side | replaced | expired_or_apex |
|---|---|---|---|---|---|---|---|---|
| D0_base (pivots 5/5, >=4 touches) | ascending_triangle | 72 | 39 | 54.2% | 11 | 0 | 21 | 1 |
| D0_base (pivots 5/5, >=4 touches) | bear_flag | 24 | 6 | 25.0% | 3 | 4 | 11 | 0 |
| D0_base (pivots 5/5, >=4 touches) | bear_pennant | 21 | 6 | 28.6% | 2 | 7 | 6 | 0 |
| D0_base (pivots 5/5, >=4 touches) | bull_flag | 26 | 8 | 30.8% | 3 | 6 | 9 | 0 |
| D0_base (pivots 5/5, >=4 touches) | bull_pennant | 32 | 4 | 12.5% | 2 | 18 | 8 | 0 |
| D0_base (pivots 5/5, >=4 touches) | descending_triangle | 61 | 29 | 47.5% | 10 | 0 | 22 | 0 |
| D0_base (pivots 5/5, >=4 touches) | falling_wedge | 80 | 36 | 45.0% | 19 | 0 | 25 | 0 |
| D0_base (pivots 5/5, >=4 touches) | rising_wedge | 121 | 45 | 37.2% | 34 | 0 | 42 | 0 |
| D0_base (pivots 5/5, >=4 touches) | symmetrical_triangle | 150 | 70 | 46.7% | 39 | 0 | 39 | 2 |
| D0_base (pivots 5/5, >=4 touches) | TOTAL | 587 | 243 | 41.4% | 123 | 35 | 183 | 3 |
| D1_fast (pivots 3/3) | ascending_triangle | 111 | 47 | 42.3% | 13 | 0 | 48 | 3 |
| D1_fast (pivots 3/3) | bear_flag | 24 | 6 | 25.0% | 3 | 4 | 11 | 0 |
| D1_fast (pivots 3/3) | bear_pennant | 21 | 6 | 28.6% | 2 | 7 | 6 | 0 |
| D1_fast (pivots 3/3) | bull_flag | 26 | 8 | 30.8% | 3 | 6 | 9 | 0 |
| D1_fast (pivots 3/3) | bull_pennant | 32 | 4 | 12.5% | 2 | 18 | 8 | 0 |
| D1_fast (pivots 3/3) | descending_triangle | 126 | 50 | 39.7% | 21 | 0 | 52 | 3 |
| D1_fast (pivots 3/3) | falling_wedge | 136 | 51 | 37.5% | 36 | 0 | 49 | 0 |
| D1_fast (pivots 3/3) | rising_wedge | 177 | 67 | 37.9% | 46 | 0 | 63 | 1 |
| D1_fast (pivots 3/3) | symmetrical_triangle | 224 | 77 | 34.4% | 58 | 0 | 70 | 19 |
| D1_fast (pivots 3/3) | TOTAL | 877 | 316 | 36.0% | 184 | 35 | 316 | 26 |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | ascending_triangle | 23 | 13 | 56.5% | 3 | 0 | 5 | 2 |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | bear_flag | 10 | 3 | 30.0% | 0 | 0 | 7 | 0 |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | bear_pennant | 9 | 4 | 44.4% | 1 | 2 | 2 | 0 |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | bull_flag | 5 | 2 | 40.0% | 1 | 0 | 2 | 0 |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | bull_pennant | 10 | 0 | 0.0% | 0 | 5 | 4 | 1 |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | descending_triangle | 24 | 9 | 37.5% | 6 | 0 | 8 | 1 |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | falling_wedge | 36 | 14 | 38.9% | 6 | 0 | 15 | 1 |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | rising_wedge | 41 | 18 | 43.9% | 10 | 0 | 13 | 0 |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | symmetrical_triangle | 54 | 18 | 33.3% | 12 | 0 | 17 | 7 |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | TOTAL | 212 | 81 | 38.2% | 39 | 7 | 73 | 12 |
| D3_fast_strict (3/3 + strict gates) | ascending_triangle | 53 | 16 | 30.2% | 5 | 0 | 27 | 5 |
| D3_fast_strict (3/3 + strict gates) | bear_flag | 10 | 3 | 30.0% | 0 | 0 | 7 | 0 |
| D3_fast_strict (3/3 + strict gates) | bear_pennant | 9 | 4 | 44.4% | 1 | 2 | 2 | 0 |
| D3_fast_strict (3/3 + strict gates) | bull_flag | 5 | 2 | 40.0% | 1 | 0 | 2 | 0 |
| D3_fast_strict (3/3 + strict gates) | bull_pennant | 10 | 0 | 0.0% | 0 | 5 | 4 | 1 |
| D3_fast_strict (3/3 + strict gates) | descending_triangle | 68 | 20 | 29.4% | 9 | 0 | 33 | 6 |
| D3_fast_strict (3/3 + strict gates) | falling_wedge | 64 | 24 | 37.5% | 9 | 0 | 28 | 3 |
| D3_fast_strict (3/3 + strict gates) | rising_wedge | 72 | 27 | 37.5% | 11 | 0 | 34 | 0 |
| D3_fast_strict (3/3 + strict gates) | symmetrical_triangle | 98 | 27 | 27.6% | 19 | 0 | 33 | 19 |
| D3_fast_strict (3/3 + strict gates) | TOTAL | 389 | 123 | 31.6% | 55 | 7 | 170 | 34 |

## 1b. Detection variants: performance (baseline entry, exit, no filters)

| variant | group | trades | win_rate | breakeven_wr | avg_r_gross | expectancy | ci_lo | ci_hi | expectancy_stress | profit_factor | max_dd |
|---|---|---|---|---|---|---|---|---|---|---|---|
| D0_base (pivots 5/5, >=4 touches) | all | 152 | 46.7% | 49.6% | -0.00 | -0.05 | -0.21 | 0.12 | -0.08 | 0.90 | 12.5% |
| D0_base (pivots 5/5, >=4 touches) | pooled_long | 88 | 51.1% | 49.8% | 0.08 | 0.04 | -0.19 | 0.26 | 0.00 | 1.08 | 5.0% |
| D0_base (pivots 5/5, >=4 touches) | pooled_short | 64 | 40.6% | 50.7% | -0.11 | -0.16 | -0.38 | 0.06 | -0.20 | 0.66 | 13.0% |
| D1_fast (pivots 3/3) | all | 191 | 53.4% | 48.8% | 0.13 | 0.09 | -0.06 | 0.24 | 0.06 | 1.23 | 16.2% |
| D1_fast (pivots 3/3) | pooled_long | 96 | 56.2% | 50.7% | 0.14 | 0.10 | -0.09 | 0.30 | 0.07 | 1.28 | 12.3% |
| D1_fast (pivots 3/3) | pooled_short | 98 | 51.0% | 47.6% | 0.11 | 0.07 | -0.13 | 0.28 | 0.04 | 1.17 | 7.2% |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | all | 52 | 51.9% | 49.5% | 0.09 | 0.05 | -0.24 | 0.33 | 0.01 | 1.10 | 6.0% |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | pooled_long | 29 | 55.2% | 51.4% | 0.12 | 0.08 | -0.33 | 0.49 | 0.04 | 1.16 | 5.0% |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | pooled_short | 23 | 47.8% | 47.4% | 0.05 | 0.01 | -0.38 | 0.42 | -0.03 | 1.02 | 4.9% |
| D3_fast_strict (3/3 + strict gates) | all | 76 | 63.2% | 47.8% | 0.33 | 0.29 | 0.07 | 0.51 | 0.26 | 1.94 | 5.0% |
| D3_fast_strict (3/3 + strict gates) | pooled_long | 36 | 63.9% | 51.3% | 0.28 | 0.24 | -0.06 | 0.54 | 0.21 | 1.82 | 2.7% |
| D3_fast_strict (3/3 + strict gates) | pooled_short | 41 | 63.4% | 45.6% | 0.38 | 0.34 | 0.03 | 0.66 | 0.31 | 2.07 | 4.2% |

## 2. Baseline by pattern, direction and role

Baseline = D0 detection, buffer 0.15 ATR, body >= 50%, immediate entry, exit X1, no filters. role: continuation = breakout in the direction of the move that led into the pattern (>= 1 ATR over 30 bars; flags/pennants always).

| group | trades | win_rate | breakeven_wr | avg_r_gross | expectancy | ci_lo | ci_hi | expectancy_stress | profit_factor | max_dd |
|---|---|---|---|---|---|---|---|---|---|---|
| all | 152 | 46.7% | 49.6% | -0.00 | -0.05 | -0.21 | 0.12 | -0.08 | 0.90 | 12.5% |
| pooled_long | 88 | 51.1% | 49.8% | 0.08 | 0.04 | -0.19 | 0.26 | 0.00 | 1.08 | 5.0% |
| pooled_short | 64 | 40.6% | 50.7% | -0.11 | -0.16 | -0.38 | 0.06 | -0.20 | 0.66 | 13.0% |
| role:continuation | 69 | 44.9% | 49.1% | -0.03 | -0.08 | -0.33 | 0.17 | -0.12 | 0.84 | 12.1% |
| role:reversal | 58 | 44.8% | 51.1% | -0.06 | -0.11 | -0.35 | 0.15 | -0.15 | 0.78 | 9.5% |
| role:neutral | 27 | 51.9% | 49.7% | 0.12 | 0.08 | -0.33 | 0.50 | 0.05 | 1.18 | 6.0% |
| ascending_triangle_long | 17 | 41.2% | 50.0% | -0.07 | -0.12 | -0.60 | 0.38 | -0.16 | 0.78 | 4.5% |
| bear_flag_short | 6 | 33.3% | 62.8% | -0.35 | -0.40 | -0.93 | 0.24 | -0.44 | 0.30 | 3.4% |
| bear_pennant_short | 5 | 40.0% | 50.4% | -0.09 | -0.15 | -0.85 | 0.56 | -0.19 | 0.66 | 1.1% |
| bull_flag_long | 8 | 75.0% | 39.4% | 0.76 | 0.72 | -0.03 | 1.42 | 0.69 | 4.61 | 1.2% |
| bull_pennant_long | 4 | 50.0% | 65.6% | -0.21 | -0.25 | -1.04 | 0.54 | -0.28 | 0.52 | 1.1% |
| descending_triangle_short | 11 | 27.3% | 44.4% | -0.22 | -0.28 | -0.75 | 0.29 | -0.32 | 0.47 | 3.1% |
| falling_wedge_long | 21 | 42.9% | 53.5% | -0.15 | -0.19 | -0.59 | 0.22 | -0.22 | 0.65 | 8.1% |
| rising_wedge_short | 21 | 52.4% | 50.6% | 0.07 | 0.03 | -0.38 | 0.45 | -0.00 | 1.08 | 5.1% |
| symmetrical_triangle_long | 40 | 55.0% | 50.1% | 0.15 | 0.10 | -0.25 | 0.45 | 0.06 | 1.22 | 5.3% |
| symmetrical_triangle_short | 22 | 36.4% | 53.0% | -0.22 | -0.28 | -0.64 | 0.11 | -0.32 | 0.51 | 8.2% |

## 3. Filter ablation (one at a time, then combined)

removed = share of baseline breakouts the filter rejects. d_* = change vs baseline. kept_minus_removed = mean net R of kept breakouts minus removed ones, with bootstrap CI diff_lo..diff_hi; verdict says helps/hurts only if that interval excludes 0.

| group | filter | removed | trades | win_rate | breakeven_wr | avg_r_gross | expectancy | ci_lo | ci_hi | expectancy_stress | profit_factor | max_dd | d_win_rate | d_expectancy | kept_minus_removed | diff_lo | diff_hi | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| all | (none: baseline) | 0.0% | 152 | 46.7% | 49.6% | -0.00 | -0.05 | -0.21 | 0.12 | -0.08 | 0.90 | 12.5% | 0.0% | 0.00 | - | - | - | - |
| all | vol_spike (vol > 1.5x SMA20) | 65.8% | 52 | 46.2% | 50.9% | -0.02 | -0.07 | -0.33 | 0.20 | -0.10 | 0.86 | 9.4% | -0.6% | -0.02 | -0.04 | -0.37 | 0.29 | no clear effect |
| all | vol_decline (slope<0, min bars) | 19.4% | 123 | 45.5% | 49.1% | -0.01 | -0.06 | -0.24 | 0.13 | -0.10 | 0.88 | 10.4% | -1.2% | -0.01 | -0.03 | -0.42 | 0.35 | no clear effect |
| all | volume (spike + decline) | 73.5% | 41 | 41.5% | 50.8% | -0.10 | -0.15 | -0.46 | 0.16 | -0.19 | 0.71 | 9.7% | -5.2% | -0.10 | -0.13 | -0.49 | 0.24 | no clear effect |
| all | chop_high (CI mean > 55 in pattern) | 89.7% | 16 | 31.2% | 38.2% | -0.06 | -0.10 | -0.63 | 0.47 | -0.14 | 0.81 | 5.4% | -15.5% | -0.06 | -0.05 | -0.60 | 0.56 | too few trades |
| all | chop_falling (CI falling at breakout) | 41.9% | 87 | 49.4% | 47.6% | 0.10 | 0.05 | -0.18 | 0.27 | 0.01 | 1.10 | 6.0% | 2.7% | 0.09 | 0.20 | -0.12 | 0.52 | no clear effect |
| all | chop (high + falling) | 91.6% | 13 | 38.5% | 39.3% | 0.10 | 0.05 | -0.58 | 0.70 | 0.01 | 1.10 | 4.2% | -8.2% | 0.10 | 0.12 | -0.52 | 0.80 | too few trades |
| all | cvd_proxy aligned | 25.2% | 113 | 49.6% | 50.1% | 0.04 | -0.00 | -0.18 | 0.18 | -0.04 | 1.00 | 7.0% | 2.8% | 0.05 | 0.16 | -0.23 | 0.53 | no clear effect |
| all | htf trend (EMA200, closed HTF bars) | 49.0% | 76 | 46.1% | 47.4% | 0.03 | -0.01 | -0.26 | 0.23 | -0.05 | 0.97 | 10.8% | -0.7% | 0.03 | 0.04 | -0.27 | 0.37 | no clear effect |
| all | body >= 0.7 of range | 41.3% | 89 | 51.7% | 49.0% | 0.10 | 0.06 | -0.15 | 0.27 | 0.03 | 1.14 | 6.0% | 5.0% | 0.11 | 0.26 | -0.07 | 0.58 | no clear effect |
| all | COMBINED volume + chop + htf | 95.5% | 7 | 28.6% | 40.3% | -0.08 | -0.12 | -0.76 | 0.64 | -0.14 | 0.74 | 2.1% | -18.1% | -0.07 | -0.06 | -0.76 | 0.70 | too few trades |
| all | COMBINED volume + chop + htf + cvd_proxy | 96.1% | 6 | 33.3% | 37.3% | 0.07 | 0.04 | -0.69 | 0.85 | 0.02 | 1.12 | 1.1% | -13.4% | 0.09 | 0.10 | -0.64 | 0.97 | too few trades |
| all | COMBINED vol_spike + htf | 83.2% | 25 | 40.0% | 51.4% | -0.12 | -0.17 | -0.55 | 0.23 | -0.21 | 0.67 | 6.1% | -6.7% | -0.12 | -0.17 | -0.60 | 0.26 | no clear effect |
| all | COMBINED vol_spike + chop_falling + htf | 88.4% | 17 | 29.4% | 43.1% | -0.20 | -0.25 | -0.76 | 0.28 | -0.29 | 0.60 | 5.3% | -17.3% | -0.20 | -0.27 | -0.77 | 0.28 | too few trades |
| all | body rule OFF (weak-body breakouts allowed) | -57.4% | 237 | 47.3% | 49.5% | 0.01 | -0.04 | -0.17 | 0.09 | -0.07 | 0.92 | 19.6% | 0.5% | 0.01 | -0.07 | -0.33 | 0.19 | no clear effect |
| pooled_long | (none: baseline) | 0.0% | 88 | 51.1% | 49.8% | 0.08 | 0.04 | -0.19 | 0.26 | 0.00 | 1.08 | 5.0% | 0.0% | 0.00 | - | - | - | - |
| pooled_long | vol_spike (vol > 1.5x SMA20) | 64.4% | 31 | 54.8% | 50.8% | 0.15 | 0.11 | -0.25 | 0.48 | 0.08 | 1.26 | 3.3% | 3.7% | 0.07 | 0.07 | -0.38 | 0.52 | no clear effect |
| pooled_long | vol_decline (slope<0, min bars) | 21.1% | 70 | 51.4% | 48.8% | 0.11 | 0.07 | -0.19 | 0.34 | 0.03 | 1.14 | 4.7% | 0.3% | 0.03 | 0.21 | -0.28 | 0.69 | too few trades |
| pooled_long | volume (spike + decline) | 73.3% | 24 | 54.2% | 50.6% | 0.16 | 0.12 | -0.32 | 0.55 | 0.08 | 1.27 | 3.3% | 3.0% | 0.08 | 0.12 | -0.40 | 0.62 | no clear effect |
| pooled_long | chop_high (CI mean > 55 in pattern) | 88.9% | 10 | 40.0% | 42.9% | 0.08 | 0.03 | -0.68 | 0.82 | -0.00 | 1.07 | 2.1% | -11.1% | -0.00 | 0.01 | -0.75 | 0.81 | too few trades |
| pooled_long | chop_falling (CI falling at breakout) | 38.9% | 53 | 54.7% | 47.7% | 0.21 | 0.16 | -0.15 | 0.48 | 0.13 | 1.38 | 4.4% | 3.6% | 0.13 | 0.30 | -0.15 | 0.75 | no clear effect |
| pooled_long | chop (high + falling) | 90.0% | 9 | 44.4% | 43.1% | 0.20 | 0.15 | -0.61 | 0.96 | 0.11 | 1.32 | 2.1% | -6.7% | 0.11 | 0.14 | -0.66 | 0.96 | too few trades |
| pooled_long | cvd_proxy aligned | 16.7% | 73 | 53.4% | 51.1% | 0.10 | 0.06 | -0.18 | 0.30 | 0.02 | 1.13 | 6.4% | 2.3% | 0.02 | 0.11 | -0.58 | 0.78 | too few trades |
| pooled_long | htf trend (EMA200, closed HTF bars) | 37.8% | 54 | 50.0% | 47.2% | 0.12 | 0.08 | -0.22 | 0.40 | 0.04 | 1.16 | 3.8% | -1.1% | 0.04 | 0.09 | -0.34 | 0.54 | no clear effect |
| pooled_long | body >= 0.7 of range | 38.9% | 53 | 62.3% | 51.0% | 0.28 | 0.24 | -0.03 | 0.52 | 0.21 | 1.67 | 3.0% | 11.1% | 0.20 | 0.49 | 0.02 | 0.94 | helps |
| pooled_long | COMBINED volume + chop + htf | 94.4% | 5 | 40.0% | 47.0% | 0.08 | 0.05 | -0.83 | 1.01 | 0.03 | 1.13 | 1.1% | -11.1% | 0.01 | 0.02 | -0.89 | 1.03 | too few trades |
| pooled_long | COMBINED volume + chop + htf + cvd_proxy | 94.4% | 5 | 40.0% | 47.0% | 0.08 | 0.05 | -0.83 | 1.01 | 0.03 | 1.13 | 1.1% | -11.1% | 0.01 | 0.02 | -0.89 | 1.03 | too few trades |
| pooled_long | COMBINED vol_spike + htf | 80.0% | 17 | 47.1% | 50.8% | 0.03 | -0.02 | -0.54 | 0.53 | -0.05 | 0.97 | 4.2% | -4.1% | -0.05 | -0.13 | -0.69 | 0.45 | too few trades |
| pooled_long | COMBINED vol_spike + chop_falling + htf | 85.6% | 12 | 41.7% | 45.3% | 0.05 | 0.00 | -0.64 | 0.70 | -0.03 | 1.01 | 3.2% | -9.5% | -0.03 | -0.13 | -0.80 | 0.56 | too few trades |
| pooled_long | body rule OFF (weak-body breakouts allowed) | -44.4% | 127 | 49.6% | 49.0% | 0.06 | 0.02 | -0.16 | 0.21 | -0.01 | 1.04 | 12.1% | -1.5% | -0.02 | 0.02 | -0.38 | 0.42 | no clear effect |
| pooled_short | (none: baseline) | 0.0% | 64 | 40.6% | 50.7% | -0.11 | -0.16 | -0.38 | 0.06 | -0.20 | 0.66 | 13.0% | 0.0% | 0.00 | - | - | - | - |
| pooled_short | vol_spike (vol > 1.5x SMA20) | 67.7% | 21 | 33.3% | 56.6% | -0.28 | -0.33 | -0.65 | -0.01 | -0.37 | 0.38 | 7.2% | -7.3% | -0.16 | -0.22 | -0.65 | 0.21 | no clear effect |
| pooled_short | vol_decline (slope<0, min bars) | 16.9% | 53 | 37.7% | 51.6% | -0.17 | -0.23 | -0.47 | 0.03 | -0.27 | 0.57 | 12.4% | -2.9% | -0.06 | -0.38 | -0.95 | 0.21 | too few trades |
| pooled_short | volume (spike + decline) | 73.8% | 17 | 23.5% | 61.7% | -0.48 | -0.53 | -0.84 | -0.18 | -0.57 | 0.19 | 8.7% | -17.1% | -0.37 | -0.48 | -0.89 | -0.06 | too few trades |
| pooled_short | chop_high (CI mean > 55 in pattern) | 90.8% | 6 | 16.7% | 32.7% | -0.28 | -0.34 | -0.92 | 0.45 | -0.37 | 0.41 | 3.4% | -24.0% | -0.17 | -0.17 | -0.84 | 0.65 | too few trades |
| pooled_short | chop_falling (CI falling at breakout) | 46.2% | 34 | 41.2% | 50.3% | -0.08 | -0.14 | -0.43 | 0.17 | -0.19 | 0.69 | 5.8% | 0.6% | 0.02 | 0.02 | -0.43 | 0.46 | no clear effect |
| pooled_short | chop (high + falling) | 93.8% | 4 | 25.0% | 33.5% | -0.13 | -0.18 | -1.06 | 0.80 | -0.22 | 0.66 | 2.1% | -15.6% | -0.02 | -0.00 | -0.93 | 1.10 | too few trades |
| pooled_short | cvd_proxy aligned | 36.9% | 40 | 42.5% | 49.4% | -0.06 | -0.11 | -0.38 | 0.17 | -0.15 | 0.76 | 6.5% | 1.9% | 0.05 | 0.12 | -0.35 | 0.56 | no clear effect |
| pooled_short | htf trend (EMA200, closed HTF bars) | 64.6% | 22 | 36.4% | 51.6% | -0.18 | -0.24 | -0.59 | 0.13 | -0.29 | 0.54 | 7.5% | -4.3% | -0.08 | -0.16 | -0.60 | 0.30 | no clear effect |
| pooled_short | body >= 0.7 of range | 44.6% | 36 | 36.1% | 48.3% | -0.16 | -0.21 | -0.50 | 0.10 | -0.25 | 0.61 | 9.2% | -4.5% | -0.04 | -0.07 | -0.50 | 0.38 | no clear effect |
| pooled_short | COMBINED volume + chop + htf | 96.9% | 2 | 0.0% | 100.0% | -0.50 | -0.54 | -1.07 | -0.01 | -0.57 | 0.00 | 1.1% | -40.6% | -0.38 | -0.37 | -1.05 | 0.31 | too few trades |
| pooled_short | COMBINED volume + chop + htf + cvd_proxy | 98.5% | 1 | 0.0% | 100.0% | 0.01 | -0.01 | - | - | -0.03 | 0.00 | 0.0% | -40.6% | 0.15 | 0.17 | - | - | too few trades |
| pooled_short | COMBINED vol_spike + htf | 87.7% | 8 | 25.0% | 72.8% | -0.43 | -0.49 | -0.90 | -0.07 | -0.54 | 0.12 | 4.4% | -15.6% | -0.33 | -0.36 | -0.83 | 0.12 | too few trades |
| pooled_short | COMBINED vol_spike + chop_falling + htf | 92.3% | 5 | 0.0% | 100.0% | -0.80 | -0.86 | -1.09 | -0.43 | -0.90 | 0.00 | 4.2% | -40.6% | -0.69 | -0.73 | -1.11 | -0.27 | too few trades |
| pooled_short | body rule OFF (weak-body breakouts allowed) | -75.4% | 111 | 45.0% | 50.9% | -0.05 | -0.10 | -0.28 | 0.08 | -0.14 | 0.79 | 18.4% | 4.4% | 0.06 | -0.20 | -0.56 | 0.16 | no clear effect |

## 3b. Breakout buffer

| variant | group | trades | win_rate | breakeven_wr | avg_r_gross | expectancy | ci_lo | ci_hi | expectancy_stress | profit_factor | max_dd |
|---|---|---|---|---|---|---|---|---|---|---|---|
| buffer 0.00 ATR | all | 136 | 46.3% | 47.8% | 0.02 | -0.02 | -0.21 | 0.16 | -0.06 | 0.96 | 15.4% |
| buffer 0.00 ATR | pooled_long | 76 | 53.9% | 47.3% | 0.19 | 0.15 | -0.11 | 0.41 | 0.12 | 1.34 | 4.2% |
| buffer 0.00 ATR | pooled_short | 60 | 36.7% | 50.1% | -0.18 | -0.24 | -0.46 | 0.01 | -0.28 | 0.58 | 15.6% |
| buffer 0.15 ATR (base) | all | 152 | 46.7% | 49.6% | -0.00 | -0.05 | -0.21 | 0.12 | -0.08 | 0.90 | 12.5% |
| buffer 0.15 ATR (base) | pooled_long | 88 | 51.1% | 49.8% | 0.08 | 0.04 | -0.19 | 0.26 | 0.00 | 1.08 | 5.0% |
| buffer 0.15 ATR (base) | pooled_short | 64 | 40.6% | 50.7% | -0.11 | -0.16 | -0.38 | 0.06 | -0.20 | 0.66 | 13.0% |
| buffer 0.30 ATR | all | 163 | 52.1% | 49.4% | 0.10 | 0.06 | -0.10 | 0.22 | 0.02 | 1.13 | 10.6% |
| buffer 0.30 ATR | pooled_long | 92 | 55.4% | 47.5% | 0.21 | 0.17 | -0.06 | 0.40 | 0.13 | 1.41 | 6.7% |
| buffer 0.30 ATR | pooled_short | 71 | 47.9% | 53.2% | -0.04 | -0.09 | -0.29 | 0.13 | -0.12 | 0.81 | 13.6% |

## 4. Entry: immediate vs retest

Retest entries that never come are missed trades (compare the trade counts).

| variant | group | trades | win_rate | breakeven_wr | avg_r_gross | expectancy | ci_lo | ci_hi | expectancy_stress | profit_factor | max_dd |
|---|---|---|---|---|---|---|---|---|---|---|---|
| E1_immediate (close of breakout bar) | all | 152 | 46.7% | 49.6% | -0.00 | -0.05 | -0.21 | 0.12 | -0.08 | 0.90 | 12.5% |
| E1_immediate (close of breakout bar) | pooled_long | 88 | 51.1% | 49.8% | 0.08 | 0.04 | -0.19 | 0.26 | 0.00 | 1.08 | 5.0% |
| E1_immediate (close of breakout bar) | pooled_short | 64 | 40.6% | 50.7% | -0.11 | -0.16 | -0.38 | 0.06 | -0.20 | 0.66 | 13.0% |
| E2_retest (touch of broken line within 6 bars, close beyond) | all | 46 | 43.5% | 50.0% | -0.07 | -0.11 | -0.38 | 0.17 | -0.14 | 0.77 | 6.7% |
| E2_retest (touch of broken line within 6 bars, close beyond) | pooled_long | 28 | 39.3% | 49.8% | -0.16 | -0.20 | -0.57 | 0.20 | -0.23 | 0.65 | 6.6% |
| E2_retest (touch of broken line within 6 bars, close beyond) | pooled_short | 19 | 47.4% | 49.2% | 0.02 | -0.03 | -0.38 | 0.34 | -0.06 | 0.93 | 3.1% |

## 5. Exit variants

| variant | group | trades | win_rate | breakeven_wr | avg_r_gross | expectancy | ci_lo | ci_hi | expectancy_stress | profit_factor | max_dd |
|---|---|---|---|---|---|---|---|---|---|---|---|
| X1_base (SL closer of line/1.5ATR, TP1 1.0R 50% -> BE, TP2 move, 12 bars) | all | 152 | 46.7% | 49.6% | -0.00 | -0.05 | -0.21 | 0.12 | -0.08 | 0.90 | 12.5% |
| X1_base (SL closer of line/1.5ATR, TP1 1.0R 50% -> BE, TP2 move, 12 bars) | pooled_long | 88 | 51.1% | 49.8% | 0.08 | 0.04 | -0.19 | 0.26 | 0.00 | 1.08 | 5.0% |
| X1_base (SL closer of line/1.5ATR, TP1 1.0R 50% -> BE, TP2 move, 12 bars) | pooled_short | 64 | 40.6% | 50.7% | -0.11 | -0.16 | -0.38 | 0.06 | -0.20 | 0.66 | 13.0% |
| X2 (TP1 0.8R) | all | 152 | 50.0% | 53.6% | -0.01 | -0.06 | -0.21 | 0.09 | -0.10 | 0.87 | 15.1% |
| X2 (TP1 0.8R) | pooled_long | 88 | 55.7% | 54.3% | 0.07 | 0.03 | -0.19 | 0.24 | -0.01 | 1.06 | 5.1% |
| X2 (TP1 0.8R) | pooled_short | 64 | 42.2% | 53.9% | -0.13 | -0.18 | -0.39 | 0.04 | -0.22 | 0.62 | 13.2% |
| X3 (TP1 0.8R, time stop 8 bars) | all | 152 | 48.0% | 54.1% | -0.05 | -0.10 | -0.24 | 0.04 | -0.13 | 0.79 | 17.2% |
| X3 (TP1 0.8R, time stop 8 bars) | pooled_long | 88 | 53.4% | 54.3% | 0.03 | -0.01 | -0.22 | 0.18 | -0.05 | 0.97 | 4.8% |
| X3 (TP1 0.8R, time stop 8 bars) | pooled_short | 64 | 40.6% | 54.9% | -0.16 | -0.21 | -0.41 | -0.01 | -0.25 | 0.56 | 13.8% |
| X4 (SL opposite side of pattern only, cap 3 ATR) | all | 96 | 47.9% | 51.2% | -0.01 | -0.05 | -0.22 | 0.12 | -0.08 | 0.88 | 7.3% |
| X4 (SL opposite side of pattern only, cap 3 ATR) | pooled_long | 55 | 54.5% | 49.5% | 0.12 | 0.08 | -0.16 | 0.33 | 0.05 | 1.22 | 3.9% |
| X4 (SL opposite side of pattern only, cap 3 ATR) | pooled_short | 41 | 39.0% | 55.1% | -0.19 | -0.23 | -0.47 | 0.02 | -0.26 | 0.52 | 10.8% |
| X5 (SL 1.5 ATR only) | all | 152 | 46.7% | 49.7% | -0.00 | -0.05 | -0.21 | 0.12 | -0.08 | 0.90 | 12.6% |
| X5 (SL 1.5 ATR only) | pooled_long | 88 | 51.1% | 49.9% | 0.08 | 0.04 | -0.19 | 0.26 | 0.00 | 1.08 | 5.0% |
| X5 (SL 1.5 ATR only) | pooled_short | 64 | 40.6% | 50.7% | -0.11 | -0.16 | -0.38 | 0.06 | -0.20 | 0.67 | 13.0% |
| X6 (single target: all out at 1.0R) | all | 152 | 46.7% | 51.3% | -0.03 | -0.08 | -0.22 | 0.07 | -0.11 | 0.84 | 12.1% |
| X6 (single target: all out at 1.0R) | pooled_long | 88 | 51.1% | 53.2% | 0.01 | -0.03 | -0.23 | 0.16 | -0.06 | 0.94 | 6.6% |
| X6 (single target: all out at 1.0R) | pooled_short | 64 | 40.6% | 49.1% | -0.09 | -0.14 | -0.36 | 0.08 | -0.18 | 0.71 | 10.9% |
| X7 (no move to breakeven after TP1) | all | 151 | 41.7% | 43.8% | 0.01 | -0.03 | -0.20 | 0.14 | -0.07 | 0.93 | 11.7% |
| X7 (no move to breakeven after TP1) | pooled_long | 88 | 45.5% | 43.8% | 0.09 | 0.04 | -0.19 | 0.27 | 0.01 | 1.09 | 5.0% |
| X7 (no move to breakeven after TP1) | pooled_short | 64 | 35.9% | 45.2% | -0.11 | -0.16 | -0.38 | 0.08 | -0.20 | 0.68 | 13.1% |

## 6. Ranking of every single-factor variant (all patterns pooled)

Sorted by net expectancy; rank_win is the rank by win rate. Each row changes ONE factor against the baseline. Rows with few trades rank high or low by chance - read the interval, not the rank.

| rank_exp | rank_win | factor | variant | trades | win_rate | breakeven_wr | expectancy | ci_lo | ci_hi | profit_factor |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | detection | D3_fast_strict (3/3 + strict gates) | 76 | 63.2% | 47.8% | 0.29 | 0.07 | 0.51 | 1.94 |
| 2 | 2 | detection | D1_fast (pivots 3/3) | 191 | 53.4% | 48.8% | 0.09 | -0.06 | 0.24 | 1.23 |
| 3 | 5 | filter | body >= 0.7 of range | 89 | 51.7% | 49.0% | 0.06 | -0.15 | 0.27 | 1.14 |
| 4 | 3 | buffer | buffer 0.30 ATR | 163 | 52.1% | 49.4% | 0.06 | -0.10 | 0.22 | 1.13 |
| 5 | 27 | filter | chop (high + falling) | 13 | 38.5% | 39.3% | 0.05 | -0.58 | 0.70 | 1.10 |
| 6 | 4 | detection | D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | 52 | 51.9% | 49.5% | 0.05 | -0.24 | 0.33 | 1.10 |
| 7 | 8 | filter | chop_falling (CI falling at breakout) | 87 | 49.4% | 47.6% | 0.05 | -0.18 | 0.27 | 1.10 |
| 8 | 28 | filter | COMBINED volume + chop + htf + cvd_proxy | 6 | 33.3% | 37.3% | 0.04 | -0.69 | 0.85 | 1.12 |
| 9 | 7 | filter | cvd_proxy aligned | 113 | 49.6% | 50.1% | -0.00 | -0.18 | 0.18 | 1.00 |
| 10 | 21 | filter | htf trend (EMA200, closed HTF bars) | 76 | 46.1% | 47.4% | -0.01 | -0.26 | 0.23 | 0.97 |
| 11 | 19 | buffer | buffer 0.00 ATR | 136 | 46.3% | 47.8% | -0.02 | -0.21 | 0.16 | 0.96 |
| 12 | 24 | exit | X7 (no move to breakeven after TP1) | 151 | 41.7% | 43.8% | -0.03 | -0.20 | 0.14 | 0.93 |
| 13 | 11 | filter | body rule OFF (weak-body breakouts allowed) | 237 | 47.3% | 49.5% | -0.04 | -0.17 | 0.09 | 0.92 |
| 14 | 12 | detection | D0_base (pivots 5/5, >=4 touches) | 152 | 46.7% | 49.6% | -0.05 | -0.21 | 0.12 | 0.90 |
| 15 | 12 | buffer | buffer 0.15 ATR (base) | 152 | 46.7% | 49.6% | -0.05 | -0.21 | 0.12 | 0.90 |
| 16 | 12 | entry | E1_immediate (close of breakout bar) | 152 | 46.7% | 49.6% | -0.05 | -0.21 | 0.12 | 0.90 |
| 17 | 12 | exit | X1_base (SL closer of line/1.5ATR, TP1 1.0R 50% -> BE, TP2 move, 12 bars) | 152 | 46.7% | 49.6% | -0.05 | -0.21 | 0.12 | 0.90 |
| 18 | 12 | filter | (none: baseline) | 152 | 46.7% | 49.6% | -0.05 | -0.21 | 0.12 | 0.90 |
| 19 | 12 | exit | X5 (SL 1.5 ATR only) | 152 | 46.7% | 49.7% | -0.05 | -0.21 | 0.12 | 0.90 |
| 20 | 10 | exit | X4 (SL opposite side of pattern only, cap 3 ATR) | 96 | 47.9% | 51.2% | -0.05 | -0.22 | 0.12 | 0.88 |
| 21 | 22 | filter | vol_decline (slope<0, min bars) | 123 | 45.5% | 49.1% | -0.06 | -0.24 | 0.13 | 0.88 |
| 22 | 6 | exit | X2 (TP1 0.8R) | 152 | 50.0% | 53.6% | -0.06 | -0.21 | 0.09 | 0.87 |
| 23 | 20 | filter | vol_spike (vol > 1.5x SMA20) | 52 | 46.2% | 50.9% | -0.07 | -0.33 | 0.20 | 0.86 |
| 24 | 12 | exit | X6 (single target: all out at 1.0R) | 152 | 46.7% | 51.3% | -0.08 | -0.22 | 0.07 | 0.84 |
| 25 | 9 | exit | X3 (TP1 0.8R, time stop 8 bars) | 152 | 48.0% | 54.1% | -0.10 | -0.24 | 0.04 | 0.79 |
| 26 | 29 | filter | chop_high (CI mean > 55 in pattern) | 16 | 31.2% | 38.2% | -0.10 | -0.63 | 0.47 | 0.81 |
| 27 | 23 | entry | E2_retest (touch of broken line within 6 bars, close beyond) | 46 | 43.5% | 50.0% | -0.11 | -0.38 | 0.17 | 0.77 |
| 28 | 31 | filter | COMBINED volume + chop + htf | 7 | 28.6% | 40.3% | -0.12 | -0.76 | 0.64 | 0.74 |
| 29 | 25 | filter | volume (spike + decline) | 41 | 41.5% | 50.8% | -0.15 | -0.46 | 0.16 | 0.71 |
| 30 | 26 | filter | COMBINED vol_spike + htf | 25 | 40.0% | 51.4% | -0.17 | -0.55 | 0.23 | 0.67 |
| 31 | 30 | filter | COMBINED vol_spike + chop_falling + htf | 17 | 29.4% | 43.1% | -0.25 | -0.76 | 0.28 | 0.60 |
