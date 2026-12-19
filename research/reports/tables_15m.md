# XAU breakout refinement - 15m
Data: 2026-02-01 23:00:00+00:00 to 2026-12-18 21:30:00+00:00, 20980 bars of 15min. All metrics are net of base costs unless a column says gross; expectancy_stress uses 3 ticks slippage; ci_lo/ci_hi is the 95% bootstrap interval of net expectancy (R). One position at a time within each row's group. Research output, not evidence of future profitability.

## 1. Pattern detection: detected vs broke out

valid_breakout = close beyond the line + buffer with body >= 50% in the tradable direction. replaced = a new pivot redrew the pattern before any breakout.

| variant | pattern | detected | valid_breakout | breakout_rate | weak_body | wrong_side | replaced | expired_or_apex |
|---|---|---|---|---|---|---|---|---|
| D0_base (pivots 5/5, >=4 touches) | ascending_triangle | 60 | 31 | 51.7% | 6 | 0 | 22 | 1 |
| D0_base (pivots 5/5, >=4 touches) | bear_flag | 22 | 10 | 45.5% | 1 | 3 | 8 | 0 |
| D0_base (pivots 5/5, >=4 touches) | bear_pennant | 35 | 6 | 17.1% | 1 | 21 | 7 | 0 |
| D0_base (pivots 5/5, >=4 touches) | bull_flag | 19 | 5 | 26.3% | 2 | 6 | 6 | 0 |
| D0_base (pivots 5/5, >=4 touches) | bull_pennant | 31 | 13 | 41.9% | 0 | 9 | 9 | 0 |
| D0_base (pivots 5/5, >=4 touches) | descending_triangle | 72 | 35 | 48.6% | 8 | 0 | 29 | 0 |
| D0_base (pivots 5/5, >=4 touches) | falling_wedge | 81 | 41 | 50.6% | 19 | 0 | 21 | 0 |
| D0_base (pivots 5/5, >=4 touches) | rising_wedge | 107 | 53 | 49.5% | 21 | 0 | 33 | 0 |
| D0_base (pivots 5/5, >=4 touches) | symmetrical_triangle | 101 | 45 | 44.6% | 30 | 0 | 22 | 4 |
| D0_base (pivots 5/5, >=4 touches) | TOTAL | 528 | 239 | 45.3% | 88 | 39 | 157 | 5 |
| D1_fast (pivots 3/3) | ascending_triangle | 93 | 47 | 50.5% | 17 | 0 | 29 | 0 |
| D1_fast (pivots 3/3) | bear_flag | 22 | 10 | 45.5% | 1 | 3 | 8 | 0 |
| D1_fast (pivots 3/3) | bear_pennant | 35 | 6 | 17.1% | 1 | 21 | 7 | 0 |
| D1_fast (pivots 3/3) | bull_flag | 19 | 5 | 26.3% | 2 | 6 | 6 | 0 |
| D1_fast (pivots 3/3) | bull_pennant | 31 | 13 | 41.9% | 0 | 9 | 9 | 0 |
| D1_fast (pivots 3/3) | descending_triangle | 109 | 51 | 46.8% | 12 | 0 | 44 | 2 |
| D1_fast (pivots 3/3) | falling_wedge | 197 | 68 | 34.5% | 47 | 0 | 82 | 0 |
| D1_fast (pivots 3/3) | rising_wedge | 186 | 75 | 40.3% | 43 | 0 | 68 | 0 |
| D1_fast (pivots 3/3) | symmetrical_triangle | 179 | 65 | 36.3% | 36 | 0 | 64 | 14 |
| D1_fast (pivots 3/3) | TOTAL | 871 | 340 | 39.0% | 159 | 39 | 317 | 16 |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | ascending_triangle | 22 | 8 | 36.4% | 3 | 0 | 10 | 1 |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | bear_flag | 8 | 3 | 37.5% | 0 | 1 | 4 | 0 |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | bear_pennant | 17 | 2 | 11.8% | 0 | 10 | 4 | 1 |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | bull_flag | 10 | 2 | 20.0% | 0 | 5 | 3 | 0 |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | bull_pennant | 15 | 8 | 53.3% | 0 | 3 | 4 | 0 |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | descending_triangle | 26 | 7 | 26.9% | 5 | 0 | 13 | 1 |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | falling_wedge | 37 | 17 | 45.9% | 10 | 0 | 9 | 1 |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | rising_wedge | 45 | 19 | 42.2% | 7 | 0 | 18 | 1 |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | symmetrical_triangle | 39 | 15 | 38.5% | 11 | 0 | 6 | 7 |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | TOTAL | 219 | 81 | 37.0% | 36 | 19 | 71 | 12 |
| D3_fast_strict (3/3 + strict gates) | ascending_triangle | 42 | 18 | 42.9% | 6 | 0 | 15 | 3 |
| D3_fast_strict (3/3 + strict gates) | bear_flag | 8 | 3 | 37.5% | 0 | 1 | 4 | 0 |
| D3_fast_strict (3/3 + strict gates) | bear_pennant | 17 | 2 | 11.8% | 0 | 10 | 4 | 1 |
| D3_fast_strict (3/3 + strict gates) | bull_flag | 10 | 2 | 20.0% | 0 | 5 | 3 | 0 |
| D3_fast_strict (3/3 + strict gates) | bull_pennant | 15 | 8 | 53.3% | 0 | 3 | 4 | 0 |
| D3_fast_strict (3/3 + strict gates) | descending_triangle | 60 | 31 | 51.7% | 1 | 0 | 21 | 7 |
| D3_fast_strict (3/3 + strict gates) | falling_wedge | 98 | 37 | 37.8% | 14 | 0 | 45 | 2 |
| D3_fast_strict (3/3 + strict gates) | rising_wedge | 88 | 34 | 38.6% | 14 | 0 | 38 | 2 |
| D3_fast_strict (3/3 + strict gates) | symmetrical_triangle | 77 | 22 | 28.6% | 12 | 0 | 29 | 14 |
| D3_fast_strict (3/3 + strict gates) | TOTAL | 415 | 157 | 37.8% | 47 | 19 | 163 | 29 |

## 1b. Detection variants: performance (baseline entry, exit, no filters)

| variant | group | trades | win_rate | breakeven_wr | avg_r_gross | expectancy | ci_lo | ci_hi | expectancy_stress | profit_factor | max_dd |
|---|---|---|---|---|---|---|---|---|---|---|---|
| D0_base (pivots 5/5, >=4 touches) | all | 167 | 46.7% | 49.1% | -0.01 | -0.04 | -0.20 | 0.11 | -0.07 | 0.91 | 16.5% |
| D0_base (pivots 5/5, >=4 touches) | pooled_long | 85 | 45.9% | 48.5% | -0.02 | -0.05 | -0.28 | 0.18 | -0.08 | 0.90 | 11.5% |
| D0_base (pivots 5/5, >=4 touches) | pooled_short | 87 | 48.3% | 50.7% | -0.00 | -0.04 | -0.25 | 0.18 | -0.07 | 0.91 | 10.3% |
| D1_fast (pivots 3/3) | all | 218 | 47.7% | 51.4% | -0.03 | -0.07 | -0.20 | 0.07 | -0.09 | 0.86 | 22.4% |
| D1_fast (pivots 3/3) | pooled_long | 111 | 45.0% | 50.7% | -0.07 | -0.11 | -0.29 | 0.08 | -0.13 | 0.80 | 19.4% |
| D1_fast (pivots 3/3) | pooled_short | 113 | 49.6% | 52.0% | -0.00 | -0.04 | -0.22 | 0.14 | -0.07 | 0.91 | 8.4% |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | all | 62 | 56.5% | 46.2% | 0.23 | 0.19 | -0.07 | 0.47 | 0.17 | 1.51 | 4.5% |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | pooled_long | 35 | 48.6% | 43.5% | 0.14 | 0.10 | -0.27 | 0.49 | 0.08 | 1.23 | 3.7% |
| D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | pooled_short | 27 | 66.7% | 48.6% | 0.35 | 0.31 | -0.05 | 0.68 | 0.28 | 2.12 | 3.1% |
| D3_fast_strict (3/3 + strict gates) | all | 95 | 47.4% | 47.2% | 0.04 | 0.00 | -0.21 | 0.22 | -0.02 | 1.01 | 9.7% |
| D3_fast_strict (3/3 + strict gates) | pooled_long | 46 | 45.7% | 46.8% | 0.01 | -0.02 | -0.34 | 0.30 | -0.05 | 0.96 | 9.9% |
| D3_fast_strict (3/3 + strict gates) | pooled_short | 50 | 48.0% | 47.6% | 0.04 | 0.01 | -0.25 | 0.28 | -0.02 | 1.02 | 4.8% |

## 2. Baseline by pattern, direction and role

Baseline = D0 detection, buffer 0.15 ATR, body >= 50%, immediate entry, exit X1, no filters. role: continuation = breakout in the direction of the move that led into the pattern (>= 1 ATR over 30 bars; flags/pennants always).

| group | trades | win_rate | breakeven_wr | avg_r_gross | expectancy | ci_lo | ci_hi | expectancy_stress | profit_factor | max_dd |
|---|---|---|---|---|---|---|---|---|---|---|
| all | 167 | 46.7% | 49.1% | -0.01 | -0.04 | -0.20 | 0.11 | -0.07 | 0.91 | 16.5% |
| pooled_long | 85 | 45.9% | 48.5% | -0.02 | -0.05 | -0.28 | 0.18 | -0.08 | 0.90 | 11.5% |
| pooled_short | 87 | 48.3% | 50.7% | -0.00 | -0.04 | -0.25 | 0.18 | -0.07 | 0.91 | 10.3% |
| role:continuation | 89 | 47.2% | 47.9% | 0.02 | -0.01 | -0.24 | 0.22 | -0.04 | 0.97 | 9.7% |
| role:reversal | 62 | 51.6% | 53.5% | 0.00 | -0.03 | -0.28 | 0.22 | -0.06 | 0.93 | 10.9% |
| role:neutral | 20 | 30.0% | 41.6% | -0.16 | -0.20 | -0.59 | 0.23 | -0.23 | 0.60 | 6.7% |
| ascending_triangle_long | 13 | 69.2% | 44.7% | 0.56 | 0.53 | -0.06 | 1.09 | 0.51 | 2.78 | 2.1% |
| bear_flag_short | 10 | 40.0% | 61.6% | -0.29 | -0.33 | -0.80 | 0.18 | -0.35 | 0.42 | 3.7% |
| bear_pennant_short | 6 | 66.7% | 59.5% | 0.17 | 0.13 | -0.60 | 0.84 | 0.10 | 1.36 | 2.1% |
| bull_flag_long | 5 | 20.0% | 64.3% | -0.55 | -0.59 | -1.05 | 0.02 | -0.62 | 0.14 | 2.9% |
| bull_pennant_long | 13 | 53.8% | 49.0% | 0.15 | 0.10 | -0.51 | 0.77 | 0.07 | 1.22 | 2.7% |
| descending_triangle_short | 16 | 50.0% | 44.4% | 0.16 | 0.12 | -0.45 | 0.72 | 0.09 | 1.25 | 3.5% |
| falling_wedge_long | 31 | 32.3% | 50.3% | -0.28 | -0.32 | -0.62 | 0.01 | -0.34 | 0.47 | 9.4% |
| rising_wedge_short | 40 | 50.0% | 50.4% | 0.03 | -0.01 | -0.29 | 0.29 | -0.04 | 0.98 | 4.6% |
| symmetrical_triangle_long | 25 | 52.0% | 51.6% | 0.05 | 0.01 | -0.39 | 0.44 | -0.02 | 1.02 | 4.9% |
| symmetrical_triangle_short | 17 | 47.1% | 54.1% | -0.09 | -0.13 | -0.57 | 0.36 | -0.16 | 0.75 | 5.3% |

## 3. Filter ablation (one at a time, then combined)

removed = share of baseline breakouts the filter rejects. d_* = change vs baseline. kept_minus_removed = mean net R of kept breakouts minus removed ones, with bootstrap CI diff_lo..diff_hi; verdict says helps/hurts only if that interval excludes 0.

| group | filter | removed | trades | win_rate | breakeven_wr | avg_r_gross | expectancy | ci_lo | ci_hi | expectancy_stress | profit_factor | max_dd | d_win_rate | d_expectancy | kept_minus_removed | diff_lo | diff_hi | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| all | (none: baseline) | 0.0% | 167 | 46.7% | 49.1% | -0.01 | -0.04 | -0.20 | 0.11 | -0.07 | 0.91 | 16.5% | 0.0% | 0.00 | - | - | - | - |
| all | vol_spike (vol > 1.5x SMA20) | 67.8% | 54 | 46.3% | 48.5% | -0.01 | -0.04 | -0.32 | 0.24 | -0.07 | 0.92 | 10.4% | -0.4% | 0.00 | -0.01 | -0.34 | 0.31 | no clear effect |
| all | vol_decline (slope<0, min bars) | 29.9% | 117 | 47.9% | 50.1% | -0.00 | -0.04 | -0.23 | 0.16 | -0.07 | 0.91 | 14.1% | 1.2% | 0.00 | -0.01 | -0.34 | 0.31 | no clear effect |
| all | volume (spike + decline) | 78.0% | 36 | 52.8% | 50.2% | 0.09 | 0.05 | -0.30 | 0.41 | 0.03 | 1.11 | 4.9% | 6.1% | 0.10 | 0.10 | -0.26 | 0.48 | no clear effect |
| all | chop_high (CI mean > 55 in pattern) | 83.1% | 28 | 64.3% | 43.2% | 0.46 | 0.43 | 0.03 | 0.82 | 0.40 | 2.37 | 3.1% | 17.6% | 0.47 | 0.55 | 0.12 | 0.98 | helps |
| all | chop_falling (CI falling at breakout) | 40.1% | 102 | 50.0% | 47.8% | 0.08 | 0.04 | -0.16 | 0.24 | 0.01 | 1.09 | 10.8% | 3.3% | 0.09 | 0.20 | -0.10 | 0.51 | no clear effect |
| all | chop (high + falling) | 87.0% | 21 | 66.7% | 44.3% | 0.48 | 0.45 | -0.02 | 0.90 | 0.43 | 2.52 | 3.1% | 20.0% | 0.50 | 0.55 | 0.10 | 1.00 | helps |
| all | cvd_proxy aligned | 19.8% | 137 | 48.2% | 50.4% | -0.01 | -0.04 | -0.22 | 0.13 | -0.07 | 0.92 | 16.9% | 1.5% | 0.00 | -0.01 | -0.36 | 0.32 | no clear effect |
| all | htf trend (EMA200, closed HTF bars) | 52.0% | 84 | 47.6% | 49.3% | 0.01 | -0.03 | -0.26 | 0.19 | -0.06 | 0.93 | 14.5% | 0.9% | 0.01 | 0.02 | -0.28 | 0.33 | no clear effect |
| all | body >= 0.7 of range | 41.8% | 101 | 47.5% | 50.0% | -0.01 | -0.04 | -0.24 | 0.16 | -0.07 | 0.91 | 11.3% | 0.8% | -0.00 | -0.02 | -0.32 | 0.30 | no clear effect |
| all | COMBINED volume + chop + htf | 97.2% | 4 | 100.0% | 0.0% | 0.94 | 0.90 | 0.31 | 1.50 | 0.88 | inf | 0.0% | 53.3% | 0.95 | 0.82 | 0.29 | 1.43 | too few trades |
| all | COMBINED volume + chop + htf + cvd_proxy | 97.2% | 4 | 100.0% | 0.0% | 0.94 | 0.90 | 0.31 | 1.50 | 0.88 | inf | 0.0% | 53.3% | 0.95 | 0.82 | 0.29 | 1.43 | too few trades |
| all | COMBINED vol_spike + htf | 84.2% | 27 | 51.9% | 48.1% | 0.11 | 0.08 | -0.34 | 0.51 | 0.05 | 1.16 | 6.1% | 5.1% | 0.12 | 0.14 | -0.28 | 0.59 | no clear effect |
| all | COMBINED vol_spike + chop_falling + htf | 85.9% | 24 | 50.0% | 48.5% | 0.07 | 0.03 | -0.41 | 0.48 | 0.00 | 1.06 | 6.8% | 3.3% | 0.07 | 0.09 | -0.36 | 0.58 | no clear effect |
| all | body rule OFF (weak-body breakouts allowed) | -38.4% | 230 | 45.2% | 50.3% | -0.06 | -0.09 | -0.22 | 0.04 | -0.12 | 0.81 | 27.7% | -1.5% | -0.05 | 0.19 | -0.08 | 0.46 | no clear effect |
| pooled_long | (none: baseline) | 0.0% | 85 | 45.9% | 48.5% | -0.02 | -0.05 | -0.28 | 0.18 | -0.08 | 0.90 | 11.5% | 0.0% | 0.00 | - | - | - | - |
| pooled_long | vol_spike (vol > 1.5x SMA20) | 71.6% | 24 | 50.0% | 48.6% | 0.07 | 0.03 | -0.40 | 0.48 | 0.00 | 1.06 | 7.1% | 4.1% | 0.08 | 0.05 | -0.44 | 0.58 | no clear effect |
| pooled_long | vol_decline (slope<0, min bars) | 30.7% | 59 | 45.8% | 48.9% | -0.02 | -0.06 | -0.33 | 0.22 | -0.09 | 0.88 | 12.3% | -0.1% | -0.01 | -0.09 | -0.56 | 0.38 | no clear effect |
| pooled_long | volume (spike + decline) | 84.1% | 13 | 53.8% | 47.0% | 0.19 | 0.15 | -0.48 | 0.84 | 0.13 | 1.32 | 5.2% | 8.0% | 0.20 | 0.14 | -0.51 | 0.84 | too few trades |
| pooled_long | chop_high (CI mean > 55 in pattern) | 78.4% | 19 | 73.7% | 37.6% | 0.71 | 0.68 | 0.22 | 1.11 | 0.66 | 4.64 | 1.1% | 27.8% | 0.73 | 0.93 | 0.41 | 1.43 | too few trades |
| pooled_long | chop_falling (CI falling at breakout) | 47.7% | 45 | 48.9% | 45.2% | 0.11 | 0.07 | -0.24 | 0.38 | 0.04 | 1.16 | 4.5% | 3.0% | 0.12 | 0.20 | -0.24 | 0.65 | no clear effect |
| pooled_long | chop (high + falling) | 85.2% | 13 | 84.6% | 31.9% | 0.92 | 0.89 | 0.45 | 1.27 | 0.87 | 11.73 | 1.0% | 38.7% | 0.94 | 1.10 | 0.60 | 1.55 | too few trades |
| pooled_long | cvd_proxy aligned | 18.2% | 70 | 48.6% | 48.8% | 0.03 | -0.00 | -0.26 | 0.26 | -0.03 | 0.99 | 10.3% | 2.7% | 0.05 | 0.25 | -0.18 | 0.68 | too few trades |
| pooled_long | htf trend (EMA200, closed HTF bars) | 63.6% | 32 | 43.8% | 49.1% | -0.07 | -0.10 | -0.46 | 0.26 | -0.13 | 0.81 | 5.6% | -2.1% | -0.05 | -0.09 | -0.56 | 0.37 | no clear effect |
| pooled_long | body >= 0.7 of range | 33.0% | 58 | 41.4% | 50.0% | -0.13 | -0.16 | -0.42 | 0.11 | -0.19 | 0.71 | 14.5% | -4.5% | -0.11 | -0.39 | -0.87 | 0.08 | no clear effect |
| pooled_long | COMBINED volume + chop + htf | 97.7% | 2 | 100.0% | 0.0% | 1.14 | 1.11 | 0.47 | 1.75 | 1.09 | inf | 0.0% | 54.1% | 1.16 | 1.18 | 0.39 | 1.96 | too few trades |
| pooled_long | COMBINED volume + chop + htf + cvd_proxy | 97.7% | 2 | 100.0% | 0.0% | 1.14 | 1.11 | 0.47 | 1.75 | 1.09 | inf | 0.0% | 54.1% | 1.16 | 1.18 | 0.39 | 1.96 | too few trades |
| pooled_long | COMBINED vol_spike + htf | 90.9% | 8 | 50.0% | 42.0% | 0.24 | 0.20 | -0.69 | 1.14 | 0.17 | 1.38 | 2.1% | 4.1% | 0.25 | 0.27 | -0.66 | 1.26 | too few trades |
| pooled_long | COMBINED vol_spike + chop_falling + htf | 90.9% | 8 | 50.0% | 42.0% | 0.24 | 0.20 | -0.69 | 1.14 | 0.17 | 1.38 | 2.1% | 4.1% | 0.25 | 0.27 | -0.66 | 1.26 | too few trades |
| pooled_long | body rule OFF (weak-body breakouts allowed) | -28.4% | 110 | 41.8% | 47.6% | -0.08 | -0.11 | -0.31 | 0.10 | -0.14 | 0.79 | 17.7% | -4.1% | -0.06 | 0.28 | -0.21 | 0.72 | no clear effect |
| pooled_short | (none: baseline) | 0.0% | 87 | 48.3% | 50.7% | -0.00 | -0.04 | -0.25 | 0.18 | -0.07 | 0.91 | 10.3% | 0.0% | 0.00 | - | - | - | - |
| pooled_short | vol_spike (vol > 1.5x SMA20) | 64.0% | 30 | 43.3% | 48.6% | -0.06 | -0.10 | -0.45 | 0.28 | -0.13 | 0.81 | 4.6% | -4.9% | -0.06 | -0.06 | -0.49 | 0.36 | no clear effect |
| pooled_short | vol_decline (slope<0, min bars) | 29.2% | 61 | 50.8% | 52.1% | 0.02 | -0.02 | -0.27 | 0.23 | -0.05 | 0.95 | 9.8% | 2.5% | 0.02 | 0.08 | -0.41 | 0.53 | no clear effect |
| pooled_short | volume (spike + decline) | 71.9% | 23 | 52.2% | 52.3% | 0.04 | -0.00 | -0.43 | 0.44 | -0.03 | 0.99 | 3.8% | 3.9% | 0.04 | 0.08 | -0.38 | 0.54 | no clear effect |
| pooled_short | chop_high (CI mean > 55 in pattern) | 87.6% | 9 | 44.4% | 49.5% | -0.07 | -0.11 | -0.79 | 0.64 | -0.13 | 0.82 | 4.1% | -3.8% | -0.06 | 0.00 | -0.62 | 0.68 | too few trades |
| pooled_short | chop_falling (CI falling at breakout) | 32.6% | 58 | 51.7% | 50.3% | 0.06 | 0.03 | -0.23 | 0.30 | -0.00 | 1.06 | 8.3% | 3.4% | 0.07 | 0.21 | -0.21 | 0.62 | no clear effect |
| pooled_short | chop (high + falling) | 88.8% | 8 | 37.5% | 50.0% | -0.22 | -0.26 | -0.89 | 0.56 | -0.29 | 0.60 | 4.1% | -10.8% | -0.22 | -0.13 | -0.75 | 0.54 | too few trades |
| pooled_short | cvd_proxy aligned | 21.3% | 68 | 47.1% | 52.4% | -0.06 | -0.10 | -0.33 | 0.15 | -0.13 | 0.81 | 12.3% | -1.2% | -0.06 | -0.24 | -0.72 | 0.23 | too few trades |
| pooled_short | htf trend (EMA200, closed HTF bars) | 40.4% | 52 | 50.0% | 49.2% | 0.05 | 0.01 | -0.26 | 0.32 | -0.02 | 1.03 | 10.2% | 1.7% | 0.06 | 0.13 | -0.28 | 0.53 | no clear effect |
| pooled_short | body >= 0.7 of range | 50.6% | 44 | 56.8% | 49.4% | 0.16 | 0.12 | -0.15 | 0.41 | 0.09 | 1.35 | 4.2% | 8.5% | 0.16 | 0.31 | -0.09 | 0.70 | no clear effect |
| pooled_short | COMBINED volume + chop + htf | 96.6% | 2 | 100.0% | 0.0% | 0.73 | 0.70 | 0.16 | 1.24 | 0.68 | inf | 0.0% | 51.7% | 0.74 | 0.57 | 0.07 | 1.26 | too few trades |
| pooled_short | COMBINED volume + chop + htf + cvd_proxy | 96.6% | 2 | 100.0% | 0.0% | 0.73 | 0.70 | 0.16 | 1.24 | 0.68 | inf | 0.0% | 51.7% | 0.74 | 0.57 | 0.07 | 1.26 | too few trades |
| pooled_short | COMBINED vol_spike + htf | 77.5% | 19 | 52.6% | 51.4% | 0.06 | 0.02 | -0.42 | 0.47 | -0.01 | 1.05 | 4.1% | 4.4% | 0.06 | 0.08 | -0.39 | 0.58 | no clear effect |
| pooled_short | COMBINED vol_spike + chop_falling + htf | 80.9% | 16 | 50.0% | 53.2% | -0.02 | -0.06 | -0.52 | 0.42 | -0.08 | 0.88 | 5.3% | 1.7% | -0.01 | -0.01 | -0.52 | 0.49 | too few trades |
| pooled_short | body rule OFF (weak-body breakouts allowed) | -48.3% | 128 | 48.4% | 53.4% | -0.05 | -0.09 | -0.25 | 0.08 | -0.11 | 0.82 | 15.7% | 0.2% | -0.04 | 0.15 | -0.19 | 0.48 | no clear effect |

## 3b. Breakout buffer

| variant | group | trades | win_rate | breakeven_wr | avg_r_gross | expectancy | ci_lo | ci_hi | expectancy_stress | profit_factor | max_dd |
|---|---|---|---|---|---|---|---|---|---|---|---|
| buffer 0.00 ATR | all | 145 | 50.3% | 50.4% | 0.04 | -0.00 | -0.16 | 0.16 | -0.03 | 1.00 | 11.4% |
| buffer 0.00 ATR | pooled_long | 72 | 47.2% | 47.3% | 0.03 | -0.00 | -0.24 | 0.24 | -0.03 | 1.00 | 7.7% |
| buffer 0.00 ATR | pooled_short | 76 | 53.9% | 54.1% | 0.04 | -0.00 | -0.21 | 0.21 | -0.03 | 1.00 | 8.7% |
| buffer 0.15 ATR (base) | all | 167 | 46.7% | 49.1% | -0.01 | -0.04 | -0.20 | 0.11 | -0.07 | 0.91 | 16.5% |
| buffer 0.15 ATR (base) | pooled_long | 85 | 45.9% | 48.5% | -0.02 | -0.05 | -0.28 | 0.18 | -0.08 | 0.90 | 11.5% |
| buffer 0.15 ATR (base) | pooled_short | 87 | 48.3% | 50.7% | -0.00 | -0.04 | -0.25 | 0.18 | -0.07 | 0.91 | 10.3% |
| buffer 0.30 ATR | all | 176 | 44.3% | 51.8% | -0.10 | -0.13 | -0.28 | 0.01 | -0.16 | 0.74 | 25.4% |
| buffer 0.30 ATR | pooled_long | 83 | 42.2% | 50.5% | -0.12 | -0.16 | -0.38 | 0.07 | -0.19 | 0.72 | 16.1% |
| buffer 0.30 ATR | pooled_short | 96 | 47.9% | 53.6% | -0.06 | -0.09 | -0.28 | 0.09 | -0.12 | 0.80 | 13.4% |

## 4. Entry: immediate vs retest

Retest entries that never come are missed trades (compare the trade counts).

| variant | group | trades | win_rate | breakeven_wr | avg_r_gross | expectancy | ci_lo | ci_hi | expectancy_stress | profit_factor | max_dd |
|---|---|---|---|---|---|---|---|---|---|---|---|
| E1_immediate (close of breakout bar) | all | 167 | 46.7% | 49.1% | -0.01 | -0.04 | -0.20 | 0.11 | -0.07 | 0.91 | 16.5% |
| E1_immediate (close of breakout bar) | pooled_long | 85 | 45.9% | 48.5% | -0.02 | -0.05 | -0.28 | 0.18 | -0.08 | 0.90 | 11.5% |
| E1_immediate (close of breakout bar) | pooled_short | 87 | 48.3% | 50.7% | -0.00 | -0.04 | -0.25 | 0.18 | -0.07 | 0.91 | 10.3% |
| E2_retest (touch of broken line within 6 bars, close beyond) | all | 68 | 44.1% | 54.5% | -0.14 | -0.18 | -0.40 | 0.05 | -0.21 | 0.66 | 15.4% |
| E2_retest (touch of broken line within 6 bars, close beyond) | pooled_long | 35 | 48.6% | 53.6% | -0.06 | -0.09 | -0.42 | 0.24 | -0.12 | 0.82 | 9.1% |
| E2_retest (touch of broken line within 6 bars, close beyond) | pooled_short | 33 | 39.4% | 56.7% | -0.22 | -0.26 | -0.54 | 0.02 | -0.29 | 0.50 | 10.7% |

## 5. Exit variants

| variant | group | trades | win_rate | breakeven_wr | avg_r_gross | expectancy | ci_lo | ci_hi | expectancy_stress | profit_factor | max_dd |
|---|---|---|---|---|---|---|---|---|---|---|---|
| X1_base (SL closer of line/1.5ATR, TP1 1.0R 50% -> BE, TP2 move, 12 bars) | all | 167 | 46.7% | 49.1% | -0.01 | -0.04 | -0.20 | 0.11 | -0.07 | 0.91 | 16.5% |
| X1_base (SL closer of line/1.5ATR, TP1 1.0R 50% -> BE, TP2 move, 12 bars) | pooled_long | 85 | 45.9% | 48.5% | -0.02 | -0.05 | -0.28 | 0.18 | -0.08 | 0.90 | 11.5% |
| X1_base (SL closer of line/1.5ATR, TP1 1.0R 50% -> BE, TP2 move, 12 bars) | pooled_short | 87 | 48.3% | 50.7% | -0.00 | -0.04 | -0.25 | 0.18 | -0.07 | 0.91 | 10.3% |
| X2 (TP1 0.8R) | all | 168 | 49.4% | 54.2% | -0.04 | -0.08 | -0.23 | 0.06 | -0.11 | 0.83 | 19.9% |
| X2 (TP1 0.8R) | pooled_long | 85 | 47.1% | 54.7% | -0.10 | -0.13 | -0.33 | 0.08 | -0.16 | 0.74 | 15.3% |
| X2 (TP1 0.8R) | pooled_short | 87 | 52.9% | 54.5% | 0.01 | -0.03 | -0.22 | 0.18 | -0.05 | 0.94 | 8.6% |
| X3 (TP1 0.8R, time stop 8 bars) | all | 170 | 48.8% | 53.9% | -0.04 | -0.08 | -0.22 | 0.05 | -0.11 | 0.81 | 19.3% |
| X3 (TP1 0.8R, time stop 8 bars) | pooled_long | 87 | 46.0% | 55.5% | -0.12 | -0.15 | -0.34 | 0.03 | -0.18 | 0.68 | 15.2% |
| X3 (TP1 0.8R, time stop 8 bars) | pooled_short | 87 | 52.9% | 53.2% | 0.03 | -0.01 | -0.20 | 0.18 | -0.03 | 0.99 | 8.1% |
| X4 (SL opposite side of pattern only, cap 3 ATR) | all | 106 | 45.3% | 52.6% | -0.09 | -0.11 | -0.29 | 0.06 | -0.14 | 0.74 | 19.0% |
| X4 (SL opposite side of pattern only, cap 3 ATR) | pooled_long | 53 | 41.5% | 47.9% | -0.08 | -0.10 | -0.35 | 0.16 | -0.13 | 0.77 | 12.2% |
| X4 (SL opposite side of pattern only, cap 3 ATR) | pooled_short | 57 | 49.1% | 55.8% | -0.07 | -0.10 | -0.31 | 0.12 | -0.12 | 0.77 | 10.3% |
| X5 (SL 1.5 ATR only) | all | 167 | 47.3% | 49.3% | -0.00 | -0.04 | -0.20 | 0.12 | -0.06 | 0.92 | 14.2% |
| X5 (SL 1.5 ATR only) | pooled_long | 85 | 47.1% | 49.3% | -0.01 | -0.04 | -0.26 | 0.18 | -0.07 | 0.91 | 11.0% |
| X5 (SL 1.5 ATR only) | pooled_short | 87 | 48.3% | 50.4% | 0.00 | -0.04 | -0.24 | 0.18 | -0.07 | 0.92 | 9.4% |
| X6 (single target: all out at 1.0R) | all | 167 | 46.7% | 51.2% | -0.04 | -0.08 | -0.22 | 0.06 | -0.10 | 0.84 | 18.1% |
| X6 (single target: all out at 1.0R) | pooled_long | 85 | 45.9% | 51.1% | -0.06 | -0.10 | -0.30 | 0.10 | -0.12 | 0.81 | 13.1% |
| X6 (single target: all out at 1.0R) | pooled_short | 87 | 48.3% | 51.0% | -0.01 | -0.05 | -0.24 | 0.15 | -0.07 | 0.90 | 9.5% |
| X7 (no move to breakeven after TP1) | all | 167 | 38.3% | 41.7% | -0.03 | -0.06 | -0.22 | 0.10 | -0.09 | 0.87 | 19.0% |
| X7 (no move to breakeven after TP1) | pooled_long | 85 | 36.5% | 40.9% | -0.05 | -0.09 | -0.31 | 0.15 | -0.11 | 0.83 | 13.6% |
| X7 (no move to breakeven after TP1) | pooled_short | 87 | 40.2% | 42.8% | -0.01 | -0.05 | -0.26 | 0.18 | -0.08 | 0.90 | 10.6% |

## 6. Ranking of every single-factor variant (all patterns pooled)

Sorted by net expectancy; rank_win is the rank by win rate. Each row changes ONE factor against the baseline. Rows with few trades rank high or low by chance - read the interval, not the rank.

| rank_exp | rank_win | factor | variant | trades | win_rate | breakeven_wr | expectancy | ci_lo | ci_hi | profit_factor |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | filter | COMBINED volume + chop + htf | 4 | 100.0% | 0.0% | 0.90 | 0.31 | 1.50 | inf |
| 2 | 1 | filter | COMBINED volume + chop + htf + cvd_proxy | 4 | 100.0% | 0.0% | 0.90 | 0.31 | 1.50 | inf |
| 3 | 3 | filter | chop (high + falling) | 21 | 66.7% | 44.3% | 0.45 | -0.02 | 0.90 | 2.52 |
| 4 | 4 | filter | chop_high (CI mean > 55 in pattern) | 28 | 64.3% | 43.2% | 0.43 | 0.03 | 0.82 | 2.37 |
| 5 | 5 | detection | D2_strict (5/5, >=5 touches, apex<=85%, slope cap, clean) | 62 | 56.5% | 46.2% | 0.19 | -0.07 | 0.47 | 1.51 |
| 6 | 7 | filter | COMBINED vol_spike + htf | 27 | 51.9% | 48.1% | 0.08 | -0.34 | 0.51 | 1.16 |
| 7 | 6 | filter | volume (spike + decline) | 36 | 52.8% | 50.2% | 0.05 | -0.30 | 0.41 | 1.11 |
| 8 | 9 | filter | chop_falling (CI falling at breakout) | 102 | 50.0% | 47.8% | 0.04 | -0.16 | 0.24 | 1.09 |
| 9 | 9 | filter | COMBINED vol_spike + chop_falling + htf | 24 | 50.0% | 48.5% | 0.03 | -0.41 | 0.48 | 1.06 |
| 10 | 18 | detection | D3_fast_strict (3/3 + strict gates) | 95 | 47.4% | 47.2% | 0.00 | -0.21 | 0.22 | 1.01 |
| 11 | 8 | buffer | buffer 0.00 ATR | 145 | 50.3% | 50.4% | -0.00 | -0.16 | 0.16 | 1.00 |
| 12 | 16 | filter | htf trend (EMA200, closed HTF bars) | 84 | 47.6% | 49.3% | -0.03 | -0.26 | 0.19 | 0.93 |
| 13 | 19 | exit | X5 (SL 1.5 ATR only) | 167 | 47.3% | 49.3% | -0.04 | -0.20 | 0.12 | 0.92 |
| 14 | 14 | filter | vol_decline (slope<0, min bars) | 117 | 47.9% | 50.1% | -0.04 | -0.23 | 0.16 | 0.91 |
| 15 | 26 | filter | vol_spike (vol > 1.5x SMA20) | 54 | 46.3% | 48.5% | -0.04 | -0.32 | 0.24 | 0.92 |
| 16 | 13 | filter | cvd_proxy aligned | 137 | 48.2% | 50.4% | -0.04 | -0.22 | 0.13 | 0.92 |
| 17 | 20 | detection | D0_base (pivots 5/5, >=4 touches) | 167 | 46.7% | 49.1% | -0.04 | -0.20 | 0.11 | 0.91 |
| 18 | 20 | buffer | buffer 0.15 ATR (base) | 167 | 46.7% | 49.1% | -0.04 | -0.20 | 0.11 | 0.91 |
| 19 | 20 | entry | E1_immediate (close of breakout bar) | 167 | 46.7% | 49.1% | -0.04 | -0.20 | 0.11 | 0.91 |
| 20 | 20 | exit | X1_base (SL closer of line/1.5ATR, TP1 1.0R 50% -> BE, TP2 move, 12 bars) | 167 | 46.7% | 49.1% | -0.04 | -0.20 | 0.11 | 0.91 |
| 21 | 20 | filter | (none: baseline) | 167 | 46.7% | 49.1% | -0.04 | -0.20 | 0.11 | 0.91 |
| 22 | 17 | filter | body >= 0.7 of range | 101 | 47.5% | 50.0% | -0.04 | -0.24 | 0.16 | 0.91 |
| 23 | 31 | exit | X7 (no move to breakeven after TP1) | 167 | 38.3% | 41.7% | -0.06 | -0.22 | 0.10 | 0.87 |
| 24 | 15 | detection | D1_fast (pivots 3/3) | 218 | 47.7% | 51.4% | -0.07 | -0.20 | 0.07 | 0.86 |
| 25 | 20 | exit | X6 (single target: all out at 1.0R) | 167 | 46.7% | 51.2% | -0.08 | -0.22 | 0.06 | 0.84 |
| 26 | 11 | exit | X2 (TP1 0.8R) | 168 | 49.4% | 54.2% | -0.08 | -0.23 | 0.06 | 0.83 |
| 27 | 12 | exit | X3 (TP1 0.8R, time stop 8 bars) | 170 | 48.8% | 53.9% | -0.08 | -0.22 | 0.05 | 0.81 |
| 28 | 28 | filter | body rule OFF (weak-body breakouts allowed) | 230 | 45.2% | 50.3% | -0.09 | -0.22 | 0.04 | 0.81 |
| 29 | 27 | exit | X4 (SL opposite side of pattern only, cap 3 ATR) | 106 | 45.3% | 52.6% | -0.11 | -0.29 | 0.06 | 0.74 |
| 30 | 29 | buffer | buffer 0.30 ATR | 176 | 44.3% | 51.8% | -0.13 | -0.28 | 0.01 | 0.74 |
| 31 | 30 | entry | E2_retest (touch of broken line within 6 bars, close beyond) | 68 | 44.1% | 54.5% | -0.18 | -0.40 | 0.05 | 0.66 |
