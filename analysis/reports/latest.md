# Delay prediction report — 2026-12-24 04:01 UTC

- polls: 1159, 10.12 04:18 → 24.12 04:01 UTC
- physical flights: 6366 (1982 with codeshares), labelled: 5376, canceled: 40
- models available: HGB, LGBM, XGB

# Data quality — 2026-12-24 04:01 UTC

Data: `/home/runner/work/tlv-flight-delays/tlv-flight-delays/data`

## Flags

⚠️ gap of 135 min between polls, ending 2026-12-10 07:08 UTC
⚠️ 3 codeshare groups hold two codes of the same airline (distinct flights merged?) e.g. LO155, LY9252, LY9255; LO155, LY9252, LY9255; LO155, LY9252, LY9255
⚠️ forecast issue gap of 180 min

## Polls

1344 collector runs seen (1159 with board changes), 2026-12-10 04:18 → 2026-12-24 04:01 UTC (expected one every 15 min = 96/day). Runs are detected from data/changes + data/adsb; a run that wrote neither is invisible.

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
| 2026-12-24 | 17 | 14 | 17 | 16 | 0 |

## Sources (data/status.json)

Last run: 2026-12-24T04:01:10Z (1 min ago)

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

- change rows: 32812, flight numbers: 9674, physical flights: 6366
- codeshares: 1982 physical flights carry 5290 codes (max 5 codes on one flight); groups holding two codes of the same airline (suspect merge of distinct flights): 3
- final status seen: 5416 (40 canceled), not final yet: 950
- scheduled > 6 h before the last poll but never final (left the board without DEPARTED/LANDED/CANCELED): 36 of 5390 (0.7%)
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

Status values (rows): A/CANCELED: 38, A/DELAYED: 268, A/EARLY: 25, A/FINAL: 5002, A/LANDED: 4149, A/LANDING: 4517, A/NOT FINAL: 4557, D/CANCELED: 20, D/DELAYED: 135, D/DEPARTED: 4059, D/EARLY: 17, D/ON TIME: 10025

## Weather & forecast coverage

- LLBG METAR: 677 obs, 12-10 01:20 → 12-24 03:50 UTC, largest gap 60 min
- network METAR: 54807 obs from 91 stations
- forecast: 335 issues, largest gap 180 min


## Q2 · Delay distribution (minutes, actual − scheduled)

| direction   |   count |   mean |   std |   min |   10% |   50% |   90% |   max |
|:------------|--------:|-------:|------:|------:|------:|------:|------:|------:|
| A           |    2702 |    8.3 |  42.8 |  -278 |   -21 |     0 |    41 |   942 |
| D           |    2674 |   34.4 |  40.9 |  -196 |    11 |    26 |    61 |   609 |

## Q3/Q4 · Results on the test period

MAE = mean absolute error in minutes (lower is better); within15 = % predicted within ±15 min; bias > 0 = predicts too late. **B3 board+offset** is the baseline to beat.

|                 |   horizon_h |   MAE |   bias |   within15 |    n |
|:----------------|------------:|------:|-------:|-----------:|-----:|
| B0 on time      |          24 |  29.1 |  -23.8 |       39.5 | 1350 |
| B1 history      |          24 |  21.2 |  -10.5 |       62.2 | 1350 |
| B2 board        |          24 |  29.1 |  -23.8 |       39.5 | 1350 |
| B3 board+offset |          24 |  21.6 |  -12.2 |       62.6 | 1350 |
| HGB             |          24 |  20.4 |  -10.6 |       63.8 | 1350 |
| LGBM            |          24 |  20.5 |  -11.1 |       63.9 | 1350 |
| XGB             |          24 |  20.7 |  -10   |       62.2 | 1350 |
| B0 on time      |           6 |  29.4 |  -23.8 |       39.5 | 1456 |
| B1 history      |           6 |  21.3 |  -10.2 |       62.5 | 1456 |
| B2 board        |           6 |  27.3 |  -22.5 |       42.4 | 1456 |
| B3 board+offset |           6 |  19.6 |  -10.4 |       66.1 | 1456 |
| HGB             |           6 |  18.8 |   -8.4 |       65.1 | 1456 |
| LGBM            |           6 |  18.7 |   -9.3 |       65.3 | 1456 |
| XGB             |           6 |  19.4 |   -9.2 |       63.3 | 1456 |
| B0 on time      |           2 |  29.6 |  -23.7 |       39.2 | 1480 |
| B1 history      |           2 |  21.4 |  -10   |       62.6 | 1480 |
| B2 board        |           2 |  22.6 |  -19   |       53.4 | 1480 |
| B3 board+offset |           2 |  15.1 |   -7.4 |       77.3 | 1480 |
| HGB             |           2 |  14.7 |   -7.1 |       75.9 | 1480 |
| LGBM            |           2 |  14.6 |   -7.4 |       76.8 | 1480 |
| XGB             |           2 |  15.6 |   -6.4 |       74.3 | 1480 |
| B0 on time      |           1 |  29.6 |  -23.8 |       39.1 | 1487 |
| B1 history      |           1 |  21.3 |  -10   |       62.5 | 1487 |
| B2 board        |           1 |  20   |  -16.6 |       58   | 1487 |
| B3 board+offset |           1 |  12.5 |   -5.4 |       82.4 | 1487 |
| HGB             |           1 |  12.4 |   -6.1 |       81.4 | 1487 |
| LGBM            |           1 |  12.3 |   -5.7 |       81.6 | 1487 |
| XGB             |           1 |  13.3 |   -5.9 |       80.2 | 1487 |

![MAE by horizon](mae_by_horizon.png)

## Q5 · What drives the prediction (permutation importance, best model)

Minutes of MAE lost when the feature is shuffled — higher = more useful.

|                    |   24h (HGB) |   6h (LGBM) |   2h (LGBM) |   1h (LGBM) |
|:-------------------|------------:|------------:|------------:|------------:|
| board_delay        |        0    |        3.05 |       10.86 |       15.69 |
| direction          |        3.93 |        4.04 |        1.23 |        2.88 |
| airline            |        1.17 |        1.04 |        0.45 |        0.19 |
| airport            |        0.25 |        0.14 |        0.57 |        0.48 |
| ib_status          |        0    |        0.05 |        0.77 |        0.58 |
| country            |        0.41 |        0.08 |        0.08 |        0.09 |
| load_2h            |        0.15 |        0.11 |        0.09 |        0.11 |
| hist_airline_mean  |       -0.04 |        0.09 |        0.32 |        0.03 |
| hist_route_mean    |       -0.06 |        0.22 |        0.12 |        0.11 |
| board_says_delayed |        0    |        0.02 |        0.14 |        0.22 |
| rot_slack_min      |        0.06 |        0.07 |        0.1  |        0.06 |
| dow                |        0.01 |        0.07 |        0.02 |        0.03 |

## Q6 · Is the 80% interval honest?

Share of test flights inside the predicted 80% range (target: 80). "raw" = quantile models alone; "calibrated" = after conformal widening.

|                                |   24h |   6h |   2h |   1h |
|:-------------------------------|------:|-----:|-----:|-----:|
| raw: inside 80%                |  72.8 | 69   | 69   | 70.4 |
| raw: median width (min)        |  42   | 36   | 28.8 | 25.7 |
| calibrated: inside 80%         |  84   | 80.8 | 79.7 | 82.6 |
| calibrated: median width (min) |  55.8 | 47.7 | 35.9 | 33   |

## Q7 · Learning curve (does more data help?)

|   train_days |   n_train |   MAE |
|-------------:|----------:|------:|
|            1 |       263 |  17   |
|            2 |       474 |  15   |
|            3 |       912 |  14.2 |
|            5 |      1665 |  13.5 |
|            7 |      2477 |  12.7 |

![Learning curve](learning_curve.png)

## Notes

- 24h: train 11.12–20.12 (3148), test 20.12–24.12 (1350)
- 6h: train 10.12–20.12 (3390), test 20.12–24.12 (1456)
- 2h: train 10.12–20.12 (3450), test 20.12–24.12 (1480)
- 1h: train 10.12–20.12 (3457), test 20.12–24.12 (1487)