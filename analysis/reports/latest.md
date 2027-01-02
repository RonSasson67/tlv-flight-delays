# Delay prediction report — 2027-01-02 04:01 UTC

- polls: 1927, 10.12 04:18 → 02.01 04:00 UTC
- physical flights: 9583 (2991 with codeshares), labelled: 8407, canceled: 162
- models available: HGB, LGBM, XGB

# Data quality — 2027-01-02 04:01 UTC

Data: `/home/runner/work/tlv-flight-delays/tlv-flight-delays/data`

## Flags

⚠️ gap of 135 min between polls, ending 2026-12-10 07:08 UTC
⚠️ 7 codeshare groups hold two codes of the same airline (distinct flights merged?) e.g. LO155, LY9252, LY9255; LO155, LY9252, LY9255; LO155, LY9252, LY9255
⚠️ forecast issue gap of 180 min

## Polls

2206 collector runs seen (1927 with board changes), 2026-12-10 04:18 → 2027-01-02 04:00 UTC (expected one every 15 min = 96/day). Runs are detected from data/changes + data/adsb; a run that wrote neither is invisible.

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
| 2027-01-01 | 96 | 92 | 96 | 16 | 0 |
| 2027-01-02 | 15 | 15 | 17 | 30 | 0 |

## Sources (data/status.json)

Last run: 2027-01-02T04:00:43Z (1 min ago)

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

- change rows: 50759, flight numbers: 14599, physical flights: 9583
- codeshares: 2991 physical flights carry 8007 codes (max 5 codes on one flight); groups holding two codes of the same airline (suspect merge of distinct flights): 7
- final status seen: 8569 (162 canceled), not final yet: 1014
- scheduled > 6 h before the last poll but never final (left the board without DEPARTED/LANDED/CANCELED): 52 of 8518 (0.6%)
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

Status values (rows): A/CANCELED: 113, A/DELAYED: 377, A/EARLY: 36, A/FINAL: 7538, A/LANDED: 6476, A/LANDING: 7229, A/NOT FINAL: 7047, D/CANCELED: 104, D/DELAYED: 224, D/DEPARTED: 6391, D/EARLY: 34, D/ON TIME: 15190

## Weather & forecast coverage

- LLBG METAR: 1109 obs, 12-10 01:20 → 01-02 03:50 UTC, largest gap 60 min
- network METAR: 90206 obs from 96 stations
- forecast: 551 issues, largest gap 180 min


## Q2 · Delay distribution (minutes, actual − scheduled)

| direction   |   count |   mean |   std |   min |   10% |   50% |   90% |   max |
|:------------|--------:|-------:|------:|------:|------:|------:|------:|------:|
| A           |    4212 |    7.2 |  44.8 |  -278 |   -23 |    -1 |    40 |   942 |
| D           |    4195 |   34.1 |  41.1 |  -196 |    11 |    25 |    60 |   730 |

## Q3/Q4 · Results on the test period

MAE = mean absolute error in minutes (lower is better); within15 = % predicted within ±15 min; bias > 0 = predicts too late. **B3 board+offset** is the baseline to beat.

|                 |   horizon_h |   MAE |   bias |   within15 |    n |
|:----------------|------------:|------:|-------:|-----------:|-----:|
| B0 on time      |          24 |  28.1 |  -16.9 |       36.4 | 2257 |
| B1 history      |          24 |  19.5 |   -3   |       61.7 | 2257 |
| B2 board        |          24 |  27.7 |  -16.7 |       36.4 | 2257 |
| B3 board+offset |          24 |  20   |   -3.7 |       60.4 | 2257 |
| HGB             |          24 |  19.2 |   -1.8 |       59.9 | 2257 |
| LGBM            |          24 |  19.3 |   -1.6 |       59.6 | 2257 |
| XGB             |          24 |  19.9 |   -0.6 |       56.8 | 2257 |
| B0 on time      |           6 |  27.9 |  -16.6 |       37.2 | 2363 |
| B1 history      |           6 |  19.7 |   -2.3 |       60.9 | 2363 |
| B2 board        |           6 |  25.1 |  -17   |       41.1 | 2363 |
| B3 board+offset |           6 |  17.7 |   -3.5 |       63.9 | 2363 |
| HGB             |           6 |  17.1 |   -1   |       63.5 | 2363 |
| LGBM            |           6 |  17.2 |   -1.1 |       63.5 | 2363 |
| XGB             |           6 |  17.9 |   -0.3 |       60.5 | 2363 |
| B0 on time      |           2 |  28.1 |  -16.8 |       37.3 | 2388 |
| B1 history      |           2 |  19.8 |   -2.5 |       61   | 2388 |
| B2 board        |           2 |  20.7 |  -16.3 |       53   | 2388 |
| B3 board+offset |           2 |  13.2 |   -3.8 |       77.5 | 2388 |
| HGB             |           2 |  12.5 |   -2   |       77.4 | 2388 |
| LGBM            |           2 |  12.6 |   -1.9 |       77.4 | 2388 |
| XGB             |           2 |  13.2 |   -1.6 |       76   | 2388 |
| B0 on time      |           1 |  28   |  -16.8 |       37.4 | 2392 |
| B1 history      |           1 |  19.8 |   -2.5 |       61.2 | 2392 |
| B2 board        |           1 |  18.6 |  -14.9 |       57.1 | 2392 |
| B3 board+offset |           1 |  11.2 |   -3   |       82.2 | 2392 |
| HGB             |           1 |  10.5 |   -1.6 |       83.2 | 2392 |
| LGBM            |           1 |  10.5 |   -1.5 |       82.8 | 2392 |
| XGB             |           1 |  11.2 |   -1.3 |       81.4 | 2392 |

![MAE by horizon](mae_by_horizon.png)

## Q5 · What drives the prediction (permutation importance, best model)

Minutes of MAE lost when the feature is shuffled — higher = more useful.

|                    |   24h (HGB) |   6h (HGB) |   2h (HGB) |   1h (HGB) |
|:-------------------|------------:|-----------:|-----------:|-----------:|
| board_delay        |        0    |       4.13 |      14.76 |      18.81 |
| direction          |        5.93 |       1.78 |       1.38 |       2.06 |
| ib_status          |        0    |       1.99 |       1.02 |       0.89 |
| airline            |        1.4  |       1    |       0.44 |       0.36 |
| airport            |        0.69 |       0.5  |       0.76 |       0.52 |
| load_2h            |        0.32 |       0.39 |       0.36 |       0.35 |
| hist_airline_mean  |        0.09 |       0.27 |       0.31 |       0.09 |
| hist_route_mean    |        0.11 |       0.18 |       0.04 |       0.04 |
| rot_slack_min      |        0.03 |       0.02 |       0.17 |       0.11 |
| board_says_delayed |        0    |       0    |       0.11 |       0.11 |
| hour               |        0.06 |       0.05 |       0.03 |       0.03 |
| country            |        0.06 |       0.04 |       0.02 |       0    |

## Q6 · Is the 80% interval honest?

Share of test flights inside the predicted 80% range (target: 80). "raw" = quantile models alone; "calibrated" = after conformal widening.

|                                |   24h |   6h |   2h |   1h |
|:-------------------------------|------:|-----:|-----:|-----:|
| raw: inside 80%                |  65.9 | 68.1 | 69.2 | 71.4 |
| raw: median width (min)        |  41.3 | 39.3 | 27.6 | 24.9 |
| calibrated: inside 80%         |  78.7 | 75.4 | 77.2 | 81.1 |
| calibrated: median width (min) |  51.2 | 44.3 | 31.3 | 29.1 |

## Q7 · Learning curve (does more data help?)

|   train_days |   n_train |   MAE |
|-------------:|----------:|------:|
|            1 |       344 |  14.3 |
|            2 |       764 |  12.2 |
|            3 |      1131 |  11.9 |
|            5 |      1885 |  11.5 |
|            7 |      2437 |  11   |
|           14 |      4942 |  10.6 |

![Learning curve](learning_curve.png)

## Notes

- 24h: train 11.12–26.12 (5264), test 26.12–01.01 (2257)
- 6h: train 10.12–26.12 (5512), test 26.12–01.01 (2363)
- 2h: train 10.12–25.12 (5572), test 25.12–01.01 (2388)
- 1h: train 10.12–25.12 (5582), test 25.12–01.01 (2392)