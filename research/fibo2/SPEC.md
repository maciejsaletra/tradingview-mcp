# Run 2 - confluence zones (Fibo / FVG / volume profile / swept liquidity) + footprint

Declared and committed BEFORE any trade outcome is computed. Step 1 produces signal
counts only. Nothing here may be changed after outcomes are seen. Run 1 files
(`research/fibo/`, `research/reports/fibo/`) are not modified; helper functions are
imported from them unchanged.

No ATR, RSI, MACD or moving averages. Distances are fixed points (1 point = 1.00 USD/oz).
Closed candles and confirmed pivots only.

## Data, clock, common rules
- COMEX:GC1! unadjusted, 5m bars; 15m and 1h built from 5m; UK time (Europe/London).
- Entries when the entry candle closes in 08:00-11:30 or 13:20-17:00 UK; flat at 21:50.
  ("Last entry 20:30" never binds.) No entry within 5 minutes of US CPI / NFP / FOMC
  (`research/data/news_events.csv`); other releases are not filtered.
- Max 3 trades per UK day, no new trade after 2 consecutive losses that day, one position
  at a time.
- 1h bias exactly as run 1 (1h pivots 3 each side; last two pivot highs and lows both
  rising = long only, both falling = short only, otherwise no trade).

## Sources (long side; short is the mirror image)
Each source gives price levels or bands known at the close of the current 5m bar.
- **F - Fibonacci.** 15m pivots, 5 bars each side, collapsed to an alternating sequence
  (as run 1). From the up-legs among the last 4 confirmed legs: retracements 0.5 and
  0.618 of the leg, and extensions 1.272 and 1.618 measured from the leg's low.
- **G - FVG.** Bullish 5m fair value gap (low[i] > high[i-2], at least 0.5 point), formed
  in the current or previous CME trading day, not yet fully filled. Band = the gap.
- **P - volume profile.** 1.0-point bins, CME trading day, value area 70%, HVN = local
  maximum bin with at least 1.5x the mean bin volume (all as run 1). Levels: previous-day
  POC, VAL and HVNs; current-day developing POC and VAL (closed bars only).
- **S - swept liquidity.** A level counts only after a sweep: a 5m bar trades at least
  1.0 point below the level and a 5m bar (the same or one of the next 6) closes back above
  it. The source is then active for 12 bars. If price does not close back within 6 bars
  the level is dead for the day. Two separate variants, never mixed:
  - **L1**: previous CME-day low (long) / high (short).
  - **L2**: previous session low / high - Asia (00:00-08:00 UK) for bars 08:00-13:20,
    London morning (08:00-13:20 UK) for bars 13:20-17:00.

## Zone
At each 5m close, for the bias direction only: take all source elements lying wholly
below the close (long) and within 30 points of it. Walk them from nearest to farthest
and group: an element joins the current group if the gap to the group is at most 3.0
points (the zone width W) and the group would stay at most 6.0 points wide; otherwise it
starts a new group. The nearest group that contains at least two different source types
is the zone [lowest element, highest element]. Only that one zone is live per bar.

## Return (entry occasion)
The next 5m bar trades into the zone (long: low <= zone top) AND the highest high of the
24 bars before it is at least 5.0 points above the zone top (price arrives from an
impulse leg, not from sitting on the zone). No touch-away-return requirement. One return
per zone per UK day: a later return whose zone lies within 3.0 points of an earlier one
of the same direction that day is ignored. Returns are evaluated for bars closing
07:00-17:00 UK. Trigger window: the return bar and the next 11 bars; the window ends if
a 5m candle closes more than 1.0 point beyond the far side of the zone.

## Triggers
- **Price trigger**: the first candle in the window that is an MSS with displacement OR a
  same-direction engulfing (definitions exactly as run 1; the MSS swing must have formed
  within the 12 bars before the return bar or later).
- **Footprint trigger** (5m footprint, 10 ticks per row, imbalance 300%; buy/sell split is
  TradingView's estimate): the first candle in the window with
  (1) candle delta / volume >= +0.10 (long; <= -0.10 short),
  (2) at least one buy-imbalance row (long) in the rows overlapping the zone +/- 1.0 point,
      on any candle from the return bar to this candle,
  (3) no opposing stacked imbalance - two or more vertically adjacent sell-imbalance rows
      (long) - anywhere in this candle or the two candles before it.
  Logged only, not required: absorption (delta/volume beyond 0.25 against the candle's own
  direction on volume >= 1.5x the mean of the previous 10 bars), candle POC vs zone,
  volume vs previous 10 bars, cumulative delta.
- Entry = close of the trigger candle.

## Stop, targets, costs
- Stop 1.0 point beyond the far side of the zone. Skip if the stop is more than 15.0 or
  less than 3.0 points from entry.
- Target levels: previous-day high, low, POC, VAH, VAL, HVNs; current-day developing POC,
  VAH, VAL; Asia high / low. Previous-day and Asia highs / lows are dropped if price has
  already traded through them since they were set ("unbroken").
- TP1 = nearest level at least 0.5 point beyond entry; skip if closer than 1R. Because
  HVNs are themselves targets, the path to TP1 never crosses one. Close 50% at TP1, stop
  to entry. TP2 = next level beyond TP1 among day / Asia highs and lows and VAH / VAL.
- Stop is checked before targets inside a bar; TP2 is never credited on the TP1 bar.
- Costs 1.2 points per trade (1.0 slippage + 0.2 commission): net R = gross R - 1.2 / stop.

## Variants (no others will be run)
Profile is a core condition: every variant requires source P in the zone.
| variant | zone | trigger | history |
|---|---|---|---|
| Z2 | P + at least 1 other source | price | all |
| Z3 | P + at least 2 other sources | price | all |
| Z2F | as Z2 | footprint | footprint window only |
Each is run twice, with S = L1 and with S = L2 (6 runs). Zones without P are counted in
the funnel for information and not traded.

## Step 2 (only after confirmation)
- Per variant: N signals, N trades, win rate, average R, net expectancy, 95% bootstrap CI
  (5000 resamples, seed 12345), profit factor, max drawdown in R, longest losing streak;
  by direction, session window, source combination (descriptive), and Sep-Oct vs Nov-Dec.
- Control: for every real return, 5 control zones (seed 12345). Each is placed at a
  random 5m bar in the same entry window on a randomly drawn day where the 1h bias is
  not flat, in the bias direction, with the same width and the same distance from the
  close as the real zone had on the bar before its return. The control zone is live for
  48 bars; return, trigger, stop, target and cost logic are identical. Every signal is
  simulated on its own (no daily limits) on both sides, and the difference in net
  expectancy (zones minus control) is reported with a bootstrap 95% CI.
- Verdict per variant: "edge supported" only if N >= 50, the CI of net expectancy
  excludes zero AND the CI of the difference vs control excludes zero; "no edge" if the
  expectancy CI lies wholly below zero, or N >= 50 with expectancy <= 0; otherwise
  "inconclusive".

## Changes after the count check
(none yet)

## Run 2b amendments (declared before any outcome; run 2 step-1 counts stay as they are)
Everything above is unchanged except:
1. **TP1** = the nearest unbroken target level that is at least 1R from entry. Levels
   closer than 1R are recorded (`near_level`) but no order is placed at them: the 50%
   exit and the move to breakeven both happen at TP1 only. The signal is skipped if no
   level lies at or beyond 1R, or if a **large HVN** lies between entry (+0.5 point) and
   TP1. Large HVN = a previous-day profile bin that is a local maximum with at least 2.0x
   the mean bin volume (the ordinary HVN threshold stays 1.5x). TP2 = next level beyond
   TP1, as before. Stop min 3 / max 15 points unchanged.
2. **Entry window** = continuous 08:00-20:30 UK (entry candle closes in that range), flat
   at 21:50. Returns are evaluated for bars closing 07:00-20:30. For S = L2 the previous
   session for bars after 17:00 is the afternoon session (13:20-17:00 UK). Results are
   shown by sub-window 08:00-11:30, 11:30-13:20, 13:20-17:00, 17:00-20:30, descriptively
   only; no sub-window is filtered out on the basis of results.
3. Step 2 is labelled DESCRIPTIVE for any variant with N < 30 and cannot confirm an edge.
