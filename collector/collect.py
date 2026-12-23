"""Collect Ben Gurion (TLV) flight-board + weather data.

Runs every ~15 minutes from GitHub Actions. Standard library only.

Outputs (all under data/):
  changes/YYYY-MM-DD.csv     every row that is new or changed since the last poll
  snapshots/YYYY-MM-DD.csv.gz first full board seen each UTC day
  state/latest.csv           last known version of every flight (used for diffing)
  weather/metar_YYYY-MM.csv  LLBG METAR observations (deduplicated)
  weather/metar_network_*.csv METAR for every origin/destination on the board
  adsb/YYYY-MM-DD.csv        aircraft positions ~110 km around TLV (OpenSky)
  forecast/YYYY-MM-DD.csv    hourly 48h TLV forecast, one issue per hour
  static/holidays.csv        Israeli holidays (fetched once)
  static/airports.csv        IATA -> ICAO map (OurAirports, fetched once)
"""
import csv
import gzip
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
IAA_URL = "https://data.gov.il/api/3/action/datastore_search"
IAA_RESOURCE = "e83f763b-b7d7-479e-b172-ae981ddc6de5"
METAR_URL = "https://aviationweather.gov/api/data/metar?ids=LLBG&format=json&hours=3"
HEBCAL_URL = "https://www.hebcal.com/hebcal?v=1&cfg=json&maj=on&min=on&mod=on&i=on&year={year}"

# Fields from the IAA board
FIELDS = [
    "CHOPER", "CHFLTN", "CHOPERD", "CHSTOL", "CHPTOL", "CHAORD",
    "CHLOC1", "CHLOC1D", "CHLOC1T", "CHLOCCT", "CHTERM", "CHCINT",
    "CHCKZN", "CHRMINE",
]
KEY = ("CHOPER", "CHFLTN", "CHSTOL", "CHAORD")
# A row counts as "changed" when any of these differ from the last poll
TRACKED = ("CHPTOL", "CHRMINE", "CHTERM", "CHCINT", "CHCKZN")

NOW = datetime.now(timezone.utc)
POLL_TS = NOW.strftime("%Y-%m-%dT%H:%M:%SZ")


def get_json(url, params=None, timeout=60):
    if params:
        url = url + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "tlv-flight-delays/0.1"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def path(*parts):
    p = os.path.join(ROOT, *parts)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


def append_csv(p, header, rows):
    new = not os.path.exists(p)
    with open(p, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(header)
        w.writerows(rows)


# ---------------------------------------------------------------- flights
def fetch_board():
    records, offset = [], 0
    while True:
        res = get_json(IAA_URL, {"resource_id": IAA_RESOURCE, "limit": 5000, "offset": offset})["result"]
        batch = res["records"]
        records += batch
        offset += len(batch)
        if not batch or offset >= res.get("total", 0):
            break
    return [{k: ("" if r.get(k) is None else str(r.get(k)).strip()) for k in FIELDS} for r in records]


def collect_flights():
    # data.gov.il occasionally returns an empty board for a moment (seen twice on 11.12) -
    # retry before giving up, so a transient blip doesn't cost a poll.
    import time
    board = []
    for attempt in range(3):
        board = fetch_board()
        if board:
            break
        print(f"flights: empty board, retry {attempt + 1}/2")
        time.sleep(20)
    if not board:
        raise RuntimeError("IAA board returned 0 rows (3 attempts)")

    state_p = path("state", "latest.csv")
    prev = {}
    if os.path.exists(state_p):
        with open(state_p, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                prev[tuple(r[k] for k in KEY)] = r

    changed = []
    for r in board:
        old = prev.get(tuple(r[k] for k in KEY))
        if old is None or any(old.get(k, "") != r[k] for k in TRACKED):
            changed.append([POLL_TS] + [r[k] for k in FIELDS])
        prev[tuple(r[k] for k in KEY)] = r

    day = NOW.strftime("%Y-%m-%d")
    if changed:
        append_csv(path("changes", f"{day}.csv"), ["poll_ts_utc"] + FIELDS, changed)

    snap_p = path("snapshots", f"{day}.csv.gz")
    if not os.path.exists(snap_p):
        with gzip.open(snap_p, "wt", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["poll_ts_utc"] + FIELDS)
            w.writerows([POLL_TS] + [r[k] for k in FIELDS] for r in board)

    # Keep state small: drop flights scheduled more than 7 days ago
    cutoff = (NOW.replace(tzinfo=None).toordinal() - 7)
    def recent(r):
        try:
            return datetime.fromisoformat(r["CHSTOL"]).toordinal() >= cutoff
        except ValueError:
            return True
    with open(state_p, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(r for r in prev.values() if recent(r))

    print(f"flights: board={len(board)} changed={len(changed)}")


# ---------------------------------------------------------------- weather
METAR_FIELDS = ["obs_time_utc", "temp", "dewp", "wdir", "wspd", "wgst", "visib",
                "altim", "cover", "cloud_base_ft", "fltCat", "wxString", "rawOb"]


def collect_metar():
    obs = get_json(METAR_URL)
    p = path("weather", f"metar_{NOW.strftime('%Y-%m')}.csv")
    seen = set()
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            seen = {r["obs_time_utc"] for r in csv.DictReader(f)}
    rows = []
    for o in sorted(obs, key=lambda o: o.get("obsTime", 0)):
        t = datetime.fromtimestamp(o["obsTime"], timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        if t in seen:
            continue
        seen.add(t)
        clouds = o.get("clouds") or []
        base = min((c.get("base") for c in clouds if c.get("base") is not None), default="")
        rows.append([t, o.get("temp"), o.get("dewp"), o.get("wdir"), o.get("wspd"), o.get("wgst"),
                     o.get("visib"), o.get("altim"), o.get("cover"), base, o.get("fltCat"),
                     o.get("wxString"), o.get("rawOb")])
    if rows:
        append_csv(p, METAR_FIELDS, rows)
    print(f"metar: new={len(rows)}")


# ---------------------------------------------------------------- holidays
def collect_holidays():
    p = path("static", "holidays.csv")
    if os.path.exists(p):
        return
    rows = []
    for year in (NOW.year - 1, NOW.year, NOW.year + 1):
        for it in get_json(HEBCAL_URL.format(year=year)).get("items", []):
            rows.append([it.get("date", "")[:10], it.get("title"), it.get("hebrew"),
                         it.get("category"), it.get("subcat", "")])
    append_csv(p, ["date", "title", "hebrew", "category", "subcat"], rows)
    print(f"holidays: {len(rows)}")


# ---------------------------------------------------------------- airports (IATA -> ICAO)
OURAIRPORTS_URL = "https://davidmegginson.github.io/ourairports-data/airports.csv"


def airport_map():
    p = path("static", "airports.csv")
    if not os.path.exists(p):
        req = urllib.request.Request(OURAIRPORTS_URL, headers={"User-Agent": "tlv-flight-delays/0.1"})
        with urllib.request.urlopen(req, timeout=120) as r:
            text = r.read().decode("utf-8")
        rows = []
        for a in csv.DictReader(text.splitlines()):
            icao = a.get("icao_code") or a.get("gps_code") or ""
            if a.get("iata_code") and len(icao) == 4 and a.get("type") in ("large_airport", "medium_airport", "small_airport"):
                rows.append([a["iata_code"], icao, a["name"], a["iso_country"], a["latitude_deg"], a["longitude_deg"], a["type"]])
        append_csv(p, ["iata", "icao", "name", "country", "lat", "lon", "type"], rows)
    with open(p, encoding="utf-8") as f:
        m = {}
        for r in csv.DictReader(f):
            # prefer the bigger airport when an IATA code repeats
            if r["iata"] not in m or r["type"] == "large_airport":
                m[r["iata"]] = r["icao"]
        return m


# ---------------------------------------------------------------- origin/destination weather
METAR_MULTI_URL = "https://aviationweather.gov/api/data/metar"


def collect_metar_network():
    """METAR for every airport currently on the TLV board (origins + destinations)."""
    snap = path("state", "latest.csv")
    with open(snap, encoding="utf-8") as f:
        iatas = {r["CHLOC1"] for r in csv.DictReader(f) if r["CHLOC1"]}
    amap = airport_map()
    icaos = sorted({amap[i] for i in iatas if i in amap} - {"LLBG"})
    p = path("weather", f"metar_network_{NOW.strftime('%Y-%m')}.csv")
    seen = set()
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            seen = {(r["station"], r["obs_time_utc"]) for r in csv.DictReader(f)}
    rows = []
    for i in range(0, len(icaos), 40):
        obs = get_json(METAR_MULTI_URL, {"ids": ",".join(icaos[i:i + 40]), "format": "json", "hours": 2})
        for o in obs:
            t = datetime.fromtimestamp(o["obsTime"], timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            k = (o.get("icaoId"), t)
            if k in seen:
                continue
            seen.add(k)
            clouds = o.get("clouds") or []
            base = min((c.get("base") for c in clouds if c.get("base") is not None), default="")
            rows.append([o.get("icaoId"), t, o.get("temp"), o.get("wdir"), o.get("wspd"), o.get("wgst"),
                         o.get("visib"), o.get("cover"), base, o.get("fltCat"), o.get("wxString")])
    if rows:
        append_csv(p, ["station", "obs_time_utc", "temp", "wdir", "wspd", "wgst", "visib",
                       "cover", "cloud_base_ft", "fltCat", "wxString"], rows)
    print(f"metar_network: stations={len(icaos)} new={len(rows)}")


# ---------------------------------------------------------------- ADS-B around TLV (OpenSky, anonymous)
OPENSKY_URL = "https://opensky-network.org/api/states/all"
# ~110 km box around LLBG: catches approach/departure traffic; 1 API credit per call
BBOX = {"lamin": 31.0, "lamax": 33.0, "lomin": 33.9, "lomax": 35.9}
ADSB_FIELDS = ["poll_ts_utc", "icao24", "callsign", "origin_country", "time_position", "lon", "lat",
               "baro_altitude", "on_ground", "velocity", "true_track", "vertical_rate", "geo_altitude", "squawk"]


def collect_adsb():
    res = opensky_get(OPENSKY_URL, BBOX)
    rows = []
    for s in res.get("states") or []:
        rows.append([POLL_TS, s[0], (s[1] or "").strip(), s[2], s[3], s[5], s[6], s[7], s[8],
                     s[9], s[10], s[11], s[13], s[14]])
    if rows:
        append_csv(path("adsb", f"{NOW.strftime('%Y-%m-%d')}.csv"), ADSB_FIELDS, rows)
    print(f"adsb: aircraft={len(rows)}")


# ---------------------------------------------------------------- weather forecast for TLV (Open-Meteo)
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
FORECAST_VARS = ["temperature_2m", "precipitation", "cloud_cover", "visibility", "wind_speed_10m",
                 "wind_direction_10m", "wind_gusts_10m", "weather_code"]


def collect_forecast():
    """Hourly 48h forecast, stored once per hour of issue so we know what was knowable when."""
    p = path("forecast", f"{NOW.strftime('%Y-%m-%d')}.csv")
    issued = NOW.strftime("%Y-%m-%dT%H:00Z")
    if os.path.exists(p):  # migrate files written before the fetched_utc column existed
        with open(p, encoding="utf-8") as f:
            old = list(csv.reader(f))
        if old and "fetched_utc" not in old[0]:
            with open(p, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(old[0] + ["fetched_utc"])
                w.writerows(r + [""] for r in old[1:])
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            if any(r["issued_utc"] == issued for r in csv.DictReader(f)):
                print("forecast: already stored this hour")
                return
    params = {"latitude": 32.011, "longitude": 34.887, "hourly": ",".join(FORECAST_VARS),
              "wind_speed_unit": "kn", "forecast_hours": 48, "timezone": "GMT"}
    try:
        res = get_json(FORECAST_URL, params)
    except urllib.error.HTTPError as e:  # shared GitHub IPs sometimes hit Open-Meteo's rate limit
        if e.code != 429:
            raise
        import time
        time.sleep(15)
        res = get_json(FORECAST_URL, params)
    h = res["hourly"]
    rows = [[issued, h["time"][i] + "Z"] + [h[v][i] for v in FORECAST_VARS] + [POLL_TS] for i in range(len(h["time"]))]
    append_csv(p, ["issued_utc", "valid_utc"] + FORECAST_VARS + ["fetched_utc"], rows)
    print(f"forecast: rows={len(rows)}")


# ---------------------------------------------------------------- Home Front Command alerts
OREF_URL = "https://www.oref.org.il/warningMessages/alert/History/AlertsHistory.json"


def collect_alerts():
    """Rocket/hostile-aircraft alerts. Often geo-blocked outside Israel — failure is tolerated."""
    req = urllib.request.Request(OREF_URL, headers={"User-Agent": "Mozilla/5.0", "Referer": "https://www.oref.org.il/",
                                                    "X-Requested-With": "XMLHttpRequest"})
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = r.read().decode("utf-8-sig").strip()
    alerts = json.loads(raw) if raw else []
    p = path("alerts", f"{NOW.strftime('%Y-%m')}.csv")
    seen = set()
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            seen = {(r["alert_date"], r["area"], r["title"]) for r in csv.DictReader(f)}
    rows = []
    for a in alerts:
        k = (a.get("alertDate", ""), a.get("data", ""), a.get("title", ""))
        if k not in seen:
            seen.add(k)
            rows.append([k[0], k[1], k[2], a.get("category", "")])
    if rows:
        append_csv(p, ["alert_date", "area", "title", "category"], rows)
    print(f"alerts: new={len(rows)}")

# ---------------------------------------------------------------- OpenSky account (optional)
OPENSKY_TOKEN_URL = "https://auth.opensky-network.org/auth/realms/opensky-network/protocol/openid-connect/token"
_token = None


def opensky_token():
    """OAuth2 client-credentials token from the OPENSKY_CLIENT_ID/SECRET env vars (GitHub secrets).
    Returns None when the secrets are not configured - then everything runs anonymously."""
    global _token
    cid, sec = os.environ.get("OPENSKY_CLIENT_ID"), os.environ.get("OPENSKY_CLIENT_SECRET")
    if not cid or not sec:
        return None
    if _token is None:
        body = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": cid,
                                       "client_secret": sec}).encode()
        req = urllib.request.Request(OPENSKY_TOKEN_URL, data=body,
                                     headers={"Content-Type": "application/x-www-form-urlencoded"})
        with urllib.request.urlopen(req, timeout=30) as r:
            _token = json.load(r)["access_token"]
    return _token


def opensky_get(url, params):
    tok = opensky_token()
    headers = {"User-Agent": "tlv-flight-delays/0.1"}
    if tok:
        headers["Authorization"] = f"Bearer {tok}"
    req = urllib.request.Request(url + "?" + urllib.parse.urlencode(params), headers=headers)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


OPENSKY_FLIGHTS_URL = "https://opensky-network.org/api/flights/{kind}"
OS_FLIGHT_FIELDS = ["icao24", "callsign", "firstSeen", "estDepartureAirport", "lastSeen",
                    "estArrivalAirport", "estDepartureAirportHorizDistance", "estArrivalAirportHorizDistance"]


def check_opensky_auth():
    """Reports in status.json whether the OpenSky API client works (raises if configured but failing)."""
    if not (os.environ.get("OPENSKY_CLIENT_ID") and os.environ.get("OPENSKY_CLIENT_SECRET")):
        raise RuntimeError("no credentials configured (running anonymously)")
    opensky_token()
    print("opensky_auth: token ok")


def collect_opensky_flights():
    """Once a day: yesterday's LLBG departures/arrivals with the aircraft (icao24) of each flight.
    Needs the OpenSky API client secrets; skipped silently without them."""
    if not opensky_token():
        print("opensky_flights: no credentials, skipped")
        return
    day = datetime.fromordinal(NOW.toordinal() - 1).replace(tzinfo=timezone.utc)
    p = path("opensky_flights", f"{day:%Y-%m-%d}.csv")
    if os.path.exists(p):
        return
    begin, end = int(day.timestamp()), int(day.timestamp()) + 86400
    rows = []
    for kind in ("departure", "arrival"):
        for f in opensky_get(OPENSKY_FLIGHTS_URL.format(kind=kind),
                             {"airport": "LLBG", "begin": begin, "end": end}) or []:
            rows.append([kind] + [(f.get(k) or "") if k != "callsign" else (f.get(k) or "").strip()
                                  for k in OS_FLIGHT_FIELDS])
    append_csv(p, ["kind"] + OS_FLIGHT_FIELDS, rows)
    print(f"opensky_flights: {len(rows)}")


if __name__ == "__main__":
    failed, status = [], {}
    for name, fn in [
        ("flights", collect_flights),
        ("metar", collect_metar),
        ("holidays", collect_holidays),
        ("metar_network", collect_metar_network),
        ("adsb", collect_adsb),
        ("forecast", collect_forecast),
        ("opensky_auth", check_opensky_auth),
        ("opensky_flights", collect_opensky_flights),
    ]:
        try:
            fn()
            status[name] = "ok"
        except Exception as e:  # one source failing must not block the others
            print(f"ERROR {name}: {e!r}", file=sys.stderr)
            failed.append(name)
            status[name] = f"error: {e!r}"[:300]
    # Small status file so the health of every source is visible from the repo (phone-friendly)
    with open(path("status.json"), "w", encoding="utf-8") as f:
        json.dump({"last_run_utc": POLL_TS, "sources": status}, f, indent=2)
    # Only a flights failure fails the run (it's the core data)
    sys.exit(1 if "flights" in failed else 0)
