import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "analysis"))

import adsb  # noqa: E402

T0 = pd.Timestamp("2026-12-10 07:30", tz="UTC")
GATE = (32.0050, 34.8850)
RWY_IN = (32.0114, 34.8750)
RWY_OUT = (32.0000, 34.8600)


def _m(minutes):
    return T0 + pd.Timedelta(minutes=minutes)


def _interp(a, b, f):
    return a + (b - a) * f


def turnaround_track(step_s=10):
    """aaa001: approach from the west as ELY338, land 07:47, taxi to gate by 07:55, park,
    becomes ELY337 at 09:00, off-block 09:30, taxi, take off 09:46, climb out west until 10:05."""
    rows = []
    t = T0
    end = _m(155)  # 10:05
    while t <= end:
        mins = (t - T0).total_seconds() / 60
        cs = "ELY338" if mins < 90 else "ELY337"
        if mins < 17:  # approach 07:30-07:47
            f = mins / 17
            lat, lon = _interp(32.0114, RWY_IN[0], f), _interp(34.0, RWY_IN[1], f)
            alt, gnd, v, vr, trk = _interp(3000, 0, f), False, 80.0, -3.0, 90.0
        elif mins < 25:  # roll-out + taxi-in 07:47-07:55
            f = (mins - 17) / 8
            lat, lon = _interp(RWY_IN[0], GATE[0], f), _interp(RWY_IN[1], GATE[1], f)
            alt, gnd, v, vr, trk = np.nan, True, 8.0, np.nan, 120.0
        elif mins < 120:  # parked 07:55-09:30
            lat, lon = GATE
            alt, gnd, v, vr, trk = np.nan, True, 0.0, np.nan, 0.0
        elif mins < 136:  # taxi-out 09:30-09:46
            f = (mins - 120) / 16
            lat, lon = _interp(GATE[0], RWY_OUT[0], f), _interp(GATE[1], RWY_OUT[1], f)
            alt, gnd, v, vr, trk = np.nan, True, 8.0, np.nan, 250.0
        else:  # climb-out 09:46-10:05
            f = (mins - 136) / 19
            lat, lon = _interp(RWY_OUT[0], 32.05, f), _interp(RWY_OUT[1], 34.0, f)
            alt, gnd, v, vr, trk = _interp(0, 4000, f) + 50, False, 120.0, 5.0, 275.0
        rows.append(("aaa001", cs, t, lat, lon, alt, gnd, v, trk, vr))
        t += pd.Timedelta(seconds=step_s)
    return rows


def spoofed_track(step_s=10):
    """bbb002: cruising south at 100 m/s; one position spoofed to Beirut, one 'parked' in the desert."""
    rows = []
    t, i = T0, 0
    end = _m(30)
    while t <= end:
        mins = (t - T0).total_seconds() / 60
        lat = 32.9 - mins * 60 * 100 / 111000
        rows.append(("bbb002", "ISR761", t, lat, 34.3, 9000.0, False, 100.0, 180.0, 0.0))
        t += pd.Timedelta(seconds=step_s)
        i += 1
    mid = len(rows) // 2
    r = list(rows[mid])
    r[3], r[4] = 33.82, 35.49  # Beirut
    rows[mid] = tuple(r)
    # a ground position far from any airfield (Negev desert), between two real points
    rows.append(("bbb002", "ISR761", _m(10) + pd.Timedelta(seconds=3), 30.9, 35.1, np.nan, True, 0.0, 0.0, np.nan))
    return rows


def to_raw(rows, step_min=None):
    """-> collector CSV format; step_min resamples to polls every step_min minutes."""
    df = pd.DataFrame(rows, columns=["icao24", "callsign", "ts", "lat", "lon", "baro_altitude", "on_ground",
                                     "velocity", "true_track", "vertical_rate"])
    if step_min:
        off = ((df["ts"] - T0).dt.total_seconds() % (step_min * 60)).abs()
        df = df[off < 1]
    out = pd.DataFrame({
        "poll_ts_utc": (df["ts"] + pd.Timedelta(seconds=2)).dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "icao24": df["icao24"], "callsign": df["callsign"], "origin_country": "Israel",
        "time_position": ((df["ts"] - pd.Timestamp(0, tz="UTC")) // pd.Timedelta(seconds=1)), "lon": df["lon"], "lat": df["lat"],
        "baro_altitude": df["baro_altitude"], "on_ground": df["on_ground"].map({True: "True", False: "False"}),
        "velocity": df["velocity"], "true_track": df["true_track"], "vertical_rate": df["vertical_rate"],
        "geo_altitude": df["baro_altitude"], "squawk": "1234"})
    return out.reset_index(drop=True)


def board():
    s = lambda h, m: pd.Timestamp(f"2026-12-10 {h:02d}:{m:02d}", tz="UTC")  # noqa: E731
    return pd.DataFrame([
        {"direction": "A", "sched": s(8, 0), "airport": "AMS", "codes": ["LY0338"],
         "flight_ids": ["LY|0338|x|A"], "airline": "LY"},
        {"direction": "D", "sched": s(10, 0), "airport": "AMS", "codes": ["KL2473", "LY337"],
         "flight_ids": ["KL|2473|x|D", "LY|337|x|D"], "airline": "KL"},
        {"direction": "D", "sched": s(9, 0), "airport": "PRG", "codes": ["6H761"],
         "flight_ids": ["6H|761|x|D"], "airline": "6H"},
        {"direction": "D", "sched": s(12, 0), "airport": "LHR", "codes": ["BA405"],
         "flight_ids": ["BA|405|x|D"], "airline": "BA"},
    ])


@pytest.fixture(params=[None, 15], ids=["10s", "15min"])
def states(request):
    raw = to_raw(turnaround_track() + spoofed_track(), step_min=request.param)
    return request.param, adsb.normalize_states(raw)


# ----------------------------------------------------------------------------- unit tests
def test_callsign_to_flight():
    assert adsb.callsign_to_flight("ELY337") == ("LY", "337")
    assert adsb.callsign_to_flight("ELY082") == ("LY", "82")
    assert adsb.callsign_to_flight("ELY5B") == ("LY", "5B")
    assert adsb.callsign_to_flight("ISR761 ") == ("6H", "761")
    assert adsb.callsign_to_flight("AIZ801") == ("IZ", "801")
    assert adsb.callsign_to_flight("BBG123") == ("BZ", "123")
    assert adsb.callsign_to_flight("WZZ40VU") == ("W6", "40VU")  # alphanumeric ATC callsign kept raw
    assert adsb.callsign_to_flight("4XHYI") == (None, None)
    assert adsb.callsign_to_flight("XYZ123") == (None, "123")
    assert adsb.callsign_to_flight(None) == (None, None)
    assert adsb.norm_fltn("082") == adsb.norm_fltn("82") == "82"


def test_normalize_types(states):
    _, s = states
    assert str(s["ts"].dt.tz) == "UTC"
    assert s["on_ground"].dtype == bool
    assert s["ts"].is_monotonic_increasing or s.groupby("icao24")["ts"].apply(lambda x: x.is_monotonic_increasing).all()


def test_trino_columns_accepted():
    raw = to_raw(turnaround_track(60))
    trino = raw.rename(columns={"poll_ts_utc": "time", "time_position": "lastposupdate", "on_ground": "onground",
                                "true_track": "heading", "vertical_rate": "vertrate",
                                "baro_altitude": "baroaltitude", "geo_altitude": "geoaltitude"})
    trino["time"] = trino["lastposupdate"]
    trino["onground"] = trino["onground"].eq("True")
    s = adsb.normalize_states(trino)
    assert len(s) == len(raw)
    ev = adsb.detect_events(adsb.spoof_filter(s))
    assert set(ev["event"]) == {"landing", "on_block", "off_block", "takeoff"}


def test_spoof_filter(states):
    step, s = states
    flagged = adsb.spoof_filter(s, return_flags=True)
    b = flagged[flagged["icao24"] == "bbb002"]
    assert (b.loc[b["lat"] > 33.5, "spoof"] != "").all()           # Beirut jump
    assert (b.loc[b["lat"] < 31.0, "spoof"] == "ground_off_airport").all()  # desert ground fix
    kept = adsb.spoof_filter(s)
    kb = kept[kept["icao24"] == "bbb002"]
    assert not (kb["lat"] > 33.5).any() and not (kb["lat"] < 31.0).any()
    if step is None:
        assert (b["spoof"] != "").sum() == 2  # nothing else dropped
    # the turnaround aircraft is untouched
    assert (kept["icao24"] == "aaa001").sum() == (s["icao24"] == "aaa001").sum()


def _check_event(ev, name, true_t, max_prec):
    e = ev[ev["event"] == name]
    assert len(e) == 1, (name, ev)
    e = e.iloc[0]
    assert e["time_lo"] <= true_t <= e["time_hi"], (name, e["time_lo"], true_t, e["time_hi"])
    assert e["time_lo"] <= e["time"] <= e["time_hi"]
    assert e["precision_min"] <= max_prec
    assert e["airport"] == "LLBG"


def test_detect_events(states):
    step, s = states
    ev = adsb.detect_events(adsb.spoof_filter(s))
    a = ev[ev["icao24"] == "aaa001"]
    prec = 0.5 if step is None else 15.01
    _check_event(a, "landing", _m(17), prec)
    _check_event(a, "on_block", _m(25), prec)
    _check_event(a, "off_block", _m(120), prec)
    _check_event(a, "takeoff", _m(136), prec)
    assert list(a.sort_values("time")["event"]) == ["landing", "on_block", "off_block", "takeoff"]
    assert not (ev["icao24"] == "bbb002").any()  # cruising overflight: no events


def test_legs(states):
    _, s = states
    lg = adsb.legs(adsb.spoof_filter(s))
    a = lg[lg["icao24"] == "aaa001"].reset_index(drop=True)
    assert len(a) == 2
    inbound, outbound = a.iloc[0], a.iloc[1]
    assert inbound["arr_airport"] == "LLBG" and pd.isna(inbound["dep_airport"]) and pd.notna(inbound["on_block"])
    assert inbound["callsign"] == "ELY338"
    assert outbound["dep_airport"] == "LLBG" and pd.isna(outbound["arr_airport"])
    assert outbound["off_block"] < outbound["takeoff"]


def test_link_tails(states):
    _, s = states
    s = adsb.spoof_filter(s)
    lk = adsb.link_tails(s, board())
    arr = lk[lk["fid"] == "LY|0338|x|A"]
    dep = lk[lk["fid"] == "KL|2473|x|D"]
    assert list(arr["icao24"]) == ["aaa001"]
    assert list(dep["icao24"]) == ["aaa001"]
    assert dep["matched_code"].iloc[0] == "LY337" and dep["operator_iata"].iloc[0] == "LY"  # codeshare -> operator
    assert arr["confidence"].iloc[0] == pytest.approx(1.0)
    assert dep["confidence"].iloc[0] == pytest.approx(1.0)
    # ISR761 seen 07:30-08:00 is within -3h of the 09:00 6H761 departure but never at TLV: low confidence
    isr = lk[lk["fid"] == "6H|761|x|D"]
    assert list(isr["icao24"]) == ["bbb002"] and isr["confidence"].iloc[0] < 0.7
    assert not (lk["fid"] == "BA|405|x|D").any()


@pytest.mark.parametrize("cut_min,expected", [(-30, "not_seen"), (10, "airborne"), (20, "landed_tlv"),
                                             (60, "at_gate_tlv")])
def test_inbound_status(states, cut_min, expected):
    step, s = states
    if step == 15 and cut_min == 20:
        expected = "airborne"  # last 15-min poll before 07:50 is 07:45, still on approach
    s = adsb.spoof_filter(s)
    fl = board()
    lk = adsb.link_tails(s, fl)
    cut = _m(cut_min)
    ib = adsb.inbound_status(fl, lk, s, cut).set_index("fid")
    r = ib.loc["KL|2473|x|D"]
    assert r["ib_status"] == expected
    if expected != "not_seen":
        assert r["ib_icao24"] == "aaa001" and r["ib_tail_source"] == "inbound"
        assert r["ib_last_seen"] <= cut
        assert pd.notna(r["ib_est_arrival"])
        # true on-block 07:55 / touchdown 07:47 -> slack ~ 10:00 - ~07:50 - 45 = ~85 min
        assert 60 < r["ib_slack_min"] < 105, r["ib_slack_min"]
    else:
        assert pd.isna(r["ib_icao24"])
    # no leakage: identical answer when every state after the cutoff is deleted
    ib2 = adsb.inbound_status(fl, lk, s[s["ts"] <= cut], cut).set_index("fid")
    pd.testing.assert_series_equal(ib.loc["KL|2473|x|D"], ib2.loc["KL|2473|x|D"])
    # arrivals are not scored; the BA departure has no aircraft
    assert "LY|0338|x|A" not in ib.index
    assert ib.loc["BA|405|x|D", "ib_status"] == "not_seen"


def test_inbound_status_per_row_cutoff_and_non_strict(states):
    step, s = states
    s = adsb.spoof_filter(s)
    fl = board()
    lk = adsb.link_tails(s, fl)
    cut = fl["sched"] - pd.Timedelta(hours=2)  # per-row Series, like features.build
    ib = adsb.inbound_status(fl, lk, s, cut).set_index("fid")
    # 08:00 cutoff; at 15-min sampling the 08:00 fix was polled at 08:00:02 -> not yet known
    assert ib.loc["KL|2473|x|D", "ib_status"] == ("at_gate_tlv" if step is None else "airborne")
    # strict=False may use the departure's own (future) link even before the aircraft was seen
    early = adsb.inbound_status(fl, lk, s, _m(-30), strict=False).set_index("fid")
    assert early.loc["KL|2473|x|D", "ib_tail_source"] == "future"
    assert early.loc["KL|2473|x|D", "ib_status"] == "not_seen"


def test_empty_inputs():
    empty = adsb.normalize_states(None)
    assert adsb.spoof_filter(empty).empty
    assert adsb.detect_events(empty).empty
    assert adsb.legs(empty).empty
    assert adsb.link_tails(empty, board()).empty
    ib = adsb.inbound_status(board(), adsb.link_tails(empty, board()), empty, _m(0))
    assert (ib["ib_status"] == "not_seen").all()


def test_min_turn_by_type():
    assert adsb.min_turn_by_type("B789") == 90
    assert adsb.min_turn_by_type("A320") == 45
    assert adsb.min_turn_by_type(None) == 45


def test_load_aircraft_missing_ok():
    a = adsb.load_aircraft()
    assert {"icao24", "typecode"} <= set(a.columns)


# ----------------------------------------------------------------------------- real data smoke test
def test_real_data_smoke():
    s = adsb.load_states()
    s = adsb.spoof_filter(s)
    ev = adsb.detect_events(s)
    lg = adsb.legs(s, ev)
    assert set(ev.columns) >= {"event", "time", "precision_min"}
    assert lg is not None
    try:
        from data import build_flights, load_changes
        fl = build_flights(load_changes())
    except FileNotFoundError:
        return
    lk = adsb.link_tails(s, fl, events=ev)
    fl = fl.assign(cutoff=fl["sched"] - pd.Timedelta(hours=2))
    ib = adsb.inbound_status(fl, lk, s, fl["cutoff"])
    assert len(ib) == (fl["direction"] == "D").sum()
    assert set(ib["ib_status"].dropna()) <= set(adsb.STATUSES)


def test_inferred_events_sparse():
    """Single fixes: a jet climbing out west of TLV -> inferred takeoff; a low local helicopter -> nothing."""
    raw = pd.DataFrame([
        # ELY337 example from the real sample: 12 km west of LLBG, 1128 m, climbing, track 259
        {"poll_ts_utc": "2026-12-10T04:25:15Z", "icao24": "738050", "callsign": "ELY337", "time_position": 1796876708,
         "lon": 34.7626, "lat": 31.9926, "baro_altitude": 1127.76, "on_ground": "False", "velocity": 111.18,
         "true_track": 258.79, "vertical_rate": 3.58, "geo_altitude": 1219.2, "squawk": "2273"},
        {"poll_ts_utc": "2026-12-10T07:08:41Z", "icao24": "739527", "callsign": "4XHYI", "time_position": 1796886456,
         "lon": 34.7401, "lat": 31.9594, "baro_altitude": 22.86, "on_ground": "False", "velocity": 47.91,
         "true_track": 356.92, "vertical_rate": 1.3, "geo_altitude": 137.16, "squawk": "0550"},
    ])
    ev = adsb.detect_events(adsb.normalize_states(raw))
    assert list(ev["icao24"]) == ["738050"]
    e = ev.iloc[0]
    assert e["event"] == "takeoff" and e["inferred"] and e["airport"] == "LLBG"
    assert e["time"] < pd.Timestamp(1796876708, unit="s", tz="UTC") and 0 < e["precision_min"] < 10
