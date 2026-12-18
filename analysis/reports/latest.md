# Delay prediction report — 2026-12-18 04:10 UTC

- polls: 661, 10.12 04:18 → 18.12 04:00 UTC
- physical flights: 4318 (1329 with codeshares), labelled: 3360, canceled: 24
- models available: HGB, LGBM, XGB

# Data quality — 2026-12-18 04:10 UTC

Data: `/home/runner/work/tlv-flight-delays/tlv-flight-delays/data`

## Flags

⚠️ gap of 135 min between polls, ending 2026-12-10 07:08 UTC
⚠️ 4 codeshare groups hold two codes of the same airline (distinct flights merged?) e.g. LO155, LY9252, LY9255; LO155, LY9252, LY9255; EY596, EY610, LY9606, LY9613
⚠️ forecast issue gap of 180 min

## Polls

770 collector runs seen (661 with board changes), 2026-12-10 04:18 → 2026-12-18 04:00 UTC (expected one every 15 min = 96/day). Runs are detected from data/changes + data/adsb; a run that wrote neither is invisible.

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
| 2026-12-18 | 17 | 16 | 17 | 16 | 0 |

## Sources (data/status.json)

Last run: 2026-12-18T04:00:48Z (10 min ago)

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

- change rows: 20242, flight numbers: 6539, physical flights: 4318
- codeshares: 1329 physical flights carry 3550 codes (max 5 codes on one flight); groups holding two codes of the same airline (suspect merge of distinct flights): 4
- final status seen: 3384 (24 canceled), not final yet: 934
- scheduled > 6 h before the last poll but never final (left the board without DEPARTED/LANDED/CANCELED): 24 of 3336 (0.7%)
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

Status values (rows): A/CANCELED: 24, A/DELAYED: 116, A/EARLY: 15, A/FINAL: 3153, A/LANDED: 2580, A/LANDING: 2642, A/NOT FINAL: 2969, D/CANCELED: 11, D/DELAYED: 84, D/DEPARTED: 2535, D/EARLY: 6, D/ON TIME: 6107

## Weather & forecast coverage

- LLBG METAR: 390 obs, 12-10 01:20 → 12-18 03:50 UTC, largest gap 30 min
- network METAR: 31058 obs from 89 stations
- forecast: 191 issues, largest gap 180 min


## Q2 · Delay distribution (minutes, actual − scheduled)

| direction   |   count |   mean |   std |   min |   10% |   50% |   90% |   max |
|:------------|--------:|-------:|------:|------:|------:|------:|------:|------:|
| A           |    1691 |    7   |  37.6 |   -59 |   -21 |    -1 |  38   |   590 |
| D           |    1669 |   35.3 |  42.9 |  -196 |    11 |    27 |  59.2 |   609 |

## Q3/Q4 · Results on the test period

MAE = mean absolute error in minutes (lower is better); within15 = % predicted within ±15 min; bias > 0 = predicts too late. **B3 board+offset** is the baseline to beat.

|                 |   horizon_h |   MAE |   bias |   within15 |   n |
|:----------------|------------:|------:|-------:|-----------:|----:|
| B0 on time      |          24 |  32.8 |  -25.7 |       33.4 | 751 |
| B1 history      |          24 |  23.5 |  -12.1 |       57.8 | 751 |
| B2 board        |          24 |  32.5 |  -25.5 |       33.7 | 751 |
| B3 board+offset |          24 |  23.4 |  -14.6 |       59.4 | 751 |
| HGB             |          24 |  23   |  -12.2 |       56.9 | 751 |
| LGBM            |          24 |  22.9 |  -12.1 |       56.2 | 751 |
| XGB             |          24 |  22.7 |  -11.7 |       57.8 | 751 |
| B0 on time      |           6 |  32   |  -24.9 |       32.5 | 850 |
| B1 history      |           6 |  22.2 |  -10.8 |       60.2 | 850 |
| B2 board        |           6 |  28.6 |  -22.7 |       35.3 | 850 |
| B3 board+offset |           6 |  18.9 |  -10.1 |       64.1 | 850 |
| HGB             |           6 |  19.8 |   -9.5 |       60.7 | 850 |
| LGBM            |           6 |  19.7 |   -9.1 |       60.7 | 850 |
| XGB             |           6 |  21   |   -9.5 |       59.3 | 850 |
| B0 on time      |           2 |  31.6 |  -24.5 |       32.9 | 875 |
| B1 history      |           2 |  21.8 |  -10.7 |       60.6 | 875 |
| B2 board        |           2 |  23.8 |  -19.1 |       47.4 | 875 |
| B3 board+offset |           2 |  14.3 |   -7.1 |       77.8 | 875 |
| HGB             |           2 |  14.3 |   -6.3 |       74.9 | 875 |
| LGBM            |           2 |  14.4 |   -6.4 |       75.1 | 875 |
| XGB             |           2 |  15.8 |   -6.5 |       72   | 875 |
| B0 on time      |           1 |  31.5 |  -24.4 |       33.2 | 880 |
| B1 history      |           1 |  21.7 |  -10.5 |       60.7 | 880 |
| B2 board        |           1 |  21.7 |  -17   |       51   | 880 |
| B3 board+offset |           1 |  12.1 |   -5   |       82.2 | 880 |
| HGB             |           1 |  12.2 |   -5.9 |       81   | 880 |
| LGBM            |           1 |  12.4 |   -6.2 |       81   | 880 |
| XGB             |           1 |  13.5 |   -6.2 |       79.3 | 880 |

![MAE by horizon](mae_by_horizon.png)

## Q5 · What drives the prediction (permutation importance, best model)

Minutes of MAE lost when the feature is shuffled — higher = more useful.

|                    |   24h (XGB) |   6h (LGBM) |   2h (HGB) |   1h (HGB) |
|:-------------------|------------:|------------:|-----------:|-----------:|
| board_delay        |        0    |        2.9  |      12.61 |      16.49 |
| direction          |        6.14 |        5.4  |       1.37 |       2.9  |
| airline            |        1.94 |        0.95 |       0.43 |       0.61 |
| ib_status          |        0    |        0.08 |       2.18 |       1.22 |
| airport            |        1.3  |        0.2  |       0.12 |       0.08 |
| hist_airline_mean  |        0.09 |        0.26 |       0.53 |       0.31 |
| load_2h            |        0.1  |        0.16 |       0.23 |       0.21 |
| hist_route_mean    |        0.04 |        0.26 |       0.19 |       0.18 |
| board_says_delayed |        0    |        0    |       0.31 |       0.19 |
| rot_slack_min      |        0.02 |        0.02 |       0.12 |       0.14 |
| hist_airline_n     |        0.01 |        0.13 |       0.02 |       0.04 |
| country            |       -0    |        0.08 |       0    |       0.04 |

## Q6 · Is the 80% interval honest?

Share of test flights inside the predicted 80% range (target: 80). "raw" = quantile models alone; "calibrated" = after conformal widening.

|                                |   24h |   6h |   2h |   1h |
|:-------------------------------|------:|-----:|-----:|-----:|
| raw: inside 80%                |  57.7 | 61.2 | 65   | 66.1 |
| raw: median width (min)        |  32.9 | 31.9 | 27.8 | 23.3 |
| calibrated: inside 80%         |  72.8 | 77.1 | 79.3 | 81.1 |
| calibrated: median width (min) |  43   | 42.4 | 34.8 | 30.9 |

## Q7 · Learning curve (does more data help?)

|   train_days |   n_train |   MAE |
|-------------:|----------:|------:|
|            1 |       357 |  15.9 |
|            2 |       754 |  15   |
|            3 |      1194 |  13.7 |
|            5 |      1695 |  12.4 |

![Learning curve](learning_curve.png)

## Notes

- 24h: train 11.12–16.12 (1737), test 16.12–18.12 (751)
- 6h: train 10.12–16.12 (1983), test 16.12–18.12 (850)
- 2h: train 10.12–15.12 (2042), test 15.12–18.12 (875)
- 1h: train 10.12–15.12 (2050), test 15.12–18.12 (880)