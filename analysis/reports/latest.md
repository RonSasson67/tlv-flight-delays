# Delay prediction report — 2026-12-30 04:01 UTC

- polls: 1673, 10.12 04:18 → 30.12 04:00 UTC
- physical flights: 8538 (2667 with codeshares), labelled: 7403, canceled: 52
- models available: HGB, LGBM, XGB

# Data quality — 2026-12-30 04:01 UTC

Data: `/home/runner/work/tlv-flight-delays/tlv-flight-delays/data`

## Flags

⚠️ gap of 135 min between polls, ending 2026-12-10 07:08 UTC
⚠️ 6 codeshare groups hold two codes of the same airline (distinct flights merged?) e.g. LO155, LY9252, LY9255; LO155, LY9252, LY9255; LO155, LY9252, LY9255
⚠️ forecast issue gap of 180 min

## Polls

1920 collector runs seen (1673 with board changes), 2026-12-10 04:18 → 2026-12-30 04:00 UTC (expected one every 15 min = 96/day). Runs are detected from data/changes + data/adsb; a run that wrote neither is invisible.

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
| 2026-12-29 | 96 | 86 | 96 | 30 | 0 |
| 2026-12-30 | 17 | 16 | 17 | 16 | 0 |

## Sources (data/status.json)

Last run: 2026-12-30T04:00:49Z (1 min ago)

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

- change rows: 44771, flight numbers: 13013, physical flights: 8538
- codeshares: 2667 physical flights carry 7142 codes (max 6 codes on one flight); groups holding two codes of the same airline (suspect merge of distinct flights): 6
- final status seen: 7455 (52 canceled), not final yet: 1083
- scheduled > 6 h before the last poll but never final (left the board without DEPARTED/LANDED/CANCELED): 47 of 7454 (0.6%)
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

Status values (rows): A/CANCELED: 45, A/DELAYED: 345, A/EARLY: 33, A/FINAL: 6712, A/LANDED: 5711, A/LANDING: 6392, A/NOT FINAL: 6245, D/CANCELED: 28, D/DELAYED: 199, D/DEPARTED: 5611, D/EARLY: 28, D/ON TIME: 13422

## Weather & forecast coverage

- LLBG METAR: 965 obs, 12-10 01:20 → 12-30 03:50 UTC, largest gap 60 min
- network METAR: 78117 obs from 92 stations
- forecast: 479 issues, largest gap 180 min


## Q2 · Delay distribution (minutes, actual − scheduled)

| direction   |   count |   mean |   std |   min |   10% |   50% |   90% |   max |
|:------------|--------:|-------:|------:|------:|------:|------:|------:|------:|
| A           |    3717 |    8.3 |  45.1 |  -278 |   -22 |     0 |    41 |   942 |
| D           |    3686 |   34.6 |  42.8 |  -196 |    10 |    25 |    61 |   730 |

## Q3/Q4 · Results on the test period

MAE = mean absolute error in minutes (lower is better); within15 = % predicted within ±15 min; bias > 0 = predicts too late. **B3 board+offset** is the baseline to beat.

|                 |   horizon_h |   MAE |   bias |   within15 |    n |
|:----------------|------------:|------:|-------:|-----------:|-----:|
| B0 on time      |          24 |  29.6 |  -20.7 |       40.6 | 1958 |
| B1 history      |          24 |  21.7 |   -6.8 |       62.4 | 1958 |
| B2 board        |          24 |  29   |  -20.2 |       40.7 | 1958 |
| B3 board+offset |          24 |  21.8 |   -7.5 |       62   | 1958 |
| HGB             |          24 |  21.4 |   -4.5 |       60.3 | 1958 |
| LGBM            |          24 |  21.3 |   -4.9 |       60.7 | 1958 |
| XGB             |          24 |  22.2 |   -2.9 |       56.6 | 1958 |
| B0 on time      |           6 |  30   |  -21.4 |       40.3 | 2063 |
| B1 history      |           6 |  21.9 |   -7.3 |       61.9 | 2063 |
| B2 board        |           6 |  25.5 |  -19.2 |       43.7 | 2063 |
| B3 board+offset |           6 |  18.2 |   -6   |       65   | 2063 |
| HGB             |           6 |  17.7 |   -2.2 |       65   | 2063 |
| LGBM            |           6 |  17.7 |   -2.3 |       65.5 | 2063 |
| XGB             |           6 |  19.3 |   -2.8 |       60.7 | 2063 |
| B0 on time      |           2 |  30   |  -21.4 |       40.3 | 2089 |
| B1 history      |           2 |  21.8 |   -7.3 |       62.2 | 2089 |
| B2 board        |           2 |  21.3 |  -17.6 |       54   | 2089 |
| B3 board+offset |           2 |  14.1 |   -5.2 |       77.2 | 2089 |
| HGB             |           2 |  13.4 |   -3   |       77.8 | 2089 |
| LGBM            |           2 |  13.3 |   -2.9 |       78.3 | 2089 |
| XGB             |           2 |  14.2 |   -3.7 |       76.5 | 2089 |
| B0 on time      |           1 |  30.1 |  -21.5 |       40.2 | 2092 |
| B1 history      |           1 |  21.8 |   -7.4 |       62.4 | 2092 |
| B2 board        |           1 |  19.4 |  -16.2 |       57.2 | 2092 |
| B3 board+offset |           1 |  12.1 |   -4.2 |       80.5 | 2092 |
| HGB             |           1 |  11.5 |   -2   |       82   | 2092 |
| LGBM            |           1 |  11.4 |   -2   |       81.5 | 2092 |
| XGB             |           1 |  12.3 |   -2.8 |       81.6 | 2092 |

![MAE by horizon](mae_by_horizon.png)

## Q5 · What drives the prediction (permutation importance, best model)

Minutes of MAE lost when the feature is shuffled — higher = more useful.

|                    |   24h (LGBM) |   6h (LGBM) |   2h (LGBM) |   1h (LGBM) |
|:-------------------|-------------:|------------:|------------:|------------:|
| board_delay        |         0    |        7.76 |       16.53 |       20.27 |
| direction          |         5    |        3.55 |        1.63 |        3.38 |
| airline            |         1.51 |        0.95 |        0.47 |        0.37 |
| airport            |         0.54 |        0.6  |        0.77 |        0.52 |
| load_2h            |         0.44 |        0.35 |        0.3  |        0.29 |
| ib_status          |         0    |        0.21 |        0.61 |        0.15 |
| rot_slack_min      |         0.08 |        0.07 |        0.19 |        0.14 |
| hist_airline_mean  |         0.03 |        0.14 |        0.2  |        0    |
| hist_route_mean    |         0.07 |        0.22 |        0.05 |        0.02 |
| recent_n           |         0.06 |        0.12 |        0.09 |        0.04 |
| board_says_delayed |         0    |       -0.02 |        0.13 |        0.11 |
| hour               |         0.08 |        0.05 |        0.01 |        0.01 |

## Q6 · Is the 80% interval honest?

Share of test flights inside the predicted 80% range (target: 80). "raw" = quantile models alone; "calibrated" = after conformal widening.

|                                |   24h |   6h |   2h |   1h |
|:-------------------------------|------:|-----:|-----:|-----:|
| raw: inside 80%                |  70.4 | 72.5 | 71.6 | 72.2 |
| raw: median width (min)        |  43.4 | 40.1 | 30.1 | 27   |
| calibrated: inside 80%         |  79   | 80.7 | 79.1 | 81.1 |
| calibrated: median width (min) |  50.1 | 46.2 | 34.5 | 31.7 |

## Q7 · Learning curve (does more data help?)

|   train_days |   n_train |   MAE |
|-------------:|----------:|------:|
|            1 |       379 |  16.2 |
|            2 |       720 |  14.8 |
|            3 |      1117 |  14.2 |
|            5 |      1723 |  12.5 |
|            7 |      2457 |  11.6 |
|           14 |      4879 |  11.5 |

![Learning curve](learning_curve.png)

## Notes

- 24h: train 11.12–24.12 (4561), test 24.12–30.12 (1958)
- 6h: train 10.12–23.12 (4809), test 23.12–30.12 (2063)
- 2h: train 10.12–23.12 (4868), test 23.12–30.12 (2089)
- 1h: train 10.12–23.12 (4879), test 23.12–30.12 (2092)