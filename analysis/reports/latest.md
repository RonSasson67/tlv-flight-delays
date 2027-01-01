# Delay prediction report — 2027-01-01 04:01 UTC

- polls: 1834, 10.12 04:18 → 01.01 04:00 UTC
- physical flights: 9193 (2861 with codeshares), labelled: 8185, canceled: 60
- models available: HGB, LGBM, XGB

# Data quality — 2027-01-01 04:01 UTC

Data: `/home/runner/work/tlv-flight-delays/tlv-flight-delays/data`

## Flags

⚠️ gap of 135 min between polls, ending 2026-12-10 07:08 UTC
⚠️ 7 codeshare groups hold two codes of the same airline (distinct flights merged?) e.g. LO155, LY9252, LY9255; LO155, LY9252, LY9255; LO155, LY9252, LY9255
⚠️ forecast issue gap of 180 min

## Polls

2112 collector runs seen (1834 with board changes), 2026-12-10 04:18 → 2027-01-01 04:00 UTC (expected one every 15 min = 96/day). Runs are detected from data/changes + data/adsb; a run that wrote neither is invisible.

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
| 2026-12-30 | 96 | 79 | 96 | 16 | 0 |
| 2026-12-31 | 96 | 84 | 96 | 16 | 0 |
| 2027-01-01 | 17 | 14 | 17 | 15 | 0 |

## Sources (data/status.json)

Last run: 2027-01-01T04:00:47Z (1 min ago)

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

- change rows: 49214, flight numbers: 13988, physical flights: 9193
- codeshares: 2861 physical flights carry 7656 codes (max 6 codes on one flight); groups holding two codes of the same airline (suspect merge of distinct flights): 7
- final status seen: 8245 (60 canceled), not final yet: 948
- scheduled > 6 h before the last poll but never final (left the board without DEPARTED/LANDED/CANCELED): 50 of 8232 (0.6%)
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

Status values (rows): A/CANCELED: 50, A/DELAYED: 369, A/EARLY: 35, A/FINAL: 7360, A/LANDED: 6315, A/LANDING: 7044, A/NOT FINAL: 6745, D/CANCELED: 33, D/DELAYED: 216, D/DEPARTED: 6222, D/EARLY: 31, D/ON TIME: 14794

## Weather & forecast coverage

- LLBG METAR: 1061 obs, 12-10 01:20 → 01-01 03:50 UTC, largest gap 60 min
- network METAR: 86264 obs from 94 stations
- forecast: 527 issues, largest gap 180 min


## Q2 · Delay distribution (minutes, actual − scheduled)

| direction   |   count |   mean |   std |   min |   10% |   50% |   90% |   max |
|:------------|--------:|-------:|------:|------:|------:|------:|------:|------:|
| A           |    4105 |    7.4 |  45.1 |  -278 |   -23 |    -1 |  40   |   942 |
| D           |    4080 |   34.2 |  41.3 |  -196 |    11 |    25 |  60.1 |   730 |

## Q3/Q4 · Results on the test period

MAE = mean absolute error in minutes (lower is better); within15 = % predicted within ±15 min; bias > 0 = predicts too late. **B3 board+offset** is the baseline to beat.

|                 |   horizon_h |   MAE |   bias |   within15 |    n |
|:----------------|------------:|------:|-------:|-----------:|-----:|
| B0 on time      |          24 |  27.9 |  -16.7 |       37.7 | 2190 |
| B1 history      |          24 |  19.8 |   -2.5 |       60.9 | 2190 |
| B2 board        |          24 |  27.5 |  -16.4 |       37.8 | 2190 |
| B3 board+offset |          24 |  20.2 |   -3.1 |       59.7 | 2190 |
| HGB             |          24 |  19.7 |   -0.7 |       59   | 2190 |
| LGBM            |          24 |  19.8 |   -0.6 |       59.2 | 2190 |
| XGB             |          24 |  20.4 |    0.7 |       55.3 | 2190 |
| B0 on time      |           6 |  28.3 |  -17.3 |       38.2 | 2299 |
| B1 history      |           6 |  20.2 |   -3.2 |       60.8 | 2299 |
| B2 board        |           6 |  25.3 |  -17.1 |       41.8 | 2299 |
| B3 board+offset |           6 |  18.1 |   -3.8 |       63.5 | 2299 |
| HGB             |           6 |  17.8 |   -0.8 |       62.7 | 2299 |
| LGBM            |           6 |  17.8 |   -0.9 |       63   | 2299 |
| XGB             |           6 |  18.5 |    0   |       59.5 | 2299 |
| B0 on time      |           2 |  28.1 |  -17.2 |       38.3 | 2322 |
| B1 history      |           2 |  20.1 |   -3   |       60.9 | 2322 |
| B2 board        |           2 |  20.6 |  -16.3 |       54   | 2322 |
| B3 board+offset |           2 |  13.4 |   -4   |       77.8 | 2322 |
| HGB             |           2 |  12.8 |   -1.9 |       77.6 | 2322 |
| LGBM            |           2 |  12.7 |   -1.8 |       77.5 | 2322 |
| XGB             |           2 |  13.4 |   -1.8 |       76.4 | 2322 |
| B0 on time      |           1 |  28.1 |  -17.3 |       38.3 | 2332 |
| B1 history      |           1 |  20.1 |   -3   |       60.8 | 2332 |
| B2 board        |           1 |  18.7 |  -15.2 |       57.5 | 2332 |
| B3 board+offset |           1 |  11.4 |   -3.4 |       81.7 | 2332 |
| HGB             |           1 |  10.8 |   -1.6 |       83.1 | 2332 |
| LGBM            |           1 |  10.7 |   -1.6 |       82.8 | 2332 |
| XGB             |           1 |  11.4 |   -1.5 |       81.7 | 2332 |

![MAE by horizon](mae_by_horizon.png)

## Q5 · What drives the prediction (permutation importance, best model)

Minutes of MAE lost when the feature is shuffled — higher = more useful.

|                    |   24h (HGB) |   6h (LGBM) |   2h (LGBM) |   1h (LGBM) |
|:-------------------|------------:|------------:|------------:|------------:|
| board_delay        |        0    |        4.38 |       14.68 |       18.68 |
| direction          |        5.42 |        3.3  |        1.21 |        2.6  |
| airline            |        1.39 |        1.07 |        0.53 |        0.38 |
| airport            |        0.72 |        0.45 |        0.72 |        0.51 |
| ib_status          |        0    |        0.48 |        0.97 |        0.29 |
| load_2h            |        0.41 |        0.36 |        0.28 |        0.36 |
| hist_airline_mean  |        0.14 |        0.21 |        0.23 |        0.06 |
| rot_slack_min      |        0.07 |        0.06 |        0.2  |        0.16 |
| hist_route_mean    |        0.08 |        0.18 |        0.03 |        0.03 |
| board_says_delayed |        0    |       -0.01 |        0.09 |        0.16 |
| recent_n           |        0.02 |        0.04 |        0.07 |        0.04 |
| hour               |        0.05 |        0.07 |        0.02 |        0.01 |

## Q6 · Is the 80% interval honest?

Share of test flights inside the predicted 80% range (target: 80). "raw" = quantile models alone; "calibrated" = after conformal widening.

|                                |   24h |   6h |   2h |   1h |
|:-------------------------------|------:|-----:|-----:|-----:|
| raw: inside 80%                |  65.1 | 68.5 | 69.3 | 72   |
| raw: median width (min)        |  41.6 | 41   | 28.6 | 24.9 |
| calibrated: inside 80%         |  76.1 | 73   | 76.1 | 81.1 |
| calibrated: median width (min) |  49.2 | 43.9 | 31.5 | 29.4 |

## Q7 · Learning curve (does more data help?)

|   train_days |   n_train |   MAE |
|-------------:|----------:|------:|
|            1 |       416 |  14.5 |
|            2 |       818 |  12.8 |
|            3 |      1158 |  12.3 |
|            5 |      1963 |  11.7 |
|            7 |      2436 |  11.2 |
|           14 |      4942 |  10.8 |

![Learning curve](learning_curve.png)

## Notes

- 24h: train 11.12–25.12 (5109), test 25.12–01.01 (2190)
- 6h: train 10.12–25.12 (5354), test 25.12–01.01 (2299)
- 2h: train 10.12–25.12 (5416), test 25.12–01.01 (2322)
- 1h: train 10.12–25.12 (5420), test 25.12–01.01 (2332)