# Delay prediction report — 2026-12-11 11:43 UTC

- polls: 106, 10.12 04:18 → 11.12 11:39 UTC
- physical flights: 1934 (579 with codeshares), labelled: 967, canceled: 8
- models available: HGB, LGBM, XGB

# Data quality — 2026-12-11 11:43 UTC

Data: `/home/runner/work/tlv-flight-delays/tlv-flight-delays/data`

## Flags

⚠️ gap of 135 min between polls, ending 2026-12-10 07:08 UTC
⚠️ 4 codeshare groups hold two codes of the same airline (distinct flights merged?) e.g. LO155, LY9252, LY9255; U8461, U8463; IZ772, IZ776
⚠️ forecast issue gap of 180 min

## Polls

128 collector runs seen (106 with board changes), 2026-12-10 04:18 → 2026-12-11 11:39 UTC (expected one every 15 min = 96/day). Runs are detected from data/changes + data/adsb; a run that wrote neither is invisible.

| UTC day | runs | with board changes | expected | largest gap (min) | gaps > 40 min |
|---|---|---|---|---|---|
| 2026-12-10 | 78 | 68 | 79 | 135 | 1 |
| 2026-12-11 | 50 | 38 | 47 | 15 | 0 |

## Sources (data/status.json)

Last run: 2026-12-11T11:39:52Z (4 min ago)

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

- change rows: 5228, flight numbers: 2891, physical flights: 1934
- codeshares: 579 physical flights carry 1536 codes (max 5 codes on one flight); groups holding two codes of the same airline (suspect merge of distinct flights): 4
- final status seen: 975 (8 canceled), not final yet: 959
- scheduled > 6 h before the last poll but never final (left the board without DEPARTED/LANDED/CANCELED): 5 of 891 (0.6%)
- estimate (CHPTOL) missing/unparseable: 0 rows, 0 flight numbers in their latest version, 0 final flights without a usable time
- scheduled time (CHSTOL) unparseable (incl. DST-ambiguous hour): 0 rows
- duplicate (poll, flight) rows: 0

Examples of flights that never got a final status:

| codes | dir | airport | scheduled (UTC) |
|---|---|---|---|
| IZ909 | D | OTP | 2026-12-10 21:45 |
| EY609, LY9610 | A | AUH | 2026-12-11 02:30 |
| LX257 | D | ZRH | 2026-12-11 03:20 |
| EY610, LY9613 | D | AUH | 2026-12-11 04:20 |
| IZ910 | A | OTP | 2026-12-11 04:30 |

Status values (rows): A/CANCELED: 6, A/DELAYED: 29, A/FINAL: 628, A/LANDED: 690, A/LANDING: 468, A/NOT FINAL: 1088, D/CANCELED: 2, D/DELAYED: 14, D/DEPARTED: 764, D/EARLY: 1, D/ON TIME: 1538

## Weather & forecast coverage

- LLBG METAR: 69 obs, 12-10 01:20 → 12-11 11:20 UTC, largest gap 30 min
- network METAR: 4964 obs from 84 stations
- forecast: 30 issues, largest gap 180 min


## Q2 · Delay distribution (minutes, actual − scheduled)

| direction   |   count |   mean |   std |   min |   10% |   50% |   90% |   max |
|:------------|--------:|-------:|------:|------:|------:|------:|------:|------:|
| A           |     462 |    4.8 |  31.9 |   -49 |   -25 |    -1 |    36 |   275 |
| D           |     505 |   32.2 |  27.3 |  -196 |    12 |    26 |    57 |   214 |

## Q3/Q4 · Results on the test period

MAE = mean absolute error in minutes (lower is better); within15 = % predicted within ±15 min; bias > 0 = predicts too late. **B3 board+offset** is the baseline to beat.

|                 |   horizon_h |   MAE |   bias |   within15 |   n |
|:----------------|------------:|------:|-------:|-----------:|----:|
| B0 on time      |           6 |  24.5 |  -16.7 |       35.3 | 133 |
| B1 history      |           6 |  16.7 |    1.3 |       66.2 | 133 |
| B2 board        |           6 |  20.6 |  -17.8 |       42.9 | 133 |
| B3 board+offset |           6 |  12   |    0.9 |       76.7 | 133 |
| HGB             |           6 |  14.8 |    1.3 |       65.4 | 133 |
| LGBM            |           6 |  15.8 |    2.7 |       61.7 | 133 |
| XGB             |           6 |  16.8 |    2.9 |       65.4 | 133 |
| B0 on time      |           2 |  26.4 |  -17.4 |       36.7 | 158 |
| B1 history      |           2 |  20.8 |    1.6 |       59.5 | 158 |
| B2 board        |           2 |  19.9 |  -16.6 |       51.9 | 158 |
| B3 board+offset |           2 |  13.9 |    1.2 |       76.6 | 158 |
| HGB             |           2 |  14.3 |   -3.5 |       67.7 | 158 |
| LGBM            |           2 |  14.8 |   -2.7 |       71.5 | 158 |
| XGB             |           2 |  16.9 |   -1   |       64.6 | 158 |
| B0 on time      |           1 |  26.1 |  -17.2 |       36.8 | 163 |
| B1 history      |           1 |  20.3 |    1.6 |       60.7 | 163 |
| B2 board        |           1 |  18.5 |  -15   |       54.6 | 163 |
| B3 board+offset |           1 |  12.6 |    1.8 |       79.8 | 163 |
| HGB             |           1 |  14   |    0.4 |       67.5 | 163 |
| LGBM            |           1 |  13.9 |   -0.4 |       73   | 163 |
| XGB             |           1 |  15.9 |    0.9 |       69.9 | 163 |

![MAE by horizon](mae_by_horizon.png)

## Q5 · What drives the prediction (permutation importance, best model)

Minutes of MAE lost when the feature is shuffled — higher = more useful.

|                   |   6h (HGB) |   2h (HGB) |   1h (LGBM) |
|:------------------|-----------:|-----------:|------------:|
| board_delay       |       0    |       6    |        7.97 |
| hist_airline_mean |       2.5  |       1.25 |        0.94 |
| direction         |       0.7  |       0.24 |        0.37 |
| country           |       0.43 |       0.12 |        0.11 |
| hist_route_mean   |       0.6  |      -0.12 |        0.13 |
| ib_status         |      -0.08 |       0.7  |       -0.15 |
| airline           |       0.11 |       0.12 |        0.04 |
| n_codes           |       0.05 |       0.01 |        0.21 |
| hist_airline_n    |       0.03 |       0.01 |        0.17 |
| far_wspd          |      -0.08 |       0.2  |        0.1  |
| recent_mean_delay |       0.03 |      -0.05 |        0.07 |
| terminal          |       0    |       0.02 |       -0    |

## Q6 · Is the 80% interval honest?

Share of test flights inside the predicted 80% range (target: 80). "raw" = quantile models alone; "calibrated" = after conformal widening.

|                                |   6h |   2h |   1h |
|:-------------------------------|-----:|-----:|-----:|
| raw: inside 80%                | 55.6 | 55.1 | 55.2 |
| raw: median width (min)        | 36.6 | 21.2 | 22.9 |
| calibrated: inside 80%         | 88   | 90.5 | 82.2 |
| calibrated: median width (min) | 61   | 45.1 | 36.4 |

## Q7 · Learning curve (does more data help?)

Not enough days yet.

## Notes

- 24h: only 106 labelled flights — need 250+
- 6h: train 10.12–11.12 (310), test 11.12–11.12 (133)
- 2h: train 10.12–11.12 (369), test 11.12–11.12 (158)
- 1h: train 10.12–11.12 (377), test 11.12–11.12 (163)