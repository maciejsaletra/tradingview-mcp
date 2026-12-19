## Funnel

| item | value |
|---|---|
| 5m bars | 20612 |
| first bar (UTC) | 2026-09-06 22:00:00+00:00 |
| last bar (UTC) | 2026-12-18 21:50:00+00:00 |
| 15m bars (built from 5m) | 6871 |
| 1h bars (built from 5m) | 1719 |
| 5m bars with footprint | 12639 |
| first footprint bar (UTC) | 2026-10-15 20:55:00+00:00 |
| news events inside the data window | 10 |
| fib cluster zones (long / short) | 20 / 39 |
| returns to a zone after an impulse | 7 |
| ... with matching 1h bias | 3 |
| ... with unfilled FVG in zone | 4 |
| ... near a profile level | 4 |
| qualified returns (all three) | 2 |
| a_mss: triggers | 0 |
| b_engulfing: triggers | 2 |
| b_engulfing: outside session | 1 |
| b_engulfing: TP1 under 1R | 1 |
| b_engulfing: tradable with footprint data | 0 |
| c_no_confirmation: triggers | 2 |
| c_no_confirmation: outside session | 1 |
| c_no_confirmation: tradable | 1 |
| c_no_confirmation: tradable with footprint data | 1 |
| fp_only: triggers | 1 |
| fp_only: tradable | 1 |
| fp_only: tradable with footprint data | 1 |

## Variants

| set | n | win_rate | avg_r_gross | exp_net | ci95 | profit_factor | max_dd_r | lose_streak | total_r |
|---|---|---|---|---|---|---|---|---|---|
| a_mss | all | 0 |  |  |  |  |  |  |  |  |
| b_engulfing | all | 0 |  |  |  |  |  |  |  |  |
| c_no_confirmation | all | 1 | 100% | 2.30 | 2.18 | +nan .. +nan | inf | 0.00 | 0.00 | 2.18 |
| c_no_confirmation | long | 1 | 100% | 2.30 | 2.18 | +nan .. +nan | inf | 0.00 | 0.00 | 2.18 |
| c_no_confirmation | short | 0 |  |  |  |  |  |  |  |  |
| c_no_confirmation | morning | 1 | 100% | 2.30 | 2.18 | +nan .. +nan | inf | 0.00 | 0.00 | 2.18 |
| c_no_confirmation | afternoon | 0 |  |  |  |  |  |  |  |  |
| c_no_confirmation | NO footprint data | 0 |  |  |  |  |  |  |  |  |
| c_no_confirmation | footprint window | 1 | 100% | 2.30 | 2.18 | +nan .. +nan | inf | 0.00 | 0.00 | 2.18 |

## Footprint tests

| set | n | win_rate | avg_r_gross | exp_net | ci95 | profit_factor | max_dd_r | lose_streak | total_r |
|---|---|---|---|---|---|---|---|---|---|
| A: MSS only | 0 |  |  |  |  |  |  |  |  |
| B: MSS + footprint | 0 |  |  |  |  |  |  |  |  |
| C: footprint only | 1 | 100% | 2.30 | 2.18 | +nan .. +nan | inf | 0.00 | 0.00 | 2.18 |
| ref: no confirmation (same window) | 1 | 100% | 2.30 | 2.18 | +nan .. +nan | inf | 0.00 | 0.00 | 2.18 |
| ref: no confirmation, footprint pass on return bar | 1 | 100% | 2.30 | 2.18 | +nan .. +nan | inf | 0.00 | 0.00 | 2.18 |
| ref: no confirmation, footprint fail on return bar | 0 |  |  |  |  |  |  |  |  |
