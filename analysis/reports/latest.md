# Delay prediction report — 2026-12-26 04:01 UTC

- polls: 1333, 10.12 04:18 → 26.12 04:00 UTC
- physical flights: 7154 (2230 with codeshares), labelled: 6058, canceled: 41
- models available: HGB, LGBM, XGB

# Data quality — 2026-12-26 04:01 UTC

Data: `/home/runner/work/tlv-flight-delays/tlv-flight-delays/data`

## Flags

⚠️ gap of 135 min between polls, ending 2026-12-10 07:08 UTC
⚠️ 3 codeshare groups hold two codes of the same airline (distinct flights merged?) e.g. LO155, LY9252, LY9255; LO155, LY9252, LY9255; LO155, LY9252, LY9255
⚠️ forecast issue gap of 180 min

## Polls

1536 collector runs seen (1333 with board changes), 2026-12-10 04:18 → 2026-12-26 04:00 UTC (expected one every 15 min = 96/day). Runs are detected from data/changes + data/adsb; a run that wrote neither is invisible.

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
| 2026-12-26 | 17 | 14 | 17 | 15 | 0 |

## Sources (data/status.json)

Last run: 2026-12-26T04:00:49Z (1 min ago)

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

- change rows: 36753, flight numbers: 10884, physical flights: 7154
- codeshares: 2230 physical flights carry 5960 codes (max 5 codes on one flight); groups holding two codes of the same airline (suspect merge of distinct flights): 3
- final status seen: 6099 (41 canceled), not final yet: 1055
- scheduled > 6 h before the last poll but never final (left the board without DEPARTED/LANDED/CANCELED): 44 of 6119 (0.7%)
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

Status values (rows): A/CANCELED: 39, A/DELAYED: 301, A/EARLY: 31, A/FINAL: 5522, A/LANDED: 4660, A/LANDING: 5154, A/NOT FINAL: 5167, D/CANCELED: 20, D/DELAYED: 165, D/DEPARTED: 4588, D/EARLY: 27, D/ON TIME: 11079

## Weather & forecast coverage

- LLBG METAR: 773 obs, 12-10 01:20 → 12-26 03:50 UTC, largest gap 60 min
- network METAR: 62615 obs from 91 stations
- forecast: 383 issues, largest gap 180 min


## Q2 · Delay distribution (minutes, actual − scheduled)

| direction   |   count |   mean |   std |   min |   10% |   50% |   90% |   max |
|:------------|--------:|-------:|------:|------:|------:|------:|------:|------:|
| A           |    3039 |    9.5 |  44.5 |  -278 |   -20 |     1 |    43 |   942 |
| D           |    3019 |   34.8 |  42   |  -196 |    11 |    26 |    62 |   609 |

## Q3/Q4 · Results on the test period

MAE = mean absolute error in minutes (lower is better); within15 = % predicted within ±15 min; bias > 0 = predicts too late. **B3 board+offset** is the baseline to beat.

|                 |   horizon_h |   MAE |   bias |   within15 |    n |
|:----------------|------------:|------:|-------:|-----------:|-----:|
| B0 on time      |          24 |  30.6 |  -25.7 |       40.7 | 1554 |
| B1 history      |          24 |  22.2 |  -12.2 |       65   | 1554 |
| B2 board        |          24 |  30.3 |  -25.3 |       40.7 | 1554 |
| B3 board+offset |          24 |  22.6 |  -12.5 |       63.4 | 1554 |
| HGB             |          24 |  21.4 |  -11.3 |       64.6 | 1554 |
| LGBM            |          24 |  21.5 |  -11.5 |       64.5 | 1554 |
| XGB             |          24 |  21.8 |   -9.4 |       61.2 | 1554 |
| B0 on time      |           6 |  30.2 |  -25.2 |       41.1 | 1659 |
| B1 history      |           6 |  22   |  -11.8 |       64   | 1659 |
| B2 board        |           6 |  26.1 |  -21.7 |       44.1 | 1659 |
| B3 board+offset |           6 |  18.4 |   -9.5 |       66.9 | 1659 |
| HGB             |           6 |  17.3 |   -7.5 |       68.4 | 1659 |
| LGBM            |           6 |  17.4 |   -7.5 |       67.8 | 1659 |
| XGB             |           6 |  19   |   -8.3 |       65.2 | 1659 |
| B0 on time      |           2 |  30.1 |  -25.2 |       41.3 | 1684 |
| B1 history      |           2 |  22   |  -11.6 |       63.7 | 1684 |
| B2 board        |           2 |  21.6 |  -18.6 |       54.7 | 1684 |
| B3 board+offset |           2 |  14.2 |   -6.9 |       77.7 | 1684 |
| HGB             |           2 |  13.2 |   -5.4 |       78.5 | 1684 |
| LGBM            |           2 |  13.3 |   -5.9 |       78.9 | 1684 |
| XGB             |           2 |  14.7 |   -6.7 |       76.4 | 1684 |
| B0 on time      |           1 |  30.1 |  -25.2 |       41.3 | 1689 |
| B1 history      |           1 |  22   |  -11.6 |       63.6 | 1689 |
| B2 board        |           1 |  19.3 |  -16.5 |       58.1 | 1689 |
| B3 board+offset |           1 |  12.1 |   -5.2 |       81.5 | 1689 |
| HGB             |           1 |  11.5 |   -3.9 |       82.2 | 1689 |
| LGBM            |           1 |  11.4 |   -4.2 |       81.9 | 1689 |
| XGB             |           1 |  12.6 |   -4.9 |       81.1 | 1689 |

![MAE by horizon](mae_by_horizon.png)

## Q5 · What drives the prediction (permutation importance, best model)

Minutes of MAE lost when the feature is shuffled — higher = more useful.

|                    |   24h (HGB) |   6h (HGB) |   2h (HGB) |   1h (LGBM) |
|:-------------------|------------:|-----------:|-----------:|------------:|
| board_delay        |        0    |       7.59 |      15.16 |       19.27 |
| direction          |        4.22 |       2.02 |       0.94 |        2.74 |
| airline            |        1.57 |       1.05 |       0.47 |        0.26 |
| ib_status          |        0    |       0.68 |       1.45 |        0.25 |
| airport            |        0.22 |       0.3  |       0.69 |        0.42 |
| load_2h            |        0.41 |       0.26 |       0.23 |        0.24 |
| hist_airline_mean  |        0.02 |       0.1  |       0.29 |        0.14 |
| country            |        0.29 |       0.11 |       0.03 |       -0.01 |
| rot_slack_min      |        0.08 |       0.12 |       0.1  |        0.08 |
| board_says_delayed |        0    |      -0    |       0.2  |        0.17 |
| recent_n           |       -0.01 |       0.12 |       0.12 |        0.04 |
| hist_route_mean    |       -0    |       0.05 |       0.04 |        0.07 |

## Q6 · Is the 80% interval honest?

Share of test flights inside the predicted 80% range (target: 80). "raw" = quantile models alone; "calibrated" = after conformal widening.

|                                |   24h |   6h |   2h |   1h |
|:-------------------------------|------:|-----:|-----:|-----:|
| raw: inside 80%                |  71.6 | 69.3 | 68.8 | 72.2 |
| raw: median width (min)        |  38.8 | 36.4 | 27.7 | 26.5 |
| calibrated: inside 80%         |  83.7 | 82.6 | 83.5 | 82.7 |
| calibrated: median width (min) |  54.4 | 49   | 36.9 | 33.3 |

## Q7 · Learning curve (does more data help?)

|   train_days |   n_train |   MAE |
|-------------:|----------:|------:|
|            1 |       428 |  14.9 |
|            2 |       717 |  14.5 |
|            3 |       907 |  14.3 |
|            5 |      1740 |  12.3 |
|            7 |      2477 |  11.6 |

![Learning curve](learning_curve.png)

## Notes

- 24h: train 11.12–21.12 (3626), test 21.12–26.12 (1554)
- 6h: train 10.12–21.12 (3869), test 21.12–26.12 (1659)
- 2h: train 10.12–21.12 (3928), test 21.12–26.12 (1684)
- 1h: train 10.12–21.12 (3937), test 21.12–26.12 (1689)