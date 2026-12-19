# Delay prediction report — 2026-12-19 04:09 UTC

- polls: 746, 10.12 04:18 → 19.12 04:00 UTC
- physical flights: 4702 (1451 with codeshares), labelled: 3611, canceled: 25
- models available: HGB, LGBM, XGB

# Data quality — 2026-12-19 04:09 UTC

Data: `/home/runner/work/tlv-flight-delays/tlv-flight-delays/data`

## Flags

⚠️ gap of 135 min between polls, ending 2026-12-10 07:08 UTC
⚠️ 4 codeshare groups hold two codes of the same airline (distinct flights merged?) e.g. LO155, LY9252, LY9255; LO155, LY9252, LY9255; EY596, EY610, LY9606, LY9613
⚠️ forecast issue gap of 180 min

## Polls

865 collector runs seen (746 with board changes), 2026-12-10 04:18 → 2026-12-19 04:00 UTC (expected one every 15 min = 96/day). Runs are detected from data/changes + data/adsb; a run that wrote neither is invisible.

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
| 2026-12-19 | 17 | 16 | 17 | 16 | 0 |

## Sources (data/status.json)

Last run: 2026-12-19T04:00:44Z (9 min ago)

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

- change rows: 21745, flight numbers: 7132, physical flights: 4702
- codeshares: 1451 physical flights carry 3881 codes (max 5 codes on one flight); groups holding two codes of the same airline (suspect merge of distinct flights): 4
- final status seen: 3636 (25 canceled), not final yet: 1066
- scheduled > 6 h before the last poll but never final (left the board without DEPARTED/LANDED/CANCELED): 26 of 3638 (0.7%)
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

Status values (rows): A/CANCELED: 24, A/DELAYED: 120, A/EARLY: 19, A/FINAL: 3368, A/LANDED: 2764, A/LANDING: 2858, A/NOT FINAL: 3276, D/CANCELED: 13, D/DELAYED: 89, D/DEPARTED: 2726, D/EARLY: 6, D/ON TIME: 6482

## Weather & forecast coverage

- LLBG METAR: 438 obs, 12-10 01:20 → 12-19 03:50 UTC, largest gap 30 min
- network METAR: 35173 obs from 90 stations
- forecast: 215 issues, largest gap 180 min


## Q2 · Delay distribution (minutes, actual − scheduled)

| direction   |   count |   mean |   std |   min |   10% |   50% |   90% |   max |
|:------------|--------:|-------:|------:|------:|------:|------:|------:|------:|
| A           |    1812 |    6.9 |  37.1 |  -119 |   -21 |    -1 |    38 |   590 |
| D           |    1799 |   35.3 |  42.7 |  -196 |    11 |    27 |    60 |   609 |

## Q3/Q4 · Results on the test period

MAE = mean absolute error in minutes (lower is better); within15 = % predicted within ±15 min; bias > 0 = predicts too late. **B3 board+offset** is the baseline to beat.

|                 |   horizon_h |   MAE |   bias |   within15 |   n |
|:----------------|------------:|------:|-------:|-----------:|----:|
| B0 on time      |          24 |  32.1 |  -24.6 |       32.6 | 822 |
| B1 history      |          24 |  22.6 |  -10.7 |       58.8 | 822 |
| B2 board        |          24 |  31.8 |  -24.4 |       32.7 | 822 |
| B3 board+offset |          24 |  23   |  -13.3 |       57.7 | 822 |
| HGB             |          24 |  22   |  -10.4 |       57.5 | 822 |
| LGBM            |          24 |  22.2 |  -10.5 |       56.6 | 822 |
| XGB             |          24 |  21.9 |   -9.5 |       58   | 822 |
| B0 on time      |           6 |  32   |  -24.7 |       33.6 | 925 |
| B1 history      |           6 |  22.2 |  -11.1 |       59.5 | 925 |
| B2 board        |           6 |  28.6 |  -22.8 |       36.9 | 925 |
| B3 board+offset |           6 |  19.7 |  -10.7 |       61.4 | 925 |
| HGB             |           6 |  20   |   -9.8 |       60.8 | 925 |
| LGBM            |           6 |  20   |  -10.1 |       61.3 | 925 |
| XGB             |           6 |  20.6 |   -9.9 |       59.9 | 925 |
| B0 on time      |           2 |  31.7 |  -24.4 |       33.8 | 955 |
| B1 history      |           2 |  21.8 |  -10.9 |       59.8 | 955 |
| B2 board        |           2 |  23.4 |  -19   |       49.3 | 955 |
| B3 board+offset |           2 |  14.6 |   -7.5 |       75.8 | 955 |
| HGB             |           2 |  14.4 |   -6.6 |       75.7 | 955 |
| LGBM            |           2 |  14.4 |   -6.7 |       75.6 | 955 |
| XGB             |           2 |  15.6 |   -7.3 |       73.3 | 955 |
| B0 on time      |           1 |  31.7 |  -24.4 |       33.8 | 955 |
| B1 history      |           1 |  21.8 |  -11   |       59.9 | 955 |
| B2 board        |           1 |  21.6 |  -17.2 |       53.1 | 955 |
| B3 board+offset |           1 |  12.7 |   -6.2 |       80.1 | 955 |
| HGB             |           1 |  12.5 |   -6.1 |       80.4 | 955 |
| LGBM            |           1 |  12.6 |   -6   |       80.6 | 955 |
| XGB             |           1 |  13.6 |   -6.4 |       78.4 | 955 |

![MAE by horizon](mae_by_horizon.png)

## Q5 · What drives the prediction (permutation importance, best model)

Minutes of MAE lost when the feature is shuffled — higher = more useful.

|                    |   24h (XGB) |   6h (LGBM) |   2h (LGBM) |   1h (HGB) |
|:-------------------|------------:|------------:|------------:|-----------:|
| board_delay        |        0    |        2.74 |       12.74 |      16.46 |
| direction          |        5.99 |        4.76 |        2.24 |       3.57 |
| airline            |        2.14 |        1.29 |        0.63 |       0.69 |
| ib_status          |        0    |        0.06 |        1.01 |       0.77 |
| hist_airline_mean  |        0.06 |        0.28 |        0.6  |       0.43 |
| airport            |        0.9  |        0.1  |        0.11 |       0.12 |
| hist_route_mean    |        0.05 |        0.29 |        0.17 |       0.24 |
| load_2h            |        0.12 |        0.19 |        0.18 |       0.2  |
| board_says_delayed |        0    |        0    |        0.22 |       0.2  |
| rot_slack_min      |        0.05 |        0.03 |        0.14 |       0.12 |
| fc_wind_speed_10m  |        0.13 |        0.05 |        0.03 |       0.01 |
| fc_visibility      |        0.05 |        0.02 |        0.04 |       0.05 |

## Q6 · Is the 80% interval honest?

Share of test flights inside the predicted 80% range (target: 80). "raw" = quantile models alone; "calibrated" = after conformal widening.

|                                |   24h |   6h |   2h |   1h |
|:-------------------------------|------:|-----:|-----:|-----:|
| raw: inside 80%                |  63.3 | 62.4 | 65.4 | 65.8 |
| raw: median width (min)        |  37.5 | 34.2 | 28.7 | 24.8 |
| calibrated: inside 80%         |  75.1 | 73.2 | 76.5 | 77.2 |
| calibrated: median width (min) |  46.7 | 43.2 | 34.6 | 29.9 |

## Q7 · Learning curve (does more data help?)

|   train_days |   n_train |   MAE |
|-------------:|----------:|------:|
|            1 |       354 |  16.1 |
|            2 |       735 |  15.1 |
|            3 |      1162 |  13.8 |
|            5 |      1678 |  13.6 |

![Learning curve](learning_curve.png)

## Notes

- 24h: train 11.12–16.12 (1915), test 16.12–19.12 (822)
- 6h: train 10.12–16.12 (2159), test 16.12–19.12 (925)
- 2h: train 10.12–16.12 (2213), test 16.12–19.12 (955)
- 1h: train 10.12–16.12 (2226), test 16.12–19.12 (955)