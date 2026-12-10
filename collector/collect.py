"""Collect Ben Gurion (TLV) flight-board + weather data.

Runs every ~15 minutes from GitHub Actions. Standard library only.

Outputs (all under data/):
  changes/YYYY-MM-DD.csv     every row that is new or changed since the last poll
  snapshots/YYYY-MM-DD.csv.gz first full board seen each UTC day
  state/latest.csv           last known version of every flight (used for diffing)
  weather/metar_YYYY-MM.csv  LLBG METAR observations (deduplicated)
  static/holidays.csv        Israeli holidays (fetched once)
"""
import csv
import gzip
import json
import os
import sys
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
    board = fetch_board()
    if not board:
        raise RuntimeError("IAA board returned 0 rows")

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


if __name__ == "__main__":
    failed = []
    for name, fn in [("flights", collect_flights), ("metar", collect_metar), ("holidays", collect_holidays)]:
        try:
            fn()
        except Exception as e:  # one source failing must not block the others
            print(f"ERROR {name}: {e!r}", file=sys.stderr)
            failed.append(name)
    # Only a flights failure fails the run (it's the core data)
    sys.exit(1 if "flights" in failed else 0)
