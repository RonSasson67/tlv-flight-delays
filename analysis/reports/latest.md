# Delay prediction report — 2026-12-10 08:25 UTC

- polls: 8, 10.12 04:18 → 10.12 08:17 UTC
- physical flights: 1437 (426 with codeshares), labelled: 469, canceled: 4
- models available: HGB, LGBM, XGB

# Data quality — 2026-12-10 08:25 UTC

Data: `/home/runner/work/tlv-flight-delays/tlv-flight-delays/data`

## Flags

⚠️ 2026-12-10: only 13 polls of ~17 expected for the covered span
⚠️ gap of 135 min between polls, ending 2026-12-10 07:08 UTC
⚠️ 3 codeshare groups hold two codes of the same airline (distinct flights merged?) e.g. LO155, LY9252, LY9255; U8461, U8463; EY596, EY610, LY9606, LY9613
⚠️ forecast issue gap of 180 min

## Polls

13 collector runs seen (8 with board changes), 2026-12-10 04:18 → 2026-12-10 08:24 UTC (expected one every 15 min = 96/day). Runs are detected from data/changes + data/adsb; a run that wrote neither is invisible.

| UTC day | runs | with board changes | expected | largest gap (min) | gaps > 40 min |
|---|---|---|---|---|---|
| 2026-12-10 | 13 | 8 | 17 | 135 | 1 |

## Sources (data/status.json)

Last run: 2026-12-10T08:24:14Z (2 min ago)

| source | status |
|---|---|
| flights | ok |
| metar | ok |
| holidays | ok |
| metar_network | ok |
| adsb | ok |
| forecast | ok |
| opensky_flights | ok |

## Flights

- change rows: 2468, flight numbers: 2143, physical flights: 1437
- codeshares: 426 physical flights carry 1132 codes (max 5 codes on one flight); groups holding two codes of the same airline (suspect merge of distinct flights): 3
- final status seen: 473 (4 canceled), not final yet: 964
- scheduled > 6 h before the last poll but never final (left the board without DEPARTED/LANDED/CANCELED): 0 of 376 (0.0%)
- estimate (CHPTOL) missing/unparseable: 0 rows, 0 flight numbers in their latest version, 0 final flights without a usable time
- scheduled time (CHSTOL) unparseable (incl. DST-ambiguous hour): 0 rows
- duplicate (poll, flight) rows: 0

Status values (rows): A/CANCELED: 3, A/DELAYED: 3, A/FINAL: 74, A/LANDED: 334, A/LANDING: 23, A/NOT FINAL: 709, D/CANCELED: 1, D/DELAYED: 1, D/DEPARTED: 387, D/ON TIME: 933

## Weather & forecast coverage

- LLBG METAR: 15 obs, 12-10 01:20 → 12-10 08:20 UTC, largest gap 30 min
- network METAR: 800 obs from 80 stations
- forecast: 3 issues, largest gap 180 min


## Q2 · Delay distribution (minutes, actual − scheduled)

| direction   |   count |   mean |   std |   min |   10% |   50% |   90% |   max |
|:------------|--------:|-------:|------:|------:|------:|------:|------:|------:|
| A           |     219 |    3   |  29.3 |   -49 |   -25 |    -1 |  29.6 |   177 |
| D           |     250 |   31.5 |  27.3 |  -196 |    13 |    27 |  51.1 |   193 |

## Notes

- 24h: only 0 labelled flights — need 250+
- 6h: only 0 labelled flights — need 250+
- 2h: only 29 labelled flights — need 250+
- 1h: only 42 labelled flights — need 250+