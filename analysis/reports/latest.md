# Delay prediction report — 2026-12-17 04:06 UTC

- polls: 579, 10.12 04:18 → 17.12 04:00 UTC
- physical flights: 3881 (1204 with codeshares), labelled: 2916, canceled: 21
- models available: HGB, LGBM, XGB

# Data quality — 2026-12-17 04:06 UTC

Data: `/home/runner/work/tlv-flight-delays/tlv-flight-delays/data`

## Flags

⚠️ gap of 135 min between polls, ending 2026-12-10 07:08 UTC
⚠️ 3 codeshare groups hold two codes of the same airline (distinct flights merged?) e.g. LO155, LY9252, LY9255; BZ441, BZ443; LO155, LY9252, LY9255
⚠️ forecast issue gap of 180 min

## Polls

674 collector runs seen (579 with board changes), 2026-12-10 04:18 → 2026-12-17 04:00 UTC (expected one every 15 min = 96/day). Runs are detected from data/changes + data/adsb; a run that wrote neither is invisible.

| UTC day | runs | with board changes | expected | largest gap (min) | gaps > 40 min |
|---|---|---|---|---|---|
| 2026-12-10 | 78 | 68 | 79 | 135 | 1 |
| 2026-12-11 | 99 | 76 | 96 | 15 | 0 |
| 2026-12-12 | 96 | 84 | 96 | 15 | 0 |
| 2026-12-13 | 96 | 89 | 96 | 15 | 0 |
| 2026-12-14 | 96 | 77 | 96 | 16 | 0 |
| 2026-12-15 | 96 | 85 | 96 | 15 | 0 |
| 2026-12-16 | 96 | 88 | 96 | 16 | 0 |
| 2026-12-17 | 17 | 12 | 17 | 15 | 0 |

## Sources (data/status.json)

Last run: 2026-12-17T04:00:40Z (6 min ago)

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

- change rows: 17255, flight numbers: 5884, physical flights: 3881
- codeshares: 1204 physical flights carry 3207 codes (max 5 codes on one flight); groups holding two codes of the same airline (suspect merge of distinct flights): 3
- final status seen: 2937 (21 canceled), not final yet: 944
- scheduled > 6 h before the last poll but never final (left the board without DEPARTED/LANDED/CANCELED): 11 of 2886 (0.4%)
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

Status values (rows): A/CANCELED: 21, A/DELAYED: 89, A/EARLY: 15, A/FINAL: 2689, A/LANDED: 2247, A/LANDING: 2244, A/NOT FINAL: 2639, D/CANCELED: 7, D/DELAYED: 57, D/DEPARTED: 2188, D/EARLY: 6, D/ON TIME: 5053

## Weather & forecast coverage

- LLBG METAR: 342 obs, 12-10 01:20 → 12-17 03:50 UTC, largest gap 30 min
- network METAR: 27029 obs from 88 stations
- forecast: 167 issues, largest gap 180 min


## Q2 · Delay distribution (minutes, actual − scheduled)

| direction   |   count |   mean |   std |   min |   10% |   50% |   90% |   max |
|:------------|--------:|-------:|------:|------:|------:|------:|------:|------:|
| A           |    1472 |    6.1 |  35.3 |   -59 |   -21 |    -1 |  36.9 |   590 |
| D           |    1444 |   33.9 |  41.5 |  -196 |    11 |    26 |  57   |   609 |

## Q3/Q4 · Results on the test period

MAE = mean absolute error in minutes (lower is better); within15 = % predicted within ±15 min; bias > 0 = predicts too late. **B3 board+offset** is the baseline to beat.

|                 |   horizon_h |   MAE |   bias |   within15 |   n |
|:----------------|------------:|------:|-------:|-----------:|----:|
| B0 on time      |          24 |  25.8 |  -18.7 |       40.1 | 614 |
| B1 history      |          24 |  18.1 |   -5.6 |       60.9 | 614 |
| B2 board        |          24 |  25.8 |  -18.8 |       40.2 | 614 |
| B3 board+offset |          24 |  17.6 |   -8.2 |       66.1 | 614 |
| HGB             |          24 |  17.6 |   -5.5 |       62.9 | 614 |
| LGBM            |          24 |  17.6 |   -5.6 |       62.7 | 614 |
| XGB             |          24 |  17.2 |   -5.1 |       64.8 | 614 |
| B0 on time      |           6 |  25.5 |  -18.8 |       40.6 | 719 |
| B1 history      |           6 |  17.7 |   -5.2 |       62.7 | 719 |
| B2 board        |           6 |  24.1 |  -18.4 |       43.1 | 719 |
| B3 board+offset |           6 |  15.6 |   -5.7 |       70.5 | 719 |
| HGB             |           6 |  15.9 |   -5.1 |       66.2 | 719 |
| LGBM            |           6 |  16   |   -5.2 |       65.6 | 719 |
| XGB             |           6 |  16.5 |   -5.7 |       65.9 | 719 |
| B0 on time      |           2 |  25.5 |  -18.9 |       40   | 743 |
| B1 history      |           2 |  17.3 |   -5.3 |       63.1 | 743 |
| B2 board        |           2 |  21   |  -16.9 |       52.2 | 743 |
| B3 board+offset |           2 |  12.2 |   -5   |       81.3 | 743 |
| HGB             |           2 |  11.9 |   -3.8 |       79   | 743 |
| LGBM            |           2 |  11.9 |   -4.1 |       78.7 | 743 |
| XGB             |           2 |  12.7 |   -4.1 |       76.9 | 743 |
| B0 on time      |           1 |  25.5 |  -18.9 |       39.9 | 747 |
| B1 history      |           1 |  17.3 |   -5.2 |       63.3 | 747 |
| B2 board        |           1 |  18.9 |  -14.6 |       55.4 | 747 |
| B3 board+offset |           1 |  10.1 |   -3.1 |       85.5 | 747 |
| HGB             |           1 |   9.6 |   -3.7 |       83.5 | 747 |
| LGBM            |           1 |   9.6 |   -3.6 |       84.7 | 747 |
| XGB             |           1 |  10.4 |   -3.9 |       82.2 | 747 |

![MAE by horizon](mae_by_horizon.png)

## Q5 · What drives the prediction (permutation importance, best model)

Minutes of MAE lost when the feature is shuffled — higher = more useful.

|                   |   24h (XGB) |   6h (HGB) |   2h (HGB) |   1h (HGB) |
|:------------------|------------:|-----------:|-----------:|-----------:|
| board_delay       |        0    |       1.62 |       9.13 |      13.41 |
| direction         |        6.43 |       4.47 |       1.3  |       2.81 |
| airline           |        1.43 |       0.73 |       0.4  |       0.5  |
| airport           |        1.7  |       0.21 |       0.34 |       0.22 |
| ib_status         |        0    |       0.06 |       1.53 |       0.64 |
| hist_airline_mean |        0.02 |       0.24 |       0.44 |       0.5  |
| load_2h           |        0.06 |       0.2  |       0.17 |       0.2  |
| hist_route_mean   |        0.03 |       0.1  |       0.29 |       0.17 |
| country           |        0.02 |       0.25 |       0.15 |       0.08 |
| hist_airline_n    |        0.05 |       0.22 |       0.01 |       0.09 |
| rot_slack_min     |        0.02 |       0.01 |       0.1  |       0.11 |
| fc_wind_speed_10m |        0.16 |       0.02 |      -0.03 |       0.03 |

## Q6 · Is the 80% interval honest?

Share of test flights inside the predicted 80% range (target: 80). "raw" = quantile models alone; "calibrated" = after conformal widening.

|                                |   24h |   6h |   2h |   1h |
|:-------------------------------|------:|-----:|-----:|-----:|
| raw: inside 80%                |  64.5 | 67.7 | 67.3 | 63.7 |
| raw: median width (min)        |  34.3 | 33.2 | 26.5 | 23.8 |
| calibrated: inside 80%         |  71.5 | 76.8 | 77.3 | 81.5 |
| calibrated: median width (min) |  39.8 | 40.4 | 32.2 | 31.4 |

## Q7 · Learning curve (does more data help?)

|   train_days |   n_train |   MAE |
|-------------:|----------:|------:|
|            1 |       389 |  12   |
|            2 |       830 |  10.9 |
|            3 |      1060 |  10.2 |
|            5 |      1739 |   9.6 |

![Learning curve](learning_curve.png)

## Notes

- 24h: train 11.12–15.12 (1431), test 15.12–17.12 (614)
- 6h: train 10.12–15.12 (1670), test 15.12–17.12 (719)
- 2h: train 10.12–15.12 (1730), test 15.12–17.12 (743)
- 1h: train 10.12–15.12 (1739), test 15.12–17.12 (747)