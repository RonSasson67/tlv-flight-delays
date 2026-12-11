"""Can we predict departure/arrival delay in minutes, and beat the board's own estimate?

For each horizon (hours before scheduled time) we compare, on a later test period:
  B0  on time        -> predict 0
  B1  history        -> median delay of (airline, direction) in the train period
  B2  board          -> the estimate shown on the IAA board at the cutoff
  B3  board+offset   -> B2 + constant per-direction correction learned on train  (main baseline)
  HGB / LGBM / XGB   -> gradient boosting, median (L1) objective, all as-of features
plus an 80% interval (10th–90th percentile HGB models).

Report sections answer the research questions:
  Q2 delay distribution · Q3/Q4 results by horizon · Q5 feature importance ·
  Q6 interval calibration · Q7 learning curve (days of data)

Split is by time (train on earlier scheduled days, test on later) — never random.

Usage:  python analysis/evaluate.py [--horizons 24 6 2 1] [--test-frac 0.3]
Writes: analysis/reports/latest.md (+ PNG charts)
"""
import argparse
import sys
import warnings
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.inspection import permutation_importance

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from data import build_flights, load_changes, timeline  # noqa: E402
from features import build, feature_columns  # noqa: E402

warnings.filterwarnings("ignore")
REPORTS = HERE / "reports"
MIN_TRAIN, MIN_TEST = 200, 50

try:
    import lightgbm as lgb
except ImportError:  # optional
    lgb = None
try:
    import xgboost as xgb
except ImportError:  # optional
    xgb = None


# ---------------------------------------------------------------- models
def hgb(q=0.5):
    loss = {"loss": "absolute_error"} if q == 0.5 else {"loss": "quantile", "quantile": q}
    return HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, max_leaf_nodes=15,
                                         min_samples_leaf=20, categorical_features="from_dtype",
                                         random_state=0, **loss)


def models():
    m = {"HGB": hgb()}
    if lgb is not None:
        m["LGBM"] = lgb.LGBMRegressor(objective="l1", n_estimators=300, learning_rate=0.05,
                                      num_leaves=15, min_child_samples=20, verbose=-1, random_state=0)
    if xgb is not None:
        m["XGB"] = xgb.XGBRegressor(objective="reg:absoluteerror", n_estimators=300, learning_rate=0.05,
                                    max_depth=4, min_child_weight=20, tree_method="hist",
                                    enable_categorical=True, random_state=0)
    return m


def metrics(y, p):
    e = p - y
    return {"MAE": np.mean(np.abs(e)), "bias": np.mean(e),
            "within15": np.mean(np.abs(e) <= 15) * 100, "n": len(y)}


def usable_columns(df, tr):
    """Feature columns with at least some non-missing training values (all-NaN columns break binning)."""
    return [c for c in feature_columns(df) if tr[c].notna().any()]


def split(df, test_frac):
    df = df.sort_values("sched")
    cut = df["sched"].quantile(1 - test_frac)
    return df[df["sched"] < cut], df[df["sched"] >= cut]


# ---------------------------------------------------------------- one horizon
def run_horizon(flights, tl, h, test_frac):
    df = build(flights, tl, h)
    if len(df) < MIN_TRAIN + MIN_TEST:
        return None, f"{h}h: only {len(df)} labelled flights — need {MIN_TRAIN + MIN_TEST}+"
    tr, te = split(df, test_frac)
    if len(tr) < MIN_TRAIN or len(te) < MIN_TEST:
        return None, f"{h}h: train {len(tr)} / test {len(te)} — too small"
    cols = usable_columns(df, tr)
    y_tr, y_te = tr["delay_min"].values, te["delay_min"].values

    rows = {"B0 on time": metrics(y_te, np.zeros(len(te)))}
    hist = tr.groupby(["airline", "direction"], observed=True)["delay_min"].median()
    b1 = te.set_index(["airline", "direction"]).index.map(hist).to_numpy(dtype=float)
    rows["B1 history"] = metrics(y_te, np.where(np.isnan(b1), np.median(y_tr), b1))
    rows["B2 board"] = metrics(y_te, te["board_delay"].fillna(0).values)
    # B3: the board plus a constant per-direction correction learned on train (departures: the board
    # reports takeoff, so a near-constant taxi gap). The model must beat this, not just the raw board.
    off = (tr["delay_min"] - tr["board_delay"].fillna(0)).groupby(tr["direction"].astype(str)).median()
    b3 = te["board_delay"].fillna(0).values + te["direction"].astype(str).map(off).fillna(0).values
    rows["B3 board+offset"] = metrics(y_te, b3)

    fitted = {}
    for name, m in models().items():
        try:
            m.fit(tr[cols], y_tr)
            rows[name] = metrics(y_te, m.predict(te[cols]))
            fitted[name] = m
        except Exception as e:  # a model failing must not kill the report
            rows[name] = {"MAE": np.nan, "bias": np.nan, "within15": np.nan, "n": len(te)}
            print(f"{name} failed at {h}h: {e!r}", file=sys.stderr)

    # Q6: 80% interval. Quantile models alone tend to be too narrow on small data, so we use
    # conformalized quantile regression: fit P10/P90 on the first 80% of train, measure how far
    # the last 20% (calibration slice) falls outside, and widen the interval by that amount.
    n_fit = int(len(tr) * 0.8)
    fit, cal = tr.iloc[:n_fit], tr.iloc[n_fit:]
    lo_m, hi_m = hgb(0.1).fit(fit[cols], fit["delay_min"]), hgb(0.9).fit(fit[cols], fit["delay_min"])
    y_cal = cal["delay_min"].values
    score = np.maximum(lo_m.predict(cal[cols]) - y_cal, y_cal - hi_m.predict(cal[cols]))
    qhat = np.quantile(score, min(1.0, 0.8 * (1 + 1 / len(cal))))
    raw_lo, raw_hi = lo_m.predict(te[cols]), hi_m.predict(te[cols])
    calib = {"raw: inside 80%": np.mean((y_te >= raw_lo) & (y_te <= raw_hi)) * 100,
             "raw: median width (min)": float(np.median(raw_hi - raw_lo)),
             "calibrated: inside 80%": np.mean((y_te >= raw_lo - qhat) & (y_te <= raw_hi + qhat)) * 100,
             "calibrated: median width (min)": float(np.median(raw_hi - raw_lo + 2 * qhat))}

    # Q5: permutation importance of the best model on the test set (MAE increase in minutes)
    best = min(fitted, key=lambda k: rows[k]["MAE"])
    pi = permutation_importance(fitted[best], te[cols], y_te, scoring="neg_mean_absolute_error",
                                n_repeats=5, random_state=0)
    imp = pd.Series(pi.importances_mean, index=cols).sort_values(ascending=False)

    res = pd.DataFrame(rows).T
    res.insert(0, "horizon_h", h)
    info = {"train": f"{tr['sched'].min():%d.%m}–{tr['sched'].max():%d.%m} ({len(tr)})",
            "test": f"{te['sched'].min():%d.%m}–{te['sched'].max():%d.%m} ({len(te)})",
            "calib": calib, "importance": imp, "best": best}
    return (res, info, df), None


# ---------------------------------------------------------------- Q7 learning curve
def learning_curve(df, test_frac):
    tr, te = split(df, test_frac)
    cols = usable_columns(df, tr)
    last = tr["sched"].max()
    days_avail = (last - tr["sched"].min()).total_seconds() / 86400
    out = []
    for d in [1, 2, 3, 5, 7, 14, 30, 60, 90]:
        if d > days_avail + 0.5:
            break
        sub = tr[tr["sched"] > last - pd.Timedelta(days=d)]
        if len(sub) < MIN_TRAIN:
            continue
        p = hgb().fit(sub[cols], sub["delay_min"]).predict(te[cols])
        out.append({"train_days": d, "n_train": len(sub), "MAE": np.mean(np.abs(p - te["delay_min"].values))})
    return pd.DataFrame(out)


# ---------------------------------------------------------------- charts
def chart_horizons(tab, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    keep = ["B0 on time", "B1 history", "B2 board", "B3 board+offset"] + [m for m in ("HGB", "LGBM", "XGB") if m in tab.index]
    piv = tab.reset_index().pivot_table(index="horizon_h", columns="index", values="MAE")[keep]
    piv = piv.sort_index(ascending=False)
    ax = piv.plot(kind="bar", figsize=(8, 4.5), width=0.8)
    ax.set_xlabel("hours before scheduled time")
    ax.set_ylabel("MAE (minutes, lower is better)")
    ax.set_title("Prediction error by horizon")
    ax.legend(fontsize=8, ncol=3)
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig(path, dpi=110)
    plt.close()


def chart_learning(lc, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.plot(lc["train_days"], lc["MAE"], marker="o")
    ax.set_xlabel("days of training data")
    ax.set_ylabel("MAE (minutes)")
    ax.set_title("Learning curve")
    plt.tight_layout()
    plt.savefig(path, dpi=110)
    plt.close()


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--horizons", type=float, nargs="+", default=[24, 6, 2, 1])
    ap.add_argument("--test-frac", type=float, default=0.3)
    a = ap.parse_args()
    REPORTS.mkdir(exist_ok=True)

    ch = load_changes()
    flights = build_flights(ch)
    tl = timeline(ch)
    done = flights[flights["is_final"] & ~flights["canceled"]]

    out = [f"# Delay prediction report — {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC", "",
           f"- polls: {ch['poll_ts'].nunique()}, {ch['poll_ts'].min():%d.%m %H:%M} → "
           f"{ch['poll_ts'].max():%d.%m %H:%M} UTC",
           f"- physical flights: {len(flights)} ({(flights['n_codes'] > 1).sum()} with codeshares), "
           f"labelled: {len(done)}, canceled: {int(flights['canceled'].sum())}",
           f"- models available: {', '.join(models())}", ""]

    try:  # data-quality section (analysis/quality.py), if present
        from quality import quality_report
        out += [quality_report(), ""]
    except Exception as e:
        out += [f"_quality section unavailable: {e!r}_", ""]

    if len(done):
        g = done.groupby("direction", observed=True)["delay_min"]
        out += ["## Q2 · Delay distribution (minutes, actual − scheduled)", "",
                g.describe(percentiles=[.1, .5, .9]).round(1).to_markdown(), ""]

    tables, notes, infos, best_df = [], [], {}, None
    for h in a.horizons:
        r, err = run_horizon(flights, tl, h, a.test_frac)
        if err:
            notes.append(f"- {err}")
            continue
        res, info, df = r
        tables.append(res)
        infos[h] = info
        notes.append(f"- {h}h: train {info['train']}, test {info['test']}")
        if best_df is None or len(df) > len(best_df):
            best_df = df

    if tables:
        tab = pd.concat(tables)
        out += ["## Q3/Q4 · Results on the test period", "",
                "MAE = mean absolute error in minutes (lower is better); within15 = % predicted within "
                "±15 min; bias > 0 = predicts too late. **B3 board+offset** is the baseline to beat.", "",
                tab.round(1).to_markdown(), ""]
        try:
            chart_horizons(tab, REPORTS / "mae_by_horizon.png")
            out += ["![MAE by horizon](mae_by_horizon.png)", ""]
        except Exception as e:
            out += [f"_chart failed: {e!r}_", ""]

        out += ["## Q5 · What drives the prediction (permutation importance, best model)", "",
                "Minutes of MAE lost when the feature is shuffled — higher = more useful.", ""]
        imp = pd.DataFrame({f"{h}h ({i['best']})": i["importance"] for h, i in infos.items()})
        imp = imp.loc[imp.mean(axis=1).sort_values(ascending=False).index]
        out += [imp.head(12).round(2).to_markdown(), ""]

        out += ["## Q6 · Is the 80% interval honest?", "",
                "Share of test flights inside the predicted 80% range (target: 80). \"raw\" = quantile "
                "models alone; \"calibrated\" = after conformal widening.", "",
                pd.DataFrame({f"{h}h": i["calib"] for h, i in infos.items()}).round(1).to_markdown(), ""]

        lc = learning_curve(best_df, a.test_frac)
        out += ["## Q7 · Learning curve (does more data help?)", ""]
        if len(lc) >= 2:
            out += [lc.round(1).to_markdown(index=False), ""]
            try:
                chart_learning(lc, REPORTS / "learning_curve.png")
                out += ["![Learning curve](learning_curve.png)", ""]
            except Exception as e:
                out += [f"_chart failed: {e!r}_", ""]
        else:
            out += ["Not enough days yet.", ""]

    out += ["## Notes", ""] + notes
    report = "\n".join(out)
    (REPORTS / "latest.md").write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
