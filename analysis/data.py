"""Load collected data and build the per-flight table.

All times are converted to UTC. The IAA board gives Israel local time.

Main outputs:
  load_changes()   -> every observed version of every board row (poll_ts, flight key, estimate, status)
  build_flights()  -> one row per physical flight (codeshares merged) with the final label:
                      delay_min = actual - scheduled, for flights whose final status we observed
"""
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
IL_TZ = "Asia/Jerusalem"
KEY = ["CHOPER", "CHFLTN", "CHSTOL", "CHAORD"]
FINAL_OK = {"DEPARTED", "LANDED"}
FINAL_BAD = {"CANCELED"}


def _il_to_utc(s: pd.Series) -> pd.Series:
    t = pd.to_datetime(s, errors="coerce")
    return t.dt.tz_localize(IL_TZ, ambiguous=True, nonexistent="shift_forward").dt.tz_convert("UTC")


def _fix_date_rollover(sched: pd.Series, est: pd.Series) -> pd.Series:
    """The board sometimes shows an estimate with the wrong date around midnight
    (e.g. sched 11.12 03:00, est 10.12 03:06 = "-1434 min"). If shifting by a whole day
    brings the estimate within -6h..+18h of schedule, apply the shift; if not, drop it."""
    d = (est - sched).dt.total_seconds() / 60
    ok = d.between(-360, 1080)
    out = est.copy()
    for k in (1, -1):
        dk = d + k * 1440
        fix = ~ok & dk.between(-360, 1080)
        out[fix] = est[fix] + pd.Timedelta(days=k)
        ok = ok | fix
    out[~ok & est.notna()] = pd.NaT
    return out


def load_changes() -> pd.DataFrame:
    files = sorted((DATA / "changes").glob("*.csv"))
    if not files:
        raise FileNotFoundError("no data/changes/*.csv yet")
    df = pd.concat((pd.read_csv(f, dtype=str, keep_default_na=False) for f in files), ignore_index=True)
    df["poll_ts"] = pd.to_datetime(df["poll_ts_utc"], utc=True)
    df["sched"] = _il_to_utc(df["CHSTOL"])
    df["est"] = _fix_date_rollover(df["sched"], _il_to_utc(df["CHPTOL"]))
    df["flight_id"] = df[KEY].agg("|".join, axis=1)
    return df.sort_values(["flight_id", "poll_ts"]).reset_index(drop=True)


def build_flights(ch: pd.DataFrame) -> pd.DataFrame:
    """One row per flight number, then codeshares merged into one physical flight."""
    last = ch.groupby("flight_id").tail(1).set_index("flight_id")
    first_seen = ch.groupby("flight_id")["poll_ts"].min()

    # time the final status was first observed (used to know when the label became public)
    fin = ch[ch["CHRMINE"].isin(FINAL_OK | FINAL_BAD)]
    final_seen = fin.groupby("flight_id")["poll_ts"].min()

    f = last[["CHOPER", "CHFLTN", "CHOPERD", "CHAORD", "CHLOC1", "CHLOC1T", "CHLOCCT",
              "CHTERM", "CHCINT", "CHCKZN", "CHRMINE", "sched", "est"]].copy()
    f["first_seen"] = first_seen
    f["final_seen"] = final_seen
    f["status"] = f["CHRMINE"]
    f["is_final"] = f["status"].isin(FINAL_OK | FINAL_BAD)
    f["canceled"] = f["status"].isin(FINAL_BAD)
    f["delay_min"] = np.where(f["status"].isin(FINAL_OK),
                              (f["est"] - f["sched"]).dt.total_seconds() / 60, np.nan)
    f = f.reset_index()

    # Codeshares: same direction, scheduled time and airport, and identical final estimate/status.
    # Check-in counters/zone separate distinct flights that share time, airport and estimate.
    grp_cols = ["CHAORD", "sched", "CHLOC1", "est", "status", "CHCINT", "CHCKZN"]
    f["flight_no"] = f["CHOPER"] + f["CHFLTN"]
    agg = (f.sort_values(["first_seen", "CHOPER", "CHFLTN"], kind="stable")
             .groupby(grp_cols, dropna=False, sort=False)
             .agg(flight_ids=("flight_id", list), codes=("flight_no", list),
                  airline=("CHOPER", "first"), airline_name=("CHOPERD", "first"),
                  city=("CHLOC1T", "first"), country=("CHLOCCT", "first"),
                  terminal=("CHTERM", "first"), first_seen=("first_seen", "min"),
                  final_seen=("final_seen", "min"), is_final=("is_final", "first"),
                  canceled=("canceled", "first"), delay_min=("delay_min", "first"))
             .reset_index())
    agg["n_codes"] = agg["codes"].str.len()
    agg = agg.rename(columns={"CHAORD": "direction", "CHLOC1": "airport"})
    # NOTE: airline = first code seen; the operating carrier is not marked on the board.
    # Later: match to the ADS-B callsign (e.g. ELY337 -> LY337) to pick the operator.
    return agg


def timeline(ch: pd.DataFrame) -> pd.DataFrame:
    """poll_ts, flight_id, est, status — every version, for as-of lookups."""
    return ch[["flight_id", "poll_ts", "sched", "est", "CHRMINE", "CHTERM"]].rename(
        columns={"CHRMINE": "status", "CHTERM": "terminal_asof"})


def load_metar(network: bool = False) -> pd.DataFrame:
    pat = "metar_network_*.csv" if network else "metar_2*.csv"
    files = sorted((DATA / "weather").glob(pat))
    if not files:
        return pd.DataFrame()
    m = pd.concat((pd.read_csv(f) for f in files), ignore_index=True)
    m["obs_time"] = pd.to_datetime(m["obs_time_utc"], utc=True)
    m["avail"] = m["obs_time"] + pd.Timedelta(minutes=10)  # METAR is published a few minutes after obs
    m["visib_num"] = pd.to_numeric(m["visib"].astype(str).str.replace("+", "", regex=False), errors="coerce")
    m["has_wx"] = m["wxString"].notna() & (m["wxString"].astype(str).str.len() > 0)
    if "station" not in m:
        m["station"] = "LLBG"
    return m.sort_values("obs_time")


def load_forecast() -> pd.DataFrame:
    files = sorted((DATA / "forecast").glob("*.csv"))
    if not files:
        return pd.DataFrame()
    fc = pd.concat((pd.read_csv(f) for f in files), ignore_index=True)
    fc["issued"] = pd.to_datetime(fc["issued_utc"], utc=True)
    fc["valid"] = pd.to_datetime(fc["valid_utc"], utc=True)
    # When the forecast was actually fetched. Older rows lack fetched_utc: be conservative (+1h).
    if "fetched_utc" in fc:
        fc["avail"] = pd.to_datetime(fc["fetched_utc"], utc=True).fillna(fc["issued"] + pd.Timedelta(hours=1))
    else:
        fc["avail"] = fc["issued"] + pd.Timedelta(hours=1)
    return fc


def load_holidays() -> set:
    p = DATA / "static" / "holidays.csv"
    if not p.exists():
        return set()
    h = pd.read_csv(p)
    return set(h.loc[h["category"].isin(["holiday", "roshchodesh"]) | h["subcat"].eq("major"), "date"])


def load_airports() -> dict:
    a = pd.read_csv(DATA / "static" / "airports.csv")
    a = a.sort_values("type")  # large_airport first
    return a.drop_duplicates("iata").set_index("iata")["icao"].to_dict()
