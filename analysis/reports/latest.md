# Delay prediction report — 2026-12-29 04:02 UTC

- polls: 1585, 10.12 04:18 → 29.12 04:00 UTC
- physical flights: 8294 (2591 with codeshares), labelled: 7064, canceled: 52
- models available: HGB, LGBM, XGB

# Data quality — 2026-12-29 04:02 UTC

Data: `/home/runner/work/tlv-flight-delays/tlv-flight-delays/data`

## Flags

⚠️ gap of 135 min between polls, ending 2026-12-10 07:08 UTC
⚠️ 6 codeshare groups hold two codes of the same airline (distinct flights merged?) e.g. LO155, LY9252, LY9255; LO155, LY9252, LY9255; LO155, LY9252, LY9255
⚠️ forecast issue gap of 180 min

## Polls

1824 collector runs seen (1585 with board changes), 2026-12-10 04:18 → 2026-12-29 04:00 UTC (expected one every 15 min = 96/day). Runs are detected from data/changes + data/adsb; a run that wrote neither is invisible.

| UTC day | runs | with board changes | expected | largest gap (min) | gaps > 40 min |
|---|---|---|---|---|---|
| 2026-12-10 | 78 | 68 | 79 | 135 | 1 |
| 2026-12-11 | 99 | 76 | 96 | 15 | 0 |
| 2026-12-12 | 96 | 84 | 96 | 15 | 0 |
| 2026-12-13 | 96 | 89 | 96 | 15 | 0 |
| 2026-12-14 | 96 | 77 | 96 | 16 | 0 |
| 2026-12-15 | 96 | 85 | 96 | 15 | 0 |
| 2026-12-16 | 96 | 88 | 96 | 16 | 0 |
| 2026-12-17 | 96 | 78 | 96 | 15 | 0 |
| 2026-12-18 | 95 | 85 | 96 | 30 | 0 |
| 2026-12-19 | 96 | 80 | 96 | 16 | 0 |
| 2026-12-20 | 96 | 88 | 96 | 16 | 0 |
| 2026-12-21 | 96 | 86 | 96 | 16 | 0 |
| 2026-12-22 | 95 | 76 | 96 | 35 | 0 |
| 2026-12-23 | 96 | 85 | 96 | 35 | 0 |
| 2026-12-24 | 96 | 90 | 96 | 16 | 0 |
| 2026-12-25 | 96 | 84 | 96 | 16 | 0 |
| 2026-12-26 | 96 | 83 | 96 | 15 | 0 |
| 2026-12-27 | 96 | 81 | 96 | 16 | 0 |
| 2026-12-28 | 96 | 88 | 96 | 16 | 0 |
| 2026-12-29 | 17 | 14 | 17 | 15 | 0 |

## Sources (data/status.json)

Last run: 2026-12-29T04:00:50Z (1 min ago)

| source | status |
|---|---|
| flights | ok |
| metar | ok |
| holidays | ok |
| metar_network | ok |
| adsb | ok |
| forecast | ok |
| opensky_auth | ok |
| opensky_flights | ok |

## Flights

- change rows: 43144, flight numbers: 12647, physical flights: 8294
- codeshares: 2591 physical flights carry 6944 codes (max 5 codes on one flight); groups holding two codes of the same airline (suspect merge of distinct flights): 6
- final status seen: 7116 (52 canceled), not final yet: 1178
- scheduled > 6 h before the last poll but never final (left the board without DEPARTED/LANDED/CANCELED): 47 of 7103 (0.7%)
- estimate (CHPTOL) missing/unparseable: 0 rows, 0 flight numbers in their latest version, 0 final flights without a usable time
- scheduled time (CHSTOL) unparseable (incl. DST-ambiguous hour): 0 rows
- duplicate (poll, flight) rows: 0

Examples of flights that never got a final status:

| codes | dir | airport | scheduled (UTC) |
|---|---|---|---|
| IZ909 | D | OTP | 2026-12-10 21:45 |
| EY609, LY9610 | A | AUH | 2026-12-11 02:30 |
| EY610, LY9613 | D | AUH | 2026-12-11 04:20 |
| IZ296 | A | OTP | 2026-12-11 10:55 |
| EY610, LY9613 | D | AUH | 2026-12-12 03:45 |
| IZ751 | D | LYS | 2026-12-12 03:45 |
| IZ755 | D | LYS | 2026-12-12 07:40 |
| EY609, LY9610 | A | AUH | 2026-12-13 02:50 |
| ET8406 | D | JRO | 2026-12-15 04:35 |
| BZ316 | D | VIE | 2026-12-15 08:55 |

Status values (rows): A/CANCELED: 45, A/DELAYED: 340, A/EARLY: 33, A/FINAL: 6421, A/LANDED: 5441, A/LANDING: 6051, A/NOT FINAL: 6059, D/CANCELED: 28, D/DELAYED: 191, D/DEPARTED: 5355, D/EARLY: 28, D/ON TIME: 13152

## Weather & forecast coverage

- LLBG METAR: 917 obs, 12-10 01:20 → 12-29 03:50 UTC, largest gap 60 min
- network METAR: 74238 obs from 91 stations
- forecast: 455 issues, largest gap 180 min


## Q2 · Delay distribution (minutes, actual − scheduled)

| direction   |   count |   mean |   std |   min |   10% |   50% |   90% |   max |
|:------------|--------:|-------:|------:|------:|------:|------:|------:|------:|
| A           |    3546 |    8.8 |  45.6 |  -278 |   -21 |     0 |  41.5 |   942 |
| D           |    3518 |   34.7 |  43   |  -196 |    10 |    25 |  62   |   730 |

## Q3/Q4 · Results on the test period

MAE = mean absolute error in minutes (lower is better); within15 = % predicted within ±15 min; bias > 0 = predicts too late. **B3 board+offset** is the baseline to beat.

|                 |   horizon_h |   MAE |   bias |   within15 |    n |
|:----------------|------------:|------:|-------:|-----------:|-----:|
| B0 on time      |          24 |  30.7 |  -23.1 |       41.2 | 1856 |
| B1 history      |          24 |  22.7 |   -9.2 |       62.3 | 1856 |
| B2 board        |          24 |  30.3 |  -22.8 |       41.3 | 1856 |
| B3 board+offset |          24 |  23.1 |  -10   |       61.4 | 1856 |
| HGB             |          24 |  22.2 |   -8.1 |       61.7 | 1856 |
| LGBM            |          24 |  22.2 |   -7.7 |       61.6 | 1856 |
| XGB             |          24 |  22.6 |   -6.3 |       58.5 | 1856 |
| B0 on time      |           6 |  30.9 |  -23.3 |       41   | 1962 |
| B1 history      |           6 |  22.8 |   -9.4 |       62.2 | 1962 |
| B2 board        |           6 |  26.4 |  -21.1 |       44.1 | 1962 |
| B3 board+offset |           6 |  19   |   -8.4 |       65.5 | 1962 |
| HGB             |           6 |  18.2 |   -4.6 |       66.1 | 1962 |
| LGBM            |           6 |  18.2 |   -4.4 |       65   | 1962 |
| XGB             |           6 |  19.9 |   -4.9 |       61.2 | 1962 |
| B0 on time      |           2 |  30.7 |  -23.2 |       41.1 | 1987 |
| B1 history      |           2 |  22.6 |   -9.3 |       62.4 | 1987 |
| B2 board        |           2 |  22.1 |  -18.6 |       54.2 | 1987 |
| B3 board+offset |           2 |  14.9 |   -6.9 |       76.1 | 1987 |
| HGB             |           2 |  13.9 |   -4.4 |       77.4 | 1987 |
| LGBM            |           2 |  14   |   -4.6 |       77.4 | 1987 |
| XGB             |           2 |  14.9 |   -5.4 |       75.6 | 1987 |
| B0 on time      |           1 |  30.7 |  -23.2 |       41   | 1991 |
| B1 history      |           1 |  22.5 |   -9.3 |       62.4 | 1991 |
| B2 board        |           1 |  19.9 |  -16.9 |       57.6 | 1991 |
| B3 board+offset |           1 |  12.8 |   -5.1 |       79.8 | 1991 |
| HGB             |           1 |  12   |   -3.5 |       81.2 | 1991 |
| LGBM            |           1 |  11.9 |   -3.3 |       81.1 | 1991 |
| XGB             |           1 |  12.9 |   -4.6 |       80.5 | 1991 |

![MAE by horizon](mae_by_horizon.png)

## Q5 · What drives the prediction (permutation importance, best model)

Minutes of MAE lost when the feature is shuffled — higher = more useful.

|                    |   24h (HGB) |   6h (HGB) |   2h (HGB) |   1h (LGBM) |
|:-------------------|------------:|-----------:|-----------:|------------:|
| board_delay        |        0    |       8.03 |      16.22 |       20.54 |
| direction          |        4.96 |       3.45 |       1.09 |        3.24 |
| airline            |        1.44 |       1.16 |       0.42 |        0.36 |
| airport            |        0.43 |       0.34 |       0.68 |        0.46 |
| ib_status          |        0    |       0.23 |       1.23 |        0.32 |
| load_2h            |        0.52 |       0.45 |       0.32 |        0.38 |
| hist_airline_mean  |        0.02 |       0.14 |       0.29 |        0.11 |
| rot_slack_min      |        0.08 |       0.08 |       0.18 |        0.12 |
| hist_route_mean    |        0.08 |       0.21 |       0.06 |        0.06 |
| board_says_delayed |        0    |       0.01 |       0.16 |        0.16 |
| recent_n           |        0.06 |       0.14 |       0.08 |        0.02 |
| country            |        0.13 |       0.12 |       0.02 |       -0.02 |

## Q6 · Is the 80% interval honest?

Share of test flights inside the predicted 80% range (target: 80). "raw" = quantile models alone; "calibrated" = after conformal widening.

|                                |   24h |   6h |   2h |   1h |
|:-------------------------------|------:|-----:|-----:|-----:|
| raw: inside 80%                |  72.1 | 73.5 | 70.9 | 72.6 |
| raw: median width (min)        |  43.9 | 42.6 | 30.3 | 29   |
| calibrated: inside 80%         |  76.6 | 80.1 | 78.3 | 80.4 |
| calibrated: median width (min) |  48   | 47.4 | 34.4 | 33.2 |

## Q7 · Learning curve (does more data help?)

|   train_days |   n_train |   MAE |
|-------------:|----------:|------:|
|            1 |       341 |  16.9 |
|            2 |       714 |  15.1 |
|            3 |      1141 |  14   |
|            5 |      1619 |  13.2 |
|            7 |      2456 |  12.1 |

![Learning curve](learning_curve.png)

## Notes

- 24h: train 11.12–23.12 (4326), test 23.12–29.12 (1856)
- 6h: train 10.12–23.12 (4571), test 23.12–29.12 (1962)
- 2h: train 10.12–23.12 (4631), test 23.12–29.12 (1987)
- 1h: train 10.12–23.12 (4641), test 23.12–29.12 (1991)