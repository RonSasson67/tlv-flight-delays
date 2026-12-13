# Delay prediction report — 2026-12-13 04:07 UTC

- polls: 241, 10.12 04:18 → 13.12 04:00 UTC
- physical flights: 2542 (784 with codeshares), labelled: 1337, canceled: 11
- models available: HGB, LGBM, XGB

# Data quality — 2026-12-13 04:07 UTC

Data: `/home/runner/work/tlv-flight-delays/tlv-flight-delays/data`

## Flags

⚠️ gap of 135 min between polls, ending 2026-12-10 07:08 UTC
⚠️ source `forecast` failed on the last run: error: URLError(TimeoutError('_ssl.c:994: The handshake operation timed out'))
⚠️ 6 codeshare groups hold two codes of the same airline (distinct flights merged?) e.g. LO155, LY9252, LY9255; EY596, EY610, LY9606, LY9613; IZ772, IZ776
⚠️ forecast issue gap of 180 min

## Polls

290 collector runs seen (241 with board changes), 2026-12-10 04:18 → 2026-12-13 04:00 UTC (expected one every 15 min = 96/day). Runs are detected from data/changes + data/adsb; a run that wrote neither is invisible.

| UTC day | runs | with board changes | expected | largest gap (min) | gaps > 40 min |
|---|---|---|---|---|---|
| 2026-12-10 | 78 | 68 | 79 | 135 | 1 |
| 2026-12-11 | 99 | 76 | 96 | 15 | 0 |
| 2026-12-12 | 96 | 84 | 96 | 15 | 0 |
| 2026-12-13 | 17 | 13 | 17 | 15 | 0 |

## Sources (data/status.json)

Last run: 2026-12-13T04:00:45Z (7 min ago)

| source | status |
|---|---|
| flights | ok |
| metar | ok |
| holidays | ok |
| metar_network | ok |
| adsb | ok |
| forecast | error: URLError(TimeoutError('_ssl.c:994: The handshake operation timed out')) |
| opensky_auth | ok |
| opensky_flights | ok |

## Flights

- change rows: 7502, flight numbers: 3853, physical flights: 2542
- codeshares: 784 physical flights carry 2095 codes (max 5 codes on one flight); groups holding two codes of the same airline (suspect merge of distinct flights): 6
- final status seen: 1348 (11 canceled), not final yet: 1194
- scheduled > 6 h before the last poll but never final (left the board without DEPARTED/LANDED/CANCELED): 7 of 1294 (0.5%)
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

Status values (rows): A/CANCELED: 10, A/DELAYED: 42, A/EARLY: 1, A/FINAL: 950, A/LANDED: 1013, A/LANDING: 807, A/NOT FINAL: 1616, D/CANCELED: 2, D/DELAYED: 31, D/DEPARTED: 981, D/EARLY: 2, D/ON TIME: 2047

## Weather & forecast coverage

- LLBG METAR: 150 obs, 12-10 01:20 → 12-13 03:50 UTC, largest gap 30 min
- network METAR: 11326 obs from 85 stations
- forecast: 70 issues, largest gap 180 min


## Q2 · Delay distribution (minutes, actual − scheduled)

| direction   |   count |   mean |   std |   min |   10% |   50% |   90% |   max |
|:------------|--------:|-------:|------:|------:|------:|------:|------:|------:|
| A           |     682 |    6.2 |  40.3 |   -49 |   -24 |    -1 |    37 |   590 |
| D           |     655 |   33.9 |  49.5 |  -196 |     9 |    25 |    57 |   609 |

## Q3/Q4 · Results on the test period

MAE = mean absolute error in minutes (lower is better); within15 = % predicted within ±15 min; bias > 0 = predicts too late. **B3 board+offset** is the baseline to beat.

|                 |   horizon_h |   MAE |   bias |   within15 |   n |
|:----------------|------------:|------:|-------:|-----------:|----:|
| B0 on time      |          24 |  19.8 |   -7   |       41.5 | 142 |
| B1 history      |          24 |  17.6 |    5.5 |       49.3 | 142 |
| B2 board        |          24 |  19.8 |   -7   |       41.5 | 142 |
| B3 board+offset |          24 |  15.8 |    0.5 |       54.9 | 142 |
| HGB             |          24 |  16.1 |    0.8 |       50   | 142 |
| LGBM            |          24 |  15.8 |    0.1 |       50   | 142 |
| XGB             |          24 |  16.9 |    2.7 |       50.7 | 142 |
| B0 on time      |           6 |  19.3 |   -9.5 |       48   | 244 |
| B1 history      |           6 |  16.9 |    2   |       54.1 | 244 |
| B2 board        |           6 |  19   |   -9.7 |       48.8 | 244 |
| B3 board+offset |           6 |  15.7 |    2.8 |       57   | 244 |
| HGB             |           6 |  16.3 |    2.7 |       54.1 | 244 |
| LGBM            |           6 |  16.8 |    3.2 |       50.4 | 244 |
| XGB             |           6 |  18.6 |    4.7 |       47.1 | 244 |
| B0 on time      |           2 |  21.7 |  -12.1 |       47.4 | 270 |
| B1 history      |           2 |  19.2 |    0.6 |       54.8 | 270 |
| B2 board        |           2 |  15.5 |   -9.2 |       63   | 270 |
| B3 board+offset |           2 |  12   |    1.5 |       74.8 | 270 |
| HGB             |           2 |  13.7 |    0.4 |       69.6 | 270 |
| LGBM            |           2 |  13.2 |   -0.7 |       74.8 | 270 |
| XGB             |           2 |  14.7 |   -0.3 |       69.6 | 270 |
| B0 on time      |           1 |  21.5 |  -11.9 |       48   | 273 |
| B1 history      |           1 |  19.2 |    0.7 |       54.9 | 273 |
| B2 board        |           1 |  12.1 |   -6.6 |       71.1 | 273 |
| B3 board+offset |           1 |   8.7 |    4.1 |       83.9 | 273 |
| HGB             |           1 |  11   |    1.2 |       79.5 | 273 |
| LGBM            |           1 |  11.5 |    2.6 |       81.7 | 273 |
| XGB             |           1 |  12.2 |    1.4 |       78.8 | 273 |

![MAE by horizon](mae_by_horizon.png)

## Q5 · What drives the prediction (permutation importance, best model)

Minutes of MAE lost when the feature is shuffled — higher = more useful.

|                   |   24h (LGBM) |   6h (HGB) |   2h (LGBM) |   1h (HGB) |
|:------------------|-------------:|-----------:|------------:|-----------:|
| board_delay       |         0    |       0.1  |        7.2  |      11.04 |
| hist_airline_mean |         1.24 |       1.3  |        0.9  |       0.9  |
| hist_route_mean   |         2.74 |       0.06 |        0.06 |       0.13 |
| airline           |         0.02 |       0.23 |        0.32 |       0.12 |
| direction         |         0.02 |       0.11 |        0.19 |       0.36 |
| ib_status         |         0    |       0.02 |        0.34 |       0.32 |
| country           |         0.03 |       0.31 |        0.16 |       0.12 |
| load_2h           |         0.06 |       0.08 |        0.14 |       0.12 |
| far_cloud_base_ft |         0.29 |       0.08 |       -0    |       0.01 |
| fc_visibility     |         0.09 |       0.08 |        0.07 |       0.11 |
| airport           |         0.05 |      -0.1  |        0.31 |       0.07 |
| far_wspd          |         0.11 |       0.14 |        0.02 |       0.03 |

## Q6 · Is the 80% interval honest?

Share of test flights inside the predicted 80% range (target: 80). "raw" = quantile models alone; "calibrated" = after conformal widening.

|                                |   24h |   6h |   2h |   1h |
|:-------------------------------|------:|-----:|-----:|-----:|
| raw: inside 80%                |  55.6 | 48.4 | 56.7 | 50.9 |
| raw: median width (min)        |  41.3 | 33.3 | 22.9 | 19.6 |
| calibrated: inside 80%         |  66.9 | 80.3 | 84.8 | 88.6 |
| calibrated: median width (min) |  52.4 | 55.6 | 38.8 | 39.3 |

## Q7 · Learning curve (does more data help?)

Not enough days yet.

## Notes

- 24h: train 11.12–12.12 (329), test 12.12–13.12 (142)
- 6h: train 10.12–11.12 (569), test 11.12–13.12 (244)
- 2h: train 10.12–11.12 (627), test 11.12–13.12 (270)
- 1h: train 10.12–11.12 (637), test 11.12–13.12 (273)