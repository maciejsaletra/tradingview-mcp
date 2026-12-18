# XAU breakout refinement - 1h_pre2026-02
Data: 2023-01-02 23:00:00+00:00 to 2026-01-30 21:00:00+00:00, 18215 bars of 1h. All metrics are net of base costs unless a column says gross; expectancy_stress uses 3 ticks slippage; ci_lo/ci_hi is the 95% bootstrap interval of net expectancy (R). One position at a time within each row's group. Research output, not evidence of future profitability.

## 1. Pattern detection: detected vs broke out

valid_breakout = close beyond the line + buffer with body >= 50% in the tradable direction. replaced = a new pivot redrew the pattern before any breakout.

| variant | pattern | detected | valid_breakout | breakout_rate | weak_body | wrong_side | replaced | expired_or_apex |
|---|---|---|---|---|---|---|---|---|
| D0_base (pivots 5/5, >=4 touches) | ascending_triangle | 59 | 33 | 55.9% | 8 | 0 | 17 | 1 |
| D0_base (pivots 5/5, >=4 touches) | bear_flag | 19 | 5 | 26.3% | 3 | 3 | 8 | 0 |
| D0_base (pivots 5/5, >=4 touches) | bear_pennant | 16 | 5 | 31.2% | 2 | 4 | 5 | 0 |
| D0_base (pivots 5/5, >=4 touches) | bull_flag | 20 | 5 | 25.0% | 2 | 6 | 7 | 0 |
| D0_base (pivots 5/5, >=4 touches) | bull_pennant | 29 | 3 | 10.3% | 2 | 17 | 7 | 0 |
| D0_base (pivots 5/5, >=4 touches) | descending_triangle | 45 | 25 | 55.6% | 5 | 0 | 15 | 0 |
| D0_base (pivots 5/5, >=4 touches) | falling_wedge | 46 | 20 | 43.5% | 12 | 0 | 14 | 0 |
| D0_base (pivots 5/5, >=4 touches) | rising_wedge | 92 | 36 | 39.1% | 27 | 0 | 29 | 0 |
| D0_base (pivots 5/5, >=4 touches) | symmetrical_triangle | 121 | 59 | 48.8% | 31 | 0 | 29 | 2 |
| D0_base (pivots 5/5, >=4 touches) | TOTAL | 447 | 191 | 42.7% | 92 | 30 | 131 | 3 |
| D1_fast (pivots 3/3) | ascending_triangle | 87 | 34 | 39.1% | 9 | 0 | 41 | 3 |
| D1_fast (pivots 3/3) | bear_flag | 19 | 5 | 26.3% | 3 | 3 | 8 | 0 |
| D1_fast (pivots 3/3) | bear_pennant | 16 | 5 | 31.2% | 2 | 4 | 5 | 0 |
| D1_fast (pivots 3/3) | bull_flag | 20 | 5 | 25.0% | 2 | 6 | 7 | 0 |
| D1_fast (pivots 3/3) | bull_pennant | 29 | 3 | 10.3% | 2 | 17 | 7 | 0 |
| D1_fast (pivots 3/3) | descending_triangle | 90 | 39 | 43.3% | 14 | 0 | 34 | 3 |
| D1_fast (pivots 3/3) | falling_wedge | 99 | 33 | 33.3% | 30 | 0 | 36 | 0 |
| D1_fast (pivots 3/3) | rising_wedge | 142 | 59 | 41.5% | 37 | 0 | 45 | 1 |
| D1_fast (pivots 3/3) | symmetrical_triangle | 173 | 61 | 35.3% | 47 | 0 | 49 | 16 |
| D1_fast (pivots 3/3) | TOTAL | 675 | 244 | 36.1% | 146 | 30 | 232 | 23 |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | ascending_triangle | 18 | 10 | 55.6% | 2 | 0 | 5 | 1 |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | bear_flag | 8 | 3 | 37.5% | 0 | 0 | 5 | 0 |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | bear_pennant | 6 | 4 | 66.7% | 1 | 0 | 1 | 0 |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | bull_flag | 3 | 1 | 33.3% | 0 | 0 | 2 | 0 |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | bull_pennant | 8 | 0 | 0.0% | 0 | 5 | 2 | 1 |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | descending_triangle | 13 | 6 | 46.2% | 2 | 0 | 4 | 1 |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | falling_wedge | 20 | 7 | 35.0% | 4 | 0 | 9 | 0 |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | rising_wedge | 28 | 13 | 46.4% | 7 | 0 | 8 | 0 |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | symmetrical_triangle | 45 | 16 | 35.6% | 10 | 0 | 12 | 7 |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | TOTAL | 149 | 60 | 40.3% | 26 | 5 | 48 | 10 |
| D3_fast_strict (3/3 + strict gates) | ascending_triangle | 43 | 14 | 32.6% | 4 | 0 | 22 | 3 |
| D3_fast_strict (3/3 + strict gates) | bear_flag | 8 | 3 | 37.5% | 0 | 0 | 5 | 0 |
| D3_fast_strict (3/3 + strict gates) | bear_pennant | 6 | 4 | 66.7% | 1 | 0 | 1 | 0 |
| D3_fast_strict (3/3 + strict gates) | bull_flag | 3 | 1 | 33.3% | 0 | 0 | 2 | 0 |
| D3_fast_strict (3/3 + strict gates) | bull_pennant | 8 | 0 | 0.0% | 0 | 5 | 2 | 1 |
| D3_fast_strict (3/3 + strict gates) | descending_triangle | 42 | 14 | 33.3% | 4 | 0 | 20 | 4 |
| D3_fast_strict (3/3 + strict gates) | falling_wedge | 45 | 17 | 37.8% | 7 | 0 | 20 | 1 |
| D3_fast_strict (3/3 + strict gates) | rising_wedge | 56 | 22 | 39.3% | 11 | 0 | 23 | 0 |
| D3_fast_strict (3/3 + strict gates) | symmetrical_triangle | 74 | 21 | 28.4% | 17 | 0 | 23 | 13 |
| D3_fast_strict (3/3 + strict gates) | TOTAL | 285 | 96 | 33.7% | 44 | 5 | 118 | 22 |

## 1b. Detection variants: performance (baseline entry, exit, no filters)

| variant | group | trades | win_rate | breakeven_wr | avg_r_gross | expectancy | ci_lo | ci_hi | expectancy_stress | profit_factor | max_dd |
|---|---|---|---|---|---|---|---|---|---|---|---|
| D0_base (pivots 5/5, >=4 touches) | all | 119 | 48.7% | 52.8% | -0.01 | -0.07 | -0.25 | 0.11 | -0.11 | 0.86 | 12.1% |
| D0_base (pivots 5/5, >=4 touches) | pooled_long | 65 | 55.4% | 52.4% | 0.13 | 0.07 | -0.18 | 0.34 | 0.03 | 1.17 | 3.8% |
| D0_base (pivots 5/5, >=4 touches) | pooled_short | 54 | 40.7% | 55.2% | -0.18 | -0.23 | -0.47 | 0.00 | -0.28 | 0.56 | 12.6% |
| D1_fast (pivots 3/3) | all | 148 | 52.7% | 49.8% | 0.11 | 0.06 | -0.11 | 0.22 | 0.02 | 1.14 | 16.2% |
| D1_fast (pivots 3/3) | pooled_long | 71 | 53.5% | 50.3% | 0.12 | 0.07 | -0.15 | 0.29 | 0.03 | 1.17 | 12.3% |
| D1_fast (pivots 3/3) | pooled_short | 80 | 52.5% | 50.1% | 0.09 | 0.04 | -0.18 | 0.27 | 0.01 | 1.10 | 7.2% |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | all | 40 | 55.0% | 51.8% | 0.11 | 0.06 | -0.26 | 0.39 | 0.02 | 1.14 | 5.1% |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | pooled_long | 20 | 60.0% | 52.4% | 0.21 | 0.16 | -0.34 | 0.65 | 0.12 | 1.37 | 4.3% |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | pooled_short | 20 | 50.0% | 52.2% | 0.01 | -0.04 | -0.45 | 0.38 | -0.08 | 0.91 | 4.7% |
| D3_fast_strict (3/3 + strict gates) | all | 59 | 57.6% | 50.7% | 0.18 | 0.14 | -0.11 | 0.38 | 0.10 | 1.38 | 5.0% |
| D3_fast_strict (3/3 + strict gates) | pooled_long | 29 | 55.2% | 53.5% | 0.11 | 0.06 | -0.26 | 0.39 | 0.02 | 1.16 | 2.7% |
| D3_fast_strict (3/3 + strict gates) | pooled_short | 31 | 61.3% | 49.3% | 0.27 | 0.22 | -0.14 | 0.57 | 0.18 | 1.63 | 4.2% |

## 2. Baseline by pattern, direction and role

Baseline = D0 detection, buffer 0.15 ATR, body >= 50%, immediate entry, exit X1, no filters. role: continuation = breakout in the direction of the move that led into the pattern (>= 1 ATR over 30 bars; flags/pennants always).

| group | trades | win_rate | breakeven_wr | avg_r_gross | expectancy | ci_lo | ci_hi | expectancy_stress | profit_factor | max_dd |
|---|---|---|---|---|---|---|---|---|---|---|
| all | 119 | 48.7% | 52.8% | -0.01 | -0.07 | -0.25 | 0.11 | -0.11 | 0.86 | 12.1% |
| pooled_long | 65 | 55.4% | 52.4% | 0.13 | 0.07 | -0.18 | 0.34 | 0.03 | 1.17 | 3.8% |
| pooled_short | 54 | 40.7% | 55.2% | -0.18 | -0.23 | -0.47 | 0.00 | -0.28 | 0.56 | 12.6% |
| role:continuation | 55 | 45.5% | 49.7% | -0.02 | -0.08 | -0.34 | 0.20 | -0.12 | 0.84 | 12.1% |
| role:reversal | 46 | 47.8% | 56.5% | -0.09 | -0.15 | -0.40 | 0.12 | -0.19 | 0.70 | 9.5% |
| role:neutral | 20 | 55.0% | 54.6% | 0.11 | 0.06 | -0.37 | 0.52 | 0.02 | 1.14 | 3.6% |
| ascending_triangle_long | 14 | 42.9% | 52.3% | -0.05 | -0.11 | -0.60 | 0.42 | -0.15 | 0.78 | 3.2% |
| bear_flag_short | 5 | 20.0% | 87.0% | -0.60 | -0.66 | -1.07 | -0.18 | -0.71 | 0.04 | 3.4% |
| bear_pennant_short | 4 | 50.0% | 44.1% | 0.14 | 0.07 | -0.66 | 0.70 | 0.03 | 1.27 | 1.1% |
| bull_flag_long | 5 | 60.0% | 38.5% | 0.50 | 0.44 | -0.55 | 1.44 | 0.40 | 2.39 | 1.2% |
| bull_pennant_long | 3 | 66.7% | 66.0% | 0.06 | 0.01 | -1.06 | 0.64 | -0.03 | 1.03 | 1.1% |
| descending_triangle_short | 10 | 30.0% | 46.3% | -0.21 | -0.27 | -0.80 | 0.33 | -0.32 | 0.50 | 2.7% |
| falling_wedge_long | 12 | 50.0% | 55.6% | -0.05 | -0.11 | -0.65 | 0.49 | -0.15 | 0.80 | 5.5% |
| rising_wedge_short | 16 | 50.0% | 58.9% | -0.10 | -0.15 | -0.57 | 0.29 | -0.19 | 0.70 | 5.1% |
| symmetrical_triangle_long | 33 | 60.6% | 53.4% | 0.20 | 0.14 | -0.23 | 0.53 | 0.10 | 1.34 | 5.3% |
| symmetrical_triangle_short | 20 | 40.0% | 55.9% | -0.22 | -0.28 | -0.66 | 0.15 | -0.33 | 0.53 | 7.8% |

## 3. Filter ablation (one at a time, then combined)

removed = share of baseline breakouts the filter rejects. d_* = change vs baseline. kept_minus_removed = mean net R of kept breakouts minus removed ones, with bootstrap CI diff_lo..diff_hi; verdict says helps/hurts only if that interval excludes 0.

| group | filter | removed | trades | win_rate | breakeven_wr | avg_r_gross | expectancy | ci_lo | ci_hi | expectancy_stress | profit_factor | max_dd | d_win_rate | d_expectancy | kept_minus_removed | diff_lo | diff_hi | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| all | (none: baseline) | 0.0% | 119 | 48.7% | 52.8% | -0.01 | -0.07 | -0.25 | 0.11 | -0.11 | 0.86 | 12.1% | 0.0% | 0.00 | - | - | - | - |
| all | vol_spike (vol > 1.5x SMA20) | 68.9% | 37 | 48.6% | 54.1% | -0.02 | -0.07 | -0.38 | 0.26 | -0.12 | 0.85 | 9.4% | -0.1% | -0.01 | -0.03 | -0.41 | 0.35 | no clear effect |
| all | vol_decline (slope<0, min bars) | 18.9% | 97 | 48.5% | 51.9% | 0.00 | -0.06 | -0.26 | 0.14 | -0.10 | 0.89 | 8.6% | -0.3% | 0.01 | 0.09 | -0.28 | 0.49 | no clear effect |
| all | volume (spike + decline) | 75.4% | 30 | 43.3% | 53.7% | -0.11 | -0.17 | -0.51 | 0.23 | -0.22 | 0.70 | 9.7% | -5.4% | -0.10 | -0.12 | -0.52 | 0.33 | no clear effect |
| all | chop_high (CI mean > 55 in pattern) | 88.5% | 14 | 35.7% | 40.5% | 0.01 | -0.05 | -0.63 | 0.59 | -0.09 | 0.92 | 5.4% | -13.0% | 0.02 | 0.04 | -0.58 | 0.69 | too few trades |
| all | chop_falling (CI falling at breakout) | 40.2% | 70 | 51.4% | 49.7% | 0.10 | 0.05 | -0.19 | 0.29 | 0.00 | 1.10 | 6.0% | 2.7% | 0.11 | 0.25 | -0.10 | 0.61 | no clear effect |
| all | chop (high + falling) | 91.0% | 11 | 45.5% | 43.3% | 0.21 | 0.15 | -0.57 | 0.91 | 0.11 | 1.31 | 4.2% | -3.3% | 0.22 | 0.25 | -0.48 | 1.04 | too few trades |
| all | cvd_proxy aligned | 27.0% | 86 | 53.5% | 52.8% | 0.08 | 0.02 | -0.20 | 0.23 | -0.02 | 1.05 | 5.8% | 4.7% | 0.09 | 0.30 | -0.09 | 0.68 | no clear effect |
| all | htf trend (EMA200, closed HTF bars) | 49.2% | 59 | 47.5% | 50.6% | 0.01 | -0.05 | -0.32 | 0.23 | -0.09 | 0.91 | 10.8% | -1.3% | 0.02 | 0.01 | -0.34 | 0.38 | no clear effect |
| all | body >= 0.7 of range | 44.3% | 66 | 54.5% | 52.4% | 0.11 | 0.05 | -0.19 | 0.31 | 0.01 | 1.13 | 6.0% | 5.8% | 0.12 | 0.27 | -0.07 | 0.63 | no clear effect |
| all | COMBINED volume + chop + htf | 95.9% | 5 | 40.0% | 47.7% | 0.08 | 0.04 | -0.85 | 1.00 | 0.01 | 1.10 | 2.1% | -8.7% | 0.11 | 0.12 | -0.77 | 1.15 | too few trades |
| all | COMBINED volume + chop + htf + cvd_proxy | 96.7% | 4 | 50.0% | 47.6% | 0.35 | 0.32 | -0.67 | 1.39 | 0.29 | 2.20 | 1.1% | 1.3% | 0.38 | 0.41 | -0.60 | 1.47 | too few trades |
| all | COMBINED vol_spike + htf | 82.8% | 20 | 45.0% | 52.7% | -0.04 | -0.10 | -0.56 | 0.39 | -0.15 | 0.81 | 6.1% | -3.7% | -0.04 | -0.09 | -0.56 | 0.42 | no clear effect |
| all | COMBINED vol_spike + chop_falling + htf | 87.7% | 14 | 35.7% | 45.6% | -0.10 | -0.16 | -0.73 | 0.48 | -0.20 | 0.74 | 5.3% | -13.0% | -0.09 | -0.16 | -0.74 | 0.47 | too few trades |
| all | body rule OFF (weak-body breakouts allowed) | -54.9% | 183 | 47.5% | 52.3% | -0.03 | -0.08 | -0.22 | 0.07 | -0.12 | 0.84 | 19.6% | -1.2% | -0.01 | -0.01 | -0.30 | 0.29 | no clear effect |
| pooled_long | (none: baseline) | 0.0% | 65 | 55.4% | 52.4% | 0.13 | 0.07 | -0.18 | 0.34 | 0.03 | 1.17 | 3.8% | 0.0% | 0.00 | - | - | - | - |
| pooled_long | vol_spike (vol > 1.5x SMA20) | 67.2% | 21 | 52.4% | 51.3% | 0.13 | 0.07 | -0.39 | 0.57 | 0.03 | 1.16 | 3.3% | -3.0% | -0.00 | -0.06 | -0.61 | 0.51 | no clear effect |
| pooled_long | vol_decline (slope<0, min bars) | 19.4% | 53 | 56.6% | 50.9% | 0.19 | 0.14 | -0.16 | 0.42 | 0.09 | 1.31 | 3.8% | 1.2% | 0.06 | 0.41 | -0.15 | 0.92 | too few trades |
| pooled_long | volume (spike + decline) | 73.1% | 18 | 50.0% | 49.4% | 0.13 | 0.07 | -0.43 | 0.62 | 0.03 | 1.15 | 3.3% | -5.4% | -0.00 | 0.01 | -0.56 | 0.63 | too few trades |
| pooled_long | chop_high (CI mean > 55 in pattern) | 86.6% | 9 | 44.4% | 43.1% | 0.20 | 0.15 | -0.62 | 0.97 | 0.11 | 1.32 | 2.1% | -10.9% | 0.08 | 0.10 | -0.70 | 0.95 | too few trades |
| pooled_long | chop_falling (CI falling at breakout) | 35.8% | 41 | 58.5% | 50.2% | 0.25 | 0.20 | -0.14 | 0.54 | 0.16 | 1.49 | 4.4% | 3.2% | 0.12 | 0.31 | -0.19 | 0.80 | no clear effect |
| pooled_long | chop (high + falling) | 88.1% | 8 | 50.0% | 43.5% | 0.35 | 0.30 | -0.52 | 1.15 | 0.26 | 1.73 | 2.1% | -5.4% | 0.22 | 0.27 | -0.60 | 1.16 | too few trades |
| pooled_long | cvd_proxy aligned | 16.4% | 54 | 59.3% | 52.9% | 0.20 | 0.14 | -0.13 | 0.41 | 0.10 | 1.36 | 4.2% | 3.9% | 0.07 | 0.38 | -0.38 | 1.08 | too few trades |
| pooled_long | htf trend (EMA200, closed HTF bars) | 31.3% | 44 | 52.3% | 48.8% | 0.14 | 0.09 | -0.24 | 0.43 | 0.06 | 1.21 | 3.8% | -3.1% | 0.02 | 0.05 | -0.45 | 0.56 | no clear effect |
| pooled_long | body >= 0.7 of range | 41.8% | 37 | 67.6% | 53.6% | 0.36 | 0.30 | -0.03 | 0.63 | 0.27 | 1.96 | 2.2% | 12.2% | 0.23 | 0.50 | 0.00 | 1.00 | helps |
| pooled_long | COMBINED volume + chop + htf | 94.0% | 4 | 50.0% | 47.6% | 0.35 | 0.32 | -0.67 | 1.39 | 0.29 | 2.20 | 1.1% | -5.4% | 0.24 | 0.27 | -0.73 | 1.31 | too few trades |
| pooled_long | COMBINED volume + chop + htf + cvd_proxy | 94.0% | 4 | 50.0% | 47.6% | 0.35 | 0.32 | -0.67 | 1.39 | 0.29 | 2.20 | 1.1% | -5.4% | 0.24 | 0.27 | -0.73 | 1.31 | too few trades |
| pooled_long | COMBINED vol_spike + htf | 76.1% | 15 | 46.7% | 48.0% | 0.09 | 0.04 | -0.53 | 0.63 | 0.00 | 1.09 | 4.2% | -8.7% | -0.03 | -0.12 | -0.73 | 0.52 | too few trades |
| pooled_long | COMBINED vol_spike + chop_falling + htf | 82.1% | 11 | 45.5% | 45.5% | 0.15 | 0.10 | -0.60 | 0.80 | 0.06 | 1.20 | 3.2% | -9.9% | 0.02 | -0.08 | -0.78 | 0.68 | too few trades |
| pooled_long | body rule OFF (weak-body breakouts allowed) | -41.8% | 93 | 50.5% | 51.1% | 0.05 | -0.00 | -0.23 | 0.22 | -0.04 | 1.00 | 12.1% | -4.8% | -0.07 | 0.24 | -0.22 | 0.69 | no clear effect |
| pooled_short | (none: baseline) | 0.0% | 54 | 40.7% | 55.2% | -0.18 | -0.23 | -0.47 | 0.00 | -0.28 | 0.56 | 12.6% | 0.0% | 0.00 | - | - | - | - |
| pooled_short | vol_spike (vol > 1.5x SMA20) | 70.9% | 16 | 43.8% | 60.9% | -0.21 | -0.27 | -0.68 | 0.16 | -0.31 | 0.50 | 7.2% | 3.0% | -0.03 | -0.03 | -0.54 | 0.48 | too few trades |
| pooled_short | vol_decline (slope<0, min bars) | 18.2% | 44 | 38.6% | 55.6% | -0.22 | -0.28 | -0.54 | -0.01 | -0.33 | 0.50 | 11.9% | -2.1% | -0.05 | -0.29 | -0.82 | 0.25 | too few trades |
| pooled_short | volume (spike + decline) | 78.2% | 12 | 33.3% | 66.8% | -0.47 | -0.54 | -0.95 | -0.07 | -0.58 | 0.25 | 7.2% | -7.4% | -0.30 | -0.37 | -0.85 | 0.18 | too few trades |
| pooled_short | chop_high (CI mean > 55 in pattern) | 90.9% | 5 | 20.0% | 37.7% | -0.34 | -0.40 | -1.06 | 0.59 | -0.44 | 0.41 | 3.4% | -20.7% | -0.17 | -0.17 | -0.89 | 0.81 | too few trades |
| pooled_short | chop_falling (CI falling at breakout) | 45.5% | 29 | 41.4% | 51.8% | -0.10 | -0.17 | -0.50 | 0.17 | -0.22 | 0.66 | 5.8% | 0.6% | 0.07 | 0.11 | -0.37 | 0.58 | no clear effect |
| pooled_short | chop (high + falling) | 94.5% | 3 | 33.3% | 42.9% | -0.18 | -0.24 | -1.07 | 1.41 | -0.28 | 0.67 | 2.1% | -7.4% | -0.00 | 0.01 | -0.98 | 1.64 | too few trades |
| pooled_short | cvd_proxy aligned | 40.0% | 32 | 43.8% | 54.2% | -0.12 | -0.18 | -0.49 | 0.15 | -0.22 | 0.66 | 6.0% | 3.0% | 0.06 | 0.11 | -0.35 | 0.58 | no clear effect |
| pooled_short | htf trend (EMA200, closed HTF bars) | 70.9% | 15 | 33.3% | 61.4% | -0.38 | -0.46 | -0.86 | -0.01 | -0.52 | 0.31 | 7.5% | -7.4% | -0.22 | -0.35 | -0.85 | 0.17 | too few trades |
| pooled_short | body >= 0.7 of range | 47.3% | 29 | 37.9% | 53.6% | -0.21 | -0.27 | -0.57 | 0.08 | -0.31 | 0.53 | 8.7% | -2.8% | -0.03 | -0.03 | -0.48 | 0.43 | no clear effect |
| pooled_short | COMBINED volume + chop + htf | 98.2% | 1 | 0.0% | 100.0% | -1.00 | -1.07 | - | - | -1.12 | 0.00 | 1.1% | -40.7% | -0.83 | -0.83 | - | - | too few trades |
| pooled_short | COMBINED volume + chop + htf + cvd_proxy | 100.0% | 0 | - | - | - | - | - | - | - | - | - | - | - | - | - | - | too few trades |
| pooled_short | COMBINED vol_spike + htf | 90.9% | 5 | 40.0% | 79.5% | -0.46 | -0.54 | -1.09 | 0.02 | -0.60 | 0.17 | 3.2% | -0.7% | -0.30 | -0.32 | -0.92 | 0.33 | too few trades |
| pooled_short | COMBINED vol_spike + chop_falling + htf | 94.5% | 3 | 0.0% | 100.0% | -1.00 | -1.08 | -1.09 | -1.07 | -1.15 | 0.00 | 3.2% | -40.7% | -0.85 | -0.88 | -1.12 | -0.66 | too few trades |
| pooled_short | body rule OFF (weak-body breakouts allowed) | -70.9% | 91 | 45.1% | 54.6% | -0.10 | -0.16 | -0.35 | 0.04 | -0.20 | 0.68 | 18.4% | 4.3% | 0.08 | -0.25 | -0.63 | 0.13 | no clear effect |

## 3b. Breakout buffer

| variant | group | trades | win_rate | breakeven_wr | avg_r_gross | expectancy | ci_lo | ci_hi | expectancy_stress | profit_factor | max_dd |
|---|---|---|---|---|---|---|---|---|---|---|---|
| buffer 0.00 ATR | all | 106 | 48.1% | 50.0% | 0.03 | -0.03 | -0.23 | 0.18 | -0.07 | 0.94 | 15.4% |
| buffer 0.00 ATR | pooled_long | 56 | 58.9% | 48.4% | 0.28 | 0.23 | -0.07 | 0.54 | 0.19 | 1.60 | 3.7% |
| buffer 0.00 ATR | pooled_short | 50 | 36.0% | 54.0% | -0.25 | -0.31 | -0.55 | -0.05 | -0.36 | 0.48 | 15.3% |
| buffer 0.15 ATR (base) | all | 119 | 48.7% | 52.8% | -0.01 | -0.07 | -0.25 | 0.11 | -0.11 | 0.86 | 12.1% |
| buffer 0.15 ATR (base) | pooled_long | 65 | 55.4% | 52.4% | 0.13 | 0.07 | -0.18 | 0.34 | 0.03 | 1.17 | 3.8% |
| buffer 0.15 ATR (base) | pooled_short | 54 | 40.7% | 55.2% | -0.18 | -0.23 | -0.47 | 0.00 | -0.28 | 0.56 | 12.6% |
| buffer 0.30 ATR | all | 122 | 51.6% | 52.2% | 0.05 | -0.00 | -0.18 | 0.17 | -0.05 | 0.99 | 10.6% |
| buffer 0.30 ATR | pooled_long | 69 | 59.4% | 51.0% | 0.24 | 0.18 | -0.07 | 0.44 | 0.14 | 1.46 | 6.7% |
| buffer 0.30 ATR | pooled_short | 53 | 41.5% | 57.9% | -0.19 | -0.24 | -0.45 | -0.02 | -0.29 | 0.52 | 13.6% |

## 4. Entry: immediate vs retest

Retest entries that never come are missed trades (compare the trade counts).

| variant | group | trades | win_rate | breakeven_wr | avg_r_gross | expectancy | ci_lo | ci_hi | expectancy_stress | profit_factor | max_dd |
|---|---|---|---|---|---|---|---|---|---|---|---|
| E1_immediate (close of breakout bar) | all | 119 | 48.7% | 52.8% | -0.01 | -0.07 | -0.25 | 0.11 | -0.11 | 0.86 | 12.1% |
| E1_immediate (close of breakout bar) | pooled_long | 65 | 55.4% | 52.4% | 0.13 | 0.07 | -0.18 | 0.34 | 0.03 | 1.17 | 3.8% |
| E1_immediate (close of breakout bar) | pooled_short | 54 | 40.7% | 55.2% | -0.18 | -0.23 | -0.47 | 0.00 | -0.28 | 0.56 | 12.6% |
| E2_retest (touch of broken line within 6 bars, close beyond) | all | 35 | 48.6% | 54.4% | -0.04 | -0.10 | -0.39 | 0.22 | -0.14 | 0.79 | 5.7% |
| E2_retest (touch of broken line within 6 bars, close beyond) | pooled_long | 21 | 42.9% | 50.8% | -0.09 | -0.14 | -0.55 | 0.32 | -0.18 | 0.73 | 4.1% |
| E2_retest (touch of broken line within 6 bars, close beyond) | pooled_short | 15 | 53.3% | 59.3% | -0.04 | -0.09 | -0.50 | 0.31 | -0.13 | 0.78 | 3.1% |

## 5. Exit variants

| variant | group | trades | win_rate | breakeven_wr | avg_r_gross | expectancy | ci_lo | ci_hi | expectancy_stress | profit_factor | max_dd |
|---|---|---|---|---|---|---|---|---|---|---|---|
| X1_base (SL closer of line/1.5ATR, TP1 1.0R 50% -> BE, TP2 move, 12 bars) | all | 119 | 48.7% | 52.8% | -0.01 | -0.07 | -0.25 | 0.11 | -0.11 | 0.86 | 12.1% |
| X1_base (SL closer of line/1.5ATR, TP1 1.0R 50% -> BE, TP2 move, 12 bars) | pooled_long | 65 | 55.4% | 52.4% | 0.13 | 0.07 | -0.18 | 0.34 | 0.03 | 1.17 | 3.8% |
| X1_base (SL closer of line/1.5ATR, TP1 1.0R 50% -> BE, TP2 move, 12 bars) | pooled_short | 54 | 40.7% | 55.2% | -0.18 | -0.23 | -0.47 | 0.00 | -0.28 | 0.56 | 12.6% |
| X2 (TP1 0.8R) | all | 119 | 52.1% | 57.3% | -0.03 | -0.09 | -0.25 | 0.07 | -0.13 | 0.81 | 14.1% |
| X2 (TP1 0.8R) | pooled_long | 65 | 60.0% | 57.6% | 0.10 | 0.04 | -0.19 | 0.28 | 0.00 | 1.11 | 4.4% |
| X2 (TP1 0.8R) | pooled_short | 54 | 42.6% | 58.7% | -0.19 | -0.24 | -0.46 | -0.02 | -0.29 | 0.52 | 12.7% |
| X3 (TP1 0.8R, time stop 8 bars) | all | 119 | 49.6% | 56.3% | -0.05 | -0.11 | -0.27 | 0.05 | -0.15 | 0.76 | 15.7% |
| X3 (TP1 0.8R, time stop 8 bars) | pooled_long | 65 | 56.9% | 56.0% | 0.07 | 0.01 | -0.21 | 0.25 | -0.03 | 1.04 | 4.8% |
| X3 (TP1 0.8R, time stop 8 bars) | pooled_short | 54 | 40.7% | 57.9% | -0.20 | -0.26 | -0.47 | -0.04 | -0.30 | 0.50 | 13.3% |
| X4 (SL opposite side of pattern only, cap 3 ATR) | all | 83 | 50.6% | 54.0% | -0.01 | -0.05 | -0.25 | 0.14 | -0.09 | 0.87 | 7.3% |
| X4 (SL opposite side of pattern only, cap 3 ATR) | pooled_long | 47 | 57.4% | 50.5% | 0.15 | 0.11 | -0.14 | 0.38 | 0.08 | 1.32 | 3.9% |
| X4 (SL opposite side of pattern only, cap 3 ATR) | pooled_short | 36 | 41.7% | 59.8% | -0.23 | -0.27 | -0.53 | 0.00 | -0.31 | 0.48 | 10.3% |
| X5 (SL 1.5 ATR only) | all | 119 | 48.7% | 52.9% | -0.01 | -0.07 | -0.25 | 0.11 | -0.11 | 0.86 | 12.2% |
| X5 (SL 1.5 ATR only) | pooled_long | 65 | 55.4% | 52.5% | 0.12 | 0.07 | -0.18 | 0.33 | 0.03 | 1.16 | 3.8% |
| X5 (SL 1.5 ATR only) | pooled_short | 54 | 40.7% | 55.2% | -0.18 | -0.23 | -0.47 | 0.00 | -0.28 | 0.56 | 12.6% |
| X6 (single target: all out at 1.0R) | all | 119 | 48.7% | 52.9% | -0.01 | -0.07 | -0.24 | 0.10 | -0.10 | 0.86 | 10.1% |
| X6 (single target: all out at 1.0R) | pooled_long | 65 | 55.4% | 54.3% | 0.09 | 0.04 | -0.19 | 0.26 | 0.00 | 1.08 | 3.4% |
| X6 (single target: all out at 1.0R) | pooled_short | 54 | 40.7% | 51.7% | -0.13 | -0.19 | -0.43 | 0.05 | -0.23 | 0.64 | 10.5% |
| X7 (no move to breakeven after TP1) | all | 118 | 43.2% | 46.2% | 0.01 | -0.05 | -0.23 | 0.14 | -0.09 | 0.90 | 11.7% |
| X7 (no move to breakeven after TP1) | pooled_long | 65 | 49.2% | 45.5% | 0.14 | 0.09 | -0.17 | 0.36 | 0.05 | 1.20 | 4.8% |
| X7 (no move to breakeven after TP1) | pooled_short | 54 | 35.2% | 48.9% | -0.17 | -0.23 | -0.47 | 0.02 | -0.27 | 0.57 | 12.6% |

## 6. Ranking of every single-factor variant (all patterns pooled)

Sorted by net expectancy; rank_win is the rank by win rate. Each row changes ONE factor against the baseline. Rows with few trades rank high or low by chance - read the interval, not the rank.

| rank_exp | rank_win | factor | variant | trades | win_rate | breakeven_wr | expectancy | ci_lo | ci_hi | profit_factor |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 10 | filter | COMBINED volume + chop + htf + cvd_proxy | 4 | 50.0% | 47.6% | 0.32 | -0.67 | 1.39 | 2.20 |
| 2 | 25 | filter | chop (high + falling) | 11 | 45.5% | 43.3% | 0.15 | -0.57 | 0.91 | 1.31 |
| 3 | 1 | detection | D3_fast_strict (3/3 + strict gates) | 59 | 57.6% | 50.7% | 0.14 | -0.11 | 0.38 | 1.38 |
| 4 | 2 | detection | D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | 40 | 55.0% | 51.8% | 0.06 | -0.26 | 0.39 | 1.14 |
| 5 | 5 | detection | D1_fast (pivots 3/3) | 148 | 52.7% | 49.8% | 0.06 | -0.11 | 0.22 | 1.14 |
| 6 | 3 | filter | body >= 0.7 of range | 66 | 54.5% | 52.4% | 0.05 | -0.19 | 0.31 | 1.13 |
| 7 | 8 | filter | chop_falling (CI falling at breakout) | 70 | 51.4% | 49.7% | 0.05 | -0.19 | 0.29 | 1.10 |
| 8 | 29 | filter | COMBINED volume + chop + htf | 5 | 40.0% | 47.7% | 0.04 | -0.85 | 1.00 | 1.10 |
| 9 | 4 | filter | cvd_proxy aligned | 86 | 53.5% | 52.8% | 0.02 | -0.20 | 0.23 | 1.05 |
| 10 | 7 | buffer | buffer 0.30 ATR | 122 | 51.6% | 52.2% | -0.00 | -0.18 | 0.17 | 0.99 |
| 11 | 22 | buffer | buffer 0.00 ATR | 106 | 48.1% | 50.0% | -0.03 | -0.23 | 0.18 | 0.94 |
| 12 | 24 | filter | htf trend (EMA200, closed HTF bars) | 59 | 47.5% | 50.6% | -0.05 | -0.32 | 0.23 | 0.91 |
| 13 | 30 | filter | chop_high (CI mean > 55 in pattern) | 14 | 35.7% | 40.5% | -0.05 | -0.63 | 0.59 | 0.92 |
| 14 | 28 | exit | X7 (no move to breakeven after TP1) | 118 | 43.2% | 46.2% | -0.05 | -0.23 | 0.14 | 0.90 |
| 15 | 9 | exit | X4 (SL opposite side of pattern only, cap 3 ATR) | 83 | 50.6% | 54.0% | -0.05 | -0.25 | 0.14 | 0.87 |
| 16 | 21 | filter | vol_decline (slope<0, min bars) | 97 | 48.5% | 51.9% | -0.06 | -0.26 | 0.14 | 0.89 |
| 17 | 12 | detection | D0_base (pivots 5/5, >=4 touches) | 119 | 48.7% | 52.8% | -0.07 | -0.25 | 0.11 | 0.86 |
| 18 | 12 | buffer | buffer 0.15 ATR (base) | 119 | 48.7% | 52.8% | -0.07 | -0.25 | 0.11 | 0.86 |
| 19 | 12 | entry | E1_immediate (close of breakout bar) | 119 | 48.7% | 52.8% | -0.07 | -0.25 | 0.11 | 0.86 |
| 20 | 12 | exit | X1_base (SL closer of line/1.5ATR, TP1 1.0R 50% -> BE, TP2 move, 12 bars) | 119 | 48.7% | 52.8% | -0.07 | -0.25 | 0.11 | 0.86 |
| 21 | 12 | filter | (none: baseline) | 119 | 48.7% | 52.8% | -0.07 | -0.25 | 0.11 | 0.86 |
| 22 | 12 | exit | X6 (single target: all out at 1.0R) | 119 | 48.7% | 52.9% | -0.07 | -0.24 | 0.10 | 0.86 |
| 23 | 12 | exit | X5 (SL 1.5 ATR only) | 119 | 48.7% | 52.9% | -0.07 | -0.25 | 0.11 | 0.86 |
| 24 | 19 | filter | vol_spike (vol > 1.5x SMA20) | 37 | 48.6% | 54.1% | -0.07 | -0.38 | 0.26 | 0.85 |
| 25 | 23 | filter | body rule OFF (weak-body breakouts allowed) | 183 | 47.5% | 52.3% | -0.08 | -0.22 | 0.07 | 0.84 |
| 26 | 6 | exit | X2 (TP1 0.8R) | 119 | 52.1% | 57.3% | -0.09 | -0.25 | 0.07 | 0.81 |
| 27 | 20 | entry | E2_retest (touch of broken line within 6 bars, close beyond) | 35 | 48.6% | 54.4% | -0.10 | -0.39 | 0.22 | 0.79 |
| 28 | 26 | filter | COMBINED vol_spike + htf | 20 | 45.0% | 52.7% | -0.10 | -0.56 | 0.39 | 0.81 |
| 29 | 11 | exit | X3 (TP1 0.8R, time stop 8 bars) | 119 | 49.6% | 56.3% | -0.11 | -0.27 | 0.05 | 0.76 |
| 30 | 30 | filter | COMBINED vol_spike + chop_falling + htf | 14 | 35.7% | 45.6% | -0.16 | -0.73 | 0.48 | 0.74 |
| 31 | 27 | filter | volume (spike + decline) | 30 | 43.3% | 53.7% | -0.17 | -0.51 | 0.23 | 0.70 |
