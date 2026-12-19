# Fib cluster + FVG + volume profile + footprint - test specification

Written and committed BEFORE any trade outcome was computed. Nothing below may be changed
after results are seen. Signal counts (not outcomes) may be inspected once to check that
the definitions are not degenerate; any change made at that stage is listed at the end.

No ATR, RSI, MACD or moving averages are used. All distances are fixed points (1 point =
1.00 USD/oz). Every rule is evaluated on closed candles and confirmed pivots only.

## Data and clock
- COMEX:GC1!, 5m bars from the TradingView connector; 15m and 1h bars are built from the
  5m bars. All times are converted to Europe/London (UK time, DST aware).
- A signal bar's "time" is its close time.

## Session rules (UK time)
- New entries only when the entry candle closes inside 08:00-11:30 or 13:20-17:00.
  The brief also says "last new entry 20:30"; that never binds under these windows.
  Signals that occur 17:00-20:30 are counted and reported but not traded.
- Any open position is closed at the close of the 5m bar ending 21:50.
- News: no entry within 5 minutes of a release in `research/data/news_events.csv`
  (US CPI, NFP, FOMC only). Other US releases are NOT filtered.
- Max 3 trades per UK calendar day; no new trade that day after 2 consecutive losing
  trades (net R < 0). One position at a time.

## Bias (1h)
- 1h pivots: 3 bars each side. Long bias: the last two confirmed pivot highs rise AND the
  last two confirmed pivot lows rise. Short bias: both fall. Otherwise no trade.

## Zone (15m, pivots 5 bars each side)
Pivots are collapsed into an alternating high/low sequence (of consecutive same-type
pivots the more extreme is kept). Long zone, from the last four alternating pivots
L1, H1, L2, H2 where H2 is the most recent pivot high and H2 > H1:
- extension band of move L1->H1: L1 + 1.272 x (H1 - L1) .. L1 + 1.618 x (H1 - L1)
- retracement band of move L2->H2: H2 - 0.618 x (H2 - L2) .. H2 - 0.5 x (H2 - L2)
- zone = the overlap of the two bands; no overlap, no zone. 0.5 and 0.618 are equal.
Short zone mirrored. A zone is replaced when a more extreme H2 (long) is confirmed, and
dies on a 5m close more than 1.0 point beyond its far side or after 2 calendar days.

## Return to the zone (not the first touch)
1. First touch: a 5m bar trades into the zone.
2. Impulse away: a later 5m close at least 5.0 points outside the zone's near side.
3. Return: a later 5m bar trades into the zone again. This starts a 12-bar (1 hour)
   trigger window that includes the return bar. Each further return needs a new impulse.

## Zone qualifiers (checked at the return bar, identical for every variant)
- Bias matches the direction.
- FVG: a 5m fair value gap in the trade direction (bullish: low[i] > high[i-2], at least
  0.5 point), formed after L2, overlapping the zone, and not fully filled before the
  return bar.
- Volume profile: 1.0-point bins from 5m bars (bar volume spread evenly over its range),
  per CME trading day (18:00-17:00 New York). POC = largest bin; value area = 70% around
  the POC; HVN = local-maximum bin with at least 1.5x the mean bin volume. The zone must
  lie within 3.0 points of one of: previous-day POC, VAL (long) / VAH (short), an HVN,
  or the current day's developing POC or VAL/VAH (built only from bars already closed).

## Triggers (separate runs on the same qualified returns)
- (a) MSS with displacement [primary]: a 5m close beyond the most recent confirmed 5m
  swing high (pivot 2 bars each side) formed since the zone's first touch, on a candle
  whose body is at least 60% of its range and whose range exceeds each of the previous
  3 candles' ranges.
- (b) Engulfing: a bullish candle whose body engulfs the previous bearish candle's body,
  with either candle trading into the zone.
- (c) No confirmation: the return bar itself.
- The first qualifying candle in the window is used. Entry = its close.

## Stop, targets, exits
- Stop: 1.0 point beyond the zone's far side. Signal skipped if the stop is more than
  15.0 points from entry. 1R = entry to stop.
- Levels: previous-day high, low, POC, VAH, VAL and HVNs; current-day developing POC,
  VAH, VAL; Asia-session (00:00-07:00 UK) high and low once that session is complete.
- TP1 = the nearest level beyond entry in the trade direction (at least 0.5 point away).
  If it is closer than 1R the signal is skipped (this is also the "path not blocked by
  a node" rule). At TP1 close 50% and move the stop to entry.
- TP2 = the next level beyond TP1 among Asia high/low, previous-day high/low and
  VAH/VAL. If there is none, the remainder runs to the breakeven stop or 21:50.
- Within one 5m bar the stop is checked before any target; TP2 is never credited on the
  bar that fills TP1. A gap through the stop fills at the open.

## Costs
- 1.0 point slippage per round trip plus 0.2 point commission per round trip
  (MGC-like: about 1 USD per side per 10 oz). Charged in full on every trade:
  net R = gross R - 1.2 / (stop distance in points).

## Footprint (TradingView request.footprint, 5m bars, 10 ticks per row, imbalance 300%)
Buy/sell classification is TradingView's estimate, not exchange-reported aggressor data.
Window = return bar .. trigger candle. Zone rows = rows overlapping the zone +/- 1.0 point.
Readings recorded per signal: trigger-candle delta and delta / volume; window cumulative
delta; number of buy- and sell-imbalance rows in the zone rows and the longest stack of
adjacent ones; opposing and supporting absorption bars; trigger-candle POC vs the zone
(below / inside / above); trigger-candle volume / mean volume of the previous 10 bars.
- Aligned delta: trigger-candle delta / volume >= +0.10 (long; <= -0.10 short).
- Imbalance: at least one buy-imbalance row (long) among the zone rows in the window.
- Opposing absorption (long): a window bar with delta / volume >= +0.25, volume >= 1.5x
  the mean of the previous 10 bars, and close <= open. Supporting absorption is the mirror
  and is recorded only.
- Footprint rule = aligned delta AND imbalance AND no opposing absorption.

Footprint tests, per signal, each signal simulated on its own (no daily limits, so that
B is an exact subset of A):
- A: MSS trigger only. B: MSS trigger AND footprint rule on that candle.
- C: footprint only - the first window candle on which the footprint rule holds.
Signals outside the footprint history are labelled "NO footprint data".

## Statistics
N, win rate (net R > 0), average R gross, expectancy net, profit factor, max drawdown in
R, longest losing streak, by direction and by session window; 95% bootstrap CI of net
expectancy (5000 resamples, seed 12345). Verdict rule: "edge supported" only if the CI of
the primary variant (a) excludes zero with N >= 50; "no edge" if its CI lies wholly below
zero, or N >= 50 and expectancy <= 0; otherwise "inconclusive".

## Amendments made before any data was loaded into the engine
- Minimum stop distance 3.0 points (signal skipped below it), so that a near-zero stop
  cannot turn the fixed 1.2-point cost into an arbitrarily large R figure.
- Zone touches are counted only from the bar after the zone becomes known (the close of
  the 15m bar that confirms its last pivot). "2 calendar days" = 48 hours from then.
- The MSS swing high must be confirmed before the trigger candle opens.

## Changes made after the signal-count check
None. The count check (no outcomes computed) showed 59 zones, 7 returns and 2 qualified
returns in the whole 5m history, and no MSS trigger. The definitions were left exactly
as declared; nothing was loosened to produce more trades.
