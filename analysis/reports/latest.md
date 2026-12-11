# Delay prediction report — 2026-12-11 04:56 UTC

- polls: 86, 10.12 04:18 → 11.12 04:45 UTC
- physical flights: 1817 (552 with codeshares), labelled: 862, canceled: 6
- models available: HGB, LGBM, XGB

# Data quality — 2026-12-11 04:56 UTC

Data: `/home/runner/work/tlv-flight-delays/tlv-flight-delays/data`

## Flags

⚠️ gap of 135 min between polls, ending 2026-12-10 07:08 UTC
⚠️ 4 codeshare groups hold two codes of the same airline (distinct flights merged?) e.g. LO155, LY9252, LY9255; U8461, U8463; IZ772, IZ776
⚠️ forecast issue gap of 180 min

## Polls

99 collector runs seen (86 with board changes), 2026-12-10 04:18 → 2026-12-11 04:52 UTC (expected one every 15 min = 96/day). Runs are detected from data/changes + data/adsb; a run that wrote neither is invisible.

| UTC day | runs | with board changes | expected | largest gap (min) | gaps > 40 min |
|---|---|---|---|---|---|
| 2026-12-10 | 78 | 68 | 79 | 135 | 1 |
| 2026-12-11 | 21 | 18 | 20 | 15 | 0 |

## Sources (data/status.json)

Last run: 2026-12-11T04:52:06Z (5 min ago)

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

- change rows: 4708, flight numbers: 2730, physical flights: 1817
- codeshares: 552 physical flights carry 1465 codes (max 5 codes on one flight); groups holding two codes of the same airline (suspect merge of distinct flights): 4
- final status seen: 868 (6 canceled), not final yet: 949
- scheduled > 6 h before the last poll but never final (left the board without DEPARTED/LANDED/CANCELED): 1 of 797 (0.1%)
- estimate (CHPTOL) missing/unparseable: 0 rows, 0 flight numbers in their latest version, 0 final flights without a usable time
- scheduled time (CHSTOL) unparseable (incl. DST-ambiguous hour): 0 rows
- duplicate (poll, flight) rows: 0

Examples of flights that never got a final status:

| codes | dir | airport | scheduled (UTC) |
|---|---|---|---|
| IZ909 | D | OTP | 2026-12-10 21:45 |

Status values (rows): A/CANCELED: 5, A/DELAYED: 21, A/FINAL: 510, A/LANDED: 642, A/LANDING: 414, A/NOT FINAL: 1033, D/CANCELED: 1, D/DELAYED: 9, D/DEPARTED: 672, D/EARLY: 1, D/ON TIME: 1400

## Weather & forecast coverage

- LLBG METAR: 55 obs, 12-10 01:20 → 12-11 04:20 UTC, largest gap 30 min
- network METAR: 3872 obs from 82 stations
- forecast: 23 issues, largest gap 180 min


## Q2 · Delay distribution (minutes, actual − scheduled)

| direction   |   count |   mean |   std |   min |   10% |   50% |   90% |   max |
|:------------|--------:|-------:|------:|------:|------:|------:|------:|------:|
| A           |     425 |    4.6 |  29.2 |   -49 |   -24 |     0 |  36.6 |   177 |
| D           |     437 |   32.7 |  26.4 |  -196 |    13 |    27 |  58.4 |   193 |

## Q3/Q4 · Results on the test period

MAE = mean absolute error in minutes (lower is better); within15 = % predicted within ±15 min; bias > 0 = predicts too late. **B3 board+offset** is the baseline to beat.

|                 |   horizon_h |   MAE |   bias |   within15 |   n |
|:----------------|------------:|------:|-------:|-----------:|----:|
| B0 on time      |           6 |  22.6 |  -13.3 |       39.2 | 102 |
| B1 history      |           6 |  17.7 |   -0.6 |       54.9 | 102 |
| B2 board        |           6 |  21.3 |  -14   |       41.2 | 102 |
| B3 board+offset |           6 |  15.8 |   -1   |       64.7 | 102 |
| HGB             |           6 |  17.5 |   -3.9 |       52.9 | 102 |
| LGBM            |           6 |  17.8 |   -2.8 |       51   | 102 |
| XGB             |           6 |  18.8 |    0.4 |       52.9 | 102 |
| B0 on time      |           2 |  22.6 |  -13.1 |       42.5 | 127 |
| B1 history      |           2 |  18.9 |    1.8 |       53.5 | 127 |
| B2 board        |           2 |  17.4 |  -11.1 |       54.3 | 127 |
| B3 board+offset |           2 |  13   |    1.9 |       73.2 | 127 |
| HGB             |           2 |  13.6 |   -0.5 |       63.8 | 127 |
| LGBM            |           2 |  13.7 |    1   |       65.4 | 127 |
| XGB             |           2 |  15.5 |    1.9 |       58.3 | 127 |
| B0 on time      |           1 |  23.5 |  -13.8 |       41.2 | 131 |
| B1 history      |           1 |  19.5 |    0.6 |       54.2 | 131 |
| B2 board        |           1 |  14.7 |   -8.9 |       61.8 | 131 |
| B3 board+offset |           1 |   9.9 |    2.7 |       80.9 | 131 |
| HGB             |           1 |  11.9 |    2.4 |       71.8 | 131 |
| LGBM            |           1 |  12.4 |    1.8 |       70.2 | 131 |
| XGB             |           1 |  14.4 |    1.5 |       62.6 | 131 |

![MAE by horizon](mae_by_horizon.png)

## Q5 · What drives the prediction (permutation importance, best model)

Minutes of MAE lost when the feature is shuffled — higher = more useful.

|                   |   6h (HGB) |   2h (HGB) |   1h (HGB) |
|:------------------|-----------:|-----------:|-----------:|
| board_delay       |       0    |       6.15 |      10.2  |
| hist_airline_mean |       1.67 |       0.61 |       1.25 |
| ib_status         |       0    |       1.02 |       0.03 |
| direction         |       0.36 |      -0.03 |       0.42 |
| n_codes           |       0.14 |       0.12 |       0.1  |
| hist_airline_n    |      -0.12 |       0.08 |       0.31 |
| airline           |      -0.03 |       0.04 |       0.12 |
| country           |       0.07 |      -0.03 |       0.04 |
| far_wspd          |       0    |       0.03 |       0.04 |
| load_2h           |      -0.01 |       0.08 |      -0.05 |
| far_has_wx        |      -0    |       0.01 |       0.01 |
| fc_wind_gusts_10m |       0    |      -0    |       0.01 |

## Q6 · Is the 80% interval honest?

Share of test flights inside the predicted 80% range (target: 80). "raw" = quantile models alone; "calibrated" = after conformal widening.

|                                |   6h |   2h |   1h |
|:-------------------------------|-----:|-----:|-----:|
| raw: inside 80%                | 51   | 52.8 | 60.3 |
| raw: median width (min)        | 34.5 | 26.6 | 31.8 |
| calibrated: inside 80%         | 84.3 | 70.1 | 87   |
| calibrated: median width (min) | 56.9 | 37   | 47.9 |

## Q7 · Learning curve (does more data help?)

Not enough days yet.

## Notes

- 24h: only 4 labelled flights — need 250+
- 6h: train 10.12–10.12 (236), test 10.12–11.12 (102)
- 2h: train 10.12–10.12 (295), test 10.12–11.12 (127)
- 1h: train 10.12–10.12 (304), test 10.12–11.12 (131)