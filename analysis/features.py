"""Leakage-safe features: everything is computed "as of" a cutoff = scheduled time - horizon.

A feature may only use information that was public at the cutoff. This is the rule that
makes the results honest: the board's own estimate, the weather observed, the forecast
issued, and delays of flights that had already finished — all strictly before the cutoff.
"""
import numpy as np
import pandas as pd

from data import load_airports, load_forecast, load_holidays, load_metar

CAT_COLS = ["direction", "airline", "airport", "country", "terminal", "ib_status"]
IB_NUM = ["ib_slack_min", "ib_age_min", "ib_dist_km"]
ROT_NUM = ["rot_known", "rot_share", "rot_in_delay", "rot_in_landed", "rot_slack_min"]


def _asof(left, right, left_on, right_on, by=None, cols=None, prefix=""):
    l = left.sort_values(left_on).copy()
    r = right.sort_values(right_on)[[right_on] + ([by] if by else []) + cols].copy()
    # identical time resolution on both sides (newer pandas refuses us vs s)
    l[left_on] = l[left_on].astype("datetime64[ns, UTC]")
    r[right_on] = r[right_on].astype("datetime64[ns, UTC]")
    if by:  # pandas needs identical key dtypes on both sides
        l[by] = l[by].astype(str).astype(object)
        r[by] = r[by].astype(str).astype(object)
    r = r.rename(columns={c: prefix + c for c in cols})
    out = pd.merge_asof(l, r, left_on=left_on, right_on=right_on,
                        by=by, direction="backward", allow_exact_matches=True)
    return out.drop(columns=[right_on]) if right_on != left_on else out


def _rolling_mean(done, f, keys, window):
    """Mean delay of `done` flights in the same group whose result became public in (cutoff-window, cutoff]."""
    mean = np.full(len(f), np.nan)
    cnt = np.zeros(len(f), dtype=int)
    gd = {k: g for k, g in done.groupby([done[c].astype(str) for c in keys], sort=False)}
    fk = list(zip(*[f[c].astype(str) for c in keys]))
    pos = {}
    for i, k in enumerate(fk):
        pos.setdefault(k if len(keys) > 1 else k[0], []).append(i)
    cut = f["cutoff"].values
    for k, idx in pos.items():
        g = gd.get(k)
        if g is None:
            continue
        t, d = g["avail"].values, g["delay_min"].values
        cs = np.concatenate([[0.0], np.cumsum(d)])
        idx = np.array(idx)
        hi = np.searchsorted(t, cut[idx], side="right")
        lo = np.searchsorted(t, cut[idx] - np.timedelta64(window), side="right")
        n = hi - lo
        cnt[idx] = n
        mean[idx] = np.where(n > 0, (cs[hi] - cs[lo]) / np.maximum(n, 1), np.nan)
    return mean, cnt


def _add_inbound(f, flights):
    """ib_* columns from analysis/adsb.py, using only states seen up to each row's cutoff."""
    try:
        from adsb import inbound_status, link_tails, load_aircraft, load_states, spoof_filter, detect_events
        st = spoof_filter(load_states())
        if st.empty:
            raise ValueError("no ADS-B states")
        links = link_tails(st, flights, events=detect_events(st))
        g = flights.assign(fid=flights["flight_ids"].str[0]).merge(f[["fid", "cutoff"]], on="fid", how="left")
        g["cutoff"] = g["cutoff"].fillna(g["sched"])
        ib = inbound_status(g, links, st, g["cutoff"], aircraft=load_aircraft())
        ib = ib[["fid", "ib_status"] + IB_NUM]
        f = f.merge(ib, on="fid", how="left")
    except Exception as e:  # ADS-B is optional: the rest of the features must still work
        print(f"inbound features skipped: {e!r}")
        for c in ["ib_status"] + IB_NUM:
            f[c] = np.nan
    f["ib_status"] = f["ib_status"].astype("object").where(f["ib_status"].notna(), "no_data").astype(str)
    return f


def _results_as_published(flights, tl):
    """One row per physical flight: delay as first shown with a final status, and when (avail)."""
    fin = tl[tl["status"].isin(["DEPARTED", "LANDED"])].sort_values("poll_ts")
    fin = fin.drop_duplicates("flight_id")
    first_id = flights.explode("flight_ids")[["flight_ids", "airline", "airport", "direction"]]
    first_id = first_id.rename(columns={"flight_ids": "flight_id"})
    d = fin.merge(first_id, on="flight_id", how="inner")
    d["delay_min"] = (d["est"] - d["sched"]).dt.total_seconds() / 60
    # a physical flight counts once: the earliest code to show the result
    d = d.sort_values("poll_ts").drop_duplicates(["airline", "airport", "direction", "sched"])
    return d.rename(columns={"poll_ts": "avail"}).sort_values("avail").reset_index(drop=True)


def build(flights: pd.DataFrame, tl: pd.DataFrame, horizon_h: float) -> pd.DataFrame:
    f = flights[flights["is_final"] & ~flights["canceled"]].copy()
    f["cutoff"] = f["sched"] - pd.Timedelta(hours=horizon_h)
    f = f[f["first_seen"] <= f["cutoff"]]  # the board must have known the flight at the cutoff
    if f.empty:
        return f
    f["fid"] = f["flight_ids"].str[0]

    # 1) The board's own estimate at the cutoff (the airline/IAA forecast = the baseline to beat)
    t = tl.rename(columns={"flight_id": "fid", "est": "board_est", "status": "board_status"})
    f = _asof(f, t, "cutoff", "poll_ts", by="fid", cols=["board_est", "board_status", "terminal_asof"])
    f["terminal"] = f["terminal_asof"].fillna(f["terminal"].astype(str))

    # codes (codeshares) already on the board at the cutoff
    code_seen = tl.groupby("flight_id")["poll_ts"].min()
    cut_ = f["cutoff"].values
    f["n_codes"] = [sum(code_seen.get(i, pd.NaT) <= c for i in ids)
                    for ids, c in zip(f["flight_ids"], pd.to_datetime(cut_, utc=True))]
    f["board_delay"] = (f["board_est"] - f["sched"]).dt.total_seconds() / 60
    f["board_says_delayed"] = f["board_status"].eq("DELAYED").astype(int)

    # 1b) Inbound aircraft (ADS-B): where was this flight's aircraft at the cutoff?
    f = _add_inbound(f, flights)

    # 1c) Usual inbound flight (rotations learned from past OpenSky days) and its board estimate
    try:
        from rotations import add_rotation_features
        f = add_rotation_features(f.reset_index(drop=True), flights, tl)
    except Exception as e:  # optional source
        print(f"rotation features skipped: {e!r}")

    # 2) Calendar (Israel local time)
    loc = f["sched"].dt.tz_convert("Asia/Jerusalem")
    f["hour"] = loc.dt.hour
    f["dow"] = loc.dt.day_of_week
    hol = load_holidays()
    d = loc.dt.strftime("%Y-%m-%d")
    nxt = (loc + pd.Timedelta(days=1)).dt.strftime("%Y-%m-%d")
    f["holiday"] = d.isin(hol).astype(int)
    f["holiday_eve"] = nxt.isin(hol).astype(int)

    # 3) Airport load: flights scheduled within +-60 min that were already on the board at the cutoff
    fl = flights.sort_values("sched")
    s, fs = fl["sched"].values, fl["first_seen"].values
    w = np.timedelta64(60, "m")
    lo = np.searchsorted(s, f["sched"].values - w)
    hi = np.searchsorted(s, f["sched"].values + w)
    f["load_2h"] = [int((fs[a:b] <= c).sum()) for a, b, c in zip(lo, hi, f["cutoff"].values)]

    # 4) Recent operations: mean delay of flights that actually departed/landed in the 2h before
    #    the cutoff (by their actual time — the board shows it within minutes of it happening)
    #    A result counts only from the poll where the board first showed DEPARTED/LANDED
    #    (avail), with the estimate shown at that moment — never a later revision.
    done = _results_as_published(flights, tl)
    ft, dl = done["avail"].values, done["delay_min"].values
    cs = np.concatenate([[0], np.cumsum(dl)])
    hi = np.searchsorted(ft, f["cutoff"].values, side="right")
    lo = np.searchsorted(ft, (f["cutoff"] - pd.Timedelta(hours=2)).values, side="right")
    n = hi - lo
    f["recent_n"] = n
    f["recent_mean_delay"] = np.where(n > 0, (cs[hi] - cs[lo]) / np.maximum(n, 1), np.nan)

    # 4b) Rolling history (only flights that actually finished before the cutoff):
    #     airline+direction and route+direction mean delay over the last 7 days
    for name, keys in (("hist_airline", ["airline", "direction"]), ("hist_route", ["airport", "direction"])):
        m_, n_ = _rolling_mean(done, f, keys, pd.Timedelta(days=7))
        f[f"{name}_mean"], f[f"{name}_n"] = m_, n_

    # 5) Weather at TLV observed before the cutoff
    m = load_metar()
    if not m.empty:
        f = _asof(f, m.rename(columns={"avail": "_t"}), "cutoff", "_t",
                  cols=["wspd", "wgst", "visib_num", "cloud_base_ft", "has_wx"], prefix="tlv_")

    # 6) Forecast for TLV at the scheduled hour, latest issue before the cutoff
    fc = load_forecast()
    if not fc.empty:
        f["valid"] = f["sched"].dt.floor("h")
        f = _asof(f.sort_values("cutoff"), fc.rename(columns={"avail": "_i"}), "cutoff", "_i", by="valid",
                  cols=["wind_speed_10m", "wind_gusts_10m", "precipitation", "visibility", "cloud_cover"],
                  prefix="fc_")

    # 7) Weather at the other airport (origin for arrivals, destination for departures)
    mn = load_metar(network=True)
    if not mn.empty:
        f["station"] = f["airport"].astype(str).map(load_airports()).fillna("NONE")
        f = _asof(f, mn.rename(columns={"avail": "_t"}), "cutoff", "_t", by="station",
                  cols=["wspd", "visib_num", "cloud_base_ft", "has_wx"], prefix="far_")

    for c in CAT_COLS:
        f[c] = f[c].astype("category")
    for c in [c for c in f.columns if c.startswith(("tlv_", "fc_", "far_"))]:
        f[c] = pd.to_numeric(f[c].astype("object").replace({True: 1, False: 0}), errors="coerce").astype(float)
    f["horizon_h"] = horizon_h
    return f.reset_index(drop=True)


def feature_columns(df: pd.DataFrame) -> list:
    base = ["board_delay", "board_says_delayed", "hour", "dow", "holiday", "holiday_eve",
            "load_2h", "recent_n", "recent_mean_delay", "n_codes",
            "hist_airline_mean", "hist_airline_n", "hist_route_mean", "hist_route_n"] + IB_NUM + ROT_NUM + CAT_COLS
    extra = [c for c in df.columns if c.startswith(("tlv_", "fc_", "far_"))]
    return [c for c in base + extra if c in df.columns]
