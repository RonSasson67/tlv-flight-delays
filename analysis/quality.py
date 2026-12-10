"""Data-quality report for the collected TLV data (markdown).

    python analysis/quality.py            # prints the report for data/
    quality_report(data_dir=None) -> str  # data_dir defaults to analysis.data.DATA

Checks: polls per UTC day (~96 expected) and gaps between polls (> 40 min flagged), per-source
health from data/status.json, flights that left the board without a final status, missing
estimates, unparseable times, unknown statuses, codeshares, and weather/forecast coverage.
Anything abnormal gets a "⚠️" line.

Note: data/changes only holds polls in which at least one row changed, so a run is detected from
the union of poll timestamps in data/changes and data/adsb (every run that saw an aircraft
writes its poll_ts there). A run with neither leaves no trace: counts are a lower bound.
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data as D  # noqa: E402

POLL_MIN = 15
EXPECTED_PER_DAY = 24 * 60 // POLL_MIN  # 96
GAP_FLAG_MIN = 40
STALE_FLAG_MIN = 60
NO_FINAL_AFTER_H = 6     # a flight scheduled this long before the last poll should be final by now
NO_FINAL_FLAG_PCT = 5.0
KNOWN_STATUS = {"ON TIME", "NOT FINAL", "FINAL", "DELAYED", "LANDING", "LANDED", "DEPARTED",
                "CANCELED", "EARLY"}
WARN = "⚠️"


def _load_changes(data_dir: Path) -> pd.DataFrame:
    files = sorted((data_dir / "changes").glob("*.csv"))
    if not files:
        return pd.DataFrame()
    df = pd.concat((pd.read_csv(f, dtype=str, keep_default_na=False) for f in files), ignore_index=True)
    df["poll_ts"] = pd.to_datetime(df["poll_ts_utc"], utc=True, errors="coerce")
    df["sched"] = D._il_to_utc(df["CHSTOL"])
    df["est"] = D._il_to_utc(df["CHPTOL"])
    df["flight_id"] = df[D.KEY].agg("|".join, axis=1)
    return df.sort_values(["flight_id", "poll_ts"]).reset_index(drop=True)


def _fmt_min(x) -> str:
    return "—" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.0f}"


def _gaps(ts: pd.Series):
    """Sorted unique timestamps -> gaps in minutes (aligned to the later timestamp)."""
    t = pd.Series(sorted(ts.dropna().unique()))
    return t, t.diff().dt.total_seconds() / 60


def _adsb_polls(data_dir: Path) -> pd.Series:
    files = sorted((data_dir / "adsb").glob("*.csv"))
    if not files:
        return pd.Series([], dtype="datetime64[ns, UTC]")
    t = pd.concat((pd.read_csv(f, usecols=["poll_ts_utc"]) for f in files), ignore_index=True)
    return pd.to_datetime(t["poll_ts_utc"], utc=True, errors="coerce")


def _section_polls(ch, out, warns, now, data_dir):
    board = set(ch["poll_ts"].dropna().unique())
    polls, gap = _gaps(pd.concat([ch["poll_ts"], _adsb_polls(data_dir)], ignore_index=True))
    out += ["## Polls", "",
            f"{len(polls)} collector runs seen ({len(board)} with board changes), "
            f"{polls.iloc[0]:%Y-%m-%d %H:%M} → {polls.iloc[-1]:%Y-%m-%d %H:%M} UTC "
            f"(expected one every {POLL_MIN} min = {EXPECTED_PER_DAY}/day). Runs are detected from "
            f"data/changes + data/adsb; a run that wrote neither is invisible.", ""]
    df = pd.DataFrame({"poll": polls, "gap": gap})
    df["board"] = df["poll"].isin(board)
    df["day"] = df["poll"].dt.strftime("%Y-%m-%d")
    first, last = polls.iloc[0], polls.iloc[-1]
    rows = []
    for day, g in df.groupby("day"):
        d0 = pd.Timestamp(day, tz="UTC")
        span_start, span_end = max(d0, first), min(d0 + pd.Timedelta(days=1), last)
        span_min = (span_end - span_start).total_seconds() / 60
        expected = min(EXPECTED_PER_DAY, int(span_min // POLL_MIN) + 1)
        big = g[g["gap"] > GAP_FLAG_MIN]
        rows.append([day, len(g), int(g["board"].sum()), expected, _fmt_min(g["gap"].max()), len(big)])
        if len(g) < 0.8 * expected:
            warns.append(f"{WARN} {day}: only {len(g)} polls of ~{expected} expected for the covered span")
        for _, r in big.iterrows():
            warns.append(f"{WARN} gap of {r['gap']:.0f} min between polls, ending {r['poll']:%Y-%m-%d %H:%M} UTC")
    out += ["| UTC day | runs | with board changes | expected | largest gap (min) | gaps > 40 min |",
            "|---|---|---|---|---|---|"]
    out += [f"| {' | '.join(map(str, r))} |" for r in rows]
    out += [""]
    age = (now - last).total_seconds() / 60
    if age > STALE_FLAG_MIN:
        warns.append(f"{WARN} last collector run seen {age:.0f} min ago ({last:%Y-%m-%d %H:%M} UTC)")


def _section_status(data_dir, out, warns, now):
    p = data_dir / "status.json"
    out += ["## Sources (data/status.json)", ""]
    if not p.exists():
        out += ["status.json missing", ""]
        warns.append(f"{WARN} data/status.json missing")
        return
    try:
        st = json.loads(p.read_text(encoding="utf-8"))
    except ValueError as e:
        warns.append(f"{WARN} status.json unreadable: {e}")
        return
    run = pd.to_datetime(st.get("last_run_utc"), utc=True, errors="coerce")
    age = (now - run).total_seconds() / 60 if pd.notna(run) else float("nan")
    out += [f"Last run: {st.get('last_run_utc')} ({_fmt_min(age)} min ago)", "",
            "| source | status |", "|---|---|"]
    for k, v in (st.get("sources") or {}).items():
        out.append(f"| {k} | {str(v).replace('|', '/')} |")
        if v != "ok":
            warns.append(f"{WARN} source `{k}` failed on the last run: {str(v)[:120]}")
    out.append("")
    if not np.isnan(age) and age > STALE_FLAG_MIN:
        warns.append(f"{WARN} collector last ran {age:.0f} min ago")


def _section_flights(ch, out, warns):
    out += ["## Flights", ""]
    last_poll = ch["poll_ts"].max()
    fl = D.build_flights(ch)
    last = ch.groupby("flight_id").tail(1)

    n_rows, n_codes = len(ch), ch["flight_id"].nunique()
    bad_sched = int(ch["sched"].isna().sum())
    est_missing_rows = int(ch["est"].isna().sum())
    est_missing_flights = int(last["est"].isna().sum())
    final_ok = last["CHRMINE"].isin(D.FINAL_OK)
    final_no_est = int((final_ok & last["est"].isna()).sum())
    unknown = sorted(set(ch["CHRMINE"]) - KNOWN_STATUS)
    dup = int(ch.duplicated(["poll_ts_utc", "flight_id"]).sum())

    due = fl[fl["sched"] < last_poll - pd.Timedelta(hours=NO_FINAL_AFTER_H)]
    gone = due[~due["is_final"]]
    pct_gone = 100 * len(gone) / max(len(due), 1)
    multi = fl[fl["n_codes"] > 1]
    # codeshare partners are different airlines; two codes of one airline in a group = two distinct
    # flights glued together by the (direction, sched, airport, est, status) merge
    glued = fl[fl["codes"].map(lambda c: len({x[:2] for x in c}) < len(c))]

    out += [f"- change rows: {n_rows}, flight numbers: {n_codes}, physical flights: {len(fl)}",
            f"- codeshares: {len(multi)} physical flights carry {int(multi['n_codes'].sum())} codes "
            f"(max {int(fl['n_codes'].max()) if len(fl) else 0} codes on one flight); groups holding two "
            f"codes of the same airline (suspect merge of distinct flights): {len(glued)}",
            f"- final status seen: {int(fl['is_final'].sum())} "
            f"({int(fl['canceled'].sum())} canceled), not final yet: {int((~fl['is_final']).sum())}",
            f"- scheduled > {NO_FINAL_AFTER_H} h before the last poll but never final (left the board "
            f"without DEPARTED/LANDED/CANCELED): {len(gone)} of {len(due)} ({pct_gone:.1f}%)",
            f"- estimate (CHPTOL) missing/unparseable: {est_missing_rows} rows, {est_missing_flights} flight numbers "
            f"in their latest version, {final_no_est} final flights without a usable time",
            f"- scheduled time (CHSTOL) unparseable (incl. DST-ambiguous hour): {bad_sched} rows",
            f"- duplicate (poll, flight) rows: {dup}",
            ""]
    if len(gone):
        g = gone.sort_values("sched").head(10)
        out += ["Examples of flights that never got a final status:", "",
                "| codes | dir | airport | scheduled (UTC) |", "|---|---|---|---|"]
        out += [f"| {', '.join(r.codes)} | {r.direction} | {r.airport} | {r.sched:%Y-%m-%d %H:%M} |"
                for r in g.itertuples()]
        out.append("")
    st = ch.groupby(["CHAORD", "CHRMINE"]).size().rename("rows").reset_index()
    out += ["Status values (rows): " + ", ".join(f"{a}/{s}: {n}" for a, s, n in st.itertuples(index=False)), ""]

    if pct_gone > NO_FINAL_FLAG_PCT:
        warns.append(f"{WARN} {pct_gone:.1f}% of due flights left the board without a final status")
    if final_no_est:
        warns.append(f"{WARN} {final_no_est} final flights have no usable CHPTOL -> no label")
    if bad_sched:
        warns.append(f"{WARN} {bad_sched} rows with unparseable CHSTOL (dropped from labels)")
    if unknown:
        warns.append(f"{WARN} unknown status values: {', '.join(unknown)}")
    if dup:
        warns.append(f"{WARN} {dup} duplicate (poll, flight) rows")
    if len(glued):
        ex = "; ".join(", ".join(c) for c in glued["codes"].head(3))
        warns.append(f"{WARN} {len(glued)} codeshare groups hold two codes of the same airline "
                     f"(distinct flights merged?) e.g. {ex}")


def _section_weather(data_dir, out, warns, last_poll):
    out += ["## Weather & forecast coverage", ""]
    files = sorted((data_dir / "weather").glob("metar_2*.csv"))
    if files:
        m = pd.concat((pd.read_csv(f, usecols=["obs_time_utc"]) for f in files), ignore_index=True)
        t, gap = _gaps(pd.to_datetime(m["obs_time_utc"], utc=True, errors="coerce"))
        mx = gap.max() if len(gap) > 1 else float("nan")
        out.append(f"- LLBG METAR: {len(t)} obs, {t.iloc[0]:%m-%d %H:%M} → {t.iloc[-1]:%m-%d %H:%M} UTC, "
                   f"largest gap {_fmt_min(mx)} min")
        if not np.isnan(mx) and mx > 90:
            warns.append(f"{WARN} LLBG METAR gap of {mx:.0f} min")
    else:
        out.append("- LLBG METAR: none")
        warns.append(f"{WARN} no LLBG METAR files")
    files = sorted((data_dir / "weather").glob("metar_network_*.csv"))
    if files:
        n = pd.concat((pd.read_csv(f, usecols=["station"]) for f in files), ignore_index=True)
        out.append(f"- network METAR: {len(n)} obs from {n['station'].nunique()} stations")
    else:
        out.append("- network METAR: none")
    files = sorted((data_dir / "forecast").glob("*.csv"))
    if files:
        fc = pd.concat((pd.read_csv(f, usecols=["issued_utc"]) for f in files), ignore_index=True)
        t, gap = _gaps(pd.to_datetime(fc["issued_utc"], utc=True, errors="coerce"))
        mx = gap.max() if len(gap) > 1 else float("nan")
        out.append(f"- forecast: {len(t)} issues, largest gap {_fmt_min(mx)} min")
        if not np.isnan(mx) and mx > 120:
            warns.append(f"{WARN} forecast issue gap of {mx:.0f} min")
    else:
        out.append("- forecast: none")
        warns.append(f"{WARN} no forecast files")
    out.append("")


def quality_report(data_dir=None, now=None) -> str:
    data_dir = Path(data_dir) if data_dir is not None else Path(D.DATA)
    now = pd.Timestamp(now) if now is not None else pd.Timestamp(datetime.now(timezone.utc))
    if now.tzinfo is None:
        now = now.tz_localize("UTC")
    out = [f"# Data quality — {now:%Y-%m-%d %H:%M} UTC", "", f"Data: `{data_dir}`", ""]
    warns = []
    ch = _load_changes(data_dir)
    if ch.empty:
        warns.append(f"{WARN} no data/changes/*.csv")
    else:
        _section_polls(ch, out, warns, now, data_dir)
    _section_status(data_dir, out, warns, now)
    if not ch.empty:
        _section_flights(ch, out, warns)
        _section_weather(data_dir, out, warns, ch["poll_ts"].max())
    head = ["## Flags", ""] + (warns or ["No problems found."]) + [""]
    return "\n".join(out[:4] + head + out[4:])


if __name__ == "__main__":
    print(quality_report(sys.argv[1] if len(sys.argv) > 1 else None))
