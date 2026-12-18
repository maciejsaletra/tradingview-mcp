# XAU breakout - strategy refinement, round 1

Status: research. **No variant tested here shows a statistically reliable positive edge.**
The unfiltered strategy loses slightly after costs; two refinements improve it in every
sample, but every confidence interval still includes zero.

Full tables: `tables_15m.md`, `tables_1h.md`, `tables_1h_pre2026-02.md`.
Pattern sanity charts: `patterns_15m_D0_base.png`, `patterns_15m_D2_strict.png`.

## Data

Source: TradingView connector, `COMEX:GC1!` (front-month continuous, full electronic session).
Prices are NOT back-adjusted and roll dates are not marked by the feed.

| | 15m (main) | 1h (secondary) |
|---|---|---|
| First bar (UTC, bar open) | 2026-02-01 23:00 | 2023-01-02 23:00 |
| Last bar | 2026-12-18 21:30 | 2026-12-18 20:00 |
| Bars | 20,980 | 23,463 |
| Daily maintenance breaks | 180 | 788 |
| Weekend gaps | 45 | 206 |
| Other gaps (holidays, holes) | 4 early closes + one 105-minute hole on 2026-02-25 | 30, incl. an 11-hour hole on 2025-11-28 |
| Longest gap | 73.25 h (Good Friday) | 74 h |
| Zero-volume / malformed bars | 0 / 0 | 0 / 0 |
| Reopen bars flagged as jumps (> 2.5 ATR) | 13 | 20 |
| Median ATR(14) | 9.17 USD | 7.61 USD |

Both feeds were paged to their depth limit. The 1h history is 4 years, so it was also run
on the period before 2026-02-01, which does not overlap the 15m sample at all.

## Rules held fixed

- Closed candles only; a pattern is known only after its newest pivot is confirmed; the HTF
  trend uses fully closed higher-timeframe bars.
- Costs per side: 1 tick spread, 1 tick slippage, 1.00 USD commission per MGC contract
  (0.50 USD/oz for a market round trip). Stress case: 3 ticks slippage.
- Trades whose round-trip cost exceeds 12% of 1R are skipped.
- Day trading: time stop 12 bars, and every position is closed at the CME daily close
  (17:00 New York). No entry on the day's last bar.
- Patterns containing a flagged jump bar are dropped. One position at a time per group.
- Session and news filters exist as toggles and are OFF.

Baseline = D0 detection, buffer 0.15 ATR, body >= 50%, immediate entry, exit X1, no filters.

## Variants tested (complete list)

- Detection: D0 pivots 5/5 with >= 4 touches; D1 pivots 3/3; D2 = D0 + strict gates
  (>= 5 touches, breakout before 85% of the way to the apex, line slope <= 0.25 ATR/bar,
  <= 5% of closes outside the lines); D3 = D1 + the same gates.
- Buffer: 0.00, 0.15, 0.30 ATR.
- Filters, one at a time: vol_spike, vol_decline, volume (both), chop_high, chop_falling,
  chop (both), cvd_proxy, htf trend, body >= 0.7, body rule off. Combined: volume+chop+htf,
  that plus cvd_proxy, vol_spike+htf, vol_spike+chop_falling+htf.
- Entry: E1 immediate; E2 retest of the broken line within 6 bars, entered at the close.
- Exits: X1 base (SL closer of opposite line / 1.5 ATR, TP1 1.0R 50% then breakeven, TP2
  measured move); X2 TP1 0.8R; X3 TP1 0.8R + 8-bar time stop; X4 SL opposite side only;
  X5 SL 1.5 ATR only; X6 all out at 1.0R; X7 no move to breakeven.

## 1. Detection

| Variant | 15m detected | 15m valid breakouts | 1h detected | 1h valid breakouts |
|---|---|---|---|---|
| D0 base | 528 | 239 (45%) | 587 | 243 (41%) |
| D1 fast | 871 | 340 (39%) | 877 | 316 (36%) |
| D2 strict | 219 | 81 (37%) | 212 | 81 (38%) |
| D3 fast + strict | 415 | 157 (38%) | 389 | 123 (32%) |

On 15m D0, the other 289 patterns ended as: redrawn by a new pivot 157, breakout candle
with a weak body 88, broke against the pole (flags/pennants) 39, expired 5.

Net expectancy in R, all patterns pooled (trades; win rate):

| Variant | 15m | 1h before 2026-02 | 1h full |
|---|---|---|---|
| D0 base | -0.04 (167; 46.7%) | -0.07 (119; 48.7%) | -0.05 (152; 46.7%) |
| D1 fast | -0.07 (218; 47.7%) | +0.06 (148; 52.7%) | +0.09 (191; 53.4%) |
| D2 strict | +0.19 (62; 56.5%) | +0.06 (40; 55.0%) | +0.05 (52; 51.9%) |
| D3 fast + strict | 0.00 (95; 47.4%) | +0.14 (59; 57.6%) | +0.29 (76; 63.2%) |

The strict gates beat the same pivot setting without them in all six comparisons. Which
pivot size is better flips between 15m and 1h.

The charts show the main weakness: with only two pivots per line, many "patterns" are loose,
and some pennants are really rising or falling channels after a pole.

## 2. Baseline by pattern (15m; 1h full in brackets)

| Group | Trades | Win rate | Break-even win rate | Avg R gross | Net exp. R | 95% CI | PF | Max DD |
|---|---|---|---|---|---|---|---|---|
| All | 167 (152) | 46.7% (46.7%) | 49.1% | -0.01 | -0.04 (-0.05) | -0.20 .. 0.11 | 0.91 | 16.5% |
| Pooled long | 85 | 45.9% | 48.5% | -0.02 | -0.05 | -0.28 .. 0.18 | 0.90 | 11.5% |
| Pooled short | 87 | 48.3% | 50.7% | 0.00 | -0.04 | -0.25 .. 0.18 | 0.91 | 10.3% |
| Continuation | 89 (69) | 47.2% | 47.9% | 0.02 | -0.01 (-0.08) | -0.24 .. 0.22 | 0.97 | 9.7% |
| Reversal | 62 (58) | 51.6% | 53.5% | 0.00 | -0.03 (-0.11) | -0.28 .. 0.22 | 0.93 | 10.9% |
| Ascending triangle long | 13 (17) | 69.2% | 44.7% | 0.56 | +0.53 (-0.12) | -0.06 .. 1.09 | 2.78 | 2.1% |
| Descending triangle short | 16 (11) | 50.0% | 44.4% | 0.16 | +0.12 (-0.28) | -0.45 .. 0.72 | 1.25 | 3.5% |
| Falling wedge long | 31 (21) | 32.3% | 50.3% | -0.28 | -0.32 (-0.19) | -0.62 .. 0.01 | 0.47 | 9.4% |
| Rising wedge short | 40 (21) | 50.0% | 50.4% | 0.03 | -0.01 (+0.03) | -0.29 .. 0.29 | 0.98 | 4.6% |
| Symmetrical triangle long | 25 (40) | 52.0% | 51.6% | 0.05 | +0.01 (+0.10) | -0.39 .. 0.44 | 1.02 | 4.9% |
| Symmetrical triangle short | 17 (22) | 47.1% | 54.1% | -0.09 | -0.13 (-0.28) | -0.57 .. 0.36 | 0.75 | 5.3% |
| Bull flag long | 5 (8) | 20.0% | 64.3% | -0.55 | -0.59 (+0.72) | -1.05 .. 0.02 | 0.14 | 2.9% |
| Bull pennant long | 13 (4) | 53.8% | 49.0% | 0.15 | +0.10 (-0.25) | -0.51 .. 0.77 | 1.22 | 2.7% |
| Bear flag short | 10 (6) | 40.0% | 61.6% | -0.29 | -0.33 (-0.40) | -0.80 .. 0.18 | 0.42 | 3.7% |
| Bear pennant short | 6 (5) | 66.7% | 59.5% | 0.17 | +0.13 (-0.15) | -0.60 .. 0.84 | 1.36 | 2.1% |

No single pattern is consistently positive across 15m and 1h; per-pattern samples are 5-40
trades. Continuation setups are not better than reversal setups in either sample. Falling
wedge long is negative in both, and bear flag short is negative in both on very few trades.

## 3. Filters

Change in net expectancy vs baseline, R (share of breakouts removed; trades kept):

| Filter | 15m | 1h before 2026-02 | 1h full | Verdict |
|---|---|---|---|---|
| chop_falling | +0.09 (40%; 102) | +0.12 (70 kept) | +0.09 (42%; 87) | helps a little, same sign in all three; CI includes 0 |
| body >= 0.7 | 0.00 (42%; 101) | +0.12 (66) | +0.11 (41%; 89) | helps on 1h, nothing on 15m (hurts 15m longs) |
| cvd_proxy aligned | 0.00 (20%; 137) | +0.09 (86) | +0.05 (25%; 113) | does nothing on 15m, small on 1h |
| body rule off (allow weak bodies) | -0.05 | -0.01 | +0.01 | body >= 50% is neutral to slightly useful |
| htf trend | +0.01 (52%; 84) | +0.02 (59) | +0.03 (49%; 76) | does nothing, halves the trades |
| vol_decline | 0.00 (30%; 117) | +0.01 (97) | -0.01 (19%; 123) | does nothing |
| vol_spike | 0.00 (68%; 54) | 0.00 (37) | -0.02 (66%; 52) | does nothing, removes two thirds |
| volume (spike + decline) | +0.10 (78%; 36) | -0.10 (30) | -0.10 (74%; 41) | unstable, likely hurts |
| chop_high | +0.47 (83%; 28) | +0.02 (14) | -0.06 (90%; 16) | "helps" on 15m only; does not replicate |
| chop (high + falling) | +0.50 (87%; 21) | +0.22 (11) | +0.10 (92%; 13) | too few trades |
| Combined volume + chop + htf | 4 trades | 5 trades | 7 trades | unusable: removes 95-97% |
| Combined vol_spike + htf | +0.12 (27) | -0.03 (20) | -0.12 (25) | unstable |
| Buffer 0.00 vs 0.15 | +0.04 | +0.04 | +0.03 | marginal |
| Buffer 0.30 vs 0.15 | -0.09 | +0.07 | +0.11 | flips sign |

Only chop_high on 15m had a kept-minus-removed interval that excluded zero (+0.55R,
0.12 .. 0.98), and it reversed on 1h.

## 4. Entry

| Entry | 15m | 1h before 2026-02 | 1h full |
|---|---|---|---|
| E1 immediate | -0.04 (167; 46.7%) | -0.07 (119; 48.7%) | -0.05 (152; 46.7%) |
| E2 retest | -0.18 (68; 44.1%) | -0.10 (35; 48.6%) | -0.11 (46; 43.5%) |

The retest entry is worse in all three samples and misses 60-70% of the trades.

## 5. Exits (net expectancy R; win rate)

| Exit | 15m | 1h before 2026-02 | 1h full |
|---|---|---|---|
| X1 base | -0.04; 46.7% | -0.07; 48.7% | -0.05; 46.7% |
| X2 TP1 0.8R | -0.08; 49.4% | -0.09; 52.1% | -0.06; 50.0% |
| X3 TP1 0.8R, 8 bars | -0.08; 48.8% | -0.11; 49.6% | -0.10; 48.0% |
| X4 SL opposite side | -0.11; 45.3% | -0.05; 50.6% | -0.05; 47.9% |
| X5 SL 1.5 ATR | -0.04; 47.3% | -0.07; 48.7% | -0.05; 46.7% |
| X6 all out at 1R | -0.08; 46.7% | -0.07; 48.7% | -0.08; 46.7% |
| X7 no breakeven | -0.06; 38.3% | -0.05; 43.2% | -0.03; 41.7% |

No exit variant beats the base. A closer TP1 buys 2-3 points of win rate and loses
expectancy every time: the break-even win rate rises faster than the win rate. The
measured-move TP2 is rarely reached inside 12 bars (3 of 37 trades in the candidate set).

## 6. Ranking

The full ranking of all 31 single-factor variants by net expectancy and by win rate is
section 6 of each tables file. The top of every ranking is occupied by rows with 4-28
trades; ranks there are noise.

## Candidate refined rule set

D2 strict detection + chop_falling, immediate entry at the breakout close, exit X1, buffer
0.15 ATR, body >= 50%. Chosen because its two ingredients were the only ones that improved
results in every sample. It was assembled after seeing these results, so its numbers are
in-sample.

| Sample | Trades | Win rate | Break-even win rate | Avg R gross | Net exp. R | 95% CI | Stress exp. R | PF | Max DD |
|---|---|---|---|---|---|---|---|---|---|
| 15m, all | 37 | 54.1% | 46.2% | 0.18 | +0.14 | -0.19 .. 0.48 | +0.12 | 1.37 | 4.2% |
| 15m, long | 17 | 41.2% | 41.3% | 0.03 | 0.00 | -0.54 .. 0.55 | -0.03 | 1.00 | 3.8% |
| 15m, short | 20 | 65.0% | 48.2% | 0.30 | +0.27 | -0.14 .. 0.66 | +0.24 | 1.99 | 1.1% |
| 1h before 2026-02, all | 27 | 59.3% | 49.0% | 0.25 | +0.20 | -0.19 .. 0.61 | +0.16 | 1.52 | 3.1% |
| 1h full, all | 33 | 54.5% | 48.0% | 0.17 | +0.12 | -0.24 .. 0.49 | +0.09 | 1.30 | 3.1% |

About 3.5 trades a month on 15m. Long/short results flip between 15m and 1h.

## Limits

- 10.5 months of 15m data in one market regime; at most 95 trades for any strict variant.
- About 35 variants were compared on the same data, so some "winners" are expected by chance.
- GC1! is not back-adjusted. Jump bars are flagged by size, not by a roll calendar, so a
  small roll gap can slip through, and the EMA200 trend filter sees the roll steps.
- Costs are modelled for MGC but signals and volume come from GC.
- cvd_proxy is estimated from OHLCV, not real order flow.
