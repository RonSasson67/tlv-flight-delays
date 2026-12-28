# Delay prediction report — 2026-12-28 04:01 UTC

- polls: 1499, 10.12 04:18 → 28.12 04:01 UTC
- physical flights: 7904 (2469 with codeshares), labelled: 6689, canceled: 45
- models available: HGB, LGBM, XGB

# Data quality — 2026-12-28 04:01 UTC

Data: `/home/runner/work/tlv-flight-delays/tlv-flight-delays/data`

## Flags

⚠️ gap of 135 min between polls, ending 2026-12-10 07:08 UTC
⚠️ 4 codeshare groups hold two codes of the same airline (distinct flights merged?) e.g. LO155, LY9252, LY9255; LO155, LY9252, LY9255; LO155, LY9252, LY9255
⚠️ forecast issue gap of 180 min

## Polls

1728 collector runs seen (1499 with board changes), 2026-12-10 04:18 → 2026-12-28 04:01 UTC (expected one every 15 min = 96/day). Runs are detected from data/changes + data/adsb; a run that wrote neither is invisible.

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
| 2026-12-28 | 17 | 16 | 17 | 16 | 0 |

## Sources (data/status.json)

Last run: 2026-12-28T04:01:06Z (1 min ago)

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

- change rows: 41096, flight numbers: 12037, physical flights: 7904
- codeshares: 2469 physical flights carry 6602 codes (max 5 codes on one flight); groups holding two codes of the same airline (suspect merge of distinct flights): 4
- final status seen: 6734 (45 canceled), not final yet: 1170
- scheduled > 6 h before the last poll but never final (left the board without DEPARTED/LANDED/CANCELED): 44 of 6713 (0.7%)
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

Status values (rows): A/CANCELED: 40, A/DELAYED: 324, A/EARLY: 33, A/FINAL: 6098, A/LANDED: 5151, A/LANDING: 5719, A/NOT FINAL: 5756, D/CANCELED: 23, D/DELAYED: 179, D/DEPARTED: 5063, D/EARLY: 28, D/ON TIME: 12682

## Weather & forecast coverage

- LLBG METAR: 869 obs, 12-10 01:20 → 12-28 03:50 UTC, largest gap 60 min
- network METAR: 70278 obs from 91 stations
- forecast: 431 issues, largest gap 180 min


## Q2 · Delay distribution (minutes, actual − scheduled)

| direction   |   count |   mean |   std |   min |   10% |   50% |   90% |   max |
|:------------|--------:|-------:|------:|------:|------:|------:|------:|------:|
| A           |    3361 |    9   |  44.5 |  -278 |   -21 |     0 |    42 |   942 |
| D           |    3328 |   34.4 |  41.8 |  -196 |    10 |    25 |    61 |   609 |

## Q3/Q4 · Results on the test period

MAE = mean absolute error in minutes (lower is better); within15 = % predicted within ±15 min; bias > 0 = predicts too late. **B3 board+offset** is the baseline to beat.

|                 |   horizon_h |   MAE |   bias |   within15 |    n |
|:----------------|------------:|------:|-------:|-----------:|-----:|
| B0 on time      |          24 |  29.9 |  -23.2 |       42.6 | 1743 |
| B1 history      |          24 |  22.2 |   -9.4 |       63.9 | 1743 |
| B2 board        |          24 |  29.4 |  -22.9 |       42.7 | 1743 |
| B3 board+offset |          24 |  22.3 |  -10   |       63.2 | 1743 |
| HGB             |          24 |  21.6 |   -8   |       62.9 | 1743 |
| LGBM            |          24 |  21.6 |   -8.4 |       64.1 | 1743 |
| XGB             |          24 |  22.1 |   -6.4 |       59.8 | 1743 |
| B0 on time      |           6 |  29.6 |  -23   |       42.4 | 1850 |
| B1 history      |           6 |  22   |   -9.2 |       63.5 | 1850 |
| B2 board        |           6 |  25.2 |  -20.4 |       45.1 | 1850 |
| B3 board+offset |           6 |  17.9 |   -7.6 |       66.8 | 1850 |
| HGB             |           6 |  17.1 |   -4.1 |       67.7 | 1850 |
| LGBM            |           6 |  17.1 |   -4.1 |       67.4 | 1850 |
| XGB             |           6 |  18.9 |   -4.7 |       63.7 | 1850 |
| B0 on time      |           2 |  29.5 |  -22.9 |       42.4 | 1873 |
| B1 history      |           2 |  21.8 |   -9.2 |       63.8 | 1873 |
| B2 board        |           2 |  21.1 |  -17.8 |       55.2 | 1873 |
| B3 board+offset |           2 |  14   |   -6   |       77.4 | 1873 |
| HGB             |           2 |  13   |   -4.2 |       78.6 | 1873 |
| LGBM            |           2 |  12.9 |   -4.1 |       78.9 | 1873 |
| XGB             |           2 |  14.2 |   -5.3 |       77.9 | 1873 |
| B0 on time      |           1 |  29.5 |  -22.9 |       42.4 | 1879 |
| B1 history      |           1 |  21.7 |   -9.3 |       63.8 | 1879 |
| B2 board        |           1 |  18.9 |  -15.9 |       58.8 | 1879 |
| B3 board+offset |           1 |  12   |   -4.6 |       81.1 | 1879 |
| HGB             |           1 |  11.1 |   -3.1 |       82.5 | 1879 |
| LGBM            |           1 |  11.1 |   -3.1 |       82.4 | 1879 |
| XGB             |           1 |  12.1 |   -4.2 |       82.4 | 1879 |

![MAE by horizon](mae_by_horizon.png)

## Q5 · What drives the prediction (permutation importance, best model)

Minutes of MAE lost when the feature is shuffled — higher = more useful.

|                    |   24h (HGB) |   6h (HGB) |   2h (LGBM) |   1h (LGBM) |
|:-------------------|------------:|-----------:|------------:|------------:|
| board_delay        |        0    |       8.27 |       15.54 |       19.85 |
| direction          |        4.18 |       3.57 |        1.33 |        3.27 |
| airline            |        1.15 |       0.99 |        0.44 |        0.31 |
| load_2h            |        0.53 |       0.45 |        0.35 |        0.32 |
| airport            |        0.2  |       0.26 |        0.67 |        0.38 |
| ib_status          |        0    |       0.24 |        0.77 |        0.12 |
| hist_airline_mean  |        0.01 |       0.09 |        0.4  |        0.07 |
| rot_slack_min      |        0.06 |       0.09 |        0.15 |        0.08 |
| recent_n           |        0.09 |       0.14 |        0.07 |        0.04 |
| board_says_delayed |        0    |       0    |        0.16 |        0.14 |
| hist_route_mean    |        0.04 |       0.07 |        0.03 |        0.05 |
| fc_visibility      |        0.01 |       0.04 |        0.06 |        0.07 |

## Q6 · Is the 80% interval honest?

Share of test flights inside the predicted 80% range (target: 80). "raw" = quantile models alone; "calibrated" = after conformal widening.

|                                |   24h |   6h |   2h |   1h |
|:-------------------------------|------:|-----:|-----:|-----:|
| raw: inside 80%                |  74.4 | 73.4 | 68.9 | 71.3 |
| raw: median width (min)        |  44.1 | 37.9 | 27.2 | 24.5 |
| calibrated: inside 80%         |  82.9 | 84.9 | 83.3 | 81.7 |
| calibrated: median width (min) |  52   | 49.7 | 36   | 30.3 |

## Q7 · Learning curve (does more data help?)

|   train_days |   n_train |   MAE |
|-------------:|----------:|------:|
|            1 |       361 |  14.5 |
|            2 |       784 |  13.5 |
|            3 |      1128 |  12.4 |
|            5 |      1685 |  11.6 |
|            7 |      2459 |  11.1 |

![Learning curve](learning_curve.png)

## Notes

- 24h: train 11.12–22.12 (4066), test 22.12–28.12 (1743)
- 6h: train 10.12–22.12 (4308), test 22.12–28.12 (1850)
- 2h: train 10.12–22.12 (4370), test 22.12–28.12 (1873)
- 1h: train 10.12–22.12 (4378), test 22.12–28.12 (1879)