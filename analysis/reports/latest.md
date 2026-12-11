# Delay prediction report — 2026-12-11 05:04 UTC

- polls: 87, 10.12 04:18 → 11.12 05:00 UTC
- physical flights: 1823 (554 with codeshares), labelled: 868, canceled: 6
- models available: HGB, LGBM, XGB

# Data quality — 2026-12-11 05:04 UTC

Data: `/home/runner/work/tlv-flight-delays/tlv-flight-delays/data`

## Flags

⚠️ gap of 135 min between polls, ending 2026-12-10 07:08 UTC
⚠️ 4 codeshare groups hold two codes of the same airline (distinct flights merged?) e.g. LO155, LY9252, LY9255; U8461, U8463; IZ772, IZ776
⚠️ forecast issue gap of 180 min

## Polls

101 collector runs seen (87 with board changes), 2026-12-10 04:18 → 2026-12-11 05:01 UTC (expected one every 15 min = 96/day). Runs are detected from data/changes + data/adsb; a run that wrote neither is invisible.

| UTC day | runs | with board changes | expected | largest gap (min) | gaps > 40 min |
|---|---|---|---|---|---|
| 2026-12-10 | 78 | 68 | 79 | 135 | 1 |
| 2026-12-11 | 23 | 19 | 21 | 15 | 0 |

## Sources (data/status.json)

Last run: 2026-12-11T05:01:54Z (3 min ago)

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

- change rows: 4728, flight numbers: 2738, physical flights: 1823
- codeshares: 554 physical flights carry 1469 codes (max 5 codes on one flight); groups holding two codes of the same airline (suspect merge of distinct flights): 4
- final status seen: 874 (6 canceled), not final yet: 949
- scheduled > 6 h before the last poll but never final (left the board without DEPARTED/LANDED/CANCELED): 1 of 801 (0.1%)
- estimate (CHPTOL) missing/unparseable: 0 rows, 0 flight numbers in their latest version, 0 final flights without a usable time
- scheduled time (CHSTOL) unparseable (incl. DST-ambiguous hour): 0 rows
- duplicate (poll, flight) rows: 0

Examples of flights that never got a final status:

| codes | dir | airport | scheduled (UTC) |
|---|---|---|---|
| IZ909 | D | OTP | 2026-12-10 21:45 |

Status values (rows): A/CANCELED: 5, A/DELAYED: 21, A/FINAL: 511, A/LANDED: 643, A/LANDING: 417, A/NOT FINAL: 1033, D/CANCELED: 1, D/DELAYED: 9, D/DEPARTED: 677, D/EARLY: 1, D/ON TIME: 1410

## Weather & forecast coverage

- LLBG METAR: 56 obs, 12-10 01:20 → 12-11 04:50 UTC, largest gap 30 min
- network METAR: 3914 obs from 82 stations
- forecast: 24 issues, largest gap 180 min


## Q2 · Delay distribution (minutes, actual − scheduled)

| direction   |   count |   mean |   std |   min |   10% |   50% |   90% |   max |
|:------------|--------:|-------:|------:|------:|------:|------:|------:|------:|
| A           |     426 |    4.9 |  29.7 |   -49 |   -24 |     0 |  37   |   177 |
| D           |     442 |   32.6 |  26.3 |  -196 |    13 |    27 |  57.9 |   193 |

## Q3/Q4 · Results on the test period

MAE = mean absolute error in minutes (lower is better); within15 = % predicted within ±15 min; bias > 0 = predicts too late. **B3 board+offset** is the baseline to beat.

|                 |   horizon_h |   MAE |   bias |   within15 |   n |
|:----------------|------------:|------:|-------:|-----------:|----:|
| B0 on time      |           6 |  23.8 |  -15.2 |       36.5 | 104 |
| B1 history      |           6 |  18.4 |   -1.4 |       54.8 | 104 |
| B2 board        |           6 |  21.8 |  -15.1 |       38.5 | 104 |
| B3 board+offset |           6 |  15.8 |   -1.3 |       65.4 | 104 |
| HGB             |           6 |  17.4 |   -4.2 |       55.8 | 104 |
| LGBM            |           6 |  17.6 |   -3.3 |       54.8 | 104 |
| XGB             |           6 |  19.3 |    1.1 |       51.9 | 104 |
| B0 on time      |           2 |  23.7 |  -14.5 |       39.7 | 131 |
| B1 history      |           2 |  19.4 |    1.2 |       54.2 | 131 |
| B2 board        |           2 |  18   |  -12   |       51.1 | 131 |
| B3 board+offset |           2 |  13.1 |    1.6 |       73.3 | 131 |
| HGB             |           2 |  13.6 |   -0.6 |       67.9 | 131 |
| LGBM            |           2 |  14.1 |    0.2 |       62.6 | 131 |
| XGB             |           2 |  15.6 |    1.6 |       58   | 131 |
| B0 on time      |           1 |  23.3 |  -14.3 |       40.6 | 133 |
| B1 history      |           1 |  19   |    1.1 |       54.9 | 133 |
| B2 board        |           1 |  15.2 |   -9.4 |       59.4 | 133 |
| B3 board+offset |           1 |  10.1 |    3.2 |       81.2 | 133 |
| HGB             |           1 |  11.5 |    1.2 |       74.4 | 133 |
| LGBM            |           1 |  12.5 |    3.5 |       72.2 | 133 |
| XGB             |           1 |  13.5 |    1   |       63.9 | 133 |

![MAE by horizon](mae_by_horizon.png)

## Q5 · What drives the prediction (permutation importance, best model)

Minutes of MAE lost when the feature is shuffled — higher = more useful.

|                   |   6h (HGB) |   2h (HGB) |   1h (HGB) |
|:------------------|-----------:|-----------:|-----------:|
| board_delay       |       0    |       6.95 |       9.66 |
| hist_airline_mean |       1.25 |       0.92 |       1.74 |
| ib_status         |       0    |       1.17 |       0.04 |
| n_codes           |       0.25 |       0.06 |       0.07 |
| hist_airline_n    |      -0.06 |       0.1  |       0.24 |
| country           |       0.18 |      -0.01 |      -0.05 |
| airline           |       0.05 |      -0.02 |       0.05 |
| far_visib_num     |      -0    |       0.02 |       0    |
| fc_wind_gusts_10m |       0.01 |       0    |       0.01 |
| rot_in_landed     |       0    |       0    |       0    |
| tlv_visib_num     |       0    |       0    |       0    |
| rot_share         |       0    |       0    |       0    |

## Q6 · Is the 80% interval honest?

Share of test flights inside the predicted 80% range (target: 80). "raw" = quantile models alone; "calibrated" = after conformal widening.

|                                |   6h |   2h |   1h |
|:-------------------------------|-----:|-----:|-----:|
| raw: inside 80%                | 53.8 | 50.4 | 67.7 |
| raw: median width (min)        | 32.7 | 24.7 | 34.4 |
| calibrated: inside 80%         | 77.9 | 74   | 86.5 |
| calibrated: median width (min) | 51.6 | 37.9 | 46.4 |

## Q7 · Learning curve (does more data help?)

Not enough days yet.

## Notes

- 24h: only 8 labelled flights — need 250+
- 6h: train 10.12–10.12 (240), test 10.12–11.12 (104)
- 2h: train 10.12–10.12 (297), test 10.12–11.12 (131)
- 1h: train 10.12–10.12 (308), test 10.12–11.12 (133)