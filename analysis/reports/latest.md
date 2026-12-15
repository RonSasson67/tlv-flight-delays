# Delay prediction report — 2026-12-15 04:09 UTC

- polls: 410, 10.12 04:18 → 15.12 04:00 UTC
- physical flights: 3385 (1046 with codeshares), labelled: 2169, canceled: 15
- models available: HGB, LGBM, XGB

# Data quality — 2026-12-15 04:09 UTC

Data: `/home/runner/work/tlv-flight-delays/tlv-flight-delays/data`

## Flags

⚠️ gap of 135 min between polls, ending 2026-12-10 07:08 UTC
⚠️ source `metar_network` failed on the last run: error: <HTTPError 504: 'Gateway Time-out'>
⚠️ 4 codeshare groups hold two codes of the same airline (distinct flights merged?) e.g. LO155, LY9252, LY9255; U8463, U8465; BZ442, BZ444
⚠️ forecast issue gap of 180 min

## Polls

482 collector runs seen (410 with board changes), 2026-12-10 04:18 → 2026-12-15 04:00 UTC (expected one every 15 min = 96/day). Runs are detected from data/changes + data/adsb; a run that wrote neither is invisible.

| UTC day | runs | with board changes | expected | largest gap (min) | gaps > 40 min |
|---|---|---|---|---|---|
| 2026-12-10 | 78 | 68 | 79 | 135 | 1 |
| 2026-12-11 | 99 | 76 | 96 | 15 | 0 |
| 2026-12-12 | 96 | 84 | 96 | 15 | 0 |
| 2026-12-13 | 96 | 89 | 96 | 15 | 0 |
| 2026-12-14 | 96 | 77 | 96 | 16 | 0 |
| 2026-12-15 | 17 | 16 | 17 | 15 | 0 |

## Sources (data/status.json)

Last run: 2026-12-15T04:00:42Z (9 min ago)

| source | status |
|---|---|
| flights | ok |
| metar | ok |
| holidays | ok |
| metar_network | error: <HTTPError 504: 'Gateway Time-out'> |
| adsb | ok |
| forecast | ok |
| opensky_auth | ok |
| opensky_flights | ok |

## Flights

- change rows: 12629, flight numbers: 5149, physical flights: 3385
- codeshares: 1046 physical flights carry 2810 codes (max 5 codes on one flight); groups holding two codes of the same airline (suspect merge of distinct flights): 4
- final status seen: 2184 (15 canceled), not final yet: 1201
- scheduled > 6 h before the last poll but never final (left the board without DEPARTED/LANDED/CANCELED): 8 of 2138 (0.4%)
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

Status values (rows): A/CANCELED: 16, A/DELAYED: 67, A/EARLY: 5, A/FINAL: 1840, A/LANDED: 1657, A/LANDING: 1542, A/NOT FINAL: 2261, D/CANCELED: 4, D/DELAYED: 46, D/DEPARTED: 1607, D/EARLY: 6, D/ON TIME: 3578

## Weather & forecast coverage

- LLBG METAR: 246 obs, 12-10 01:20 → 12-15 03:50 UTC, largest gap 30 min
- network METAR: 19042 obs from 86 stations
- forecast: 119 issues, largest gap 180 min


## Q2 · Delay distribution (minutes, actual − scheduled)

| direction   |   count |   mean |   std |   min |   10% |   50% |   90% |   max |
|:------------|--------:|-------:|------:|------:|------:|------:|------:|------:|
| A           |    1099 |    6.5 |  37.4 |   -59 |   -22 |    -1 |    38 |   590 |
| D           |    1070 |   33.7 |  43.7 |  -196 |    10 |    26 |    57 |   609 |

## Q3/Q4 · Results on the test period

MAE = mean absolute error in minutes (lower is better); within15 = % predicted within ±15 min; bias > 0 = predicts too late. **B3 board+offset** is the baseline to beat.

|                 |   horizon_h |   MAE |   bias |   within15 |   n |
|:----------------|------------:|------:|-------:|-----------:|----:|
| B0 on time      |          24 |  24.8 |  -18.2 |       39   | 390 |
| B1 history      |          24 |  18   |   -3.3 |       63.1 | 390 |
| B2 board        |          24 |  24.8 |  -18.2 |       39   | 390 |
| B3 board+offset |          24 |  17.1 |   -6.2 |       63.1 | 390 |
| HGB             |          24 |  16.2 |   -3   |       63.6 | 390 |
| LGBM            |          24 |  16.6 |   -3.1 |       64.4 | 390 |
| XGB             |          24 |  16.5 |   -3.2 |       63.8 | 390 |
| B0 on time      |           6 |  26.5 |  -19.3 |       36.1 | 493 |
| B1 history      |           6 |  18.8 |   -6.8 |       60.4 | 493 |
| B2 board        |           6 |  25.6 |  -19.3 |       37.9 | 493 |
| B3 board+offset |           6 |  18   |   -7.2 |       62.5 | 493 |
| HGB             |           6 |  17.6 |   -6.9 |       63.7 | 493 |
| LGBM            |           6 |  17.6 |   -6.1 |       64.3 | 493 |
| XGB             |           6 |  17.8 |   -6   |       62.5 | 493 |
| B0 on time      |           2 |  26.2 |  -19   |       36.6 | 519 |
| B1 history      |           2 |  18.6 |   -6.7 |       60.3 | 519 |
| B2 board        |           2 |  20.4 |  -16   |       53.6 | 519 |
| B3 board+offset |           2 |  13   |   -5.1 |       78.2 | 519 |
| HGB             |           2 |  13.1 |   -2.5 |       77.8 | 519 |
| LGBM            |           2 |  13.2 |   -2.4 |       77.3 | 519 |
| XGB             |           2 |  13.7 |   -2.6 |       75.1 | 519 |
| B0 on time      |           1 |  26.2 |  -19.1 |       36.4 | 522 |
| B1 history      |           1 |  18.6 |   -6.8 |       60.3 | 522 |
| B2 board        |           1 |  18.5 |  -14.2 |       57.3 | 522 |
| B3 board+offset |           1 |  11.3 |   -3.3 |       82.6 | 522 |
| HGB             |           1 |  11   |   -2.6 |       83.1 | 522 |
| LGBM            |           1 |  11.2 |   -2.5 |       83   | 522 |
| XGB             |           1 |  11.8 |   -2.2 |       81.2 | 522 |

![MAE by horizon](mae_by_horizon.png)

## Q5 · What drives the prediction (permutation importance, best model)

Minutes of MAE lost when the feature is shuffled — higher = more useful.

|                   |   24h (HGB) |   6h (LGBM) |   2h (HGB) |   1h (HGB) |
|:------------------|------------:|------------:|-----------:|-----------:|
| board_delay       |        0    |        0.74 |       9.78 |      13.69 |
| direction         |        1.92 |        3.11 |      -0.07 |       0.85 |
| ib_status         |        0    |       -0.02 |       2.77 |       1.17 |
| airline           |        0.56 |        0.87 |       0.8  |       0.51 |
| hist_airline_mean |        0.98 |        0.26 |       0.13 |       0.28 |
| airport           |        0.24 |        0.21 |       0.22 |       0.23 |
| country           |        0.28 |        0.15 |       0.2  |       0.1  |
| hist_route_mean   |        0.07 |        0.17 |       0.07 |       0.23 |
| hist_airline_n    |        0.2  |        0.12 |       0.05 |       0.07 |
| hour              |        0.03 |        0.17 |       0.06 |       0.1  |
| rot_slack_min     |        0.04 |        0.01 |       0.12 |       0.02 |
| load_2h           |        0.02 |       -0.07 |       0.03 |       0.12 |

## Q6 · Is the 80% interval honest?

Share of test flights inside the predicted 80% range (target: 80). "raw" = quantile models alone; "calibrated" = after conformal widening.

|                                |   24h |   6h |   2h |   1h |
|:-------------------------------|------:|-----:|-----:|-----:|
| raw: inside 80%                |  70.5 | 64.9 | 63.6 | 63.6 |
| raw: median width (min)        |  35   | 32.6 | 23.7 | 21.1 |
| calibrated: inside 80%         |  85.6 | 79.9 | 81.9 | 81.4 |
| calibrated: median width (min) |  52.2 | 46.1 | 35.4 | 30.6 |

## Q7 · Learning curve (does more data help?)

|   train_days |   n_train |   MAE |
|-------------:|----------:|------:|
|            1 |       426 |  12.7 |
|            2 |       578 |  12.1 |
|            3 |       948 |  11   |

![Learning curve](learning_curve.png)

## Notes

- 24h: train 11.12–14.12 (910), test 14.12–15.12 (390)
- 6h: train 10.12–13.12 (1150), test 13.12–15.12 (493)
- 2h: train 10.12–13.12 (1208), test 13.12–15.12 (519)
- 1h: train 10.12–13.12 (1218), test 13.12–15.12 (522)