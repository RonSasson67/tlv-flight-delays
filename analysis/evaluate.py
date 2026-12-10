"""Can we predict departure/arrival delay in minutes, and beat the board's own estimate?

For each horizon (hours before scheduled time) we compare:
  B0  "on time"                     -> predict 0
  B1  history                       -> median delay of (airline, direction) in the train period
  B2  the board                     -> the estimate shown on the IAA board at the cutoff
  M   gradient boosting (median)    -> all as-of features, incl. the board estimate
  M10/M90                           -> 10th / 90th percentile models -> an 80% interval

Split is by time: train on earlier scheduled days, test on later ones (never random —
a random split leaks same-day conditions and flatters the model).

Usage:  python analysis/evaluate.py [--horizons 24 6 2 1] [--test-frac 0.3]
Writes: analysis/reports/latest.md
"""
import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data import build_flights, load_changes, timeline  # noqa: E402
from features import build, feature_columns  # noqa: E402

MIN_TRAIN, MIN_TEST = 200, 50


def metrics(y, p):
    e = p - y
    return {"MAE": np.mean(np.abs(e)), "bias": np.mean(e),
            "within15": np.mean(np.abs(e) <= 15) * 100, "n": len(y)}


def model(q):
    loss = {"loss": "absolute_error"} if q == 0.5 else {"loss": "quantile", "quantile": q}
    return HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, max_leaf_nodes=15,
                                         min_samples_leaf=20, categorical_features="from_dtype",
                                         random_state=0, **loss)


def run_horizon(flights, tl, h, test_frac):
    df = build(flights, tl, h)
    if len(df) < MIN_TRAIN + MIN_TEST:
        return None, f"{h}h: only {len(df)} labelled flights — need {MIN_TRAIN + MIN_TEST}+"
    df = df.sort_values("sched")
    split = df["sched"].quantile(1 - test_frac)
    tr, te = df[df["sched"] < split], df[df["sched"] >= split]
    if len(tr) < MIN_TRAIN or len(te) < MIN_TEST:
        return None, f"{h}h: train {len(tr)} / test {len(te)} — too small"
    y_tr, y_te = tr["delay_min"].values, te["delay_min"].values
    cols = feature_columns(df)

    rows = {}
    rows["B0 on time"] = metrics(y_te, np.zeros(len(te)))
    hist = tr.groupby(["airline", "direction"], observed=True)["delay_min"].median()
    b1 = te.set_index(["airline", "direction"]).index.map(hist).to_numpy(dtype=float)
    b1 = np.where(np.isnan(b1), np.median(y_tr), b1)
    rows["B1 history"] = metrics(y_te, b1)
    b2 = te["board_delay"].fillna(0).values
    rows["B2 board"] = metrics(y_te, b2)

    preds = {}
    for q in (0.1, 0.5, 0.9):
        preds[q] = model(q).fit(tr[cols], y_tr).predict(te[cols])
    rows["M model"] = metrics(y_te, preds[0.5])
    cover = np.mean((y_te >= preds[0.1]) & (y_te <= preds[0.9])) * 100
    width = np.median(preds[0.9] - preds[0.1])

    res = pd.DataFrame(rows).T
    res.insert(0, "horizon_h", h)
    extra = {"interval_cover_pct": cover, "interval_width_min": width,
             "train_days": f"{tr['sched'].min():%d.%m}–{tr['sched'].max():%d.%m}",
             "test_days": f"{te['sched'].min():%d.%m}–{te['sched'].max():%d.%m}"}
    return (res, extra), None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--horizons", type=float, nargs="+", default=[24, 6, 2, 1])
    ap.add_argument("--test-frac", type=float, default=0.3)
    a = ap.parse_args()

    ch = load_changes()
    flights = build_flights(ch)
    tl = timeline(ch)
    done = flights[flights["is_final"] & ~flights["canceled"]]

    out = [f"# Delay prediction report — {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC", ""]
    out += [f"- polls: {ch['poll_ts'].nunique()}, from {ch['poll_ts'].min():%d.%m %H:%M} to "
            f"{ch['poll_ts'].max():%d.%m %H:%M} UTC",
            f"- physical flights: {len(flights)} ({(flights['n_codes'] > 1).sum()} with codeshares), "
            f"labelled (final seen): {len(done)}, canceled: {int(flights['canceled'].sum())}",
            ""]
    if len(done):
        g = done.groupby("direction", observed=True)["delay_min"]
        out += ["## Delay distribution (minutes, actual − scheduled)", "",
                g.describe(percentiles=[.1, .5, .9]).round(1).to_markdown(), ""]

    tables, notes = [], []
    for h in a.horizons:
        r, err = run_horizon(flights, tl, h, a.test_frac)
        if err:
            notes.append(f"- {err}")
            continue
        res, extra = r
        tables.append(res)
        notes.append(f"- {h}h: train {extra['train_days']}, test {extra['test_days']}; "
                     f"80% interval covers {extra['interval_cover_pct']:.0f}% (target 80), "
                     f"median width {extra['interval_width_min']:.0f} min")
    if tables:
        out += ["## Results on the test period", "",
                "MAE = mean absolute error in minutes (lower is better); within15 = % of flights "
                "predicted within ±15 min; bias > 0 = predicts too late.", "",
                pd.concat(tables).round(1).to_markdown(), ""]
    out += ["## Notes", ""] + notes

    report = "\n".join(out)
    p = Path(__file__).resolve().parent / "reports" / "latest.md"
    p.parent.mkdir(exist_ok=True)
    p.write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
