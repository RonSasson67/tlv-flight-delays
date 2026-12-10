"""Leakage-safe features: everything is computed "as of" a cutoff = scheduled time - horizon.

A feature may only use information that was public at the cutoff. This is the rule that
makes the results honest: the board's own estimate, the weather observed, the forecast
issued, and delays of flights that had already finished — all strictly before the cutoff.
"""
import numpy as np
import pandas as pd

from data import load_airports, load_forecast, load_holidays, load_metar

CAT_COLS = ["direction", "airline", "airport", "country", "terminal"]


def _asof(left, right, left_on, right_on, by=None, cols=None, prefix=""):
    l = left.sort_values(left_on).copy()
    r = right.sort_values(right_on)[[right_on] + ([by] if by else []) + cols].copy()
    if by:  # pandas needs identical key dtypes on both sides
        l[by] = l[by].astype(str).astype(object)
        r[by] = r[by].astype(str).astype(object)
    r = r.rename(columns={c: prefix + c for c in cols})
    out = pd.merge_asof(l, r, left_on=left_on, right_on=right_on,
                        by=by, direction="backward", allow_exact_matches=True)
    return out.drop(columns=[right_on]) if right_on != left_on else out


def build(flights: pd.DataFrame, tl: pd.DataFrame, horizon_h: float) -> pd.DataFrame:
    f = flights[flights["is_final"] & ~flights["canceled"]].copy()
    f["cutoff"] = f["sched"] - pd.Timedelta(hours=horizon_h)
    f = f[f["first_seen"] <= f["cutoff"]]  # the board must have known the flight at the cutoff
    if f.empty:
        return f
    f["fid"] = f["flight_ids"].str[0]

    # 1) The board's own estimate at the cutoff (the airline/IAA forecast = the baseline to beat)
    t = tl.rename(columns={"flight_id": "fid", "est": "board_est", "status": "board_status"})
    f = _asof(f, t, "cutoff", "poll_ts", by="fid", cols=["board_est", "board_status"])
    f["board_delay"] = (f["board_est"] - f["sched"]).dt.total_seconds() / 60
    f["board_says_delayed"] = f["board_status"].eq("DELAYED").astype(int)

    # 2) Calendar (Israel local time)
    loc = f["sched"].dt.tz_convert("Asia/Jerusalem")
    f["hour"] = loc.dt.hour
    f["dow"] = loc.dt.dayofweek
    hol = load_holidays()
    d = loc.dt.strftime("%Y-%m-%d")
    nxt = (loc + pd.Timedelta(days=1)).dt.strftime("%Y-%m-%d")
    f["holiday"] = d.isin(hol).astype(int)
    f["holiday_eve"] = nxt.isin(hol).astype(int)

    # 3) Airport load: flights scheduled within +-60 min (schedule is public in advance)
    s = flights["sched"].sort_values().values
    w = np.timedelta64(60, "m")
    f["load_2h"] = np.searchsorted(s, f["sched"].values + w) - np.searchsorted(s, f["sched"].values - w)

    # 4) Recent operations: mean delay of flights that actually departed/landed in the 2h before
    #    the cutoff (by their actual time — the board shows it within minutes of it happening)
    done = flights[flights["is_final"] & ~flights["canceled"]].copy()
    done["actual"] = done["sched"] + pd.to_timedelta(done["delay_min"], unit="m")
    done = done.sort_values("actual")
    ft, dl = done["actual"].values, done["delay_min"].values
    cs = np.concatenate([[0], np.cumsum(dl)])
    hi = np.searchsorted(ft, f["cutoff"].values, side="right")
    lo = np.searchsorted(ft, (f["cutoff"] - pd.Timedelta(hours=2)).values, side="left")
    n = hi - lo
    f["recent_n"] = n
    f["recent_mean_delay"] = np.where(n > 0, (cs[hi] - cs[lo]) / np.maximum(n, 1), np.nan)

    # 5) Weather at TLV observed before the cutoff
    m = load_metar()
    if not m.empty:
        f = _asof(f, m.rename(columns={"obs_time": "_t"}), "cutoff", "_t",
                  cols=["wspd", "wgst", "visib_num", "cloud_base_ft", "has_wx"], prefix="tlv_")

    # 6) Forecast for TLV at the scheduled hour, latest issue before the cutoff
    fc = load_forecast()
    if not fc.empty:
        fc = fc.sort_values("issued")
        f["valid"] = f["sched"].dt.floor("h")
        f = _asof(f.sort_values("cutoff"), fc.rename(columns={"issued": "_i"}), "cutoff", "_i", by="valid",
                  cols=["wind_speed_10m", "wind_gusts_10m", "precipitation", "visibility", "cloud_cover"],
                  prefix="fc_")

    # 7) Weather at the other airport (origin for arrivals, destination for departures)
    mn = load_metar(network=True)
    if not mn.empty:
        f["station"] = f["airport"].astype(str).map(load_airports()).fillna("NONE")
        f = _asof(f, mn.rename(columns={"obs_time": "_t"}), "cutoff", "_t", by="station",
                  cols=["wspd", "visib_num", "cloud_base_ft", "has_wx"], prefix="far_")

    for c in CAT_COLS:
        f[c] = f[c].astype("category")
    f["horizon_h"] = horizon_h
    return f.reset_index(drop=True)


def feature_columns(df: pd.DataFrame) -> list:
    base = ["board_delay", "board_says_delayed", "hour", "dow", "holiday", "holiday_eve",
            "load_2h", "recent_n", "recent_mean_delay", "n_codes"] + CAT_COLS
    extra = [c for c in df.columns if c.startswith(("tlv_", "fc_", "far_"))]
    return [c for c in base + extra if c in df.columns]
