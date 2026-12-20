# Delay prediction report — 2026-12-20 04:08 UTC

- polls: 823, 10.12 04:18 → 20.12 04:00 UTC
- physical flights: 5046 (1563 with codeshares), labelled: 3824, canceled: 27
- models available: HGB, LGBM, XGB

# Data quality — 2026-12-20 04:08 UTC

Data: `/home/runner/work/tlv-flight-delays/tlv-flight-delays/data`

## Flags

⚠️ gap of 135 min between polls, ending 2026-12-10 07:08 UTC
⚠️ 5 codeshare groups hold two codes of the same airline (distinct flights merged?) e.g. LO155, LY9252, LY9255; LO155, LY9252, LY9255; EY596, EY610, LY9606, LY9613
⚠️ forecast issue gap of 180 min

## Polls

961 collector runs seen (823 with board changes), 2026-12-10 04:18 → 2026-12-20 04:00 UTC (expected one every 15 min = 96/day). Runs are detected from data/changes + data/adsb; a run that wrote neither is invisible.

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
| 2026-12-20 | 17 | 13 | 17 | 15 | 0 |

## Sources (data/status.json)

Last run: 2026-12-20T04:00:45Z (8 min ago)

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

- change rows: 23048, flight numbers: 7666, physical flights: 5046
- codeshares: 1563 physical flights carry 4183 codes (max 5 codes on one flight); groups holding two codes of the same airline (suspect merge of distinct flights): 5
- final status seen: 3851 (27 canceled), not final yet: 1195
- scheduled > 6 h before the last poll but never final (left the board without DEPARTED/LANDED/CANCELED): 29 of 3824 (0.8%)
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

Status values (rows): A/CANCELED: 26, A/DELAYED: 129, A/EARLY: 21, A/FINAL: 3598, A/LANDED: 2940, A/LANDING: 3032, A/NOT FINAL: 3547, D/CANCELED: 14, D/DELAYED: 96, D/DEPARTED: 2864, D/EARLY: 7, D/ON TIME: 6774

## Weather & forecast coverage

- LLBG METAR: 486 obs, 12-10 01:20 → 12-20 03:50 UTC, largest gap 30 min
- network METAR: 39143 obs from 90 stations
- forecast: 239 issues, largest gap 180 min


## Q2 · Delay distribution (minutes, actual − scheduled)

| direction   |   count |   mean |   std |   min |   10% |   50% |   90% |   max |
|:------------|--------:|-------:|------:|------:|------:|------:|------:|------:|
| A           |    1929 |    6.4 |  37.2 |  -119 |   -22 |    -1 |    38 |   590 |
| D           |    1895 |   34.7 |  42.7 |  -196 |    11 |    26 |    59 |   609 |

## Q3/Q4 · Results on the test period

MAE = mean absolute error in minutes (lower is better); within15 = % predicted within ±15 min; bias > 0 = predicts too late. **B3 board+offset** is the baseline to beat.

|                 |   horizon_h |   MAE |   bias |   within15 |    n |
|:----------------|------------:|------:|-------:|-----------:|-----:|
| B0 on time      |          24 |  31   |  -22   |       36   |  886 |
| B1 history      |          24 |  22.8 |   -8.6 |       55.8 |  886 |
| B2 board        |          24 |  30.5 |  -21.5 |       36.2 |  886 |
| B3 board+offset |          24 |  23.4 |   -9.9 |       54.6 |  886 |
| HGB             |          24 |  22.5 |   -8.4 |       56.2 |  886 |
| LGBM            |          24 |  22.6 |   -8.6 |       55.4 |  886 |
| XGB             |          24 |  22.6 |   -7.3 |       55.5 |  886 |
| B0 on time      |           6 |  30.4 |  -21.6 |       35.6 |  989 |
| B1 history      |           6 |  21.7 |   -8.2 |       58   |  989 |
| B2 board        |           6 |  26.6 |  -19.5 |       39.1 |  989 |
| B3 board+offset |           6 |  19.1 |   -7.3 |       59.9 |  989 |
| HGB             |           6 |  19.6 |   -7.4 |       61.3 |  989 |
| LGBM            |           6 |  19.6 |   -7.6 |       61.3 |  989 |
| XGB             |           6 |  20.1 |   -7.7 |       59.7 |  989 |
| B0 on time      |           2 |  30.3 |  -21.6 |       35.6 | 1015 |
| B1 history      |           2 |  21.5 |   -8.3 |       58.5 | 1015 |
| B2 board        |           2 |  21.7 |  -16.6 |       52.4 | 1015 |
| B3 board+offset |           2 |  14.3 |   -5.1 |       74.9 | 1015 |
| HGB             |           2 |  13.8 |   -5.1 |       76.4 | 1015 |
| LGBM            |           2 |  13.7 |   -4.8 |       76.4 | 1015 |
| XGB             |           2 |  14.9 |   -5.3 |       75.2 | 1015 |
| B0 on time      |           1 |  30.3 |  -21.5 |       35.6 | 1018 |
| B1 history      |           1 |  21.5 |   -8.3 |       58.5 | 1018 |
| B2 board        |           1 |  19.8 |  -14.9 |       56.7 | 1018 |
| B3 board+offset |           1 |  12.3 |   -3.9 |       79.7 | 1018 |
| HGB             |           1 |  11.8 |   -4.3 |       82.5 | 1018 |
| LGBM            |           1 |  11.9 |   -4.3 |       81.9 | 1018 |
| XGB             |           1 |  12.9 |   -4.8 |       80.5 | 1018 |

![MAE by horizon](mae_by_horizon.png)

## Q5 · What drives the prediction (permutation importance, best model)

Minutes of MAE lost when the feature is shuffled — higher = more useful.

|                    |   24h (HGB) |   6h (LGBM) |   2h (LGBM) |   1h (HGB) |
|:-------------------|------------:|------------:|------------:|-----------:|
| board_delay        |        0    |        3.18 |       13.1  |      17.49 |
| direction          |        3.41 |        4.14 |        2.07 |       1.99 |
| airline            |        1.55 |        1.13 |        0.75 |       0.74 |
| ib_status          |        0    |        0.07 |        1.32 |       1.67 |
| load_2h            |        0.55 |        0.5  |        0.62 |       0.53 |
| hist_airline_mean  |        0.3  |        0.25 |        0.54 |       0.28 |
| airport            |        0.08 |        0.2  |        0.26 |       0.28 |
| hist_route_mean    |        0.26 |        0.3  |        0.12 |       0.14 |
| board_says_delayed |        0    |        0    |        0.24 |       0.2  |
| rot_slack_min      |        0.06 |        0.02 |        0.18 |       0.15 |
| fc_wind_speed_10m  |        0.08 |       -0    |        0.05 |       0.07 |
| fc_wind_gusts_10m  |        0.05 |        0.03 |        0.05 |       0.04 |

## Q6 · Is the 80% interval honest?

Share of test flights inside the predicted 80% range (target: 80). "raw" = quantile models alone; "calibrated" = after conformal widening.

|                                |   24h |   6h |   2h |   1h |
|:-------------------------------|------:|-----:|-----:|-----:|
| raw: inside 80%                |  58.2 | 61.7 | 67.4 | 68.5 |
| raw: median width (min)        |  36.2 | 34.4 | 28.5 | 24.8 |
| calibrated: inside 80%         |  73.7 | 76.5 | 80.1 | 79.1 |
| calibrated: median width (min) |  47.1 | 45.3 | 35.9 | 29.5 |

## Q7 · Learning curve (does more data help?)

|   train_days |   n_train |   MAE |
|-------------:|----------:|------:|
|            1 |       367 |  15.2 |
|            2 |       733 |  14.3 |
|            3 |      1141 |  13.7 |
|            5 |      1730 |  12.8 |
|            7 |      2376 |  11.8 |

![Learning curve](learning_curve.png)

## Notes

- 24h: train 11.12–17.12 (2064), test 17.12–20.12 (886)
- 6h: train 10.12–16.12 (2308), test 16.12–20.12 (989)
- 2h: train 10.12–16.12 (2366), test 16.12–20.12 (1015)
- 1h: train 10.12–16.12 (2376), test 16.12–20.12 (1018)