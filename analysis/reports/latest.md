# Delay prediction report — 2026-12-25 04:01 UTC

- polls: 1247, 10.12 04:18 → 25.12 04:00 UTC
- physical flights: 6780 (2110 with codeshares), labelled: 5805, canceled: 41
- models available: HGB, LGBM, XGB

# Data quality — 2026-12-25 04:01 UTC

Data: `/home/runner/work/tlv-flight-delays/tlv-flight-delays/data`

## Flags

⚠️ gap of 135 min between polls, ending 2026-12-10 07:08 UTC
⚠️ 3 codeshare groups hold two codes of the same airline (distinct flights merged?) e.g. LO155, LY9252, LY9255; LO155, LY9252, LY9255; LO155, LY9252, LY9255
⚠️ forecast issue gap of 180 min

## Polls

1440 collector runs seen (1247 with board changes), 2026-12-10 04:18 → 2026-12-25 04:00 UTC (expected one every 15 min = 96/day). Runs are detected from data/changes + data/adsb; a run that wrote neither is invisible.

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
| 2026-12-25 | 17 | 12 | 17 | 16 | 0 |

## Sources (data/status.json)

Last run: 2026-12-25T04:00:49Z (1 min ago)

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

- change rows: 35296, flight numbers: 10307, physical flights: 6780
- codeshares: 2110 physical flights carry 5637 codes (max 5 codes on one flight); groups holding two codes of the same airline (suspect merge of distinct flights): 3
- final status seen: 5846 (41 canceled), not final yet: 934
- scheduled > 6 h before the last poll but never final (left the board without DEPARTED/LANDED/CANCELED): 43 of 5818 (0.7%)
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

Status values (rows): A/CANCELED: 39, A/DELAYED: 293, A/EARLY: 30, A/FINAL: 5346, A/LANDED: 4473, A/LANDING: 4918, A/NOT FINAL: 4875, D/CANCELED: 20, D/DELAYED: 160, D/DEPARTED: 4402, D/EARLY: 23, D/ON TIME: 10717

## Weather & forecast coverage

- LLBG METAR: 725 obs, 12-10 01:20 → 12-25 03:50 UTC, largest gap 60 min
- network METAR: 58737 obs from 91 stations
- forecast: 359 issues, largest gap 180 min


## Q2 · Delay distribution (minutes, actual − scheduled)

| direction   |   count |   mean |   std |   min |   10% |   50% |   90% |   max |
|:------------|--------:|-------:|------:|------:|------:|------:|------:|------:|
| A           |    2914 |    9.4 |  44.3 |  -278 | -20.7 |     1 |    43 |   942 |
| D           |    2891 |   35.1 |  42.1 |  -196 |  11   |    26 |    62 |   609 |

## Q3/Q4 · Results on the test period

MAE = mean absolute error in minutes (lower is better); within15 = % predicted within ±15 min; bias > 0 = predicts too late. **B3 board+offset** is the baseline to beat.

|                 |   horizon_h |   MAE |   bias |   within15 |    n |
|:----------------|------------:|------:|-------:|-----------:|-----:|
| B0 on time      |          24 |  30.5 |  -25.9 |       40.1 | 1480 |
| B1 history      |          24 |  22   |  -12.4 |       64.1 | 1480 |
| B2 board        |          24 |  30.3 |  -25.7 |       40.1 | 1480 |
| B3 board+offset |          24 |  22.5 |  -13.4 |       63.4 | 1480 |
| HGB             |          24 |  21.3 |  -11.6 |       63.9 | 1480 |
| LGBM            |          24 |  21.2 |  -11.3 |       64.1 | 1480 |
| XGB             |          24 |  21.4 |  -10.8 |       62.6 | 1480 |
| B0 on time      |           6 |  30.2 |  -25.5 |       39.7 | 1584 |
| B1 history      |           6 |  21.7 |  -11.6 |       64.3 | 1584 |
| B2 board        |           6 |  26.6 |  -22.4 |       42.7 | 1584 |
| B3 board+offset |           6 |  18.5 |   -9   |       67.5 | 1584 |
| HGB             |           6 |  17.3 |   -4.9 |       64.8 | 1584 |
| LGBM            |           6 |  17.3 |   -5.4 |       66.3 | 1584 |
| XGB             |           6 |  19   |   -6.5 |       63.3 | 1584 |
| B0 on time      |           2 |  30.3 |  -25.3 |       39.5 | 1609 |
| B1 history      |           2 |  21.7 |  -11.6 |       64   | 1609 |
| B2 board        |           2 |  22.2 |  -19   |       53   | 1609 |
| B3 board+offset |           2 |  14.4 |   -6.6 |       77.9 | 1609 |
| HGB             |           2 |  13.7 |   -4.3 |       77.2 | 1609 |
| LGBM            |           2 |  13.7 |   -4.7 |       77.9 | 1609 |
| XGB             |           2 |  14.9 |   -5   |       76   | 1609 |
| B0 on time      |           1 |  30.2 |  -25.3 |       39.6 | 1613 |
| B1 history      |           1 |  21.6 |  -11.6 |       64.2 | 1613 |
| B2 board        |           1 |  19.7 |  -16.7 |       57.1 | 1613 |
| B3 board+offset |           1 |  12.1 |   -5.3 |       82.6 | 1613 |
| HGB             |           1 |  11.6 |   -3.8 |       82.3 | 1613 |
| LGBM            |           1 |  11.5 |   -3.6 |       81.8 | 1613 |
| XGB             |           1 |  12.7 |   -3.7 |       80.8 | 1613 |

![MAE by horizon](mae_by_horizon.png)

## Q5 · What drives the prediction (permutation importance, best model)

Minutes of MAE lost when the feature is shuffled — higher = more useful.

|                    |   24h (LGBM) |   6h (HGB) |   2h (LGBM) |   1h (LGBM) |
|:-------------------|-------------:|-----------:|------------:|------------:|
| board_delay        |         0    |       6.74 |       13.44 |       18.14 |
| direction          |         4.39 |       2.19 |        1.4  |        3.06 |
| airline            |         1.38 |       1.2  |        0.33 |        0.25 |
| airport            |         0.27 |       0.36 |        0.71 |        0.45 |
| ib_status          |         0    |       0.45 |        0.72 |        0.54 |
| load_2h            |         0.23 |       0.14 |        0.11 |        0.19 |
| country            |         0.3  |       0.18 |        0    |        0.01 |
| hist_airline_mean  |         0.05 |       0.05 |        0.21 |        0.13 |
| rot_slack_min      |         0.06 |       0.1  |        0.13 |        0.13 |
| board_says_delayed |         0    |      -0    |        0.15 |        0.21 |
| hist_route_mean    |         0.11 |       0.03 |        0.06 |        0.07 |
| recent_n           |         0.01 |       0.11 |        0.1  |        0.02 |

## Q6 · Is the 80% interval honest?

Share of test flights inside the predicted 80% range (target: 80). "raw" = quantile models alone; "calibrated" = after conformal widening.

|                                |   24h |   6h |   2h |   1h |
|:-------------------------------|------:|-----:|-----:|-----:|
| raw: inside 80%                |  75.1 | 70.5 | 70.5 | 67.9 |
| raw: median width (min)        |  44   | 35.3 | 27.1 | 24.1 |
| calibrated: inside 80%         |  87.1 | 83.6 | 82.9 | 81.5 |
| calibrated: median width (min) |  61.7 | 49   | 36   | 31.8 |

## Q7 · Learning curve (does more data help?)

|   train_days |   n_train |   MAE |
|-------------:|----------:|------:|
|            1 |       428 |  15.1 |
|            2 |       605 |  14.7 |
|            3 |       907 |  14.5 |
|            5 |      1722 |  12.6 |
|            7 |      2478 |  11.8 |

![Learning curve](learning_curve.png)

## Notes

- 24h: train 11.12–21.12 (3447), test 21.12–25.12 (1480)
- 6h: train 10.12–20.12 (3691), test 20.12–25.12 (1584)
- 2h: train 10.12–20.12 (3750), test 20.12–25.12 (1609)
- 1h: train 10.12–20.12 (3760), test 20.12–25.12 (1613)