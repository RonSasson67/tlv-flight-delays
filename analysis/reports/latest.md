# Delay prediction report — 2026-12-10 08:53 UTC

- polls: 10, 10.12 04:18 → 10.12 08:51 UTC
- physical flights: 1451 (430 with codeshares), labelled: 478, canceled: 4
- models available: HGB, LGBM, XGB

# Data quality — 2026-12-10 08:53 UTC

Data: `/home/runner/work/tlv-flight-delays/tlv-flight-delays/data`

## Flags

⚠️ gap of 135 min between polls, ending 2026-12-10 07:08 UTC
⚠️ 3 codeshare groups hold two codes of the same airline (distinct flights merged?) e.g. LO155, LY9252, LY9255; U8461, U8463; EY596, EY610, LY9606, LY9613
⚠️ forecast issue gap of 180 min

## Polls

17 collector runs seen (10 with board changes), 2026-12-10 04:18 → 2026-12-10 08:51 UTC (expected one every 15 min = 96/day). Runs are detected from data/changes + data/adsb; a run that wrote neither is invisible.

| UTC day | runs | with board changes | expected | largest gap (min) | gaps > 40 min |
|---|---|---|---|---|---|
| 2026-12-10 | 17 | 10 | 19 | 135 | 1 |

## Sources (data/status.json)

Last run: 2026-12-10T08:51:19Z (2 min ago)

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

- change rows: 2552, flight numbers: 2161, physical flights: 1451
- codeshares: 430 physical flights carry 1140 codes (max 5 codes on one flight); groups holding two codes of the same airline (suspect merge of distinct flights): 3
- final status seen: 482 (4 canceled), not final yet: 969
- scheduled > 6 h before the last poll but never final (left the board without DEPARTED/LANDED/CANCELED): 0 of 381 (0.0%)
- estimate (CHPTOL) missing/unparseable: 0 rows, 0 flight numbers in their latest version, 0 final flights without a usable time
- scheduled time (CHSTOL) unparseable (incl. DST-ambiguous hour): 0 rows
- duplicate (poll, flight) rows: 0

Status values (rows): A/CANCELED: 3, A/DELAYED: 3, A/FINAL: 83, A/LANDED: 340, A/LANDING: 29, A/NOT FINAL: 715, D/CANCELED: 1, D/DELAYED: 1, D/DEPARTED: 391, D/ON TIME: 986

## Weather & forecast coverage

- LLBG METAR: 16 obs, 12-10 01:20 → 12-10 08:50 UTC, largest gap 30 min
- network METAR: 862 obs from 80 stations
- forecast: 3 issues, largest gap 180 min


## Q2 · Delay distribution (minutes, actual − scheduled)

| direction   |   count |   mean |   std |   min |   10% |   50% |   90% |   max |
|:------------|--------:|-------:|------:|------:|------:|------:|------:|------:|
| A           |     224 |    2.8 |  29   |   -49 | -24.7 |    -1 |    29 |   177 |
| D           |     254 |   31.4 |  27.1 |  -196 |  13.3 |    27 |    51 |   193 |

## Notes

- 24h: only 0 labelled flights — need 250+
- 6h: only 0 labelled flights — need 250+
- 2h: only 38 labelled flights — need 250+
- 1h: only 51 labelled flights — need 250+