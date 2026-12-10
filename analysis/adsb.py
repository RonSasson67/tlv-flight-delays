"""ADS-B (OpenSky state vectors) -> tails, ground/air events, legs and inbound-aircraft status.

Works on any state-vector DataFrame, whatever the sampling rate:
  * the ~15-min anonymous polls in data/adsb/*.csv (load_states())
  * second-resolution OpenSky research (Trino) state_vectors_data4 rows (normalize_states() renames
    time/lastposupdate/onground/... to the same canonical columns)

Canonical columns after normalize_states():
  ts (position time, UTC), poll_ts, icao24, callsign, origin_country, lat, lon, baro_altitude,
  geo_altitude, alt (baro, else geo), on_ground (bool), velocity (m/s), true_track, vertical_rate, squawk

Main entry points:
  load_states()                -> canonical states from data/adsb/*.csv
  spoof_filter(states)         -> drop GPS-spoofed / implausible positions
  detect_events(states)        -> off_block / takeoff / landing / on_block per icao24, with precision_min
  legs(states)                 -> one row per flight leg (dep airport/time, arr airport/time)
  callsign_to_flight(cs)       -> ("LY", "337") from "ELY337"
  link_tails(states, flights)  -> board flight (fid) <-> icao24 with confidence
  inbound_status(...)          -> status of a departure's aircraft as of a cutoff (leakage-safe)
  load_aircraft()              -> data/static/aircraft.csv.gz (empty DataFrame if missing)
"""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
LLBG = ("LLBG", "TLV", 32.0114, 34.8867)
EARTH_KM = 6371.0
KT = 0.514444  # m/s per knot

STOP_MS = 1.0         # ground speed below this = stationary
MOVE_MS = 3.0         # ground speed above this = moving (off-block / taxi)
AIRPORT_KM = 5.0      # an event is "at" an airport if within this distance
GROUND_SPOOF_KM = 12.0  # an on-ground position farther than this from any airfield is implausible
MAX_KT = 1000.0
MIN_TURN_MIN = 45.0

_STATE_COLS = ["poll_ts_utc", "icao24", "callsign", "origin_country", "time_position", "lon", "lat",
               "baro_altitude", "on_ground", "velocity", "true_track", "vertical_rate", "geo_altitude", "squawk"]
# OpenSky Trino state_vectors_data4 -> collector names
_TRINO_RENAME = {"time": "poll_ts_utc", "lastposupdate": "time_position", "onground": "on_ground",
                 "heading": "true_track", "vertrate": "vertical_rate", "baroaltitude": "baro_altitude",
                 "geoaltitude": "geo_altitude"}
_EVENT_COLS = ["icao24", "callsign", "event", "time", "time_lo", "time_hi", "precision_min", "inferred",
               "lat", "lon", "airport", "airport_iata", "airport_km"]
_LEG_COLS = ["icao24", "callsign", "dep_airport", "off_block", "takeoff", "takeoff_precision_min",
             "arr_airport", "landing", "landing_precision_min", "on_block"]


# ------------------------------------------------------------------------------ geometry helpers
def haversine_km(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = (np.radians(np.asarray(x, dtype=float)) for x in (lat1, lon1, lat2, lon2))
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 2 * EARTH_KM * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


_AIRPORTS = None


def load_airports_geo(types=("large_airport", "medium_airport", "small_airport")) -> pd.DataFrame:
    """icao, iata, lat, lon, type from data/static/airports.csv (LLBG always present)."""
    global _AIRPORTS
    if _AIRPORTS is None:
        p = DATA / "static" / "airports.csv"
        a = pd.read_csv(p, keep_default_na=False) if p.exists() else pd.DataFrame(
            columns=["iata", "icao", "name", "country", "lat", "lon", "type"])
        a["lat"] = pd.to_numeric(a["lat"], errors="coerce")
        a["lon"] = pd.to_numeric(a["lon"], errors="coerce")
        a = a.dropna(subset=["lat", "lon"])
        if not (a["icao"] == "LLBG").any():
            a = pd.concat([a, pd.DataFrame([{"iata": "TLV", "icao": "LLBG", "name": "Ben Gurion",
                                             "country": "IL", "lat": LLBG[2], "lon": LLBG[3],
                                             "type": "large_airport"}])], ignore_index=True)
        rank = {"large_airport": 0, "medium_airport": 1, "small_airport": 2}
        a["rank"] = a["type"].map(rank).fillna(3)
        _AIRPORTS = a.sort_values("rank").drop_duplicates("icao").reset_index(drop=True)
    return _AIRPORTS[_AIRPORTS["type"].isin(types)]


def nearest_airport(lat, lon, types=("large_airport", "medium_airport")):
    """Vectorised nearest airport -> (icao array, iata array, distance km array)."""
    lat = np.asarray(lat, dtype=float)
    lon = np.asarray(lon, dtype=float)
    n = len(lat)
    icao = np.full(n, None, dtype=object)
    iata = np.full(n, None, dtype=object)
    dist = np.full(n, np.nan)
    ok = ~(np.isnan(lat) | np.isnan(lon))
    if not ok.any():
        return icao, iata, dist
    a = load_airports_geo(types)
    # only airports near the data's extent (keeps it cheap on millions of Trino rows)
    a = a[(a["lat"].between(np.nanmin(lat) - 1, np.nanmax(lat) + 1))
          & (a["lon"].between(np.nanmin(lon) - 1.5, np.nanmax(lon) + 1.5))]
    if a.empty:
        return icao, iata, dist
    alat, alon = a["lat"].to_numpy(), a["lon"].to_numpy()
    idx = np.where(ok)[0]
    for s in range(0, len(idx), 20000):
        ii = idx[s:s + 20000]
        d = haversine_km(lat[ii, None], lon[ii, None], alat[None, :], alon[None, :])
        j = d.argmin(axis=1)
        dist[ii] = d[np.arange(len(ii)), j]
        icao[ii] = a["icao"].to_numpy()[j]
        iata[ii] = a["iata"].to_numpy()[j]
    return icao, iata, dist


# ------------------------------------------------------------------------------ loading
def _to_bool(s: pd.Series) -> pd.Series:
    if s.dtype == bool:
        return s
    m = s.astype(str).str.strip().str.lower().map({"true": True, "1": True, "false": False, "0": False})
    return m.fillna(False).astype(bool)


def _to_utc(s: pd.Series) -> pd.Series:
    if pd.api.types.is_numeric_dtype(s):
        return pd.to_datetime(s, unit="s", utc=True, errors="coerce")
    num = pd.to_numeric(s, errors="coerce")
    if num.notna().mean() > 0.9:
        return pd.to_datetime(num, unit="s", utc=True, errors="coerce")
    return pd.to_datetime(s, utc=True, errors="coerce")


def normalize_states(df: pd.DataFrame) -> pd.DataFrame:
    """Any state-vector frame (collector CSV or Trino) -> canonical, typed, sorted, de-duplicated."""
    if df is None or len(df) == 0:
        return pd.DataFrame(columns=["ts", "poll_ts", "icao24", "callsign", "lat", "lon", "alt", "on_ground",
                                     "velocity", "true_track", "vertical_rate"])
    d = df.rename(columns={k: v for k, v in _TRINO_RENAME.items() if k in df.columns and v not in df.columns})
    d = d.copy()
    for c in _STATE_COLS:
        if c not in d:
            d[c] = np.nan
    d["poll_ts"] = _to_utc(d["poll_ts_utc"])
    d["ts"] = _to_utc(d["time_position"]).fillna(d["poll_ts"])
    d["icao24"] = d["icao24"].astype(str).str.strip().str.lower()
    d["callsign"] = d["callsign"].fillna("").astype(str).str.strip().str.upper()
    for c in ["lon", "lat", "baro_altitude", "velocity", "true_track", "vertical_rate", "geo_altitude"]:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d["on_ground"] = _to_bool(d["on_ground"])
    d["alt"] = d["baro_altitude"].fillna(d["geo_altitude"])
    d["squawk"] = d["squawk"].fillna("").astype(str).str.replace(r"\.0$", "", regex=True)
    d = d.dropna(subset=["ts", "lat", "lon"])
    # anonymous polls repeat the last position when nothing new arrived: keep one row per position time
    d = d.sort_values(["icao24", "ts", "poll_ts"]).drop_duplicates(["icao24", "ts"], keep="first")
    keep = ["ts", "poll_ts", "icao24", "callsign", "origin_country", "lat", "lon", "alt", "baro_altitude",
            "geo_altitude", "on_ground", "velocity", "true_track", "vertical_rate", "squawk"]
    return d[keep].reset_index(drop=True)


def load_states(files=None) -> pd.DataFrame:
    """Concatenate data/adsb/*.csv into canonical state vectors (empty frame if none)."""
    files = sorted((DATA / "adsb").glob("*.csv")) if files is None else [Path(f) for f in files]
    parts = [pd.read_csv(f, dtype={"icao24": str, "callsign": str, "squawk": str}, keep_default_na=True)
             for f in files if Path(f).exists() and Path(f).stat().st_size > 0]
    if not parts:
        return normalize_states(None)
    return normalize_states(pd.concat(parts, ignore_index=True))


def load_aircraft() -> pd.DataFrame:
    """icao24, registration, typecode, model, operatoricao, built (empty frame if not downloaded yet)."""
    cols = ["icao24", "registration", "typecode", "model", "operatoricao", "built"]
    p = DATA / "static" / "aircraft.csv.gz"
    if not p.exists():
        return pd.DataFrame(columns=cols)
    try:
        a = pd.read_csv(p, dtype=str, keep_default_na=False)
    except Exception:  # truncated/corrupt download
        return pd.DataFrame(columns=cols)
    for c in cols:
        if c not in a:
            a[c] = ""
    a["icao24"] = a["icao24"].str.strip().str.lower()
    return a[cols].drop_duplicates("icao24")


# ------------------------------------------------------------------------------ spoofing
def spoof_filter(states: pd.DataFrame, max_kt: float = MAX_KT, ground_km: float = GROUND_SPOOF_KM,
                 reset_after: int = 3, return_flags: bool = False) -> pd.DataFrame:
    """Drop implausible positions.

    1) jump: implied speed from the last accepted point of the same icao24 > max_kt. If `reset_after`
       consecutive rejected points agree with each other, the *anchor* was the bad one: accept them.
    2) on_ground position farther than ground_km from any airfield (large/medium/small).
    3) frozen: reported airborne at > 50 m/s but the position did not move over >= 60 s.
    With return_flags=True, returns all rows with a `spoof` reason column ('' = kept).
    """
    s = normalize_states(states) if "ts" not in states.columns else states.copy()
    if s.empty:
        return s.assign(spoof=pd.Series(dtype=str)) if return_flags else s
    s = s.sort_values(["icao24", "ts"]).reset_index(drop=True)
    reason = np.full(len(s), "", dtype=object)

    # (2) ground far from any airfield
    g = s["on_ground"].to_numpy()
    if g.any():
        _, _, dg = nearest_airport(s.loc[g, "lat"], s.loc[g, "lon"],
                                   types=("large_airport", "medium_airport", "small_airport"))
        bad = np.zeros(len(s), bool)
        bad[np.where(g)[0]] = ~(dg <= ground_km)
        reason[bad] = "ground_off_airport"

    lat, lon = s["lat"].to_numpy(), s["lon"].to_numpy()
    t = (s["ts"] - pd.Timestamp(0, tz="UTC")).dt.total_seconds().to_numpy()
    vel = s["velocity"].to_numpy()
    max_ms = max_kt * KT

    def limit(a, b):
        # displacement can't exceed what the reported ground speeds allow (works on 15-min sampling too)
        va, vb = vel[a], vel[b]
        if np.isnan(va) or np.isnan(vb):
            return max_ms
        return min(max_ms, max(va, vb) * 1.5 + 50.0)

    def speed(a, b):
        return float(haversine_km(lat[a], lon[a], lat[b], lon[b])) * 1000 / max(t[b] - t[a], 1.0)

    groups = s.groupby("icao24", sort=False).indices
    # (1a) isolated outlier: breaks the limit with a neighbour while its two neighbours agree with each
    #      other (catches single spoofed fixes even at 15-min sampling, where the greedy pass can't tell
    #      which end of a bad pair is wrong)
    for _, idx in groups.items():
        idx = [i for i in idx if reason[i] == ""]
        for a, i, b in zip(idx[:-2], idx[1:-1], idx[2:]):
            if reason[a]:
                continue
            if ((speed(a, i) > limit(a, i) or speed(i, b) > limit(i, b)) and speed(a, b) <= limit(a, b)):
                reason[i] = "jump"
    # (1b) greedy pass against the last accepted point
    for _, idx in groups.items():
        idx = [i for i in idx if reason[i] == ""]
        anchor, pending = None, []
        for i in idx:
            if anchor is None:
                anchor = i
                continue
            d = float(haversine_km(lat[anchor], lon[anchor], lat[i], lon[i])) * 1000
            if d < 2000 or speed(anchor, i) <= limit(anchor, i):
                # (3) frozen airborne position
                if (not g[i] and not g[anchor] and np.nan_to_num(vel[i]) > 50 and np.nan_to_num(vel[anchor]) > 50
                        and t[i] - t[anchor] >= 60 and d < 300):
                    reason[i] = "frozen"
                    continue
                anchor, pending = i, []
                continue
            pending.append(i)
            reason[i] = "jump"
            if len(pending) >= reset_after and all(speed(a, b) <= limit(a, b)
                                                   for a, b in zip(pending[:-1], pending[1:])):
                # several mutually consistent points disagree with the anchor: the anchor was the outlier
                reason[anchor] = "jump"
                for k in pending:
                    reason[k] = ""
                anchor, pending = pending[-1], []
            elif len(pending) > reset_after:
                pending = pending[-reset_after:]
    s["spoof"] = reason
    if return_flags:
        return s
    return s[s["spoof"] == ""].drop(columns="spoof").reset_index(drop=True)


# ------------------------------------------------------------------------------ events
def _est_from_distance(t_point, lat, lon, ap_lat, ap_lon, v, sign):
    """Time at the airport extrapolated from a point's distance and speed (sign -1: before, +1: after)."""
    d = float(haversine_km(lat, lon, ap_lat, ap_lon)) * 1000
    v = max(np.nan_to_num(v, nan=0.0) * 0.75, 60.0)
    return t_point + sign * pd.Timedelta(seconds=d / v)


def _airport_of(lat, lon, km=AIRPORT_KM, near_km=None):
    icao, iata, d = nearest_airport([lat], [lon])
    lim = km if near_km is None else near_km
    if icao[0] is None or not (d[0] <= lim):
        return None, None, d[0]
    return icao[0], iata[0], d[0]


def _ap_coords(icao):
    a = load_airports_geo()
    r = a[a["icao"] == icao]
    return (float(r["lat"].iloc[0]), float(r["lon"].iloc[0])) if len(r) else (np.nan, np.nan)


def _bearing(lat1, lon1, lat2, lon2):
    """Initial bearing (deg) from point 1 to point 2."""
    p1, p2, dl = np.radians(lat1), np.radians(lat2), np.radians(lon2 - lon1)
    x = np.sin(dl) * np.cos(p2)
    y = np.cos(p1) * np.sin(p2) - np.sin(p1) * np.cos(p2) * np.cos(dl)
    return float(np.degrees(np.arctan2(x, y)) % 360)


def _plausible_climb(lat, lon, alt, track, ap_icao, away):
    """Is a single airborne fix consistent with having just left (away=True) / being about to land at an
    airport? Height must fit a climb/approach profile (~20-200 m per km) and the track must point
    away from / towards it. Rejects low-level local traffic (helicopters, survey flights)."""
    aplat, aplon = _ap_coords(ap_icao)
    d = float(haversine_km(lat, lon, aplat, aplon))
    h = np.nan_to_num(alt, nan=0.0)
    if d > 3 and not (d * 20 - 150 <= h <= d * 200 + 300):
        return False
    if d > 3 and not np.isnan(track):
        to_ap = _bearing(lat, lon, aplat, aplon)
        want = (to_ap + 180) % 360 if away else to_ap
        if abs((track - want + 180) % 360 - 180) > 75:
            return False
    return True


def _ev(rows, icao24, cs, event, t, lo, hi, inferred, lat, lon, ap):
    prec = (hi - lo).total_seconds() / 60 if pd.notna(lo) and pd.notna(hi) else np.nan
    rows.append({"icao24": icao24, "callsign": cs, "event": event, "time": t, "time_lo": lo, "time_hi": hi,
                 "precision_min": prec, "inferred": inferred, "lat": lat, "lon": lon,
                 "airport": ap[0], "airport_iata": ap[1], "airport_km": ap[2]})


def detect_events(states: pd.DataFrame, approach_km: float = 40.0, low_alt_m: float = 2500.0) -> pd.DataFrame:
    """Per icao24: off_block, takeoff, landing, on_block events.

    time is the best estimate, [time_lo, time_hi] bounds it, precision_min = width of that bound
    (the sampling gap for observed transitions; the extrapolation span for `inferred` events).
    Inferred events (sparse sampling): an aircraft first seen low and climbing near an airport ->
    takeoff; last seen low and descending near an airport -> landing.
    """
    s = states if "ts" in states.columns else normalize_states(states)
    rows = []
    if s.empty:
        return pd.DataFrame(columns=_EVENT_COLS)
    s = s.sort_values(["icao24", "ts"])
    for icao24, a in s.groupby("icao24", sort=False):
        a = a.reset_index(drop=True)
        n = len(a)
        t, g = a["ts"], a["on_ground"].to_numpy()
        v = a["velocity"].fillna(0).to_numpy()
        cs = a["callsign"].replace("", np.nan).ffill().bfill().fillna("")
        latv, lonv = a["lat"].to_numpy(), a["lon"].to_numpy()
        alt = a["alt"].to_numpy()
        vr = a["vertical_rate"].to_numpy()

        # --- inferred takeoff from first airborne point / landing from last airborne point
        trk = a["true_track"].to_numpy()
        if not g[0] and np.nan_to_num(alt[0], nan=9e9) < low_alt_m and np.nan_to_num(vr[0]) > 0.5:
            ap = _airport_of(latv[0], lonv[0], near_km=approach_km)
            if ap[0] and _plausible_climb(latv[0], lonv[0], alt[0], trk[0], ap[0], away=True):
                aplat, aplon = _ap_coords(ap[0])
                est = _est_from_distance(t[0], latv[0], lonv[0], aplat, aplon, v[0], -1)
                _ev(rows, icao24, cs[0], "takeoff", est, est, t[0], True, aplat, aplon, ap)
        # --- observed transitions
        for i in range(1, n):
            lo, hi = t[i - 1], t[i]
            if g[i - 1] and not g[i]:
                ap = _airport_of(latv[i - 1], lonv[i - 1])
                aplat, aplon = (latv[i - 1], lonv[i - 1])
                est = _est_from_distance(hi, latv[i], lonv[i], aplat, aplon, v[i], -1)
                est = min(max(est, lo), hi)
                _ev(rows, icao24, cs[i], "takeoff", est, lo, hi, False, aplat, aplon, ap)
            elif not g[i - 1] and g[i]:
                ap = _airport_of(latv[i], lonv[i])
                est = _est_from_distance(lo, latv[i - 1], lonv[i - 1], latv[i], lonv[i], v[i - 1], +1)
                est = min(max(est, lo), hi)
                _ev(rows, icao24, cs[i], "landing", est, lo, hi, False, latv[i], lonv[i], ap)
        if not g[-1] and np.nan_to_num(alt[-1], nan=9e9) < low_alt_m and np.nan_to_num(vr[-1]) < -0.5:
            ap = _airport_of(latv[-1], lonv[-1], near_km=approach_km)
            if ap[0] and _plausible_climb(latv[-1], lonv[-1], alt[-1], trk[-1], ap[0], away=False):
                aplat, aplon = _ap_coords(ap[0])
                est = _est_from_distance(t[n - 1], latv[-1], lonv[-1], aplat, aplon, v[-1], +1)
                _ev(rows, icao24, cs[n - 1], "landing", est, t[n - 1], est, True, aplat, aplon, ap)

        # --- ground segments: on_block / off_block from the longest stationary run
        i = 0
        while i < n:
            if not g[i]:
                i += 1
                continue
            j = i
            while j + 1 < n and g[j + 1]:
                j += 1
            seg = range(i, j + 1)
            stat = [k for k in seg if v[k] < STOP_MS]
            if stat:
                runs, cur = [], [stat[0]]
                for k in stat[1:]:
                    if k == cur[-1] + 1:
                        cur.append(k)
                    else:
                        runs.append(cur)
                        cur = [k]
                runs.append(cur)
                run = max(runs, key=lambda r: ((t[r[-1]] - t[r[0]]).total_seconds(), len(r)))
                r0, r1 = run[0], run[-1]
                ap = _airport_of(latv[r0], lonv[r0])
                # on_block: something moving (taxi-in, or the landing itself) precedes the stationary run
                if r0 > 0:
                    lo, hi = t[r0 - 1], t[r0]
                    _ev(rows, icao24, cs[r0], "on_block", lo + (hi - lo) / 2, lo, hi, False, latv[r0], lonv[r0], ap)
                # off_block: the next point after the run is moving on the ground, or already airborne
                if r1 < n - 1:
                    lo, hi = t[r1], t[r1 + 1]
                    _ev(rows, icao24, cs[r1 + 1], "off_block", lo + (hi - lo) / 2, lo, hi, False,
                        latv[r1], lonv[r1], ap)
            i = j + 1
    if not rows:
        return pd.DataFrame(columns=_EVENT_COLS)
    ev = pd.DataFrame(rows)[_EVENT_COLS]
    order = {"on_block": 1, "off_block": 2, "takeoff": 3, "landing": 0}
    ev["_o"] = ev["event"].map(order)
    return ev.sort_values(["icao24", "time", "_o"]).drop(columns="_o").reset_index(drop=True)


def legs(states: pd.DataFrame, events: pd.DataFrame | None = None) -> pd.DataFrame:
    """One row per leg: takeoff -> next landing of the same icao24 (either end may be unseen)."""
    ev = detect_events(states) if events is None else events
    out = []
    for icao24, e in ev.groupby("icao24", sort=False):
        e = e.sort_values("time")
        cur = None
        last_off = None
        last_on = None
        for r in e.itertuples(index=False):
            if r.event == "off_block":
                last_off = r
            elif r.event == "takeoff":
                if cur is not None:  # previous leg never landed in view
                    out.append(cur)
                cur = {"icao24": icao24, "callsign": r.callsign, "dep_airport": r.airport, "takeoff": r.time,
                       "takeoff_precision_min": r.precision_min,
                       "off_block": last_off.time if last_off is not None and last_off.time <= r.time else pd.NaT}
                last_off = None
            elif r.event == "landing":
                if cur is None:
                    cur = {"icao24": icao24, "callsign": r.callsign, "dep_airport": None, "takeoff": pd.NaT,
                           "takeoff_precision_min": np.nan, "off_block": pd.NaT}
                cur.update({"arr_airport": r.airport, "landing": r.time, "landing_precision_min": r.precision_min,
                            "on_block": pd.NaT})
                if not cur.get("callsign"):
                    cur["callsign"] = r.callsign
                out.append(cur)
                last_on = cur
                cur = None
            elif r.event == "on_block" and last_on is not None and pd.isna(last_on["on_block"]):
                last_on["on_block"] = r.time
        if cur is not None:
            out.append(cur)
    if not out:
        return pd.DataFrame(columns=_LEG_COLS)
    return pd.DataFrame(out).reindex(columns=_LEG_COLS)


# ------------------------------------------------------------------------------ callsign <-> board
_CODES = None


def airline_codes() -> dict:
    """ICAO 3-letter -> IATA 2-letter, from data/static/airline_codes.csv."""
    global _CODES
    if _CODES is None:
        p = DATA / "static" / "airline_codes.csv"
        if p.exists():
            c = pd.read_csv(p, dtype=str, keep_default_na=False)
            _CODES = dict(zip(c["icao"].str.upper(), c["iata"].str.upper()))
        else:
            _CODES = {}
    return _CODES


def norm_fltn(x) -> str:
    """Board/callsign flight number -> comparable form: '082' -> '82'; alphanumerics kept raw."""
    s = str(x).strip().upper()
    if s.isdigit():
        return s.lstrip("0") or "0"
    return s


_CS_RE = re.compile(r"^([A-Z]{3})(\d{1,4}[A-Z]{0,2})$")


def callsign_to_flight(callsign):
    """'ELY337' -> ('LY', '337'); 'ELY082' -> ('LY', '82'); 'ELY5B' -> ('LY', '5B') (raw);
    unknown airline -> (None, number); not an airline callsign (e.g. '4XHYI') -> (None, None)."""
    if not isinstance(callsign, str):
        return None, None
    cs = callsign.strip().upper()
    m = _CS_RE.match(cs)
    if not m:
        return None, None
    iata = airline_codes().get(m.group(1))
    return iata, norm_fltn(m.group(2))


def _split_code(code: str):
    """Board code 'LY337' / '6H761' (CHOPER is 2 chars) -> ('LY', '337')."""
    code = str(code).strip().upper()
    return code[:2], norm_fltn(code[2:])


def _flight_key(flights: pd.DataFrame) -> pd.Series:
    if "fid" in flights:
        return flights["fid"]
    return flights["flight_ids"].str[0]


def link_tails(states: pd.DataFrame, flights: pd.DataFrame, before_h: float = 3.0, after_h: float = 6.0,
               events: pd.DataFrame | None = None) -> pd.DataFrame:
    """Board flight <-> icao24.

    flights: build_flights() output (codes list, direction, sched, flight_ids) or any frame with `fid`.
    A candidate is an icao24 whose callsign maps to one of the flight's codes (codeshares included) and
    that was seen between sched-before_h and sched+after_h. Confidence: 0.6 for the callsign match,
    +0.3 if a matching event at LLBG was seen (takeoff for D, landing for A) within the window, +0.1 if
    seen on the ground/low near LLBG; divided by the number of candidate icao24s.
    Columns: fid, icao24, callsign, matched_code, operator_iata, first_seen (first poll that
    showed it = when the link became knowable), last_seen, n_obs, tlv_event_time, n_candidates, confidence.
    """
    cols = ["fid", "icao24", "callsign", "matched_code", "operator_iata", "first_seen", "last_seen", "n_obs",
            "tlv_event_time", "n_candidates", "confidence"]
    s = states if "ts" in states.columns else normalize_states(states)
    if s.empty or flights is None or len(flights) == 0:
        return pd.DataFrame(columns=cols)
    s = s[s["callsign"] != ""]
    cs_u = pd.Series(s["callsign"].unique())
    parsed = {c: callsign_to_flight(c) for c in cs_u}
    s = s.assign(_key=s["callsign"].map(lambda c: "{}|{}".format(*parsed[c]) if parsed[c][0] else None))
    s = s.dropna(subset=["_key"])
    if s.empty:
        return pd.DataFrame(columns=cols)
    s = s.assign(_tlv_km=haversine_km(s["lat"], s["lon"], LLBG[2], LLBG[3]),
                 _known=s["poll_ts"].fillna(s["ts"]) if "poll_ts" in s else s["ts"])
    by_key = {k: g for k, g in s.groupby("_key")}
    ev = detect_events(s) if events is None else events
    ev = ev[ev["airport"] == "LLBG"] if len(ev) else ev

    f = flights.copy()
    f["fid"] = _flight_key(f)
    if "codes" not in f:
        f["codes"] = (f["CHOPER"] + f["CHFLTN"]).map(lambda x: [x])
    out = []
    for r in f[["fid", "codes", "sched", "direction"]].itertuples(index=False):
        lo, hi = r.sched - pd.Timedelta(hours=before_h), r.sched + pd.Timedelta(hours=after_h)
        cands = []
        for code in r.codes:
            al, num = _split_code(code)
            g = by_key.get(f"{al}|{num}")
            if g is None:
                continue
            g = g[(g["ts"] >= lo) & (g["ts"] <= hi)]
            for icao24, gi in g.groupby("icao24"):
                conf = 0.6
                want = "takeoff" if r.direction == "D" else "landing"
                e = ev[(ev["icao24"] == icao24) & (ev["event"] == want) & (ev["time"] >= lo) & (ev["time"] <= hi)] \
                    if len(ev) else ev
                t_ev = e["time"].iloc[0] if len(e) else pd.NaT
                if len(e):
                    conf += 0.3
                if ((gi["_tlv_km"] < 25) & (gi["on_ground"] | (gi["alt"].fillna(9e9) < 1500))).any():
                    conf += 0.1
                cands.append({"fid": r.fid, "icao24": icao24, "callsign": gi["callsign"].iloc[0],
                              "matched_code": code, "operator_iata": al, "first_seen": gi["_known"].min(),
                              "last_seen": gi["ts"].max(), "n_obs": len(gi), "tlv_event_time": t_ev,
                              "confidence": conf})
        if cands:
            # same aircraft found via several codes -> keep one row per icao24
            c = pd.DataFrame(cands).sort_values("confidence", ascending=False).drop_duplicates("icao24")
            c["n_candidates"] = len(c)
            c["confidence"] = c["confidence"] / len(c)
            out.append(c)
    if not out:
        return pd.DataFrame(columns=cols)
    res = pd.concat(out, ignore_index=True)[cols]
    for c in ["first_seen", "last_seen", "tlv_event_time"]:
        res[c] = pd.to_datetime(res[c], utc=True)
    return res


# ------------------------------------------------------------------------------ inbound status
STATUSES = ["not_seen", "on_ground_elsewhere", "airborne", "landed_tlv", "at_gate_tlv"]


def min_turn_by_type(typecode, default=MIN_TURN_MIN) -> float:
    """Rough minimum turnaround (min) by ICAO type designator; unknown -> default (45)."""
    t = str(typecode or "").upper()
    if t.startswith(("B74", "B77", "B78", "A33", "A34", "A35", "A38", "B76")):
        return 90.0
    if t.startswith(("AT4", "AT7", "DH8", "E17", "E19", "E75", "CRJ", "SF3")):
        return 30.0
    if t.startswith(("A31", "A32", "A2", "B73", "B3", "BCS", "E29")):
        return 45.0
    return default


def _pair_inbound(dep, arrivals):
    """The arrival most likely flown by the same aircraft just before a departure: same operator, same
    other airport, flight number differing by 1 (odd/even pairing), scheduled 0.5-12 h earlier."""
    best = None
    for code in dep.codes:
        al, num = _split_code(code)
        if not num.isdigit():
            continue
        for alt in (str(int(num) - 1), str(int(num) + 1)):
            m = arrivals[(arrivals["_al"] == al) & (arrivals["_num"] == alt) & (arrivals["airport"] == dep.airport)
                         & (arrivals["sched"] <= dep.sched - pd.Timedelta(minutes=30))
                         & (arrivals["sched"] >= dep.sched - pd.Timedelta(hours=12))]
            if len(m):
                m = m.sort_values("sched").iloc[-1]
                if best is None or m["sched"] > best["sched"]:
                    best = m
    return best


def inbound_status(flights: pd.DataFrame, links: pd.DataFrame, states: pd.DataFrame, cutoff,
                   min_turn_min: float = MIN_TURN_MIN, lookback_h: float = 12.0, strict: bool = True,
                   aircraft: pd.DataFrame | None = None) -> pd.DataFrame:
    """For each departure: where was its aircraft at `cutoff` (scalar or Series aligned with flights)?

    Only states with ts <= cutoff are used. The tail is taken from, in order:
      'self'     the departure's own link, if first seen <= cutoff
      'inbound'  the link of the paired arrival (number +-1, same airport, earlier), first seen <= cutoff
      'future'   (only if strict=False) the departure's own link seen after the cutoff - this leaks the
                 tail assignment (normally known to the airline in advance, but not to us)
    Returns per departure: fid, ib_icao24, ib_tail_source, ib_status, ib_last_seen, ib_age_min,
    ib_dist_km, ib_est_arrival, ib_slack_min (= sched - est_arrival - min_turn).
    """
    cols = ["fid", "ib_icao24", "ib_tail_source", "ib_status", "ib_last_seen", "ib_age_min", "ib_dist_km",
            "ib_est_arrival", "ib_slack_min"]
    f = flights.copy()
    f["fid"] = _flight_key(f)
    if isinstance(cutoff, pd.Series):
        f["cut_"] = cutoff.reindex(f.index) if cutoff.index.equals(f.index) else cutoff.to_numpy()
    else:
        f["cut_"] = pd.Timestamp(cutoff)
    if "codes" not in f:
        f["codes"] = (f["CHOPER"] + f["CHFLTN"]).map(lambda x: [x])
    deps = f[f["direction"] == "D"]
    if deps.empty:
        return pd.DataFrame(columns=cols)

    s = states if "ts" in states.columns else normalize_states(states)
    per_tail = {k: g.sort_values("ts") for k, g in s.groupby("icao24")} if len(s) else {}
    lk = links if links is not None and len(links) else pd.DataFrame(columns=["fid", "icao24", "first_seen",
                                                                              "confidence"])
    lk = lk.sort_values("confidence", ascending=False)
    arr = flights.copy()
    arr["fid"] = _flight_key(arr)
    arr = arr[arr["direction"] == "A"].copy()
    if "codes" not in arr:
        arr["codes"] = (arr["CHOPER"] + arr["CHFLTN"]).map(lambda x: [x])
    arr = arr.explode("codes")
    arr["_al"] = arr["codes"].str[:2]
    arr["_num"] = arr["codes"].str[2:].map(norm_fltn)
    turn = {}
    if aircraft is not None and len(aircraft):
        turn = {k: min_turn_by_type(v, min_turn_min) for k, v in
                zip(aircraft["icao24"], aircraft["typecode"])}

    out = []
    for r in deps.itertuples(index=False):
        cut = r.cut_
        tail, src = None, None
        own = lk[lk["fid"] == r.fid]
        if len(own) and own["first_seen"].iloc[0] <= cut:
            tail, src = own["icao24"].iloc[0], "self"
        if tail is None:
            ib = _pair_inbound(r, arr)
            if ib is not None:
                il = lk[(lk["fid"] == ib["fid"]) & (lk["first_seen"] <= cut)]
                if len(il):
                    tail, src = il["icao24"].iloc[0], "inbound"
        if tail is None and not strict and len(own):
            tail, src = own["icao24"].iloc[0], "future"
        row = {"fid": r.fid, "ib_icao24": tail, "ib_tail_source": src, "ib_status": "not_seen",
               "ib_last_seen": pd.NaT, "ib_age_min": np.nan, "ib_dist_km": np.nan, "ib_est_arrival": pd.NaT,
               "ib_slack_min": np.nan}
        g = per_tail.get(tail) if tail is not None else None
        if g is not None:
            known = g["poll_ts"].fillna(g["ts"]) if "poll_ts" in g else g["ts"]
            g = g[(g["ts"] <= cut) & (known <= cut) & (g["ts"] >= cut - pd.Timedelta(hours=lookback_h))]
        if g is not None and len(g):
            last = g.iloc[-1]
            d = float(haversine_km(last["lat"], last["lon"], LLBG[2], LLBG[3]))
            row.update(ib_last_seen=last["ts"], ib_age_min=(cut - last["ts"]).total_seconds() / 60, ib_dist_km=d)
            est = pd.NaT
            if not last["on_ground"]:
                row["ib_status"] = "airborne"
                # heading towards TLV? compare bearing to TLV with track
                brg = np.degrees(np.arctan2(
                    np.radians(LLBG[3] - last["lon"]) * np.cos(np.radians(last["lat"])),
                    np.radians(LLBG[2] - last["lat"]))) % 360
                trk = last["true_track"]
                towards = pd.isna(trk) or abs((trk - brg + 180) % 360 - 180) < 90 or d < 15
                if towards:
                    est = last["ts"] + pd.Timedelta(seconds=d * 1000 / max(np.nan_to_num(last["velocity"]) * 0.8, 70.0))
            else:
                ap_icao, _, apd = nearest_airport([last["lat"]], [last["lon"]])
                at_tlv = ap_icao[0] == "LLBG" and apd[0] <= AIRPORT_KM
                if not at_tlv:
                    row["ib_status"] = "on_ground_elsewhere"
                else:
                    row["ib_status"] = "at_gate_tlv" if np.nan_to_num(last["velocity"]) < STOP_MS else "landed_tlv"
                    ev = detect_events(g)
                    land = ev[(ev["event"] == "landing") & (ev["airport"] == "LLBG")]
                    onb = ev[(ev["event"] == "on_block") & (ev["airport"] == "LLBG")]
                    if len(onb):
                        est = onb["time"].iloc[-1]
                    elif len(land):
                        est = land["time"].iloc[-1]
                    else:  # already on the ground when first seen: it was there by then
                        est = g["ts"].iloc[0]
            row["ib_est_arrival"] = est
            if pd.notna(est):
                mt = turn.get(tail, min_turn_min)
                row["ib_slack_min"] = (r.sched - est).total_seconds() / 60 - mt
        out.append(row)
    res = pd.DataFrame(out, columns=cols)
    res["ib_status"] = pd.Categorical(res["ib_status"], categories=STATUSES)
    return res
