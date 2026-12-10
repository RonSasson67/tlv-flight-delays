"""Synthetic TLV data directory with KNOWN true delays, in the exact formats collector/collect.py writes.

The true delay of every physical flight is

    delay = airline_effect + direction_effect + 2.0 * max(0, gust_kn(sched hour) - 18) + noise

where gust_kn is a smooth hourly wind-gust series with storms on days 2, 4 and 6. The gust is
visible before any cutoff through the hourly 48h forecast (issued every hour, small error) and,
for short horizons, through LLBG METAR. So a model can learn the delay; the on-time baseline can't.

The board is replayed exactly like the collector: polls every 15 min, and a row is written to
changes/YYYY-MM-DD.csv (UTC day of the poll) only when the flight is new or a tracked field
(CHPTOL, CHRMINE, CHTERM, CHCINT, CHCKZN) changed. Codeshares are separate rows with identical
times/airport/status, written in the same polls.

Usage:  python tests/synthetic.py OUT_DIR [--days 7] [--per-day 150] [--seed 0]
        generate(out_dir) -> dict(truth=DataFrame, polls=list[datetime], ...)

truth.csv (ground truth, one row per physical flight) is written next to the data:
  phys_id, flight_ids (';'-joined CHOPER|CHFLTN|CHSTOL|CHAORD), n_codes, airline, direction, airport,
  sched_utc, sched_local, delay_min (true, int; NaN if canceled), canceled, final (final status
  observed before the last poll), disappeared, gust_at_sched
"""
import argparse
import csv
import json
import math
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

IL = ZoneInfo("Asia/Jerusalem")
UTC = timezone.utc
FIELDS = ["CHOPER", "CHFLTN", "CHOPERD", "CHSTOL", "CHPTOL", "CHAORD", "CHLOC1", "CHLOC1D",
          "CHLOC1T", "CHLOCCT", "CHTERM", "CHCINT", "CHCKZN", "CHRMINE"]
TRACKED = ("CHPTOL", "CHRMINE", "CHTERM", "CHCINT", "CHCKZN")
METAR_FIELDS = ["obs_time_utc", "temp", "dewp", "wdir", "wspd", "wgst", "visib", "altim", "cover",
                "cloud_base_ft", "fltCat", "wxString", "rawOb"]
NET_FIELDS = ["station", "obs_time_utc", "temp", "wdir", "wspd", "wgst", "visib", "cover",
              "cloud_base_ft", "fltCat", "wxString"]
FC_VARS = ["temperature_2m", "precipitation", "cloud_cover", "visibility", "wind_speed_10m",
           "wind_direction_10m", "wind_gusts_10m", "weather_code"]

# code, name, mean delay (min), terminal
AIRLINES = [("LY", "EL AL ISRAEL AIRLINES", 5, "3"), ("IZ", "ARKIA ISRAELI AIRLINES", 25, "3"),
            ("6H", "ISRAIR AIRLINES", 15, "3"), ("W6", "WIZZ AIR", 8, "1"),
            ("FR", "RYANAIR", 12, "1"), ("U2", "EASYJET", 3, "3"), ("A3", "AEGEAN AIRLINES", 6, "3"),
            ("TK", "TURKISH AIRLINES", 10, "3"), ("LH", "LUFTHANSA", 0, "3"),
            ("AF", "AIR FRANCE", 2, "3"), ("BZ", "BLUE BIRD AIRWAYS", 30, "3"),
            ("LO", "LOT POLISH AIRLINES", 7, "3")]
# codeshare partners (never operate on the synthetic board themselves -> airline = operator)
PARTNERS = [("QS", "SMARTWINGS"), ("EW", "EUROWINGS"), ("KL", "KLM"), ("DL", "DELTA AIR LINES"),
            ("OS", "AUSTRIAN AIRLINES")]
# iata, icao, airport name, city, country, iso
AIRPORTS = [("ATH", "LGAV", "ATHENS", "ATHENS", "GREECE", "GR"),
            ("LCA", "LCLK", "LARNACA", "LARNACA", "CYPRUS", "CY"),
            ("IST", "LTFM", "ISTANBUL", "ISTANBUL", "TURKEY", "TR"),
            ("FRA", "EDDF", "FRANKFURT", "FRANKFURT", "GERMANY", "DE"),
            ("MUC", "EDDM", "MUNICH", "MUNICH", "GERMANY", "DE"),
            ("CDG", "LFPG", "PARIS - CHARLES DE GAULLE", "PARIS", "FRANCE", "FR"),
            ("LHR", "EGLL", "LONDON - HEATHROW", "LONDON", "UNITED KINGDOM", "GB"),
            ("FCO", "LIRF", "ROME - FIUMICINO", "ROME", "ITALY", "IT"),
            ("VIE", "LOWW", "VIENNA", "VIENNA", "AUSTRIA", "AT"),
            ("BUD", "LHBP", "BUDAPEST", "BUDAPEST", "HUNGARY", "HU"),
            ("PRG", "LKPR", "PRAGUE-RUZYNE", "PRAGUE", "CZECH REPUBLIC", "CZ"),
            ("WAW", "EPWA", "WARSAW", "WARSAW", "POLAND", "PL"),
            ("JFK", "KJFK", "NEW YORK - J.F.KENNEDY", "NEW YORK", "UNITED STATES", "US"),
            ("DXB", "OMDB", "DUBAI", "DUBAI", "UNITED ARAB EMIRATES", "AE"),
            ("BCN", "LEBL", "BARCELONA", "BARCELONA", "SPAIN", "ES")]
GUST_K, GUST_THR = 2.0, 18.0


def il_str(t_utc: datetime) -> str:
    """UTC datetime -> naive Israel local 'YYYY-MM-DDTHH:MM:SS' (the board's format)."""
    return t_utc.astimezone(IL).strftime("%Y-%m-%dT%H:%M:%S")


def iso_z(t: datetime) -> str:
    return t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def gust_series(start: datetime, hours: int, storm_days=(1, 3, 5), seed=0):
    """Hourly true gust (kn), keyed by UTC hour. Storms peak ~40 kn mid-day on storm_days."""
    rng = np.random.default_rng(seed + 1)
    out = {}
    for i in range(hours):
        t = start + timedelta(hours=i)
        d = (t - start).total_seconds() / 86400 - 1.0  # day index relative to first flight day
        g = 10 + 3 * math.sin(2 * math.pi * (t.hour - 8) / 24)
        for sd in storm_days:
            g += 30 * math.exp(-((d - (sd + 0.5)) ** 2) / (2 * 0.18 ** 2))
        out[t] = max(2.0, g + rng.normal(0, 1.0))
    return out


def _write_csv(p: Path, header, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def generate(out_dir, days=7, per_day=150, seed=0, start="2026-01-05", gap_polls=4,
             codeshare_frac=0.2, cancel_frac=0.02, disappear_frac=0.01):
    """Write a synthetic data dir. Returns dict(truth, polls, first_day_utc, gust)."""
    out = Path(out_dir)
    rng = np.random.default_rng(seed)
    day0_local = datetime.fromisoformat(start).replace(tzinfo=IL)
    day0 = day0_local.astimezone(UTC)
    t_first = (day0 - timedelta(days=1)).replace(minute=0, second=0)       # board polled from day -1
    t_last = day0 + timedelta(days=days, hours=2)                           # until ~day end + 2h (UTC)

    # ---- polls every 15 min with a few seconds of jitter; one gap of `gap_polls` missed polls on day 3
    polls, t = [], t_first
    gap_at = day0 + timedelta(days=2, hours=10)
    while t <= t_last:
        if not (gap_polls and gap_at <= t < gap_at + timedelta(minutes=15 * gap_polls)):
            polls.append(t + timedelta(minutes=2, seconds=int(rng.integers(0, 50))))
        t += timedelta(minutes=15)
    poll_arr = np.array([p.timestamp() for p in polls])

    def first_poll_at_or_after(tt: datetime):
        i = int(np.searchsorted(poll_arr, tt.timestamp(), side="left"))
        return polls[i] if i < len(polls) else None

    hours = int((t_last - t_first).total_seconds() // 3600) + 60
    gust = gust_series(t_first.replace(minute=0, second=0), hours, seed=seed)

    def gust_at(tt: datetime):
        return gust[tt.astimezone(UTC).replace(minute=0, second=0, microsecond=0)]

    # ---- physical flights
    truth, events_by_code = [], {}  # events: flight_key -> list of (poll, fields dict)
    used_slots = set()
    fltn = {a[0]: 100 for a in AIRLINES}
    pid = 0
    n_days_sched = days + 1  # last "day" is scheduled after the data ends -> never final
    for d in range(n_days_sched):
        n = per_day if d < days else per_day // 6
        for _ in range(n):
            # unique (direction, sched, airport) so codeshare merging is unambiguous
            while True:
                direction = "D" if rng.random() < 0.5 else "A"
                minute = int(rng.integers(4 * 12, 24 * 12)) * 5  # 04:00-23:55 local, 5-min grid
                sched_local = day0_local + timedelta(days=d, minutes=minute)
                ap = AIRPORTS[int(rng.integers(len(AIRPORTS)))]
                if (direction, sched_local, ap[0]) not in used_slots:
                    used_slots.add((direction, sched_local, ap[0]))
                    break
            S = sched_local.astimezone(UTC)
            ai = int(rng.integers(len(AIRLINES)))
            code, name, mu, term = AIRLINES[ai]
            fltn[code] += int(rng.integers(1, 7))
            codes = [(code, str(fltn[code]), name)]
            if rng.random() < codeshare_frac:
                pc, pn = PARTNERS[int(rng.integers(len(PARTNERS)))]
                codes.append((pc, str(int(rng.integers(1000, 9999))), pn))

            g = gust_at(S)
            delay = mu + (4 if direction == "D" else 0) + GUST_K * max(0.0, g - GUST_THR) + rng.normal(0, 6)
            if rng.random() < 0.03:
                delay += rng.uniform(30, 120)
            delay = int(round(max(-20.0, delay)))
            A = S + timedelta(minutes=delay)
            canceled = rng.random() < cancel_frac
            disappeared = (not canceled) and rng.random() < disappear_frac

            base = {"CHAORD": direction, "CHSTOL": il_str(S), "CHLOC1": ap[0], "CHLOC1D": ap[2],
                    "CHLOC1T": ap[3], "CHLOCCT": ap[4], "CHTERM": term,
                    "CHCINT": f"{int(rng.integers(1, 40))}-{int(rng.integers(40, 99))}" if direction == "D" else "",
                    "CHCKZN": "G" if direction == "D" else ""}
            pending = "ON TIME" if direction == "D" else "NOT FINAL"
            appear = S - timedelta(hours=float(rng.uniform(30, 40)))
            ev = [(appear, S, pending)]
            if canceled:
                tc = S - timedelta(hours=float(rng.uniform(1, 10)))
                ev.append((tc, S, "CANCELED"))
            else:
                t1 = S - timedelta(hours=float(rng.uniform(2, 5)))
                e1 = delay + rng.normal(0, 6)
                e1 = 0 if abs(e1) < 5 else int(round(e1))
                ev.append((t1, S + timedelta(minutes=e1), "DELAYED" if e1 >= 15 else pending))
                if not disappeared:
                    t2 = A - timedelta(minutes=45)
                    e2 = int(round(delay + rng.normal(0, 3)))
                    st2 = "FINAL" if direction == "A" else ("DELAYED" if e2 >= 15 else "ON TIME")
                    ev.append((t2, S + timedelta(minutes=e2), st2))
                    if direction == "A":
                        ev.append((A - timedelta(minutes=10), A, "LANDING"))
                    ev.append((A, A, "LANDED" if direction == "A" else "DEPARTED"))
            ev.sort(key=lambda x: x[0])

            keys = []
            for c, num, cname in codes:
                key = f"{c}|{num}|{base['CHSTOL']}|{direction}"
                keys.append(key)
                rows = []
                for te, est, st in ev:
                    p = first_poll_at_or_after(max(te, t_first))
                    if p is None:
                        continue
                    r = dict(base, CHOPER=c, CHFLTN=num, CHOPERD=cname, CHPTOL=il_str(est), CHRMINE=st)
                    if rows and rows[-1][0] == p:
                        rows[-1] = (p, r)  # several changes between two polls -> only the last is seen
                    else:
                        rows.append((p, r))
                # collector writes a row only if new or a tracked field changed
                kept = []
                for p, r in rows:
                    if not kept or any(kept[-1][1][k] != r[k] for k in TRACKED):
                        kept.append((p, r))
                events_by_code[key] = kept

            last_status = events_by_code[keys[0]][-1][1]["CHRMINE"] if events_by_code[keys[0]] else ""
            final_obs = last_status in ("DEPARTED", "LANDED", "CANCELED")
            truth.append({"phys_id": pid, "flight_ids": ";".join(keys), "n_codes": len(codes),
                          "airline": code, "direction": direction, "airport": ap[0],
                          "sched_utc": iso_z(S), "sched_local": base["CHSTOL"],
                          "delay_min": np.nan if canceled else delay, "canceled": canceled,
                          "final": final_obs, "disappeared": disappeared, "gust_at_sched": round(g, 2)})
            pid += 1

    # ---- changes/YYYY-MM-DD.csv by UTC day of poll
    by_day = {}
    for key, kept in events_by_code.items():
        for p, r in kept:
            by_day.setdefault(p.strftime("%Y-%m-%d"), []).append((p, [iso_z(p)] + [r[k] for k in FIELDS]))
    for day, rows in by_day.items():
        rows.sort(key=lambda x: x[0])
        _write_csv(out / "changes" / f"{day}.csv", ["poll_ts_utc"] + FIELDS, [r for _, r in rows])

    # ---- METAR LLBG at :20 and :50
    met, net = [], []
    t = t_first.replace(minute=20)
    stations = [a[1] for a in AIRPORTS]
    while t <= t_last:
        g = gust_at(t)
        storm = g > 25
        wspd = int(round(0.6 * g + rng.normal(0, 1)))
        visib = f"{max(0.5, 6 - (g - 25) / 4):.2f}" if storm else "6+"
        base_ft = 1500 if storm else 4500
        wx = "RA" if storm else ""
        met.append([iso_z(t), 14, 9, 230, wspd, int(round(g)) if g > 20 else "", visib, 1015,
                    "BKN" if storm else "SCT", base_ft, "MVFR" if storm else "VFR", wx,
                    f"METAR LLBG {t:%d%H%M}Z 230{wspd:02d}KT SYNTH"])
        for s in stations:
            net.append([s, iso_z(t), 8, 250, int(rng.integers(3, 20)), "", "6+", "SCT", 3000, "VFR", ""])
        t += timedelta(minutes=30)
    _write_csv(out / "weather" / f"metar_{day0:%Y-%m}.csv", METAR_FIELDS, met)
    _write_csv(out / "weather" / f"metar_network_{day0:%Y-%m}.csv", NET_FIELDS, net)

    # ---- forecast: one issue per hour, 48 valid hours, error grows with lead time
    fc_by_day = {}
    t = t_first.replace(minute=0)
    while t <= t_last:
        for L in range(48):
            v = t + timedelta(hours=L)
            g = gust_at(v) + rng.normal(0, 0.5 + 0.04 * L)
            fc_by_day.setdefault(f"{t:%Y-%m-%d}", []).append(
                [t.strftime("%Y-%m-%dT%H:00Z"), v.strftime("%Y-%m-%dT%H:00Z"), 15.0,
                 round(max(0.0, (g - 22) * 0.3), 1), 80 if g > 25 else 30, 24000.0 if g < 25 else 6000.0,
                 round(0.6 * g, 1), 230, round(g, 1), 61 if g > 25 else 2])
        t += timedelta(hours=1)
    for day, rows in fc_by_day.items():
        _write_csv(out / "forecast" / f"{day}.csv", ["issued_utc", "valid_utc"] + FC_VARS, rows)

    # ---- static
    hol_day = (day0_local + timedelta(days=3)).strftime("%Y-%m-%d")
    _write_csv(out / "static" / "holidays.csv", ["date", "title", "hebrew", "category", "subcat"],
               [[hol_day, "Synthetic Holiday", "חג", "holiday", "major"],
                [(day0_local + timedelta(days=5)).strftime("%Y-%m-%d"), "Minor Day", "יום", "holiday", "minor"]])
    ap_rows = [[a[0], a[1], a[2].title(), a[5], 0, 0, "large_airport"] for a in AIRPORTS]
    ap_rows += [["TLV", "LLBG", "Ben Gurion", "IL", 32.0, 34.9, "large_airport"],
                ["ATH", "XATH", "Some Strip", "GR", 0, 0, "small_airport"]]  # duplicate IATA: large must win
    _write_csv(out / "static" / "airports.csv", ["iata", "icao", "name", "country", "lat", "lon", "type"], ap_rows)
    (out / "status.json").write_text(json.dumps(
        {"last_run_utc": iso_z(polls[-1]),
         "sources": {"flights": "ok", "metar": "ok", "holidays": "ok", "metar_network": "ok",
                     "adsb": "ok", "forecast": "ok", "alerts": "error: <HTTPError 403: 'Forbidden'>"}},
        indent=2), encoding="utf-8")

    truth_df = pd.DataFrame(truth)
    truth_df.to_csv(out / "truth.csv", index=False)
    return {"truth": truth_df, "polls": polls, "first_day_utc": day0, "gust": gust,
            "gap": (gap_at, gap_at + timedelta(minutes=15 * gap_polls)) if gap_polls else None}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--per-day", type=int, default=150)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    r = generate(a.out, a.days, a.per_day, a.seed)
    tr = r["truth"]
    print(f"wrote {a.out}: {len(tr)} physical flights, {int(tr['n_codes'].sum())} codes, "
          f"{int(tr['final'].sum())} final, {len(r['polls'])} polls")
