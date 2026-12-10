"""Download the OpenSky aircraft database -> data/static/aircraft.csv.gz

Keeps only: icao24, registration, typecode, model, operatoricao, built (rows with a typecode,
registration or operator). Standard library only; streams the ~100 MB CSV so memory stays small.

Source: the public bucket behind https://opensky-network.org/datasets/metadata/
  * monthly complete snapshots  metadata/aircraft-database-complete-YYYY-MM.csv  (quotechar ', camelCase
    header: icao24, ..., model, ..., operatorIcao, ..., registration, ..., typecode, built ...)
  * older/incomplete dump       metadata/aircraftDatabase.csv  (quotechar ", lowercase header)
The newest complete snapshot is found by listing the bucket; if listing fails, recent month names
are tried, then the legacy file. As of Dec 2026 the newest listed file is ...-complete-2025-08.csv.

Usage:  python collector/fetch_aircraft_db.py [--force] [--max-age-days 30] [--url URL]
Exit code 0 also when the download fails but an older aircraft.csv.gz exists (keeps CI green).
"""
import argparse
import csv
import gzip
import io
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
OUT = os.path.join(ROOT, "static", "aircraft.csv.gz")
BUCKET = "https://s3.opensky-network.org/data-samples"
LIST_URL = BUCKET + "?list-type=2&prefix=metadata/"
LEGACY = [BUCKET + "/metadata/aircraftDatabase.csv",
          "https://opensky-network.org/datasets/metadata/aircraftDatabase.csv"]
UA = {"User-Agent": "tlv-flight-delays/0.1"}
KEEP = ["icao24", "registration", "typecode", "model", "operatoricao", "built"]
csv.field_size_limit(10_000_000)


def _open(url, timeout=120):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout)


def list_complete_snapshots():
    """Newest-first URLs of aircraft-database-complete-YYYY-MM.csv from the bucket listing."""
    keys, token = [], None
    for _ in range(10):  # paginate (the listing is small, but be safe)
        url = LIST_URL + (f"&continuation-token={urllib.parse.quote(token)}" if token else "")
        with _open(url, timeout=60) as r:
            root = ET.fromstring(r.read())
        ns = {"s3": root.tag.split("}")[0].strip("{")} if root.tag.startswith("{") else {}
        q = (lambda p: "s3:" + p) if ns else (lambda p: p)
        keys += [k.text for k in root.iter(("{%s}" % ns["s3"] if ns else "") + "Key")]
        trunc = root.find(q("IsTruncated"), ns)
        nxt = root.find(q("NextContinuationToken"), ns)
        if trunc is None or trunc.text != "true" or nxt is None:
            break
        token = nxt.text
    snaps = sorted(k for k in keys if re.search(r"aircraft-database-complete-\d{4}-\d{2}\.csv$", k or ""))
    return [f"{BUCKET}/{k}" for k in reversed(snaps)]


def guessed_snapshots(months=24):
    now = datetime.now(timezone.utc)
    y, m = now.year, now.month
    out = []
    for _ in range(months):
        out.append(f"{BUCKET}/metadata/aircraft-database-complete-{y:04d}-{m:02d}.csv")
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    return out


def _norm(h):
    return h.strip().strip("'\"").strip().lower()


def convert(stream, out_path):
    """Stream a raw OpenSky CSV (either format) into the slim gzip CSV. Returns rows written."""
    text = io.TextIOWrapper(stream, encoding="utf-8", errors="replace", newline="")
    first = text.readline()
    quote = "'" if first.lstrip().startswith("'") else '"'
    header = [_norm(h) for h in next(csv.reader([first], quotechar=quote))]
    idx = {}
    for want in KEEP:
        if want in header:
            idx[want] = header.index(want)
    if "icao24" not in idx or "typecode" not in idx:
        raise ValueError(f"unexpected header: {header[:12]}")
    tmp = out_path + ".tmp"
    n = 0
    with gzip.open(tmp, "wt", encoding="utf-8", newline="") as g:
        w = csv.writer(g)
        w.writerow(KEEP)
        for row in csv.reader(text, quotechar=quote):
            if not row:
                continue
            rec = {k: (row[i].strip().strip("'\"") if i < len(row) else "") for k, i in idx.items()}
            ic = rec.get("icao24", "").lower()
            if not re.fullmatch(r"[0-9a-f]{6}", ic):
                continue
            if not (rec.get("typecode") or rec.get("registration") or rec.get("operatoricao")):
                continue
            rec["icao24"] = ic
            rec["built"] = rec.get("built", "")[:10]
            w.writerow([rec.get(k, "") for k in KEEP])
            n += 1
    if n < 1000:
        os.remove(tmp)
        raise ValueError(f"only {n} rows parsed - refusing to overwrite")
    os.replace(tmp, out_path)
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--max-age-days", type=float, default=30)
    ap.add_argument("--url", help="explicit source URL")
    ap.add_argument("--deadline-s", type=float, default=900, help="give up trying sources after this")
    a = ap.parse_args()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)

    if os.path.exists(OUT) and not a.force:
        age = (time.time() - os.path.getmtime(OUT)) / 86400
        if age < a.max_age_days:
            print(f"aircraft db: {OUT} is {age:.1f} days old, skipping (use --force)")
            return 0

    candidates = [a.url] if a.url else []
    if not a.url:
        try:
            candidates += list_complete_snapshots()
        except Exception as e:  # listing blocked/changed: fall back to guessing names
            print(f"aircraft db: bucket listing failed ({e}); guessing file names")
            candidates += guessed_snapshots()
        candidates += LEGACY

    t0 = time.time()
    for url in candidates:
        if time.time() - t0 > a.deadline_s:
            print("aircraft db: deadline reached")
            break
        try:
            with _open(url, timeout=300) as r:
                n = convert(r, OUT)
            print(f"aircraft db: {n} aircraft from {url} -> {OUT} ({os.path.getsize(OUT) / 1e6:.1f} MB)")
            return 0
        except Exception as e:
            print(f"aircraft db: {url} failed: {e}")
    if os.path.exists(OUT):
        print("aircraft db: all sources failed, keeping the existing file")
        return 0
    print("aircraft db: all sources failed and no existing file")
    return 1


if __name__ == "__main__":
    sys.exit(main())
