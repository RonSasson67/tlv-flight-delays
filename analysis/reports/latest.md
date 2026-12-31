# Delay prediction report — 2026-12-31 04:02 UTC

- polls: 1752, 10.12 04:18 → 31.12 04:01 UTC
- physical flights: 8780 (2738 with codeshares), labelled: 7797, canceled: 59
- models available: HGB, LGBM, XGB

# Data quality — 2026-12-31 04:02 UTC

Data: `/home/runner/work/tlv-flight-delays/tlv-flight-delays/data`

## Flags

⚠️ gap of 135 min between polls, ending 2026-12-10 07:08 UTC
⚠️ 6 codeshare groups hold two codes of the same airline (distinct flights merged?) e.g. LO155, LY9252, LY9255; LO155, LY9252, LY9255; LO155, LY9252, LY9255
⚠️ forecast issue gap of 180 min

## Polls

2016 collector runs seen (1752 with board changes), 2026-12-10 04:18 → 2026-12-31 04:01 UTC (expected one every 15 min = 96/day). Runs are detected from data/changes + data/adsb; a run that wrote neither is invisible.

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
| 2026-12-31 | 17 | 16 | 17 | 16 | 0 |

## Sources (data/status.json)

Last run: 2026-12-31T04:01:16Z (1 min ago)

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

- change rows: 47166, flight numbers: 13361, physical flights: 8780
- codeshares: 2738 physical flights carry 7319 codes (max 6 codes on one flight); groups holding two codes of the same airline (suspect merge of distinct flights): 6
- final status seen: 7856 (59 canceled), not final yet: 924
- scheduled > 6 h before the last poll but never final (left the board without DEPARTED/LANDED/CANCELED): 50 of 7839 (0.6%)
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

Status values (rows): A/CANCELED: 49, A/DELAYED: 357, A/EARLY: 33, A/FINAL: 7028, A/LANDED: 6018, A/LANDING: 6733, A/NOT FINAL: 6425, D/CANCELED: 33, D/DELAYED: 202, D/DEPARTED: 5912, D/EARLY: 28, D/ON TIME: 14348

## Weather & forecast coverage

- LLBG METAR: 1013 obs, 12-10 01:20 → 12-31 03:50 UTC, largest gap 60 min
- network METAR: 82096 obs from 93 stations
- forecast: 503 issues, largest gap 180 min


## Q2 · Delay distribution (minutes, actual − scheduled)

| direction   |   count |   mean |   std |   min |   10% |   50% |   90% |   max |
|:------------|--------:|-------:|------:|------:|------:|------:|------:|------:|
| A           |    3914 |    7.9 |  45.2 |  -278 | -22.7 |     0 |    41 |   942 |
| D           |    3883 |   34.5 |  42   |  -196 |  11   |    25 |    61 |   730 |

## Q3/Q4 · Results on the test period

MAE = mean absolute error in minutes (lower is better); within15 = % predicted within ±15 min; bias > 0 = predicts too late. **B3 board+offset** is the baseline to beat.

|                 |   horizon_h |   MAE |   bias |   within15 |    n |
|:----------------|------------:|------:|-------:|-----------:|-----:|
| B0 on time      |          24 |  27.9 |  -17.6 |       39   | 2074 |
| B1 history      |          24 |  19.9 |   -3.5 |       62.2 | 2074 |
| B2 board        |          24 |  27.4 |  -17.3 |       39   | 2074 |
| B3 board+offset |          24 |  20.2 |   -4   |       60.8 | 2074 |
| HGB             |          24 |  19.8 |   -0.9 |       60.2 | 2074 |
| LGBM            |          24 |  19.9 |   -1   |       59.6 | 2074 |
| XGB             |          24 |  20.7 |    0.4 |       56.1 | 2074 |
| B0 on time      |           6 |  28.7 |  -18.8 |       38.9 | 2180 |
| B1 history      |           6 |  20.5 |   -4.7 |       61.6 | 2180 |
| B2 board        |           6 |  25.6 |  -18.3 |       42.3 | 2180 |
| B3 board+offset |           6 |  18.3 |   -5   |       64.3 | 2180 |
| HGB             |           6 |  17.5 |   -1.9 |       65.3 | 2180 |
| LGBM            |           6 |  17.5 |   -1.9 |       65.1 | 2180 |
| XGB             |           6 |  18.5 |   -1   |       60.4 | 2180 |
| B0 on time      |           2 |  28.9 |  -19.1 |       38.7 | 2209 |
| B1 history      |           2 |  20.6 |   -5   |       61.6 | 2209 |
| B2 board        |           2 |  21.1 |  -17.1 |       53.7 | 2209 |
| B3 board+offset |           2 |  13.8 |   -4.9 |       77.1 | 2209 |
| HGB             |           2 |  12.8 |   -2.6 |       78.2 | 2209 |
| LGBM            |           2 |  12.9 |   -2.5 |       78.7 | 2209 |
| XGB             |           2 |  13.5 |   -2.5 |       77.2 | 2209 |
| B0 on time      |           1 |  28.9 |  -19   |       38.7 | 2210 |
| B1 history      |           1 |  20.6 |   -5.1 |       61.7 | 2210 |
| B2 board        |           1 |  19.1 |  -15.8 |       57.2 | 2210 |
| B3 board+offset |           1 |  11.8 |   -4.1 |       81   | 2210 |
| HGB             |           1 |  10.8 |   -2.2 |       83.3 | 2210 |
| LGBM            |           1 |  10.8 |   -2.1 |       82.9 | 2210 |
| XGB             |           1 |  11.5 |   -2   |       82   | 2210 |

![MAE by horizon](mae_by_horizon.png)

## Q5 · What drives the prediction (permutation importance, best model)

Minutes of MAE lost when the feature is shuffled — higher = more useful.

|                    |   24h (HGB) |   6h (HGB) |   2h (HGB) |   1h (HGB) |
|:-------------------|------------:|-----------:|-----------:|-----------:|
| board_delay        |        0    |       5.31 |      15.09 |      18.79 |
| direction          |        5.08 |       3.85 |       1.58 |       2.7  |
| airline            |        1.23 |       1.11 |       0.5  |       0.41 |
| airport            |        0.62 |       0.55 |       0.77 |       0.55 |
| ib_status          |        0    |       0.4  |       1.05 |       0.56 |
| load_2h            |        0.39 |       0.31 |       0.39 |       0.39 |
| hist_airline_mean  |        0.14 |       0.14 |       0.21 |       0.03 |
| rot_slack_min      |        0.07 |       0.07 |       0.2  |       0.12 |
| board_says_delayed |        0    |      -0    |       0.14 |       0.17 |
| hist_route_mean    |        0.09 |       0.12 |       0.04 |       0.03 |
| recent_n           |        0.05 |       0.09 |       0.07 |       0.03 |
| fc_wind_gusts_10m  |        0.1  |       0.07 |       0    |       0.01 |

## Q6 · Is the 80% interval honest?

Share of test flights inside the predicted 80% range (target: 80). "raw" = quantile models alone; "calibrated" = after conformal widening.

|                                |   24h |   6h |   2h |   1h |
|:-------------------------------|------:|-----:|-----:|-----:|
| raw: inside 80%                |  69.2 | 71.3 | 71   | 70.7 |
| raw: median width (min)        |  42.3 | 41.4 | 28.1 | 25.1 |
| calibrated: inside 80%         |  78.4 | 78.1 | 77.7 | 81.5 |
| calibrated: median width (min) |  49.5 | 46.2 | 31.6 | 30.1 |

## Q7 · Learning curve (does more data help?)

|   train_days |   n_train |   MAE |
|-------------:|----------:|------:|
|            1 |       415 |  13.8 |
|            2 |       770 |  12.8 |
|            3 |      1129 |  12.4 |
|            5 |      1902 |  11.4 |
|            7 |      2455 |  11   |
|           14 |      4974 |  10.8 |

![Learning curve](learning_curve.png)

## Notes

- 24h: train 11.12–24.12 (4838), test 24.12–31.12 (2074)
- 6h: train 10.12–24.12 (5086), test 24.12–31.12 (2180)
- 2h: train 10.12–24.12 (5142), test 24.12–31.12 (2209)
- 1h: train 10.12–24.12 (5155), test 24.12–31.12 (2210)