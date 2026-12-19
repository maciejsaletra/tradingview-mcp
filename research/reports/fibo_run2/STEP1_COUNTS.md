# Run 2, step 1 - signal counts (no outcomes computed)

5m bars 20612: 2026-09-06 22:00:00+00:00 -> 2026-12-18 21:50:00+00:00 (UTC); 15m 6871, 1h 1719 (built from 5m); 5m footprint bars 12639 from 2026-10-15 20:55:00+00:00.

## S = L1

### Returns into a zone, by source combination

| sources | returns | in_fp_window | price_trigger | price_tradable | fp_trigger | fp_tradable |
|---|---|---|---|---|---|---|
| F+G | 38 | 29 | 17 | 4 | 18 | 3 |
| F+G+P | 27 | 15 | 18 | 3 | 7 | 2 |
| F+P | 28 | 20 | 10 | 0 | 12 | 3 |
| G+P | 65 | 41 | 19 | 3 | 15 | 3 |
| G+S | 1 | 0 | 1 | 1 | 0 | 0 |

### Variants

| variant | returns | triggers | tradable | long | short | morning | afternoon | sep_oct | nov_dec | in_fp_window | skipped |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Z2-L1 | 120 | 47 | 6 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | outside session 22, TP1 under 1R 12, stop too wide 6, stop too tight 1 |
| Z3-L1 | 27 | 18 | 3 | 1 | 2 | 2 | 1 | 1 | 2 | 2 | outside session 10, stop too wide 3, stop too tight 1, TP1 under 1R 1 |
| Z2F-L1 | 76 | 34 | 8 | 3 | 5 | 3 | 5 | 1 | 7 | 8 | TP1 under 1R 11, outside session 11, stop too wide 3, stop too tight 1 |

## S = L2

### Returns into a zone, by source combination

| sources | returns | in_fp_window | price_trigger | price_tradable | fp_trigger | fp_tradable |
|---|---|---|---|---|---|---|
| F+G | 38 | 29 | 17 | 4 | 18 | 3 |
| F+G+P | 27 | 15 | 18 | 3 | 7 | 2 |
| F+P | 28 | 20 | 10 | 0 | 12 | 3 |
| G+P | 61 | 38 | 19 | 3 | 13 | 2 |
| G+P+S | 2 | 1 | 0 | 0 | 0 | 0 |
| P+S | 6 | 6 | 2 | 0 | 1 | 0 |

### Variants

| variant | returns | triggers | tradable | long | short | morning | afternoon | sep_oct | nov_dec | in_fp_window | skipped |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Z2-L2 | 124 | 49 | 6 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | outside session 22, TP1 under 1R 13, stop too wide 7, stop too tight 1 |
| Z3-L2 | 29 | 18 | 3 | 1 | 2 | 2 | 1 | 1 | 2 | 2 | outside session 10, stop too wide 3, stop too tight 1, TP1 under 1R 1 |
| Z2F-L2 | 80 | 33 | 7 | 3 | 4 | 3 | 4 | 1 | 6 | 7 | TP1 under 1R 12, outside session 11, stop too wide 2, stop too tight 1 |

`tradable` = signals that pass session, news, stop-distance and TP1 >= 1R checks, before the
daily limits (max 3 per day, stop after 2 losses, one position), which depend on outcomes.
