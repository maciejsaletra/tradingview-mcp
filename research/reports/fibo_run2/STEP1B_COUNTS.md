# Run 2b, step 1b - signal counts (no outcomes computed)

5m bars 20612: 2026-09-06 22:00:00+00:00 -> 2026-12-18 21:50:00+00:00 (UTC); 15m 6871, 1h 1719 (built from 5m); 5m footprint bars 12639 from 2026-10-15 20:55:00+00:00.

## S = L1

### Returns into a zone, by source combination

| sources | returns | in_fp_window | price_trigger | price_tradable | fp_trigger | fp_tradable |
|---|---|---|---|---|---|---|
| F+G | 51 | 36 | 22 | 13 | 22 | 10 |
| F+G+P | 31 | 18 | 20 | 9 | 9 | 5 |
| F+P | 38 | 26 | 15 | 8 | 16 | 11 |
| G+P | 74 | 45 | 22 | 13 | 17 | 9 |
| G+S | 1 | 0 | 1 | 1 | 0 | 0 |

### Variants

| variant | returns | triggers | tradable | long | short | 08:00-11:30 | 11:30-13:20 | 13:20-17:00 | 17:00-20:30 | sep_oct | nov_dec | in_fp_window | skipped |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Z2-L1 | 143 | 57 | 30 | 15 | 15 | 9 | 8 | 7 | 6 | 15 | 15 | 16 | outside session 12, stop too wide 8, large HVN before TP1 4, no level at 1R or beyond 2, stop too tight 1 |
| Z3-L1 | 31 | 20 | 9 | 5 | 4 | 3 | 4 | 1 | 1 | 3 | 6 | 7 | outside session 5, stop too wide 3, no level at 1R or beyond 1, stop too tight 1, large HVN before TP1 1 |
| Z2F-L1 | 89 | 42 | 25 | 13 | 12 | 7 | 5 | 8 | 5 | 5 | 20 | 25 | no level at 1R or beyond 5, outside session 4, large HVN before TP1 4, stop too wide 3, stop too tight 1 |

## S = L2

### Returns into a zone, by source combination

| sources | returns | in_fp_window | price_trigger | price_tradable | fp_trigger | fp_tradable |
|---|---|---|---|---|---|---|
| F+G | 51 | 36 | 22 | 13 | 22 | 10 |
| F+G+P | 31 | 18 | 20 | 9 | 9 | 5 |
| F+P | 38 | 26 | 15 | 8 | 16 | 11 |
| G+P | 69 | 42 | 22 | 12 | 15 | 7 |
| G+P+S | 3 | 1 | 0 | 0 | 0 | 0 |
| G+S | 1 | 1 | 0 | 0 | 0 | 0 |
| P+S | 6 | 6 | 2 | 0 | 1 | 1 |

### Variants

| variant | returns | triggers | tradable | long | short | 08:00-11:30 | 11:30-13:20 | 13:20-17:00 | 17:00-20:30 | sep_oct | nov_dec | in_fp_window | skipped |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Z2-L2 | 147 | 59 | 29 | 15 | 14 | 9 | 8 | 6 | 6 | 15 | 14 | 15 | outside session 12, stop too wide 9, large HVN before TP1 6, no level at 1R or beyond 2, stop too tight 1 |
| Z3-L2 | 34 | 20 | 9 | 5 | 4 | 3 | 4 | 1 | 1 | 3 | 6 | 7 | outside session 5, stop too wide 3, no level at 1R or beyond 1, stop too tight 1, large HVN before TP1 1 |
| Z2F-L2 | 93 | 41 | 24 | 12 | 12 | 7 | 5 | 7 | 5 | 5 | 19 | 24 | no level at 1R or beyond 5, large HVN before TP1 5, outside session 4, stop too wide 2, stop too tight 1 |

`tradable` = signals that pass session, news, stop-distance, TP1 and large-HVN checks, before the
daily limits (max 3 per day, stop after 2 losses, one position), which depend on outcomes.
