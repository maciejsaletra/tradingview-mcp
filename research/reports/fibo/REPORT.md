# Fib cluster + FVG + volume profile + footprint - test report

Rules and thresholds: `research/fibo/SPEC.md`, committed before any outcome was computed
(commit 8a194a9). One run, no parameter changed afterwards. Nothing here is a claim of
profitability.

## Verdict: inconclusive - the rule set cannot be tested on the available history

The full confluence, exactly as declared, produced **2 qualified setups in 3.5 months and
1 tradable signal**. The primary variant (MSS with displacement) produced **0 trades**.
No win rate, expectancy or confidence interval can be estimated from that. The data
neither support nor refute an edge.

## Data (COMEX:GC1!, TradingView connector, not back-adjusted)

| series | range (UTC) | bars |
|---|---|---|
| 5m price | 2026-09-06 22:00 -> 2026-12-18 21:50 | 20,612 |
| 15m price (built from 5m) | same | 6,871 |
| 1h price (built from 5m) | same | 1,719 |
| 5m footprint (10 ticks/row) | 2026-10-15 20:55 -> 2026-12-18 21:50 | 12,639 |
| 1m price and footprint (5 ticks/row) | 2026-11-29 23:00 -> 2026-12-18 21:58 | 20,696 |

The 5m footprint reaches further back (about 2 months) than the 1m footprint (about
3 weeks), so the declared footprint rules use 5m. Footprint buy + sell equals bar volume
on 99.97% of bars. One-sided bars (all buy or all sell) are 5.6% of bars: the buy/sell
split is TradingView's estimate, not exchange aggressor data.

## Where the signals went

| step | count |
|---|---|
| confirmed 15m pivots (5 bars each side) | 833 |
| Fibonacci cluster zones (long / short) | 20 / 39 |
| zones ever touched after they became known | 20 |
| returns to a zone after an impulse away | 7 |
| ... with matching 1h bias | 3 |
| ... with an unfilled 5m FVG in the zone | 4 |
| ... near a profile level | 4 |
| qualified returns (all three) | 2 |
| MSS trigger | 0 |
| engulfing trigger | 2 (1 outside session, 1 skipped: TP1 under 1R) |
| no confirmation | 2 (1 outside session, 1 traded) |
| footprint-only trigger | 1 (the same bar as the no-confirmation trade) |

The zone rule is the bottleneck: the 1.272-1.618 extension band of one swing overlaps the
0.5-0.618 retracement band of the next swing only 59 times in 3.5 months, and price then
makes "touch, impulse of 5 points away, return" only 7 times.

## Trades

| variant | date (UK) | dir | entry | stop | TP1 | TP2 | exit | R after costs |
|---|---|---|---|---|---|---|---|---|
| (a) MSS | - | - | - | - | - | - | - | no trades |
| (b) engulfing | - | - | - | - | - | - | - | no trades |
| (c) no confirmation | 2026-11-09 08:55 | long | 4104.6 | 4094.16 | 4116.2 | 4141.0 | 4141.0 (TP2) | +2.18 |

One winning trade is an anecdote. Metrics by direction and session window, profit factor,
drawdown and losing streak are in `metrics.csv`; with N = 1 none of them means anything
and the 95% interval cannot be computed.

## Footprint tests (signals inside the footprint window)

| test | N | result |
|---|---|---|
| A: MSS only | 0 | not measurable |
| B: MSS + footprint | 0 | not measurable |
| C: footprint only | 1 | the same trade as above (+2.18R) |

Footprint readings at the two signals in the window (both on the 2026-11-09 long zone
4095.2-4102.9; full columns in `footprint_readings.csv`):

| signal | delta | delta / volume | buy / sell imbalance rows in zone | opposing absorption | candle POC vs zone | volume vs prev 10 | rule |
|---|---|---|---|---|---|---|---|
| return bar 08:55 (traded) | +110 | +0.46 | 1 / 0 | 0 | above | 0.52x | pass |
| engulfing 09:05 (skipped, TP1 under 1R) | +215 | +0.38 | 2 / 1 | 0 | above | 1.39x | pass |

Two setups before the footprint window (2026-09-17, short) are in
`signals_no_footprint.csv`, labelled "NO footprint data"; both fell outside the entry
windows and were not traded.

## Integrity

- Pivots are used only after their confirmation bar closes; zones, FVGs, developing
  profile and bias use closed bars only. A test checks that signals found on a truncated
  history are identical to those found on the full history.
- Stop is checked before any target inside a bar; TP2 is never credited on the TP1 bar.
- Costs: 1.0 point slippage + 0.2 point commission per round trip, charged on every trade.
- Session rules in UK time (Europe/London): entries 08:00-11:30 and 13:20-17:00, flat by
  21:50, max 3 trades a day, stop after 2 consecutive losses. "Last new entry 20:30" never
  binds because the entry windows end at 17:00.
- News filter applied for US CPI, NFP and FOMC only (10 events in the window). Other US
  releases are not filtered.

## Limitations

- 3.5 months of 5m data and 2 months of footprint are all the connector provides.
- GC1! is a continuous contract without back-adjustment; roll gaps are in the data.
- Several definitions in the brief had to be made concrete (which two swings form the
  cluster, what counts as an impulse and a return, the 3-point "near a profile level"
  distance). Different but equally reasonable readings would give different signal
  counts. They were fixed before the run and not changed after it.

## Forward paper test

At the measured rate (about one tradable signal per three months) 50-100 paper trades
would take many years, so a Pine indicator built on these exact definitions would not
deliver a usable forward test. The zone definition has to be settled first.

## Files

`funnel.csv`, `metrics.csv`, `footprint_tests.csv`, `footprint_readings.csv`,
`signals_no_footprint.csv`, `trades_all_variants.csv`, `tables.md`.
Re-run: `python -m research.run_fibo`.
