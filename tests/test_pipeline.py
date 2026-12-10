"""End-to-end tests of the analysis pipeline on synthetic data with known delays, plus a smoke run on
the real repo data.

    cd tlv-flight-delays && python -m pytest -q tests

The analysis modules read files from `data.DATA` at call time, so each test points them at a data
directory with monkeypatch (no edits to analysis/*.py needed).
"""
import shutil
import sys
import zlib
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "analysis"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import data  # noqa: E402
import evaluate  # noqa: E402
import features  # noqa: E402
import quality  # noqa: E402
import synthetic  # noqa: E402

REAL_DATA = data.DATA
IL = ZoneInfo("Asia/Jerusalem")
UTC = timezone.utc
HORIZONS = [24, 6, 2, 1]
FIELDS = synthetic.FIELDS


# ------------------------------------------------------------------ fixtures / helpers
@pytest.fixture(scope="session")
def syn_dir(tmp_path_factory):
    d = tmp_path_factory.mktemp("synthetic")
    synthetic.generate(d, days=7, per_day=150, seed=0)
    return d


def _pipeline(d):
    """(changes, flights, timeline) for data dir d — DATA must already point at d."""
    ch = data.load_changes()
    return ch, data.build_flights(ch), data.timeline(ch)


@pytest.fixture(scope="session")
def syn(syn_dir):
    mp = pytest.MonkeyPatch()
    mp.setattr(data, "DATA", syn_dir)
    try:
        ch, fl, tl = _pipeline(syn_dir)
        mats = {h: features.build(fl, tl, h) for h in HORIZONS}
    finally:
        mp.undo()
    truth = pd.read_csv(syn_dir / "truth.csv")
    return {"dir": syn_dir, "truth": truth, "ch": ch, "flights": fl, "tl": tl, "mats": mats}


@pytest.fixture
def use_syn(monkeypatch, syn):
    monkeypatch.setattr(data, "DATA", syn["dir"])
    return syn


def _same(a, b):
    if pd.isna(a) and pd.isna(b):
        return True
    if isinstance(a, (float, np.floating, int, np.integer)) and isinstance(b, (float, np.floating, int, np.integer)):
        return bool(np.isclose(float(a), float(b), rtol=0, atol=1e-9))
    return str(a) == str(b)


def _row(mat, fid):
    # match on membership: codeshares share first_seen, so which code is flight_ids[0] can vary
    r = mat[mat["flight_ids"].map(lambda ids: fid in ids)]
    assert len(r) == 1, f"{fid}: {len(r)} rows in feature matrix"
    return r.iloc[0]


# ------------------------------------------------------------------ (a) labels & codeshares
def test_build_flights_recovers_truth(syn):
    fl, truth = syn["flights"], syn["truth"]
    t = truth.assign(key=truth["flight_ids"].str.split(";").map(frozenset)).set_index("key")
    f = fl.assign(key=fl["flight_ids"].map(frozenset)).set_index("key")

    # every physical flight recovered, codeshares merged into exactly the right groups
    assert len(fl) == len(truth)
    assert set(f.index) == set(t.index)
    j = f.join(t, rsuffix="_true")
    assert (j["n_codes"] == j["n_codes_true"]).all()
    assert (j["n_codes"] > 1).sum() > 100  # the generator did produce codeshares

    # final non-canceled: exact delay; canceled flagged without a label; non-final: no label
    ok = j["final"] & ~j["canceled_true"]
    assert ok.sum() > 900
    assert j.loc[ok, "is_final"].all()
    np.testing.assert_array_equal(j.loc[ok, "delay_min"].to_numpy(float), j.loc[ok, "delay_min_true"].to_numpy(float))

    can = j["canceled_true"] & j["final"]
    assert can.sum() > 5
    assert j.loc[can, "canceled"].all() and j.loc[can, "is_final"].all()
    assert j.loc[can, "delay_min"].isna().all()
    assert not j.loc[~j["canceled_true"], "canceled"].any()

    nf = ~j["final"]
    assert nf.sum() > 10  # disappeared + not finished at the end of the data
    assert (~j.loc[nf, "is_final"]).all()
    assert j.loc[nf, "delay_min"].isna().all()
    assert (~j.loc[j["disappeared"], "is_final"]).all()

    # direction / airport preserved; airline is one of the group's codes (the board does not mark the
    # operator, and codeshare rows share first_seen, so which code wins is arbitrary)
    assert (j["direction"] == j["direction_true"]).all()
    assert (j["airport"] == j["airport_true"]).all()
    assert all(a in {c[:2] for c in codes} for a, codes in zip(j["airline"], j["codes"]))


def test_final_seen_is_after_actual_and_first_seen_before_sched(syn):
    fl = syn["flights"]
    done = fl[fl["is_final"] & ~fl["canceled"]]
    actual = done["sched"] + pd.to_timedelta(done["delay_min"], unit="m")
    lag = (done["final_seen"] - actual).dt.total_seconds() / 60
    # final status is observed at the first poll after the actual time (polls every 15 min, one 75-min gap)
    assert (lag >= 0).all() and (lag <= 80).all()
    assert (fl["first_seen"] < fl["sched"]).all()


def test_distinct_flights_with_same_slot_are_not_merged(tmp_path, monkeypatch):
    """Real board, 2026-12-11 06:00 to KRK: LO5251/LY5419 (check-in 78-99 D) and LO2112/LY9291
    (26-29 A) are two aircraft with the same direction/sched/airport/est/status. They must stay apart."""
    S = datetime(2026, 1, 20, 4, 0, tzinfo=UTC)
    p0 = S - timedelta(hours=20)
    rows = []
    for c, n, cint, zone in [("LO", "5251", "78-99", "D"), ("LY", "5419", "78-99", "D"),
                             ("LO", "2112", "26-29", "A"), ("LY", "9291", "26-29", "A")]:
        rows.append(_board_row(p0, c, n, "D", S, S, "ON TIME", ap="KRK", cint=cint, zone=zone))
    _tiny_dir(tmp_path, rows)
    monkeypatch.setattr(data, "DATA", tmp_path)
    fl = data.build_flights(data.load_changes())
    groups = sorted(sorted(c) for c in fl["codes"])
    if groups != [["LO2112", "LY9291"], ["LO5251", "LY5419"]]:
        pytest.xfail("BUG analysis/data.py build_flights: codeshare merge key (CHAORD, sched, CHLOC1, est, "
                     "status) glues distinct flights; add CHCINT/CHCKZN (check-in counters) to the key. "
                     f"got {groups}")


# ------------------------------------------------------------------ (b) time zones
@pytest.mark.parametrize("local, expected_utc", [
    ("2026-01-15T10:00:00", "2026-01-15T08:00:00Z"),   # winter IST = UTC+2
    ("2026-07-15T10:00:00", "2026-07-15T07:00:00Z"),   # summer IDT = UTC+3
    ("2026-12-31T23:30:00", "2026-12-31T21:30:00Z"),   # local date != UTC date at midnight edges
    ("2026-01-01T01:00:00", "2025-12-31T23:00:00Z"),
])
def test_il_to_utc_known_values(local, expected_utc):
    got = data._il_to_utc(pd.Series([local])).iloc[0]
    assert got == pd.Timestamp(expected_utc)
    ref = datetime.fromisoformat(local).replace(tzinfo=IL).astimezone(UTC)
    assert got == pd.Timestamp(ref)


def test_il_to_utc_dst_gap_shifts_forward():
    # 2026-03-27 02:00 IST -> 03:00 IDT; 02:30 does not exist -> shifted to 03:00 IDT = 00:00Z
    got = data._il_to_utc(pd.Series(["2026-03-27T02:30:00"])).iloc[0]
    assert got == pd.Timestamp("2026-03-27T00:00:00Z")


def test_il_to_utc_dst_ambiguous_hour_keeps_flights():
    # 2026-10-25 02:00 IDT -> 01:00 IST: 01:30 happens twice. A flight there must not lose its time.
    got = data._il_to_utc(pd.Series(["2026-10-25T01:30:00"])).iloc[0]
    if pd.isna(got):
        pytest.xfail("analysis/data.py _il_to_utc uses ambiguous='NaT': flights scheduled 01:00-01:59 on the "
                     "October fall-back night get sched=NaT and silently drop out (wrong merges, no label). "
                     "Use ambiguous=True (assume IDT, the earlier instant) or resolve with poll_ts.")
    assert got in (pd.Timestamp("2026-10-24T22:30:00Z"), pd.Timestamp("2026-10-24T23:30:00Z"))


def test_synthetic_times_constant_offset_no_dst(syn):
    """January: no DST transition -> every sched is exactly local - 2h, poll_ts stays UTC untouched."""
    fl, truth = syn["flights"], syn["truth"]
    t = truth.assign(key=truth["flight_ids"].str.split(";").map(frozenset)).set_index("key")
    f = fl.assign(key=fl["flight_ids"].map(frozenset)).set_index("key").join(t, rsuffix="_true")
    assert (f["sched"] == pd.to_datetime(f["sched_utc"], utc=True)).all()
    naive_local = pd.to_datetime(f["sched_local"])
    off = (naive_local - f["sched"].dt.tz_localize(None)).dt.total_seconds() / 3600
    assert (off == 2).all()
    ch = syn["ch"]
    assert str(ch["poll_ts"].dt.tz) == "UTC"
    assert (ch["poll_ts"] == pd.to_datetime(ch["poll_ts_utc"].str.replace("Z", "+00:00"))).all()
    # calendar features are in Israel local time
    m = syn["mats"][2]
    assert (m["hour"] == m["sched"].dt.tz_convert(IL).dt.hour).all()


# ------------------------------------------------------------------ (c) leakage: hand-built cases
def _board_row(poll, code, num, direction, sched, est, status, ap="ATH", term="3", cint="10-20", zone="G"):
    r = {"CHOPER": code, "CHFLTN": num, "CHOPERD": code + " AIR", "CHSTOL": synthetic.il_str(sched),
         "CHPTOL": synthetic.il_str(est), "CHAORD": direction, "CHLOC1": ap, "CHLOC1D": ap, "CHLOC1T": ap,
         "CHLOCCT": "GREECE", "CHTERM": term, "CHCINT": cint if direction == "D" else "",
         "CHCKZN": zone if direction == "D" else "", "CHRMINE": status}
    return [synthetic.iso_z(poll)] + [r[k] for k in FIELDS]


def _tiny_dir(d, rows, metar=(), net=(), fc=()):
    rows = sorted(rows, key=lambda r: r[0])
    synthetic._write_csv(d / "changes" / "2026-01-20.csv", ["poll_ts_utc"] + FIELDS, rows)
    if metar:
        synthetic._write_csv(d / "weather" / "metar_2026-01.csv", synthetic.METAR_FIELDS, metar)
    if net:
        synthetic._write_csv(d / "weather" / "metar_network_2026-01.csv", synthetic.NET_FIELDS, net)
    if fc:
        synthetic._write_csv(d / "forecast" / "2026-01-20.csv", ["issued_utc", "valid_utc"] + synthetic.FC_VARS, fc)
    synthetic._write_csv(d / "static" / "airports.csv", ["iata", "icao", "name", "country", "lat", "lon", "type"],
                         [["ATH", "LGAV", "Athens", "GR", 0, 0, "large_airport"],
                          ["LCA", "LCLK", "Larnaca", "CY", 0, 0, "large_airport"]])
    synthetic._write_csv(d / "static" / "holidays.csv", ["date", "title", "hebrew", "category", "subcat"], [])


def _metar(t, wspd):
    return [synthetic.iso_z(t), 15, 10, 230, wspd, "", "6+", 1015, "SCT", 4000, "VFR", "", "SYNTH"]


def _fc(issued, valid, gust):
    return [issued.strftime("%Y-%m-%dT%H:00Z"), valid.strftime("%Y-%m-%dT%H:00Z"), 15, 0, 20, 24000, gust * .6, 230, gust, 2]


S = datetime(2026, 1, 20, 12, 0, tzinfo=UTC)     # target T scheduled 12:00Z (14:00 local)
H = 2
C = S - timedelta(hours=H)                         # cutoff 10:00Z
EARLY = datetime(2026, 1, 19, 20, 2, tzinfo=UTC)


@pytest.fixture(scope="module")
def tiny(tmp_path_factory):
    d = tmp_path_factory.mktemp("tiny")
    m = lambda x: timedelta(minutes=x)  # noqa: E731
    rows = [
        # T: estimate +10 before the cutoff, +60 after it; terminal changes after the cutoff
        _board_row(EARLY, "LY", "1", "D", S, S, "ON TIME"),
        _board_row(C - m(13), "LY", "1", "D", S, S + m(10), "ON TIME"),
        _board_row(C + m(2), "LY", "1", "D", S, S + m(60), "DELAYED", term="1"),
        _board_row(S + m(62), "LY", "1", "D", S, S + m(60), "DEPARTED", term="1"),
        # codeshare of T that only appears on the board after the cutoff
        _board_row(C + m(2), "AF", "9001", "D", S, S + m(60), "DELAYED", term="1"),
        _board_row(S + m(62), "AF", "9001", "D", S, S + m(60), "DEPARTED", term="1"),
        # T2: update exactly at the cutoff poll -> public at the cutoff (allowed)
        _board_row(EARLY, "LY", "3", "A", S, S, "NOT FINAL", ap="LCA"),
        _board_row(C, "LY", "3", "A", S, S + m(25), "DELAYED", ap="LCA"),
        _board_row(S + m(32), "LY", "3", "A", S, S + m(25), "LANDED", ap="LCA"),
        # X: departs 09:58 (before the cutoff) but DEPARTED is only on the board at the 10:05 poll
        _board_row(EARLY, "IZ", "5", "D", S - m(180), S - m(180), "ON TIME", ap="LCA"),
        _board_row(C + m(5), "IZ", "5", "D", S - m(180), C - m(2), "DEPARTED", ap="LCA"),
        # Y: departed 08:30 (seen 08:32, delay 30); after the cutoff the board revises it to 09:00
        _board_row(EARLY, "6H", "7", "D", S - m(240), S - m(240), "ON TIME"),
        _board_row(S - m(208), "6H", "7", "D", S - m(240), S - m(210), "DEPARTED"),
        _board_row(C + m(30), "6H", "7", "D", S - m(240), S - m(180), "DEPARTED"),
        # Z: scheduled 12:10, first appears on the board after the cutoff
        _board_row(C + m(30), "W6", "9", "D", S + m(10), S + m(10), "ON TIME", ap="LCA"),
        _board_row(S + m(17), "W6", "9", "D", S + m(10), S + m(10), "DEPARTED", ap="LCA"),
    ]
    metar = [_metar(C - m(10), 5), _metar(C + m(20), 40)]
    net = [["LGAV", synthetic.iso_z(C - m(10)), 10, 200, 6, "", "6+", "SCT", 3000, "VFR", ""],
           ["LGAV", synthetic.iso_z(C + m(20)), 10, 200, 45, "", "1", "OVC", 200, "IFR", "TSRA"]]
    vh = S.replace(minute=0)
    fc = [_fc(C - timedelta(hours=1), vh, 10), _fc(C, vh, 20), _fc(C + timedelta(hours=1), vh, 50)]
    _tiny_dir(d, rows, metar, net, fc)
    mp = pytest.MonkeyPatch()
    mp.setattr(data, "DATA", d)
    try:
        ch, fl, tl = _pipeline(d)
        mat = features.build(fl, tl, H)
    finally:
        mp.undo()
    return {"mat": mat, "flights": fl}


def test_tiny_target_present(tiny):
    fids = set(tiny["mat"]["fid"])
    assert any(f.startswith("LY|1|") for f in fids)
    assert any(f.startswith("LY|3|") for f in fids)


def _t(tiny, prefix="LY|1|"):
    m = tiny["mat"]
    return m[m["fid"].str.startswith(prefix)].iloc[0]


def test_leak_board_estimate_changed_after_cutoff(tiny):
    r = _t(tiny)
    assert r["board_delay"] == 10 and r["board_says_delayed"] == 0
    r2 = _t(tiny, "LY|3|")  # change in the poll exactly at the cutoff is public -> used
    assert r2["board_delay"] == 25 and r2["board_says_delayed"] == 1


def test_leak_metar_after_cutoff(tiny):
    r = _t(tiny)
    assert r["tlv_wspd"] == 5
    assert r["far_wspd"] == 6 and r["far_has_wx"] in (0, False)


def test_leak_forecast_issued_after_cutoff(tiny):
    r = _t(tiny)
    assert r["fc_wind_gusts_10m"] in (10, 20)  # never the 11:00 issue (50)


def test_leak_forecast_hour_label_vs_fetch_time(tiny):
    """collector/collect.py stores issued_utc = NOW floored to the hour, but fetches at NOW
    (e.g. 10:18 -> '10:00Z'). A forecast labelled 10:00 may not exist at a 10:00 cutoff."""
    r = _t(tiny)
    if r["fc_wind_gusts_10m"] != 10:
        pytest.xfail("features.py uses forecasts by issued_utc (hour floor) although they are fetched up to "
                     "~59 min later; treat availability as issued+1h or store the real fetch time")


def test_leak_first_seen_after_cutoff_excluded(tiny):
    assert not tiny["mat"]["fid"].str.startswith("W6|9|").any()


def test_leak_recent_ops_flight_final_after_cutoff(tiny):
    r = _t(tiny)
    if r["recent_n"] != 1:
        pytest.xfail("BUG features.py step 4 (and _rolling_mean hist_*): 'done' flights are filtered by "
                     "actual time <= cutoff, but the label is public only at final_seen. Filter on "
                     f"final_seen <= cutoff. recent_n={r['recent_n']} (X departed 09:58, shown 10:05)")
    assert r["recent_n"] == 1


def test_leak_recent_ops_estimate_revised_after_cutoff(tiny):
    r = _t(tiny)
    if r["recent_mean_delay"] != 30:
        pytest.xfail("BUG features.py step 4: recent delays use the LAST estimate (delay_min), which can be "
                     "revised after the cutoff; use the estimate at final_seen (first final row) instead. "
                     f"got {r['recent_mean_delay']}")


def test_leak_terminal_changed_after_cutoff(tiny):
    r = _t(tiny)
    if str(r["terminal"]) != "3":
        pytest.xfail("BUG data.py build_flights / features.py: 'terminal' comes from the last board row "
                     "(post-cutoff). Take terminal as-of cutoff from the timeline. "
                     f"got {r['terminal']}")


def test_leak_codeshare_added_after_cutoff(tiny):
    r = _t(tiny)
    if r["n_codes"] != 1:
        pytest.xfail("BUG features.py: n_codes counts codes that appeared after the cutoff; count only "
                     f"codes with first_seen <= cutoff. got {r['n_codes']}")


def test_leak_load_counts_flights_added_after_cutoff(tiny):
    r = _t(tiny)
    if r["load_2h"] != 2:  # T and T2 are within +-60 min; Z (12:10) only appeared at 10:30
        pytest.xfail("BUG features.py step 3: load_2h counts all flights in flights['sched'], including "
                     "ones first seen after the cutoff; restrict to flights with first_seen <= cutoff. "
                     f"got {r['load_2h']}")


# ------------------------------------------------------------------ (c) leakage: perturb everything after cutoff
def _h(*parts, mod=37):
    return zlib.crc32("|".join(map(str, parts)).encode()) % mod


def _perturb_after(src: Path, dst: Path, cutoff: pd.Timestamp, target_key: dict):
    """Copy src -> dst, changing every piece of data whose timestamp is > cutoff:
    estimates/terminals in later board rows, post-final estimate revisions, a new codeshare of the
    target, a new flight next to the target, all later METAR and all later-issued forecasts."""
    shutil.copytree(src, dst)
    cut_s = cutoff
    allch = []
    for p in sorted((dst / "changes").glob("*.csv")):
        df = pd.read_csv(p, dtype=str, keep_default_na=False)
        allch.append(df)
        p.unlink()
    ch = pd.concat(allch, ignore_index=True)
    pt = pd.to_datetime(ch["poll_ts_utc"], utc=True)
    late = pt > cut_s
    # (1) shift estimates later, consistently for codeshares (same dir/sched/airport/poll)
    shift = [1 + _h(a, s, l, p) for a, s, l, p in zip(ch["CHAORD"], ch["CHSTOL"], ch["CHLOC1"], ch["poll_ts_utc"])]
    est = pd.to_datetime(ch["CHPTOL"]) + pd.to_timedelta(shift, unit="m")
    ch.loc[late, "CHPTOL"] = est[late].dt.strftime("%Y-%m-%dT%H:%M:%S")
    ch.loc[late, "CHTERM"] = "9"
    # (2) revise flights that were already final before the cutoff (new row right after it)
    polls = sorted(pt[late].unique())
    if polls:
        p1 = pd.Timestamp(polls[0]).strftime("%Y-%m-%dT%H:%M:%SZ")
        last = ch[~late].groupby(["CHOPER", "CHFLTN", "CHSTOL", "CHAORD"]).tail(1)
        sch = data._il_to_utc(last["CHSTOL"])
        rev = last[last["CHRMINE"].isin(["DEPARTED", "LANDED"]) & (sch > cut_s - pd.Timedelta(hours=8))].copy()
        rev["poll_ts_utc"] = p1
        rev["CHPTOL"] = (pd.to_datetime(rev["CHPTOL"]) + pd.Timedelta(minutes=47)).dt.strftime("%Y-%m-%dT%H:%M:%S")
        ch = pd.concat([ch, rev], ignore_index=True)
    # (3) a codeshare of the target appearing after the cutoff (copies its later rows)
    tk = target_key
    trow = ch[(ch["CHOPER"] == tk["CHOPER"]) & (ch["CHFLTN"] == tk["CHFLTN"]) & (ch["CHSTOL"] == tk["CHSTOL"])
              & (ch["CHAORD"] == tk["CHAORD"]) & (pd.to_datetime(ch["poll_ts_utc"], utc=True) > cut_s)].copy()
    trow["CHOPER"], trow["CHFLTN"], trow["CHOPERD"] = "ZZ", "9999", "LATE CODESHARE"
    # (4) a new flight 5 min after the target, first seen after the cutoff
    if polls:
        nr = ch.iloc[[0]].copy()
        nr["poll_ts_utc"] = p1
        nsched = (pd.Timestamp(tk["CHSTOL"]) + pd.Timedelta(minutes=5)).strftime("%Y-%m-%dT%H:%M:%S")
        nr["CHOPER"], nr["CHFLTN"], nr["CHSTOL"], nr["CHPTOL"] = "YY", "1", nsched, nsched
        nr["CHAORD"], nr["CHLOC1"], nr["CHRMINE"] = tk["CHAORD"], "ZZZ", "ON TIME"
        ch = pd.concat([ch, trow, nr], ignore_index=True)
    ch["_p"] = pd.to_datetime(ch["poll_ts_utc"], utc=True)
    for day, g in ch.sort_values("_p", kind="stable").groupby(ch["_p"].dt.strftime("%Y-%m-%d")):
        g.drop(columns="_p").to_csv(dst / "changes" / f"{day}.csv", index=False)

    # (5) weather observed after the cutoff
    for p in (dst / "weather").glob("*.csv"):
        m = pd.read_csv(p, dtype=str, keep_default_na=False)
        late = pd.to_datetime(m["obs_time_utc"], utc=True) > cut_s
        m.loc[late, "wspd"] = "55"
        m.loc[late, "wgst"] = "70"
        m.loc[late, "visib"] = "0.25"
        m.loc[late, "cloud_base_ft"] = "100"
        m.loc[late, "wxString"] = "+TSRA"
        m.to_csv(p, index=False)
    # (6) forecasts issued after the cutoff
    for p in (dst / "forecast").glob("*.csv"):
        fc = pd.read_csv(p)
        late = pd.to_datetime(fc["issued_utc"], utc=True) > cut_s
        for c in synthetic.FC_VARS:
            fc.loc[late, c] = fc.loc[late, c] * 3 + 17
        fc.to_csv(p, index=False)


def _is_known_leak(col):
    # features documented as leaking in the xfail tests above (see report). 'airline' is not a time
    # leak but is unstable: build_flights picks the first code after an unstable sort on first_seen,
    # and codeshares tie, so unrelated (later) rows can flip which code becomes the airline.
    return col in {"recent_n", "recent_mean_delay", "terminal", "n_codes", "load_2h", "airline"} \
        or col.startswith("hist_")


def _perturbation_diffs(syn, tmp_path, monkeypatch, h, n_targets=4):
    base = syn["mats"][h]
    cols = features.feature_columns(base)
    # targets: mostly daytime flights (busy recent-ops windows), deterministic
    cand = base[base["sched"].dt.tz_convert(IL).dt.hour.between(9, 21)]
    targets = cand.sample(n_targets, random_state=h)
    diffs = []
    for i, (_, t) in enumerate(targets.iterrows()):
        key = dict(zip(["CHOPER", "CHFLTN", "CHSTOL", "CHAORD"], t["fid"].split("|")))
        d = tmp_path / f"p{h}_{i}"
        _perturb_after(syn["dir"], d, t["cutoff"], key)
        monkeypatch.setattr(data, "DATA", d)
        ch, fl, tl = _pipeline(d)
        pm = features.build(fl, tl, h)
        pr = _row(pm, t["fid"])
        for c in cols:
            if not _same(t[c], pr[c]):
                diffs.append((t["fid"], c, t[c], pr[c]))
    return diffs


@pytest.mark.parametrize("h", HORIZONS)
def test_perturbing_post_cutoff_data_leaves_features_unchanged(syn, tmp_path, monkeypatch, h):
    diffs = _perturbation_diffs(syn, tmp_path, monkeypatch, h)
    bad = [d for d in diffs if not _is_known_leak(d[1])]
    assert not bad, f"{h}h: features changed by post-cutoff data: {bad[:10]}"
    known = sorted({d[1] for d in diffs})
    if known:
        pytest.xfail(f"{h}h: known leaking features changed by post-cutoff data: {known}")


def test_perturbation_harness_detects_leaks(syn, tmp_path, monkeypatch):
    """Sanity check of the harness itself: a feature that peeks at the final estimate is caught."""
    h = 2
    orig = features.build

    def leaky(flights, tl, horizon_h):
        f = orig(flights, tl, horizon_h)
        f["tlv_peek"] = f["delay_min"]  # the label itself, deliberately
        return f

    monkeypatch.setattr(data, "DATA", syn["dir"])
    syn2 = dict(syn, mats={h: leaky(syn["flights"], syn["tl"], h)})
    monkeypatch.setattr(features, "build", leaky)
    diffs = _perturbation_diffs(syn2, tmp_path, monkeypatch, h, n_targets=2)
    assert any(c == "tlv_peek" for _, c, _, _ in diffs)


# ------------------------------------------------------------------ (d) the signal is learnable
@pytest.mark.parametrize("h", HORIZONS)
def test_run_horizon_beats_on_time_baseline(use_syn, h):
    r, err = evaluate.run_horizon(use_syn["flights"], use_syn["tl"], h, 0.3)
    assert err is None, err
    res = r[0]
    assert {"B0 on time", "B2 board"} <= set(res.index)
    models = [i for i in res.index if not str(i).startswith("B")]
    assert models, res
    b0 = res.loc["B0 on time", "MAE"]
    for mname in models:
        mae = res.loc[mname, "MAE"]
        if np.isnan(mae):
            continue
        assert mae < 0.6 * b0, f"{h}h {mname}: MAE {mae:.1f} vs B0 {b0:.1f}"
    # at long horizons the board says "on time" -> the model must use weather/airline to win
    if h >= 6:
        assert min(res.loc[m, "MAE"] for m in models) < res.loc["B2 board", "MAE"] * 0.6


def test_features_carry_the_weather_signal(syn):
    """The forecast gust at 24h ahead correlates with the true delay (so the test above is meaningful)."""
    m = syn["mats"][24]
    assert m["fc_wind_gusts_10m"].notna().mean() > 0.95
    assert np.corrcoef(m["fc_wind_gusts_10m"], m["delay_min"])[0, 1] > 0.5


# ------------------------------------------------------------------ quality report
def test_quality_report_synthetic(syn):
    rep = quality.quality_report(syn["dir"], now=pd.Timestamp("2026-01-12T00:00Z"))
    assert "## Polls" in rep and "## Flights" in rep and "## Sources" in rep
    assert "gap of 75 min" in rep                     # the generator's deliberate outage
    assert "source `alerts` failed" in rep
    assert "codeshares:" in rep


# ------------------------------------------------------------------ (e) real data smoke test
@pytest.mark.skipif(not list((REAL_DATA / "changes").glob("*.csv")), reason="no real data yet")
def test_real_data_smoke(monkeypatch):
    monkeypatch.setattr(data, "DATA", REAL_DATA)
    ch, fl, tl = _pipeline(REAL_DATA)
    assert len(fl) > 0 and fl["sched"].notna().all()
    for h in HORIZONS:
        mat = features.build(fl, tl, h)
        assert set(features.feature_columns(mat)) <= set(mat.columns) or mat.empty
        r, err = evaluate.run_horizon(fl, tl, h, 0.3)
        assert (r is None) != (err is None)
    rep = quality.quality_report(REAL_DATA)
    assert rep.startswith("# Data quality")
