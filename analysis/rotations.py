"""Aircraft rotations at TLV learned from OpenSky's daily flight lists.

OpenSky gives, for each day, every LLBG arrival and departure with the aircraft (icao24) and
callsign. When the same aircraft lands and then takes off again within a few hours, that is a
turnaround: inbound flight -> outbound flight (e.g. LY338 -> LY337).

Airlines repeat these pairings, so from past days we learn: "LY337 is usually flown by the aircraft
that arrived as LY338, with a turnaround of ~70 min". At prediction time, the board's current
estimate for LY338 then tells us early whether LY337 will be late.

Leakage rule: a day's list is only available after it was downloaded (the next UTC day), so a
rotation learned from day D may be used only for cutoffs after D+1 00:00 + AVAIL_LAG.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from adsb import callsign_to_flight, norm_fltn

DATA = Path(__file__).resolve().parent.parent / "data"
AVAIL_LAG = pd.Timedelta(hours=1)   # list for day D is fetched shortly after D+1 00:00 UTC
MAX_TURN_H = 12


def load_os_flights(data_dir: Path | None = None) -> pd.DataFrame:
    d = Path(data_dir or DATA) / "opensky_flights"
    files = sorted(d.glob("*.csv")) if d.exists() else []
    if not files:
        return pd.DataFrame(columns=["kind", "icao24", "callsign", "t", "day", "avail", "code"])
    parts = []
    for f in files:
        x = pd.read_csv(f, dtype={"icao24": str, "callsign": str})
        x["day"] = pd.Timestamp(f.stem, tz="UTC")
        parts.append(x)
    o = pd.concat(parts, ignore_index=True)
    o["callsign"] = o["callsign"].fillna("").str.strip().str.upper()
    # departure from LLBG: firstSeen ~ takeoff; arrival to LLBG: lastSeen ~ landing
    sec = np.where(o["kind"].eq("departure"), o["firstSeen"], o["lastSeen"])
    o["t"] = pd.to_datetime(pd.to_numeric(sec, errors="coerce"), unit="s", utc=True)
    o["avail"] = o["day"] + pd.Timedelta(days=1) + AVAIL_LAG
    al_num = o["callsign"].map(callsign_to_flight)
    o["code"] = [f"{a}{n}" if a and n else None for a, n in al_num]
    return o.dropna(subset=["t"]).reset_index(drop=True)


def turnarounds(o: pd.DataFrame) -> pd.DataFrame:
    """Every observed arrival->departure pair of the same aircraft at LLBG within MAX_TURN_H."""
    if o.empty:
        return pd.DataFrame(columns=["icao24", "in_code", "out_code", "turn_min", "avail"])
    o = o.sort_values(["icao24", "t"])
    nxt = o.groupby("icao24").shift(-1)
    pair = o.assign(out_kind=nxt["kind"], out_code=nxt["code"], out_t=nxt["t"], out_avail=nxt["avail"])
    pair = pair[pair["kind"].eq("arrival") & pair["out_kind"].eq("departure")]
    pair["turn_min"] = (pair["out_t"] - pair["t"]).dt.total_seconds() / 60
    pair = pair[(pair["turn_min"] > 10) & (pair["turn_min"] <= MAX_TURN_H * 60)]
    pair = pair.dropna(subset=["code", "out_code"])
    pair["avail"] = pair[["avail", "out_avail"]].max(axis=1)
    return pair.rename(columns={"code": "in_code"})[["icao24", "in_code", "out_code", "turn_min", "avail"]]


def rotation_table(turns: pd.DataFrame, cutoff) -> pd.DataFrame:
    """Most frequent inbound per outbound flight code, using only pairs available by `cutoff`."""
    t = turns[turns["avail"] <= cutoff]
    if t.empty:
        return pd.DataFrame(columns=["out_code", "in_code", "n_pairs", "share", "turn_med"])
    g = t.groupby(["out_code", "in_code"]).agg(n_pairs=("turn_min", "size"), turn_med=("turn_min", "median"),
                                               last=("avail", "max"))
    g = g.reset_index()
    g["share"] = g["n_pairs"] / g.groupby("out_code")["n_pairs"].transform("sum")
    # most frequent pairing; ties -> the most recently seen one
    g = g.sort_values(["out_code", "n_pairs", "last"], ascending=[True, False, False])
    return g.drop_duplicates("out_code").drop(columns="last")


def _norm_code(code: str) -> str:
    code = str(code).strip().upper()
    return code[:2] + norm_fltn(code[2:])


def add_rotation_features(f: pd.DataFrame, flights: pd.DataFrame, tl: pd.DataFrame,
                          data_dir: Path | None = None) -> pd.DataFrame:
    """For each departure row of f (with cutoff): the usual inbound flight's board estimate at the cutoff.

    New columns:
      rot_known        1 if a usual inbound flight is known for this departure at the cutoff
      rot_share        how consistent the pairing is (share of observed turnarounds)
      rot_in_delay     board estimate of the inbound arrival's delay at the cutoff (min)
      rot_in_landed    1 if the inbound had LANDED on the board by the cutoff
      rot_slack_min    sched - inbound estimated arrival - usual turnaround (negative = likely late)
    """
    cols = ["rot_known", "rot_share", "rot_in_delay", "rot_in_landed", "rot_slack_min"]
    out = pd.DataFrame(np.nan, index=f.index, columns=cols)
    out["rot_known"] = 0
    turns = turnarounds(load_os_flights(data_dir))
    if turns.empty or f.empty:
        return f.join(out)

    # board arrivals by normalised code -> (sched, first flight_id)
    arr = flights[flights["direction"].astype(str).eq("A")][["codes", "sched", "flight_ids"]].explode("codes")
    arr["code"] = arr["codes"].map(_norm_code)
    arr["fid_in"] = arr["flight_ids"].str[0]
    arr = arr.sort_values("sched")
    by_code = {c: g for c, g in arr.groupby("code")}
    tl_by = {k: g.sort_values("poll_ts") for k, g in tl.groupby("flight_id")}

    # rotation tables only change when another day's list becomes available -> cache by that
    avail_sorted = turns["avail"].sort_values().to_numpy()
    cache = {}
    day = f["cutoff"].dt.floor("D")
    for d_ in day.unique():
        idx = f.index[(day == d_).to_numpy()]
        for i in idx:
            row = f.loc[i]
            if str(row["direction"]) != "D":
                continue
            key = int((avail_sorted <= row["cutoff"]).sum())   # changes only when a new day arrives
            if key not in cache:
                cache[key] = rotation_table(turns, row["cutoff"]).set_index("out_code")
            rt = cache[key]
            hit = None
            for c in row["codes"]:
                c = _norm_code(c)
                if c in rt.index:
                    hit = rt.loc[c]
                    break
            if hit is None:
                continue
            cand = by_code.get(hit["in_code"])
            if cand is None:
                continue
            lo = row["sched"] - pd.Timedelta(hours=MAX_TURN_H)
            cand = cand[(cand["sched"] >= lo) & (cand["sched"] <= row["sched"])]
            if cand.empty:
                continue
            fin = cand.iloc[-1]["fid_in"]
            g = tl_by.get(fin)
            if g is None:
                continue
            g = g[g["poll_ts"] <= row["cutoff"]]
            if g.empty:          # inbound not yet on the board at the cutoff
                continue
            last = g.iloc[-1]
            in_delay = (last["est"] - last["sched"]).total_seconds() / 60
            out.loc[i, "rot_known"] = 1
            out.loc[i, "rot_share"] = hit["share"]
            out.loc[i, "rot_in_delay"] = in_delay
            out.loc[i, "rot_in_landed"] = int(last["status"] == "LANDED")
            out.loc[i, "rot_slack_min"] = (row["sched"] - last["est"]).total_seconds() / 60 - hit["turn_med"]
    return f.join(out)
