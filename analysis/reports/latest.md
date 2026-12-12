# Delay prediction report — 2026-12-12 04:05 UTC

- polls: 160, 10.12 04:18 → 12.12 04:00 UTC
- physical flights: 2190 (670 with codeshares), labelled: 1110, canceled: 10
- models available: HGB, LGBM, XGB

# Data quality — 2026-12-12 04:05 UTC

Data: `/home/runner/work/tlv-flight-delays/tlv-flight-delays/data`

## Flags

⚠️ gap of 135 min between polls, ending 2026-12-10 07:08 UTC
⚠️ 4 codeshare groups hold two codes of the same airline (distinct flights merged?) e.g. LO155, LY9252, LY9255; U8461, U8463; IZ772, IZ776
⚠️ forecast issue gap of 180 min

## Polls

194 collector runs seen (160 with board changes), 2026-12-10 04:18 → 2026-12-12 04:00 UTC (expected one every 15 min = 96/day). Runs are detected from data/changes + data/adsb; a run that wrote neither is invisible.

| UTC day | runs | with board changes | expected | largest gap (min) | gaps > 40 min |
|---|---|---|---|---|---|
| 2026-12-10 | 78 | 68 | 79 | 135 | 1 |
| 2026-12-11 | 99 | 76 | 96 | 15 | 0 |
| 2026-12-12 | 17 | 16 | 17 | 15 | 0 |

## Sources (data/status.json)

Last run: 2026-12-12T04:00:40Z (5 min ago)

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

- change rows: 6119, flight numbers: 3302, physical flights: 2190
- codeshares: 670 physical flights carry 1782 codes (max 5 codes on one flight); groups holding two codes of the same airline (suspect merge of distinct flights): 4
- final status seen: 1120 (10 canceled), not final yet: 1070
- scheduled > 6 h before the last poll but never final (left the board without DEPARTED/LANDED/CANCELED): 5 of 1099 (0.5%)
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
| WZ016 | D | ZIA | 2026-12-11 21:55 |

Status values (rows): A/CANCELED: 8, A/DELAYED: 31, A/FINAL: 714, A/LANDED: 828, A/LANDING: 596, A/NOT FINAL: 1335, D/CANCELED: 2, D/DELAYED: 29, D/DEPARTED: 838, D/EARLY: 1, D/ON TIME: 1737

## Weather & forecast coverage

- LLBG METAR: 102 obs, 12-10 01:20 → 12-12 03:50 UTC, largest gap 30 min
- network METAR: 7515 obs from 85 stations
- forecast: 47 issues, largest gap 180 min


## Q2 · Delay distribution (minutes, actual − scheduled)

| direction   |   count |   mean |   std |   min |   10% |   50% |   90% |   max |
|:------------|--------:|-------:|------:|------:|------:|------:|------:|------:|
| A           |     553 |    7.5 |  42.9 |   -49 |   -24 |     0 |    39 |   590 |
| D           |     557 |   35.3 |  50.9 |  -196 |    11 |    26 |    60 |   609 |

## Q3/Q4 · Results on the test period

MAE = mean absolute error in minutes (lower is better); within15 = % predicted within ±15 min; bias > 0 = predicts too late. **B3 board+offset** is the baseline to beat.

|                 |   horizon_h |   MAE |   bias |   within15 |   n |
|:----------------|------------:|------:|-------:|-----------:|----:|
| B0 on time      |           6 |  24.2 |  -17.6 |       51.7 | 178 |
| B1 history      |           6 |  23.9 |   -3.4 |       55.1 | 178 |
| B2 board        |           6 |  23.2 |  -18.7 |       55.1 | 178 |
| B3 board+offset |           6 |  19.5 |   -8.2 |       60.7 | 178 |
| HGB             |           6 |  19.8 |   -8   |       58.4 | 178 |
| LGBM            |           6 |  20   |   -8.3 |       57.9 | 178 |
| XGB             |           6 |  20.4 |   -7.5 |       52.2 | 178 |
| B0 on time      |           2 |  26.4 |  -18.7 |       48.8 | 205 |
| B1 history      |           2 |  25   |   -2.9 |       54.6 | 205 |
| B2 board        |           2 |  19.7 |  -15.5 |       67.8 | 205 |
| B3 board+offset |           2 |  16.5 |   -4.8 |       73.7 | 205 |
| HGB             |           2 |  16.6 |   -6.3 |       72.7 | 205 |
| LGBM            |           2 |  17.3 |   -6   |       68.8 | 205 |
| XGB             |           2 |  18.9 |   -4.8 |       62   | 205 |
| B0 on time      |           1 |  26.4 |  -18.7 |       48.8 | 205 |
| B1 history      |           1 |  25.1 |   -2.9 |       54.6 | 205 |
| B2 board        |           1 |  16.8 |  -13.3 |       72.2 | 205 |
| B3 board+offset |           1 |  13.8 |   -3.7 |       79   | 205 |
| HGB             |           1 |  14.1 |   -6.5 |       82   | 205 |
| LGBM            |           1 |  14.2 |   -6.2 |       81   | 205 |
| XGB             |           1 |  17   |   -5   |       66.3 | 205 |

![MAE by horizon](mae_by_horizon.png)

## Q5 · What drives the prediction (permutation importance, best model)

Minutes of MAE lost when the feature is shuffled — higher = more useful.

|                   |   6h (HGB) |   2h (HGB) |   1h (HGB) |
|:------------------|-----------:|-----------:|-----------:|
| board_delay       |       0    |       8.47 |      12.65 |
| hist_airline_mean |       1.83 |       0.49 |       0.7  |
| airline           |       0.17 |       0.19 |       0.04 |
| ib_status         |      -0.06 |       0.26 |       0.14 |
| country           |       0.08 |       0.23 |       0.02 |
| hist_route_mean   |       0.33 |      -0.12 |       0.1  |
| recent_mean_delay |       0.06 |       0.17 |       0.03 |
| hour              |       0.21 |       0.02 |       0    |
| load_2h           |      -0.04 |      -0    |       0.27 |
| rot_slack_min     |       0.03 |       0.06 |       0.06 |
| far_wspd          |       0.04 |       0.04 |       0.03 |
| far_cloud_base_ft |      -0.12 |       0.1  |       0.1  |

## Q6 · Is the 80% interval honest?

Share of test flights inside the predicted 80% range (target: 80). "raw" = quantile models alone; "calibrated" = after conformal widening.

|                                |   6h |   2h |   1h |
|:-------------------------------|-----:|-----:|-----:|
| raw: inside 80%                | 59.6 | 55.1 | 53.2 |
| raw: median width (min)        | 34.5 | 21.1 | 18.6 |
| calibrated: inside 80%         | 82   | 83.9 | 80   |
| calibrated: median width (min) | 58.5 | 37   | 31   |

## Q7 · Learning curve (does more data help?)

Not enough days yet.

## Notes

- 24h: only 246 labelled flights — need 250+
- 6h: train 10.12–11.12 (408), test 11.12–12.12 (178)
- 2h: train 10.12–11.12 (465), test 11.12–12.12 (205)
- 1h: train 10.12–11.12 (478), test 11.12–12.12 (205)