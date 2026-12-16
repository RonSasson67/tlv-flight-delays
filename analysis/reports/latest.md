# Delay prediction report — 2026-12-16 04:08 UTC

- polls: 490, 10.12 04:18 → 16.12 04:00 UTC
- physical flights: 3648 (1124 with codeshares), labelled: 2523, canceled: 20
- models available: HGB, LGBM, XGB

# Data quality — 2026-12-16 04:08 UTC

Data: `/home/runner/work/tlv-flight-delays/tlv-flight-delays/data`

## Flags

⚠️ gap of 135 min between polls, ending 2026-12-10 07:08 UTC
⚠️ 2 codeshare groups hold two codes of the same airline (distinct flights merged?) e.g. LO155, LY9252, LY9255; BZ441, BZ443
⚠️ forecast issue gap of 180 min

## Polls

578 collector runs seen (490 with board changes), 2026-12-10 04:18 → 2026-12-16 04:00 UTC (expected one every 15 min = 96/day). Runs are detected from data/changes + data/adsb; a run that wrote neither is invisible.

| UTC day | runs | with board changes | expected | largest gap (min) | gaps > 40 min |
|---|---|---|---|---|---|
| 2026-12-10 | 78 | 68 | 79 | 135 | 1 |
| 2026-12-11 | 99 | 76 | 96 | 15 | 0 |
| 2026-12-12 | 96 | 84 | 96 | 15 | 0 |
| 2026-12-13 | 96 | 89 | 96 | 15 | 0 |
| 2026-12-14 | 96 | 77 | 96 | 16 | 0 |
| 2026-12-15 | 96 | 85 | 96 | 15 | 0 |
| 2026-12-16 | 17 | 11 | 17 | 15 | 0 |

## Sources (data/status.json)

Last run: 2026-12-16T04:00:42Z (8 min ago)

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

- change rows: 15269, flight numbers: 5531, physical flights: 3648
- codeshares: 1124 physical flights carry 3007 codes (max 5 codes on one flight); groups holding two codes of the same airline (suspect merge of distinct flights): 2
- final status seen: 2543 (20 canceled), not final yet: 1105
- scheduled > 6 h before the last poll but never final (left the board without DEPARTED/LANDED/CANCELED): 10 of 2500 (0.4%)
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

Status values (rows): A/CANCELED: 20, A/DELAYED: 78, A/EARLY: 13, A/FINAL: 2259, A/LANDED: 1939, A/LANDING: 1840, A/NOT FINAL: 2453, D/CANCELED: 7, D/DELAYED: 50, D/DEPARTED: 1884, D/EARLY: 6, D/ON TIME: 4720

## Weather & forecast coverage

- LLBG METAR: 294 obs, 12-10 01:20 → 12-16 03:50 UTC, largest gap 30 min
- network METAR: 23071 obs from 88 stations
- forecast: 143 issues, largest gap 180 min


## Q2 · Delay distribution (minutes, actual − scheduled)

| direction   |   count |   mean |   std |   min |   10% |   50% |   90% |   max |
|:------------|--------:|-------:|------:|------:|------:|------:|------:|------:|
| A           |    1275 |    6.1 |  35.9 |   -59 |   -21 |    -1 |    37 |   590 |
| D           |    1248 |   33.5 |  42.7 |  -196 |    11 |    26 |    57 |   609 |

## Q3/Q4 · Results on the test period

MAE = mean absolute error in minutes (lower is better); within15 = % predicted within ±15 min; bias > 0 = predicts too late. **B3 board+offset** is the baseline to beat.

|                 |   horizon_h |   MAE |   bias |   within15 |   n |
|:----------------|------------:|------:|-------:|-----------:|----:|
| B0 on time      |          24 |  22.7 |  -16.3 |       44.6 | 496 |
| B1 history      |          24 |  17.1 |   -3   |       65.1 | 496 |
| B2 board        |          24 |  22.7 |  -16.3 |       44.6 | 496 |
| B3 board+offset |          24 |  15.6 |   -5.7 |       67.1 | 496 |
| HGB             |          24 |  15.4 |   -3.8 |       67.7 | 496 |
| LGBM            |          24 |  15.6 |   -3.8 |       65.9 | 496 |
| XGB             |          24 |  15.8 |   -2.6 |       66.1 | 496 |
| B0 on time      |           6 |  22.5 |  -16   |       44.9 | 603 |
| B1 history      |           6 |  16.7 |   -3.1 |       63.2 | 603 |
| B2 board        |           6 |  20.5 |  -15   |       47.1 | 603 |
| B3 board+offset |           6 |  13.7 |   -3.1 |       69.7 | 603 |
| HGB             |           6 |  14.7 |   -2.9 |       67   | 603 |
| LGBM            |           6 |  14.8 |   -3.3 |       67.2 | 603 |
| XGB             |           6 |  15.8 |   -2.6 |       64.5 | 603 |
| B0 on time      |           2 |  22.9 |  -16.4 |       44.5 | 625 |
| B1 history      |           2 |  16.8 |   -3.7 |       63.4 | 625 |
| B2 board        |           2 |  17.9 |  -13.6 |       58.6 | 625 |
| B3 board+offset |           2 |  11   |   -2.7 |       81.3 | 625 |
| HGB             |           2 |  10.5 |   -2.5 |       83.5 | 625 |
| LGBM            |           2 |  10.6 |   -2.8 |       83   | 625 |
| XGB             |           2 |  11.6 |   -3   |       81.6 | 625 |
| B0 on time      |           1 |  23.2 |  -16.7 |       44.4 | 629 |
| B1 history      |           1 |  17   |   -4   |       63   | 629 |
| B2 board        |           1 |  16.7 |  -11.8 |       60.9 | 629 |
| B3 board+offset |           1 |   9.7 |   -0.8 |       84.6 | 629 |
| HGB             |           1 |   9.3 |   -1.7 |       86.2 | 629 |
| LGBM            |           1 |   9.2 |   -1.6 |       87.1 | 629 |
| XGB             |           1 |  10.1 |   -1.9 |       84.4 | 629 |

![MAE by horizon](mae_by_horizon.png)

## Q5 · What drives the prediction (permutation importance, best model)

Minutes of MAE lost when the feature is shuffled — higher = more useful.

|                   |   24h (HGB) |   6h (HGB) |   2h (HGB) |   1h (LGBM) |
|:------------------|------------:|-----------:|-----------:|------------:|
| board_delay       |        0    |       1.38 |       9.38 |       13.03 |
| direction         |        2.72 |       3.04 |       0.45 |        2.77 |
| airline           |        0.43 |       0.69 |       0.62 |        0.32 |
| ib_status         |        0    |       0.01 |       1.61 |        0.1  |
| hist_airline_mean |        0.19 |       0.3  |       0.56 |        0.52 |
| airport           |        0.1  |       0.25 |       0.61 |        0.51 |
| country           |        0.43 |       0.41 |       0.3  |        0.06 |
| hist_route_mean   |        0.28 |       0.1  |       0.28 |        0.3  |
| load_2h           |        0.06 |       0.08 |       0.15 |        0.21 |
| hist_airline_n    |        0.06 |       0.18 |       0.07 |        0.19 |
| recent_mean_delay |        0.04 |       0.05 |       0.1  |        0.06 |
| hour              |        0.08 |       0.08 |       0.04 |        0.04 |

## Q6 · Is the 80% interval honest?

Share of test flights inside the predicted 80% range (target: 80). "raw" = quantile models alone; "calibrated" = after conformal widening.

|                                |   24h |   6h |   2h |   1h |
|:-------------------------------|------:|-----:|-----:|-----:|
| raw: inside 80%                |  70.6 | 68   | 64.6 | 63   |
| raw: median width (min)        |  35.5 | 30   | 23.4 | 20.4 |
| calibrated: inside 80%         |  85.5 | 85.6 | 79.8 | 78.9 |
| calibrated: median width (min) |  47.8 | 45.3 | 30.9 | 27.3 |

## Q7 · Learning curve (does more data help?)

|   train_days |   n_train |   MAE |
|-------------:|----------:|------:|
|            1 |       431 |  11.4 |
|            2 |       746 |  10.6 |
|            3 |       941 |  10   |

![Learning curve](learning_curve.png)

## Notes

- 24h: train 11.12–14.12 (1158), test 14.12–16.12 (496)
- 6h: train 10.12–14.12 (1394), test 14.12–16.12 (603)
- 2h: train 10.12–14.12 (1456), test 14.12–16.12 (625)
- 1h: train 10.12–14.12 (1465), test 14.12–16.12 (629)