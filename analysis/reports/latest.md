# Delay prediction report — 2026-12-11 04:04 UTC

- polls: 83, 10.12 04:18 → 11.12 04:00 UTC
- physical flights: 1804 (546 with codeshares), labelled: 849, canceled: 6
- models available: HGB, LGBM, XGB

# Data quality — 2026-12-11 04:04 UTC

Data: `/home/runner/work/tlv-flight-delays/tlv-flight-delays/data`

## Flags

⚠️ gap of 135 min between polls, ending 2026-12-10 07:08 UTC
⚠️ 4 codeshare groups hold two codes of the same airline (distinct flights merged?) e.g. LO155, LY9252, LY9255; U8461, U8463; IZ772, IZ776
⚠️ forecast issue gap of 180 min

## Polls

95 collector runs seen (83 with board changes), 2026-12-10 04:18 → 2026-12-11 04:00 UTC (expected one every 15 min = 96/day). Runs are detected from data/changes + data/adsb; a run that wrote neither is invisible.

| UTC day | runs | with board changes | expected | largest gap (min) | gaps > 40 min |
|---|---|---|---|---|---|
| 2026-12-10 | 78 | 68 | 79 | 135 | 1 |
| 2026-12-11 | 17 | 15 | 17 | 15 | 0 |

## Sources (data/status.json)

Last run: 2026-12-11T04:00:39Z (3 min ago)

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

- change rows: 4638, flight numbers: 2703, physical flights: 1804
- codeshares: 546 physical flights carry 1445 codes (max 5 codes on one flight); groups holding two codes of the same airline (suspect merge of distinct flights): 4
- final status seen: 855 (6 canceled), not final yet: 949
- scheduled > 6 h before the last poll but never final (left the board without DEPARTED/LANDED/CANCELED): 1 of 779 (0.1%)
- estimate (CHPTOL) missing/unparseable: 0 rows, 0 flight numbers in their latest version, 0 final flights without a usable time
- scheduled time (CHSTOL) unparseable (incl. DST-ambiguous hour): 0 rows
- duplicate (poll, flight) rows: 0

Examples of flights that never got a final status:

| codes | dir | airport | scheduled (UTC) |
|---|---|---|---|
| IZ909 | D | OTP | 2026-12-10 21:45 |

Status values (rows): A/CANCELED: 5, A/DELAYED: 20, A/FINAL: 500, A/LANDED: 637, A/LANDING: 412, A/NOT FINAL: 1025, D/CANCELED: 1, D/DELAYED: 9, D/DEPARTED: 654, D/EARLY: 1, D/ON TIME: 1374

## Weather & forecast coverage

- LLBG METAR: 54 obs, 12-10 01:20 → 12-11 03:50 UTC, largest gap 30 min
- network METAR: 3764 obs from 82 stations
- forecast: 23 issues, largest gap 180 min


## Q2 · Delay distribution (minutes, actual − scheduled)

| direction   |   count |   mean |   std |   min |   10% |   50% |   90% |   max |
|:------------|--------:|-------:|------:|------:|------:|------:|------:|------:|
| A           |     423 |    4.8 |  29.1 |   -49 |   -23 |     0 |  36.8 |   177 |
| D           |     426 |   33   |  26.6 |  -196 |    13 |    27 |  58.5 |   193 |

## Q3/Q4 · Results on the test period

MAE = mean absolute error in minutes (lower is better); within15 = % predicted within ±15 min; bias > 0 = predicts too late. **B2 board** is the baseline to beat.

|            |   horizon_h |   MAE |   bias |   within15 |   n |
|:-----------|------------:|------:|-------:|-----------:|----:|
| B0 on time |           6 |  22.3 |  -12.4 |       42.4 |  99 |
| B1 history |           6 |  17.9 |   -0.5 |       53.5 |  99 |
| B2 board   |           6 |  21.7 |  -13.2 |       44.4 |  99 |
| HGB        |           6 |  17.8 |   -1   |       50.5 |  99 |
| LGBM       |           6 |  18.1 |   -0.7 |       52.5 |  99 |
| XGB        |           6 |  20.3 |    4.9 |       46.5 |  99 |
| B0 on time |           2 |  23.9 |  -14.7 |       41.5 | 123 |
| B1 history |           2 |  19.6 |   -1.3 |       56.1 | 123 |
| B2 board   |           2 |  17.3 |  -11   |       56.1 | 123 |
| HGB        |           2 |  14.3 |   -2.5 |       66.7 | 123 |
| LGBM       |           2 |  14.6 |   -2.1 |       66.7 | 123 |
| XGB        |           2 |  16.8 |   -1.9 |       56.1 | 123 |
| B0 on time |           1 |  23.5 |  -14.8 |       41.9 | 129 |
| B1 history |           1 |  20   |   -1.1 |       54.3 | 129 |
| B2 board   |           1 |  25.7 |  -19.8 |       63.6 | 129 |
| HGB        |           1 |  12   |   -0.9 |       75.2 | 129 |
| LGBM       |           1 |  12.2 |   -0.5 |       72.9 | 129 |
| XGB        |           1 |  15.3 |    0.3 |       58.9 | 129 |

![MAE by horizon](mae_by_horizon.png)

## Q5 · What drives the prediction (permutation importance, best model)

Minutes of MAE lost when the feature is shuffled — higher = more useful.

|                   |   6h (HGB) |   2h (HGB) |   1h (HGB) |
|:------------------|-----------:|-----------:|-----------:|
| board_delay       |       0    |       6.48 |      10.55 |
| hist_airline_mean |       0.87 |       1.21 |       0.61 |
| direction         |       0.13 |       0.39 |       0.45 |
| ib_status         |       0    |       0.51 |      -0.08 |
| hist_airline_n    |      -0.02 |       0.14 |       0.26 |
| n_codes           |       0.17 |       0.05 |       0.15 |
| far_wspd          |       0.14 |       0.05 |      -0.02 |
| load_2h           |      -0    |       0.03 |       0.08 |
| airline           |       0.06 |       0.01 |       0.01 |
| recent_n          |      -0    |       0.06 |       0.01 |
| far_has_wx        |       0    |       0    |       0.02 |
| country           |       0.12 |      -0.01 |      -0.08 |

## Q6 · Is the 80% interval honest?

Share of test flights inside the predicted 80% range (target: 80). "raw" = quantile models alone; "calibrated" = after conformal widening.

|                                |   6h |   2h |   1h |
|:-------------------------------|-----:|-----:|-----:|
| raw: inside 80%                | 60.6 | 53.7 | 65.9 |
| raw: median width (min)        | 36.2 | 28.6 | 34   |
| calibrated: inside 80%         | 69.7 | 78   | 88.4 |
| calibrated: median width (min) | 43.9 | 43.5 | 50.3 |

## Q7 · Learning curve (does more data help?)

Not enough days yet.

## Notes

- 24h: only 1 labelled flights — need 250+
- 6h: train 10.12–10.12 (226), test 10.12–11.12 (99)
- 2h: train 10.12–10.12 (286), test 10.12–11.12 (123)
- 1h: train 10.12–10.12 (293), test 10.12–11.12 (129)