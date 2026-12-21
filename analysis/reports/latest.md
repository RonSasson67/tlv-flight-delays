# Delay prediction report — 2026-12-21 04:08 UTC

- polls: 909, 10.12 04:18 → 21.12 04:00 UTC
- physical flights: 5449 (1697 with codeshares), labelled: 4261, canceled: 30
- models available: HGB, LGBM, XGB

# Data quality — 2026-12-21 04:08 UTC

Data: `/home/runner/work/tlv-flight-delays/tlv-flight-delays/data`

## Flags

⚠️ gap of 135 min between polls, ending 2026-12-10 07:08 UTC
⚠️ 3 codeshare groups hold two codes of the same airline (distinct flights merged?) e.g. LO155, LY9252, LY9255; LO155, LY9252, LY9255; BZ441, BZ443
⚠️ forecast issue gap of 180 min

## Polls

1057 collector runs seen (909 with board changes), 2026-12-10 04:18 → 2026-12-21 04:00 UTC (expected one every 15 min = 96/day). Runs are detected from data/changes + data/adsb; a run that wrote neither is invisible.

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
| 2026-12-21 | 17 | 11 | 17 | 16 | 0 |

## Sources (data/status.json)

Last run: 2026-12-21T04:00:45Z (7 min ago)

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

- change rows: 26095, flight numbers: 8293, physical flights: 5449
- codeshares: 1697 physical flights carry 4541 codes (max 5 codes on one flight); groups holding two codes of the same airline (suspect merge of distinct flights): 3
- final status seen: 4291 (30 canceled), not final yet: 1158
- scheduled > 6 h before the last poll but never final (left the board without DEPARTED/LANDED/CANCELED): 29 of 4254 (0.7%)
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

Status values (rows): A/CANCELED: 28, A/DELAYED: 152, A/EARLY: 21, A/FINAL: 4050, A/LANDED: 3271, A/LANDING: 3441, A/NOT FINAL: 3853, D/CANCELED: 16, D/DELAYED: 106, D/DEPARTED: 3201, D/EARLY: 9, D/ON TIME: 7947

## Weather & forecast coverage

- LLBG METAR: 534 obs, 12-10 01:20 → 12-21 03:50 UTC, largest gap 30 min
- network METAR: 43123 obs from 91 stations
- forecast: 263 issues, largest gap 180 min


## Q2 · Delay distribution (minutes, actual − scheduled)

| direction   |   count |   mean |   std |   min |   10% |   50% |   90% |   max |
|:------------|--------:|-------:|------:|------:|------:|------:|------:|------:|
| A           |    2145 |    6.8 |  38   |  -278 |   -22 |     0 |    39 |   590 |
| D           |    2116 |   34.8 |  42.3 |  -196 |    11 |    26 |    60 |   609 |

## Q3/Q4 · Results on the test period

MAE = mean absolute error in minutes (lower is better); within15 = % predicted within ±15 min; bias > 0 = predicts too late. **B3 board+offset** is the baseline to beat.

|                 |   horizon_h |   MAE |   bias |   within15 |    n |
|:----------------|------------:|------:|-------:|-----------:|-----:|
| B0 on time      |          24 |  28.7 |  -19.4 |       37.6 | 1018 |
| B1 history      |          24 |  21.4 |   -5.2 |       55.3 | 1018 |
| B2 board        |          24 |  28.4 |  -19.1 |       37.7 | 1018 |
| B3 board+offset |          24 |  21.7 |   -6.7 |       56.1 | 1018 |
| HGB             |          24 |  20.6 |   -5   |       58.1 | 1018 |
| LGBM            |          24 |  20.5 |   -5.3 |       57.7 | 1018 |
| XGB             |          24 |  21   |   -3.8 |       54.4 | 1018 |
| B0 on time      |           6 |  30.4 |  -21.4 |       36.8 | 1124 |
| B1 history      |           6 |  22.6 |   -7.6 |       55.9 | 1124 |
| B2 board        |           6 |  26.3 |  -19.2 |       40.6 | 1124 |
| B3 board+offset |           6 |  19.4 |   -6.9 |       58.9 | 1124 |
| HGB             |           6 |  19.7 |   -7.8 |       60.8 | 1124 |
| LGBM            |           6 |  19.5 |   -7.1 |       60.5 | 1124 |
| XGB             |           6 |  20.9 |   -7.2 |       58   | 1124 |
| B0 on time      |           2 |  30.3 |  -21.5 |       37   | 1146 |
| B1 history      |           2 |  22.4 |   -7.7 |       55.8 | 1146 |
| B2 board        |           2 |  21.3 |  -16   |       54.1 | 1146 |
| B3 board+offset |           2 |  14.5 |   -4   |       73.6 | 1146 |
| HGB             |           2 |  14.2 |   -3.9 |       73.8 | 1146 |
| LGBM            |           2 |  14.3 |   -4.2 |       74.2 | 1146 |
| XGB             |           2 |  15.3 |   -4.4 |       73.3 | 1146 |
| B0 on time      |           1 |  30.3 |  -21.4 |       37.1 | 1149 |
| B1 history      |           1 |  22.4 |   -7.7 |       56.2 | 1149 |
| B2 board        |           1 |  19   |  -13.8 |       59.2 | 1149 |
| B3 board+offset |           1 |  12.1 |   -2.4 |       79.1 | 1149 |
| HGB             |           1 |  11.5 |   -2.5 |       81   | 1149 |
| LGBM            |           1 |  11.8 |   -3   |       81.5 | 1149 |
| XGB             |           1 |  13.1 |   -4.2 |       79.5 | 1149 |

![MAE by horizon](mae_by_horizon.png)

## Q5 · What drives the prediction (permutation importance, best model)

Minutes of MAE lost when the feature is shuffled — higher = more useful.

|                    |   24h (LGBM) |   6h (LGBM) |   2h (HGB) |   1h (HGB) |
|:-------------------|-------------:|------------:|-----------:|-----------:|
| board_delay        |         0    |        3.13 |      13.15 |      18.27 |
| direction          |         3.02 |        3.87 |       1.88 |       2.63 |
| airline            |         1.14 |        0.98 |       0.37 |       0.4  |
| ib_status          |         0    |        0.03 |       0.91 |       0.94 |
| load_2h            |         0.52 |        0.44 |       0.37 |       0.34 |
| airport            |         0.22 |        0.19 |       0.52 |       0.27 |
| board_says_delayed |         0    |        0.61 |       0.15 |       0.42 |
| hist_route_mean    |         0.21 |        0.18 |       0.11 |       0.17 |
| hist_airline_mean  |         0.11 |        0.07 |       0.27 |       0.2  |
| country            |         0.18 |        0.04 |       0.1  |       0.12 |
| rot_slack_min      |         0.05 |        0.04 |       0.17 |       0.11 |
| recent_n           |         0.09 |        0.1  |      -0.03 |       0.02 |

## Q6 · Is the 80% interval honest?

Share of test flights inside the predicted 80% range (target: 80). "raw" = quantile models alone; "calibrated" = after conformal widening.

|                                |   24h |   6h |   2h |   1h |
|:-------------------------------|------:|-----:|-----:|-----:|
| raw: inside 80%                |  61.2 | 61.7 | 64.7 | 66   |
| raw: median width (min)        |  37.8 | 35.4 | 28.5 | 23.9 |
| calibrated: inside 80%         |  78.7 | 77.2 | 79   | 80.9 |
| calibrated: median width (min) |  53   | 47.2 | 36.7 | 31   |

## Q7 · Learning curve (does more data help?)

|   train_days |   n_train |   MAE |
|-------------:|----------:|------:|
|            1 |       417 |  17   |
|            2 |       773 |  14.5 |
|            3 |      1149 |  14.1 |
|            5 |      1936 |  13   |
|            7 |      2522 |  11.5 |

![Learning curve](learning_curve.png)

## Notes

- 24h: train 11.12–17.12 (2368), test 17.12–21.12 (1018)
- 6h: train 10.12–17.12 (2609), test 17.12–21.12 (1124)
- 2h: train 10.12–17.12 (2671), test 17.12–21.12 (1146)
- 1h: train 10.12–17.12 (2681), test 17.12–21.12 (1149)