# Run 2b - confluence zones + footprint: step 2 report

Definitions and thresholds: `research/fibo2/SPEC.md` (base spec committed in b76afca, run 2b
amendments in a737678, both before any outcome was computed). One run; nothing was changed
after results were seen. Nothing here is a claim of profitability.

## Verdicts

L1 and L2 are the same result (they differ by one or two signals) and are shown together
for completeness only.

| variant | N trades (L1 / L2) | win rate | expectancy after costs | 95% CI | verdict |
|---|---|---|---|---|---|
| **Z2** - profile + 1 other source, price trigger | 30 / 29 | 20% / 21% | -0.65R / -0.63R | -1.03 .. -0.20 / -1.02 .. -0.17 | **no edge** |
| **Z3** - profile + 2 other sources, price trigger (DESCRIPTIVE) | 9 / 9 | 22% | -0.67R | -1.19 .. +0.03 | **inconclusive** |
| **Z2F** - as Z2, footprint trigger, footprint window (DESCRIPTIVE) | 24 / 23 | 46% / 48% | +0.10R / +0.07R | -0.51 .. +0.79 / -0.54 .. +0.72 | **inconclusive** |

- **Z2: no edge.** The whole confidence interval is below zero. 24 of 30 trades were full
  stops. The zones also did worse than random control levels (see below).
- **Z3: inconclusive, descriptive only.** Nine trades cannot confirm or reject anything;
  what there is points the same way as Z2.
- **Z2F: inconclusive, descriptive only.** Expectancy is close to zero, the interval is
  wide and spans zero, and the zones did not beat random control levels. With N < 30 this
  cannot confirm an edge.

## Data
COMEX:GC1! unadjusted, TradingView connector. 5m: 2026-09-06 22:00 -> 2026-12-18 21:50 UTC,
20,612 bars. 15m (6,871) and 1h (1,719) built from 5m. 5m footprint: 2026-10-15 20:55 ->
2026-12-18 21:50, 12,639 bars. The footprint buy/sell split is TradingView's estimate.

## Full metrics (after daily limits)

| variant | signals | trades | win rate | avg R gross | exp. net | 95% CI | profit factor | max DD (R) | longest losing streak |
|---|---|---|---|---|---|---|---|---|---|
| Z2-L1 | 30 | 30 | 20% | -0.47 | -0.65 | -1.03 .. -0.20 | 0.32 | 19.5 | 9 |
| Z2-L2 | 29 | 29 | 21% | -0.45 | -0.63 | -1.02 .. -0.17 | 0.33 | 18.3 | 9 |
| Z3-L1 | 9 | 9 | 22% | -0.51 | -0.67 | -1.19 .. +0.03 | 0.27 | 6.4 | 5 |
| Z3-L2 | 9 | 9 | 22% | -0.51 | -0.67 | -1.19 .. +0.03 | 0.27 | 6.4 | 5 |
| Z2F-L1 | 25 | 24 | 46% | +0.33 | +0.10 | -0.51 .. +0.79 | 1.15 | 5.5 | 4 |
| Z2F-L2 | 24 | 23 | 48% | +0.30 | +0.07 | -0.54 .. +0.72 | 1.11 | 4.4 | 3 |

Costs take a large share: the median stop is 5-7 points (10 for Z3), so the fixed
1.2 points cost 0.15-0.25R per trade.

## Zones vs random control levels
Each signal simulated on its own, no daily limits, 5 control zones per real return.

| variant | zone signals | zone exp. | control signals | control exp. | difference | 95% CI of difference |
|---|---|---|---|---|---|---|
| Z2-L1 | 30 | -0.65 | 111 | +0.16 | -0.81 | -1.39 .. -0.20 |
| Z2-L2 | 29 | -0.63 | 107 | -0.08 | -0.55 | -1.10 .. +0.02 |
| Z3-L1 | 9 | -0.67 | 28 | -0.01 | -0.66 | -1.62 .. +0.29 |
| Z3-L2 | 9 | -0.67 | 28 | -0.51 | -0.16 | -0.97 .. +0.69 |
| Z2F-L1 | 25 | +0.05 | 96 | +0.18 | -0.13 | -0.84 .. +0.64 |
| Z2F-L2 | 24 | +0.02 | 101 | +0.08 | -0.06 | -0.74 .. +0.66 |

In no variant did confluence zones beat random levels placed at the same distance. The
control itself is noisy (its expectancy moves from +0.16 to -0.08 between the L1 and L2
draws), so the size of the Z2 shortfall should not be over-read; its direction is clear.

## Breakdowns (descriptive only - small cells, no selection is made from them)

Z2-L1:

| split | N | win rate | exp. net | 95% CI |
|---|---|---|---|---|
| long | 15 | 27% | -0.50 | -1.09 .. +0.22 |
| short | 15 | 13% | -0.80 | -1.19 .. -0.23 |
| 08:00-11:30 | 9 | 11% | -0.99 | -1.22 .. -0.60 |
| 11:30-13:20 | 8 | 0% | -1.21 | -1.27 .. -1.16 |
| 13:20-17:00 | 7 | 43% | +0.05 | -0.78 .. +1.23 |
| 17:00-20:30 | 6 | 33% | -0.20 | -1.23 .. +1.29 |
| Sep-Oct | 15 | 7% | -1.10 | -1.23 .. -0.87 |
| Nov-Dec | 15 | 33% | -0.20 | -0.87 .. +0.56 |
| F+G+P | 9 | 22% | -0.67 | -1.19 .. +0.03 |
| F+P | 8 | 50% | +0.28 | -0.78 .. +1.39 |
| G+P | 13 | 0% | -1.21 | -1.25 .. -1.17 |

Z2F-L1:

| split | N | win rate | exp. net | 95% CI |
|---|---|---|---|---|
| long | 12 | 42% | -0.24 | -0.93 .. +0.56 |
| short | 12 | 50% | +0.44 | -0.54 .. +1.48 |
| 08:00-11:30 | 7 | 43% | -0.12 | -0.99 .. +1.09 |
| 11:30-13:20 | 5 | 40% | -0.34 | -1.30 .. +0.62 |
| 13:20-17:00 | 7 | 57% | +0.88 | -0.58 .. +2.19 |
| 17:00-20:30 | 5 | 40% | -0.25 | -1.26 .. +1.02 |
| Sep-Oct (from 15 Oct) | 5 | 40% | -0.58 | -1.30 .. +0.15 |
| Nov-Dec | 19 | 47% | +0.28 | -0.48 .. +1.05 |
| F+G+P | 5 | 60% | +0.18 | -0.87 .. +1.24 |
| F+P | 11 | 36% | -0.08 | -0.96 .. +0.98 |
| G+P | 8 | 50% | +0.29 | -0.81 .. +1.56 |

All splits for all six runs are in `step2_breakdowns.csv`.

## What footprint showed where it exists
- Z2 price-trigger signals inside the footprint window: 16, expectancy -0.26R. Of those,
  6 also passed the footprint rule on the trigger candle (-0.23R, 2 winners) and 10 did
  not (-0.28R, 3 winners). No visible separation, and far too few to tell.
- Z2F (footprint as the trigger) looks better than Z2 (price trigger), +0.05R vs -0.65R
  per signal, but most of Z2's losses are in Sep-Oct, before the footprint window starts.
  On the same months (Nov-Dec) the gap is +0.28R vs -0.20R on 19 and 15 trades with
  overlapping intervals. This is a hint to follow up in forward logging, not a finding.
- Absorption was flagged on 2 of 25 Z2F signals: not enough to say anything.
- Every signal in the footprint window, with readings, level types and outcome:
  `step2_footprint_signals.csv` (145 rows over the four Z2 / Z2F runs, including
  signals skipped by stop or target rules).

## Integrity and limits
- Closed bars and confirmed pivots only; tests check that returns, triggers and plans
  are identical on truncated history.
- Stop checked before targets within a bar; TP2 never credited on the TP1 bar; levels
  closer than 1R are recorded only (no partial exit, no breakeven before TP1).
- Costs 1.0 point slippage + 0.2 point commission per trade.
- News filter covers US CPI, NFP and FOMC only.
- 3.5 months of data, about 2 months of footprint, one instrument, one falling market
  (4,470 -> 3,675). Roll gaps are in the unadjusted series.
- Three 5m footprint bars on 18 Dec (09:05, 09:15, 09:20 UTC) do not match bar volume,
  and imbalance masks cover only the first 50 rows of a bar (3 bars exceed that).
- Six runs and many splits were looked at; any single favourable cell is expected by
  chance.

## Files
`step2_summary.csv`, `step2_control.csv`, `step2_breakdowns.csv`, `step2_trades.csv`,
`step2_footprint_signals.csv`, `step2_control_<variant>.csv`, `step2_tables.md`.
Re-run: `python -m research.run_fibo2_step2`.
