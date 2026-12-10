# tlv-flight-delays

Data collection for a Ben Gurion (TLV) flight-delay prediction model — POC.

GitHub Actions runs `collector/collect.py` every ~15 minutes and commits the results to `data/`.

## Sources (free, no API key)

| Source | What | File |
|---|---|---|
| [data.gov.il – Israel Airports Authority board](https://data.gov.il/dataset/flydata) | Scheduled / updated times, status, terminal, check-in | `data/changes/`, `data/snapshots/` |
| [aviationweather.gov](https://aviationweather.gov/data/api/) METAR LLBG | Wind, visibility, clouds, weather | `data/weather/` |
| [Hebcal](https://www.hebcal.com/home/developer-apis) | Israeli holidays | `data/static/holidays.csv` |
| aviationweather.gov METAR, all board airports | Weather at every origin/destination | `data/weather/metar_network_*.csv` |
| [OpenSky](https://opensky-network.org) (anonymous) | Aircraft positions ~110 km around TLV → tail number (`icao24`) per callsign | `data/adsb/` |
| [Open-Meteo](https://open-meteo.com) | Hourly 48h TLV forecast, one issue per hour | `data/forecast/` |
| Home Front Command (oref.org.il) | Alerts — often geo-blocked outside Israel | `data/alerts/` |
| [OurAirports](https://ourairports.com/data/) | IATA → ICAO map | `data/static/airports.csv` |

`data/status.json` shows whether each source worked on the last run.

## Data layout

- `data/changes/YYYY-MM-DD.csv` — every flight row that is **new or changed** since the previous poll (`CHPTOL`, status, terminal, check-in). Replaying it gives the full timeline of each flight's estimate.
- `data/snapshots/YYYY-MM-DD.csv.gz` — one full board per UTC day.
- `data/state/latest.csv` — last known version of each flight (internal, used for diffing).
- `data/weather/metar_YYYY-MM.csv` — deduplicated METAR observations.

`poll_ts_utc` and METAR times are **UTC**. Flight times (`CHSTOL` scheduled, `CHPTOL` actual/estimated) are **Israel local time**.

Flight key: `CHOPER + CHFLTN + CHSTOL + CHAORD` (A = arrival, D = departure). Codeshares appear as separate rows — dedupe later by time + destination + terminal/check-in.

## Running manually

Actions → **collect** → **Run workflow**.
