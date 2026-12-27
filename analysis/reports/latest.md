# Delay prediction report — 2026-12-27 04:01 UTC

- polls: 1414, 10.12 04:18 → 27.12 03:45 UTC
- physical flights: 7492 (2340 with codeshares), labelled: 6269, canceled: 42
- models available: HGB, LGBM, XGB

# Data quality — 2026-12-27 04:01 UTC

Data: `/home/runner/work/tlv-flight-delays/tlv-flight-delays/data`

## Flags

⚠️ gap of 135 min between polls, ending 2026-12-10 07:08 UTC
⚠️ 5 codeshare groups hold two codes of the same airline (distinct flights merged?) e.g. LO155, LY9252, LY9255; LO155, LY9252, LY9255; LO155, LY9252, LY9255
⚠️ forecast issue gap of 180 min

## Polls

1632 collector runs seen (1414 with board changes), 2026-12-10 04:18 → 2026-12-27 04:01 UTC (expected one every 15 min = 96/day). Runs are detected from data/changes + data/adsb; a run that wrote neither is invisible.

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
| 2026-12-27 | 17 | 12 | 17 | 16 | 0 |

## Sources (data/status.json)

Last run: 2026-12-27T04:01:07Z (1 min ago)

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

- change rows: 38045, flight numbers: 11408, physical flights: 7492
- codeshares: 2340 physical flights carry 6256 codes (max 5 codes on one flight); groups holding two codes of the same airline (suspect merge of distinct flights): 5
- final status seen: 6311 (42 canceled), not final yet: 1181
- scheduled > 6 h before the last poll but never final (left the board without DEPARTED/LANDED/CANCELED): 44 of 6298 (0.7%)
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

Status values (rows): A/CANCELED: 39, A/DELAYED: 305, A/EARLY: 33, A/FINAL: 5731, A/LANDED: 4835, A/LANDING: 5341, A/NOT FINAL: 5440, D/CANCELED: 21, D/DELAYED: 171, D/DEPARTED: 4730, D/EARLY: 28, D/ON TIME: 11371

## Weather & forecast coverage

- LLBG METAR: 821 obs, 12-10 01:20 → 12-27 03:50 UTC, largest gap 60 min
- network METAR: 66431 obs from 91 stations
- forecast: 407 issues, largest gap 180 min


## Q2 · Delay distribution (minutes, actual − scheduled)

| direction   |   count |   mean |   std |   min |   10% |   50% |   90% |   max |
|:------------|--------:|-------:|------:|------:|------:|------:|------:|------:|
| A           |    3155 |    9.1 |  44.5 |  -278 |   -21 |     0 |  41.6 |   942 |
| D           |    3114 |   34.3 |  41.9 |  -196 |    10 |    25 |  61   |   609 |

## Q3/Q4 · Results on the test period

MAE = mean absolute error in minutes (lower is better); within15 = % predicted within ±15 min; bias > 0 = predicts too late. **B3 board+offset** is the baseline to beat.

|                 |   horizon_h |   MAE |   bias |   within15 |    n |
|:----------------|------------:|------:|-------:|-----------:|-----:|
| B0 on time      |          24 |  29.2 |  -23   |       42.6 | 1619 |
| B1 history      |          24 |  21.6 |   -9.3 |       64.2 | 1619 |
| B2 board        |          24 |  28.7 |  -22.7 |       42.6 | 1619 |
| B3 board+offset |          24 |  21.7 |   -9.8 |       63.1 | 1619 |
| HGB             |          24 |  20.8 |   -8.6 |       64.1 | 1619 |
| LGBM            |          24 |  20.8 |   -8.2 |       64.2 | 1619 |
| XGB             |          24 |  21.4 |   -5.7 |       60   | 1619 |
| B0 on time      |           6 |  29.5 |  -23.3 |       42.6 | 1722 |
| B1 history      |           6 |  21.8 |   -9.9 |       64.1 | 1722 |
| B2 board        |           6 |  25.2 |  -19.9 |       45.5 | 1722 |
| B3 board+offset |           6 |  17.9 |   -7.2 |       67.2 | 1722 |
| HGB             |           6 |  16.9 |   -5.5 |       68.8 | 1722 |
| LGBM            |           6 |  16.9 |   -5.4 |       68.1 | 1722 |
| XGB             |           6 |  18.7 |   -6   |       66   | 1722 |
| B0 on time      |           2 |  29.5 |  -23.4 |       42.5 | 1750 |
| B1 history      |           2 |  21.8 |   -9.8 |       63.9 | 1750 |
| B2 board        |           2 |  20.8 |  -17.5 |       55.9 | 1750 |
| B3 board+offset |           2 |  13.8 |   -5.8 |       78.1 | 1750 |
| HGB             |           2 |  12.9 |   -4.4 |       79.7 | 1750 |
| LGBM            |           2 |  12.9 |   -4.6 |       79.1 | 1750 |
| XGB             |           2 |  14.3 |   -6.2 |       77.7 | 1750 |
| B0 on time      |           1 |  29.5 |  -23.4 |       42.5 | 1751 |
| B1 history      |           1 |  21.8 |   -9.8 |       63.9 | 1751 |
| B2 board        |           1 |  18.7 |  -15.6 |       59.3 | 1751 |
| B3 board+offset |           1 |  11.8 |   -4.4 |       81.8 | 1751 |
| HGB             |           1 |  11.3 |   -3.7 |       83.2 | 1751 |
| LGBM            |           1 |  11.3 |   -4   |       82.8 | 1751 |
| XGB             |           1 |  12.2 |   -4.8 |       82.4 | 1751 |

![MAE by horizon](mae_by_horizon.png)

## Q5 · What drives the prediction (permutation importance, best model)

Minutes of MAE lost when the feature is shuffled — higher = more useful.

|                    |   24h (LGBM) |   6h (HGB) |   2h (LGBM) |   1h (HGB) |
|:-------------------|-------------:|-----------:|------------:|-----------:|
| board_delay        |         0    |       7.97 |       15.58 |      19.74 |
| direction          |         3.97 |       2.13 |        1.13 |       2.05 |
| airline            |         1.18 |       1.03 |        0.39 |       0.28 |
| ib_status          |         0    |       0.71 |        0.65 |       0.82 |
| load_2h            |         0.62 |       0.51 |        0.44 |       0.44 |
| airport            |         0.24 |       0.32 |        0.66 |       0.4  |
| hist_airline_mean  |        -0.01 |       0.08 |        0.36 |       0.08 |
| recent_n           |         0.05 |       0.25 |        0.12 |       0.04 |
| rot_slack_min      |         0.07 |       0.1  |        0.12 |       0.11 |
| country            |         0.19 |       0.12 |        0.04 |       0.03 |
| board_says_delayed |         0    |       0    |        0.17 |       0.15 |
| fc_visibility      |         0.06 |       0.05 |        0.11 |       0.05 |

## Q6 · Is the 80% interval honest?

Share of test flights inside the predicted 80% range (target: 80). "raw" = quantile models alone; "calibrated" = after conformal widening.

|                                |   24h |   6h |   2h |   1h |
|:-------------------------------|------:|-----:|-----:|-----:|
| raw: inside 80%                |  71.8 | 70.3 | 70   | 70.1 |
| raw: median width (min)        |  39.7 | 35   | 27.7 | 23.9 |
| calibrated: inside 80%         |  83.8 | 83   | 83.5 | 82.6 |
| calibrated: median width (min) |  53.4 | 46.8 | 35.5 | 30.9 |

## Q7 · Learning curve (does more data help?)

|   train_days |   n_train |   MAE |
|-------------:|----------:|------:|
|            1 |       407 |  14.9 |
|            2 |       809 |  13.7 |
|            3 |       941 |  13.7 |
|            5 |      1741 |  11.8 |
|            7 |      2474 |  11.3 |

![Learning curve](learning_curve.png)

## Notes

- 24h: train 11.12–22.12 (3772), test 22.12–27.12 (1619)
- 6h: train 10.12–21.12 (4017), test 21.12–27.12 (1722)
- 2h: train 10.12–21.12 (4073), test 21.12–27.12 (1750)
- 1h: train 10.12–21.12 (4086), test 21.12–27.12 (1751)