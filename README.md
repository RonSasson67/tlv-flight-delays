# tlv-flight-delays

📓 **Research notebook (refreshed daily):** [view on nbviewer](https://nbviewer.org/github/RonSasson67/tlv-flight-delays/blob/main/notebooks/tlv_delays_analysis.ipynb) · [on GitHub](notebooks/tlv_delays_analysis.ipynb)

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

## Analysis

`analysis/` holds the delay-prediction pipeline (pandas + scikit-learn):

- `data.py` — replays `data/changes/` into one row per physical flight (codeshares merged), label = actual − scheduled in minutes.
- `features.py` — features computed **as of** a cutoff (scheduled time − horizon), using only what was public then: the board's estimate, TLV METAR and forecast, weather at the other airport, airport load, delays of flights that finished in the last 2 h, calendar/holidays.
- `evaluate.py` — for horizons 24/6/2/1 h compares: on-time, airline history, **the board's own estimate**, and a gradient-boosting model (median + 10/90 % interval). Time-based split. Writes `analysis/reports/latest.md`.

The report is regenerated once a day (~06:00 Israel) by the collect workflow.
