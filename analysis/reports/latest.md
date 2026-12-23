# Delay prediction report — 2026-12-23 18:16 UTC

- polls: 1129, 10.12 04:18 → 23.12 18:01 UTC
- physical flights: 6248 (1929 with codeshares), labelled: 5246, canceled: 40
- models available: HGB, LGBM, XGB

# Data quality — 2026-12-23 18:16 UTC

Data: `/home/runner/work/tlv-flight-delays/tlv-flight-delays/data`

## Flags

⚠️ gap of 135 min between polls, ending 2026-12-10 07:08 UTC
⚠️ 3 codeshare groups hold two codes of the same airline (distinct flights merged?) e.g. LO155, LY9252, LY9255; LO155, LY9252, LY9255; LO155, LY9252, LY9255
⚠️ forecast issue gap of 180 min

## Polls

1304 collector runs seen (1129 with board changes), 2026-12-10 04:18 → 2026-12-23 18:05 UTC (expected one every 15 min = 96/day). Runs are detected from data/changes + data/adsb; a run that wrote neither is invisible.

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
| 2026-12-23 | 73 | 69 | 73 | 35 | 0 |

## Sources (data/status.json)

Last run: 2026-12-23T18:05:37Z (11 min ago)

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

- change rows: 32070, flight numbers: 9469, physical flights: 6248
- codeshares: 1929 physical flights carry 5150 codes (max 5 codes on one flight); groups holding two codes of the same airline (suspect merge of distinct flights): 3
- final status seen: 5286 (40 canceled), not final yet: 962
- scheduled > 6 h before the last poll but never final (left the board without DEPARTED/LANDED/CANCELED): 35 of 5204 (0.7%)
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

Status values (rows): A/CANCELED: 38, A/DELAYED: 251, A/EARLY: 23, A/FINAL: 4884, A/LANDED: 4018, A/LANDING: 4381, A/NOT FINAL: 4449, D/CANCELED: 20, D/DELAYED: 128, D/DEPARTED: 3972, D/EARLY: 13, D/ON TIME: 9893

## Weather & forecast coverage

- LLBG METAR: 657 obs, 12-10 01:20 → 12-23 17:50 UTC, largest gap 60 min
- network METAR: 53232 obs from 91 stations
- forecast: 325 issues, largest gap 180 min


## Q2 · Delay distribution (minutes, actual − scheduled)

| direction   |   count |   mean |   std |   min |   10% |   50% |   90% |   max |
|:------------|--------:|-------:|------:|------:|------:|------:|------:|------:|
| A           |    2623 |    8   |  42.9 |  -278 |   -21 |     0 |    40 |   942 |
| D           |    2623 |   34.3 |  40.9 |  -196 |    11 |    26 |    61 |   609 |

## Q3/Q4 · Results on the test period

MAE = mean absolute error in minutes (lower is better); within15 = % predicted within ±15 min; bias > 0 = predicts too late. **B3 board+offset** is the baseline to beat.

|                 |   horizon_h |   MAE |   bias |   within15 |    n |
|:----------------|------------:|------:|-------:|-----------:|-----:|
| B0 on time      |          24 |  28.9 |  -23.3 |       39.9 | 1312 |
| B1 history      |          24 |  21.1 |   -9.8 |       62.3 | 1312 |
| B2 board        |          24 |  28.9 |  -23.3 |       39.9 | 1312 |
| B3 board+offset |          24 |  21.2 |  -11   |       63.6 | 1312 |
| HGB             |          24 |  20.5 |  -10.6 |       63.6 | 1312 |
| LGBM            |          24 |  20.3 |   -9.7 |       64.2 | 1312 |
| XGB             |          24 |  20.7 |  -10.1 |       62.8 | 1312 |
| B0 on time      |           6 |  29   |  -23.2 |       39.1 | 1415 |
| B1 history      |           6 |  20.8 |   -8.9 |       63.1 | 1415 |
| B2 board        |           6 |  26.8 |  -21.9 |       42   | 1415 |
| B3 board+offset |           6 |  18.7 |   -9.2 |       67.2 | 1415 |
| HGB             |           6 |  18.3 |   -7.5 |       66.5 | 1415 |
| LGBM            |           6 |  18.2 |   -7.6 |       65.9 | 1415 |
| XGB             |           6 |  19   |   -8.1 |       64.5 | 1415 |
| B0 on time      |           2 |  29   |  -23   |       38.8 | 1440 |
| B1 history      |           2 |  20.7 |   -8.7 |       62.6 | 1440 |
| B2 board        |           2 |  22.3 |  -18.7 |       52.6 | 1440 |
| B3 board+offset |           2 |  14.5 |   -6.5 |       77.8 | 1440 |
| HGB             |           2 |  14.4 |   -6.5 |       77.2 | 1440 |
| LGBM            |           2 |  14.2 |   -6.1 |       77.6 | 1440 |
| XGB             |           2 |  15.3 |   -5.4 |       74.3 | 1440 |
| B0 on time      |           1 |  29   |  -22.9 |       38.8 | 1445 |
| B1 history      |           1 |  20.7 |   -8.7 |       62.9 | 1445 |
| B2 board        |           1 |  19.8 |  -16.5 |       57   | 1445 |
| B3 board+offset |           1 |  12.2 |   -4.8 |       82.6 | 1445 |
| HGB             |           1 |  12   |   -5.1 |       81.9 | 1445 |
| LGBM            |           1 |  12.1 |   -5.2 |       82.4 | 1445 |
| XGB             |           1 |  13   |   -5.7 |       80.3 | 1445 |

![MAE by horizon](mae_by_horizon.png)

## Q5 · What drives the prediction (permutation importance, best model)

Minutes of MAE lost when the feature is shuffled — higher = more useful.

|                    |   24h (LGBM) |   6h (LGBM) |   2h (LGBM) |   1h (HGB) |
|:-------------------|-------------:|------------:|------------:|-----------:|
| board_delay        |         0    |        2.94 |       11.06 |      15.89 |
| direction          |         4.24 |        4.13 |        1.62 |       1.06 |
| airline            |         0.98 |        0.97 |        0.39 |       0.26 |
| ib_status          |         0    |        0.01 |        0.42 |       1.97 |
| airport            |         0.26 |        0.16 |        0.59 |       0.33 |
| country            |         0.19 |        0.03 |        0.06 |       0.13 |
| hist_route_mean    |        -0.1  |        0.2  |        0.16 |       0.14 |
| load_2h            |         0.07 |        0.13 |        0.06 |       0.07 |
| board_says_delayed |         0    |        0.1  |        0.11 |       0.1  |
| hist_airline_mean  |        -0.13 |        0.05 |        0.27 |       0.12 |
| rot_slack_min      |         0.04 |        0.04 |        0.08 |       0.07 |
| dow                |         0.03 |        0.06 |        0.03 |       0.03 |

## Q6 · Is the 80% interval honest?

Share of test flights inside the predicted 80% range (target: 80). "raw" = quantile models alone; "calibrated" = after conformal widening.

|                                |   24h |   6h |   2h |   1h |
|:-------------------------------|------:|-----:|-----:|-----:|
| raw: inside 80%                |  69.4 | 69.9 | 68   | 69.5 |
| raw: median width (min)        |  39   | 35.5 | 26.7 | 24.7 |
| calibrated: inside 80%         |  80.6 | 83.2 | 80.2 | 81.5 |
| calibrated: median width (min) |  50.3 | 49.1 | 34.6 | 31.3 |

## Q7 · Learning curve (does more data help?)

|   train_days |   n_train |   MAE |
|-------------:|----------:|------:|
|            1 |       203 |  18.7 |
|            2 |       473 |  15.1 |
|            3 |       908 |  13.3 |
|            5 |      1648 |  13   |
|            7 |      2485 |  12.6 |

![Learning curve](learning_curve.png)

## Notes

- 24h: train 11.12–20.12 (3056), test 20.12–23.12 (1312)
- 6h: train 10.12–20.12 (3301), test 20.12–23.12 (1415)
- 2h: train 10.12–20.12 (3360), test 20.12–23.12 (1440)
- 1h: train 10.12–20.12 (3369), test 20.12–23.12 (1445)