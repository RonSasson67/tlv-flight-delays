# Delay prediction report — 2026-12-10 13:03 UTC

- polls: 26, 10.12 04:18 → 10.12 12:59 UTC
- physical flights: 1527 (451 with codeshares), labelled: 566, canceled: 5
- models available: HGB, LGBM, XGB

# Data quality — 2026-12-10 13:03 UTC

Data: `/home/runner/work/tlv-flight-delays/tlv-flight-delays/data`

## Flags

⚠️ gap of 135 min between polls, ending 2026-12-10 07:08 UTC
⚠️ 3 codeshare groups hold two codes of the same airline (distinct flights merged?) e.g. LO155, LY9252, LY9255; U8461, U8463; EY596, EY610, LY9606, LY9613
⚠️ forecast issue gap of 180 min

## Polls

34 collector runs seen (26 with board changes), 2026-12-10 04:18 → 2026-12-10 12:59 UTC (expected one every 15 min = 96/day). Runs are detected from data/changes + data/adsb; a run that wrote neither is invisible.

| UTC day | runs | with board changes | expected | largest gap (min) | gaps > 40 min |
|---|---|---|---|---|---|
| 2026-12-10 | 34 | 26 | 35 | 135 | 1 |

## Sources (data/status.json)

Last run: 2026-12-10T12:59:52Z (4 min ago)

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

- change rows: 3080, flight numbers: 2268, physical flights: 1527
- codeshares: 451 physical flights carry 1192 codes (max 5 codes on one flight); groups holding two codes of the same airline (suspect merge of distinct flights): 3
- final status seen: 571 (5 canceled), not final yet: 956
- scheduled > 6 h before the last poll but never final (left the board without DEPARTED/LANDED/CANCELED): 0 of 455 (0.0%)
- estimate (CHPTOL) missing/unparseable: 0 rows, 0 flight numbers in their latest version, 0 final flights without a usable time
- scheduled time (CHSTOL) unparseable (incl. DST-ambiguous hour): 0 rows
- duplicate (poll, flight) rows: 0

Status values (rows): A/CANCELED: 4, A/DELAYED: 5, A/FINAL: 207, A/LANDED: 394, A/LANDING: 109, A/NOT FINAL: 773, D/CANCELED: 1, D/DELAYED: 1, D/DEPARTED: 461, D/ON TIME: 1125

## Weather & forecast coverage

- LLBG METAR: 24 obs, 12-10 01:20 → 12-10 12:50 UTC, largest gap 30 min
- network METAR: 1488 obs from 80 stations
- forecast: 7 issues, largest gap 180 min


## Q2 · Delay distribution (minutes, actual − scheduled)

| direction   |   count |   mean |   std |   min |   10% |   50% |   90% |   max |
|:------------|--------:|-------:|------:|------:|------:|------:|------:|------:|
| A           |     263 |    3.2 |  29.2 |   -49 |   -24 |    -2 |  33   |   177 |
| D           |     303 |   33.3 |  26.8 |  -196 |    14 |    28 |  57.8 |   193 |

## Notes

- 24h: only 0 labelled flights — need 250+
- 6h: only 42 labelled flights — need 250+
- 2h: only 126 labelled flights — need 250+
- 1h: only 139 labelled flights — need 250+