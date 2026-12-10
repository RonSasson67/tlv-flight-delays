"""Rotations: learned only from OpenSky days already downloaded; inbound estimate taken as of cutoff."""
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "analysis"))
import rotations  # noqa: E402

UTC = "UTC"


def _os_day(tmp, day, rows):
    d = tmp / "opensky_flights"
    d.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows, columns=["kind", "icao24", "callsign", "firstSeen", "estDepartureAirport", "lastSeen",
                                "estArrivalAirport", "estDepartureAirportHorizDistance",
                                "estArrivalAirportHorizDistance"]).to_csv(d / f"{day}.csv", index=False)


def _ts(s):
    return int(pd.Timestamp(s, tz=UTC).timestamp())


def _turn(day, icao, arr_cs, dep_cs, land, takeoff):
    return [["arrival", icao, arr_cs, _ts(land) - 7200, "LCLK", _ts(land), "LLBG", 0, 0],
            ["departure", icao, dep_cs, _ts(takeoff), "LLBG", _ts(takeoff) + 7200, "LCLK", 0, 0]]


@pytest.fixture
def setup(tmp_path):
    # Day 1 (Jan 1): aircraft 738050 lands as ELY338 08:00 and leaves as ELY337 09:10 (70 min turn)
    _os_day(tmp_path, "2027-01-01", _turn("2027-01-01", "738050", "ELY338", "ELY337",
                                          "2027-01-01 08:00", "2027-01-01 09:10"))
    # Day 2 (Jan 2): same pairing, 60 min turn, other aircraft; only downloaded on Jan 3 ~01:00.
    # Plus a one-off pairing that must lose to the regular one.
    _os_day(tmp_path, "2027-01-02",
            _turn("2027-01-02", "738051", "ELY338", "ELY337", "2027-01-02 08:00", "2027-01-02 09:00")
            + _turn("2027-01-02", "738052", "ELY999", "ELY555", "2027-01-02 10:00", "2027-01-02 11:00"))
    sched_in = pd.Timestamp("2027-01-03 08:00", tz=UTC)
    sched_out = pd.Timestamp("2027-01-03 09:10", tz=UTC)
    flights = pd.DataFrame({
        "codes": [["LY338"], ["LY337"]], "flight_ids": [["IN"], ["OUT"]],
        "direction": ["A", "D"], "sched": [sched_in, sched_out]})
    # board timeline of the inbound: on time until 06:00, then +40 min at 07:30, landed +45 at 08:45
    tl = pd.DataFrame({
        "flight_id": ["IN", "IN", "IN", "OUT"],
        "poll_ts": pd.to_datetime(["2027-01-03 05:00", "2027-01-03 07:30", "2027-01-03 08:45",
                                   "2027-01-03 05:00"], utc=True),
        "sched": [sched_in, sched_in, sched_in, sched_out],
        "est": [sched_in, sched_in + pd.Timedelta(minutes=40), sched_in + pd.Timedelta(minutes=45), sched_out],
        "status": ["ON TIME", "DELAYED", "LANDED", "ON TIME"]})
    return tmp_path, flights, tl


def _row(flights, cutoff):
    f = flights[flights["direction"] == "D"].copy()
    f["cutoff"] = pd.Timestamp(cutoff, tz=UTC)
    return f.reset_index(drop=True)


def test_pairs_and_turn(setup):
    tmp, _, _ = setup
    t = rotations.turnarounds(rotations.load_os_flights(tmp))
    assert sorted(zip(t["in_code"], t["out_code"])) == [("LY338", "LY337"), ("LY338", "LY337"),
                                                        ("LY999", "LY555")]
    assert sorted(t.loc[t["out_code"] == "LY337", "turn_min"]) == [60, 70]


def test_day_not_used_before_downloaded(setup):
    tmp, _, _ = setup
    turns = rotations.turnarounds(rotations.load_os_flights(tmp))
    before = rotations.rotation_table(turns, pd.Timestamp("2027-01-03 00:30", tz=UTC)).set_index("out_code")
    assert before.loc["LY337", "n_pairs"] == 1 and before.loc["LY337", "turn_med"] == 70   # Jan 2 not yet
    assert "LY555" not in before.index
    after = rotations.rotation_table(turns, pd.Timestamp("2027-01-03 02:00", tz=UTC)).set_index("out_code")
    assert after.loc["LY337", "n_pairs"] == 2 and after.loc["LY337", "turn_med"] == 65


@pytest.mark.parametrize("cutoff,delay,landed", [("2027-01-03 06:00", 0, 0),
                                                  ("2027-01-03 07:40", 40, 0),
                                                  ("2027-01-03 08:50", 45, 1)])
def test_inbound_estimate_as_of_cutoff(setup, cutoff, delay, landed):
    tmp, flights, tl = setup
    out = rotations.add_rotation_features(_row(flights, cutoff), flights, tl, data_dir=tmp)
    r = out.iloc[0]
    assert r["rot_known"] == 1 and r["rot_in_delay"] == delay and r["rot_in_landed"] == landed
    # slack = sched_out - inbound est - usual turn (median of 70 and 60 = 65)
    in_est = pd.Timestamp("2027-01-03 08:00", tz=UTC) + pd.Timedelta(minutes=delay)
    assert r["rot_slack_min"] == pytest.approx(
        (pd.Timestamp("2027-01-03 09:10", tz=UTC) - in_est).total_seconds() / 60 - 65)


def test_future_board_changes_do_not_leak(setup):
    tmp, flights, tl = setup
    a = rotations.add_rotation_features(_row(flights, "2027-01-03 06:00"), flights, tl, data_dir=tmp)
    tl2 = tl.copy()
    tl2.loc[tl2["poll_ts"] > pd.Timestamp("2027-01-03 06:00", tz=UTC), "est"] += pd.Timedelta(hours=3)
    b = rotations.add_rotation_features(_row(flights, "2027-01-03 06:00"), flights, tl2, data_dir=tmp)
    pd.testing.assert_frame_equal(a, b)


def test_no_data_is_harmless(tmp_path):
    flights = pd.DataFrame({"codes": [["LY337"]], "flight_ids": [["OUT"]], "direction": ["D"],
                            "sched": [pd.Timestamp("2027-01-03 09:10", tz=UTC)]})
    out = rotations.add_rotation_features(_row(flights, "2027-01-03 06:00"), flights,
                                          pd.DataFrame(columns=["flight_id", "poll_ts", "sched", "est", "status"]),
                                          data_dir=tmp_path)
    assert out["rot_known"].iloc[0] == 0
