# Delay prediction report — 2026-12-14 04:06 UTC

- polls: 332, 10.12 04:18 → 14.12 04:00 UTC
- physical flights: 2945 (914 with codeshares), labelled: 1785, canceled: 15
- models available: HGB, LGBM, XGB

# Data quality — 2026-12-14 04:06 UTC

Data: `/home/runner/work/tlv-flight-delays/tlv-flight-delays/data`

## Flags

⚠️ gap of 135 min between polls, ending 2026-12-10 07:08 UTC
⚠️ 3 codeshare groups hold two codes of the same airline (distinct flights merged?) e.g. LO155, LY9252, LY9255; U8462, U8464; U8463, U8465
⚠️ forecast issue gap of 180 min

## Polls

386 collector runs seen (332 with board changes), 2026-12-10 04:18 → 2026-12-14 04:00 UTC (expected one every 15 min = 96/day). Runs are detected from data/changes + data/adsb; a run that wrote neither is invisible.

| UTC day | runs | with board changes | expected | largest gap (min) | gaps > 40 min |
|---|---|---|---|---|---|
| 2026-12-10 | 78 | 68 | 79 | 135 | 1 |
| 2026-12-11 | 99 | 76 | 96 | 15 | 0 |
| 2026-12-12 | 96 | 84 | 96 | 15 | 0 |
| 2026-12-13 | 96 | 89 | 96 | 15 | 0 |
| 2026-12-14 | 17 | 15 | 17 | 15 | 0 |

## Sources (data/status.json)

Last run: 2026-12-14T04:00:42Z (6 min ago)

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

- change rows: 10132, flight numbers: 4476, physical flights: 2945
- codeshares: 914 physical flights carry 2445 codes (max 5 codes on one flight); groups holding two codes of the same airline (suspect merge of distinct flights): 3
- final status seen: 1800 (15 canceled), not final yet: 1145
- scheduled > 6 h before the last poll but never final (left the board without DEPARTED/LANDED/CANCELED): 8 of 1741 (0.5%)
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

Status values (rows): A/CANCELED: 16, A/DELAYED: 57, A/EARLY: 1, A/FINAL: 1438, A/LANDED: 1356, A/LANDING: 1213, A/NOT FINAL: 1925, D/CANCELED: 4, D/DELAYED: 33, D/DEPARTED: 1315, D/EARLY: 2, D/ON TIME: 2772

## Weather & forecast coverage

- LLBG METAR: 198 obs, 12-10 01:20 → 12-14 03:50 UTC, largest gap 30 min
- network METAR: 15230 obs from 85 stations
- forecast: 95 issues, largest gap 180 min


## Q2 · Delay distribution (minutes, actual − scheduled)

| direction   |   count |   mean |   std |   min |   10% |   50% |   90% |   max |
|:------------|--------:|-------:|------:|------:|------:|------:|------:|------:|
| A           |     906 |    6.6 |  38.4 |   -59 |   -23 |    -1 |    39 |   590 |
| D           |     879 |   34.4 |  46   |  -196 |    11 |    26 |    58 |   609 |

## Q3/Q4 · Results on the test period

MAE = mean absolute error in minutes (lower is better); within15 = % predicted within ±15 min; bias > 0 = predicts too late. **B3 board+offset** is the baseline to beat.

|                 |   horizon_h |   MAE |   bias |   within15 |   n |
|:----------------|------------:|------:|-------:|-----------:|----:|
| B0 on time      |          24 |  28.1 |  -19.9 |       34.4 | 276 |
| B1 history      |          24 |  20.2 |   -9.3 |       57.2 | 276 |
| B2 board        |          24 |  28.1 |  -19.9 |       34.4 | 276 |
| B3 board+offset |          24 |  21   |  -11   |       59.8 | 276 |
| HGB             |          24 |  19.4 |   -7.5 |       59.4 | 276 |
| LGBM            |          24 |  19.6 |   -6.2 |       60.1 | 276 |
| XGB             |          24 |  19.6 |   -6.8 |       58.7 | 276 |
| B0 on time      |           6 |  28.1 |  -20.4 |       34.7 | 383 |
| B1 history      |           6 |  21.2 |   -8.1 |       58.2 | 383 |
| B2 board        |           6 |  26.9 |  -20   |       36.3 | 383 |
| B3 board+offset |           6 |  18.8 |   -8.9 |       61.6 | 383 |
| HGB             |           6 |  18.1 |   -6.4 |       63.2 | 383 |
| LGBM            |           6 |  18.5 |   -6.2 |       62.7 | 383 |
| XGB             |           6 |  19.6 |   -4.1 |       58.2 | 383 |
| B0 on time      |           2 |  28.1 |  -20.7 |       34.5 | 403 |
| B1 history      |           2 |  20.8 |   -6.8 |       60.5 | 403 |
| B2 board        |           2 |  22.7 |  -18.2 |       49.6 | 403 |
| B3 board+offset |           2 |  14.4 |   -7.7 |       76.2 | 403 |
| HGB             |           2 |  14.9 |   -1.6 |       68.2 | 403 |
| LGBM            |           2 |  15   |   -1.4 |       67.2 | 403 |
| XGB             |           2 |  16.6 |    0   |       62.8 | 403 |
| B0 on time      |           1 |  28.1 |  -20.7 |       34.1 | 408 |
| B1 history      |           1 |  20.7 |   -6.7 |       60.8 | 408 |
| B2 board        |           1 |  20.4 |  -16.2 |       52.9 | 408 |
| B3 board+offset |           1 |  12   |   -5.6 |       81.4 | 408 |
| HGB             |           1 |  11.8 |   -2.8 |       79.4 | 408 |
| LGBM            |           1 |  11.9 |   -3   |       78.2 | 408 |
| XGB             |           1 |  13.4 |   -1.2 |       71.3 | 408 |

![MAE by horizon](mae_by_horizon.png)

## Q5 · What drives the prediction (permutation importance, best model)

Minutes of MAE lost when the feature is shuffled — higher = more useful.

|                   |   24h (HGB) |   6h (HGB) |   2h (HGB) |   1h (HGB) |
|:------------------|------------:|-----------:|-----------:|-----------:|
| board_delay       |        0    |       0.4  |       8.59 |      13.69 |
| direction         |        3.09 |       2.27 |       0.18 |       1.74 |
| ib_status         |        0    |       0.31 |       2.7  |       0.92 |
| hist_airline_mean |        0.62 |       0.94 |       0.51 |       0.96 |
| airline           |        1.28 |       0.89 |       0.47 |       0.19 |
| hist_route_mean   |        1.01 |       0.09 |       0.21 |       0.35 |
| hist_route_n      |        0.27 |       0.21 |       0.05 |      -0    |
| country           |        0.34 |       0.06 |      -0.03 |       0.06 |
| load_2h           |        0.05 |       0.15 |       0.05 |       0.11 |
| tlv_cloud_base_ft |        0.04 |       0.13 |       0.05 |       0.05 |
| airport           |       -0    |       0.03 |      -0.04 |       0.2  |
| far_visib_num     |        0    |       0.12 |       0.01 |       0    |

## Q6 · Is the 80% interval honest?

Share of test flights inside the predicted 80% range (target: 80). "raw" = quantile models alone; "calibrated" = after conformal widening.

|                                |   24h |   6h |   2h |   1h |
|:-------------------------------|------:|-----:|-----:|-----:|
| raw: inside 80%                |  61.2 | 65.3 | 63.5 | 60.3 |
| raw: median width (min)        |  36.1 | 38   | 31.2 | 25.8 |
| calibrated: inside 80%         |  83   | 76.2 | 77.4 | 78.4 |
| calibrated: median width (min) |  59   | 49.9 | 40.6 | 33.5 |

## Q7 · Learning curve (does more data help?)

|   train_days |   n_train |   MAE |
|-------------:|----------:|------:|
|            1 |       258 |  13.9 |
|            2 |       498 |  12.7 |
|            3 |       949 |  11.8 |

![Learning curve](learning_curve.png)

## Notes

- 24h: train 11.12–13.12 (641), test 13.12–14.12 (276)
- 6h: train 10.12–13.12 (877), test 13.12–14.12 (383)
- 2h: train 10.12–13.12 (941), test 13.12–14.12 (403)
- 1h: train 10.12–13.12 (949), test 13.12–14.12 (408)