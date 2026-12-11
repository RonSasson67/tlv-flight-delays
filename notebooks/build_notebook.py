"""Builds notebooks/tlv_delays_analysis.ipynb from the cells below.

    python notebooks/build_notebook.py            # write the notebook
    jupyter nbconvert --execute --inplace --to notebook notebooks/tlv_delays_analysis.ipynb

Editing the notebook = editing this file (keeps the notebook reviewable in git).
"""
from pathlib import Path

import nbformat as nbf

OUT = Path(__file__).resolve().parent / "tlv_delays_analysis.ipynb"
cells = []


def md(text):
    cells.append(nbf.v4.new_markdown_cell(f'<div dir="rtl">\n\n{text.strip()}\n\n</div>'))


def code(src):
    cells.append(nbf.v4.new_code_cell(src.strip()))


# ------------------------------------------------------------------ title
md("""
# חיזוי עיכובי טיסות בנתב״ג
### מחברת מחקר · POC

**השאלה:** האם אפשר לחזות בכמה דקות תתעכב טיסה מנתב״ג או אליו, ובאיזה אופק זמן — טוב יותר מהזמן המעודכן שמופיע בלוח הטיסות?

**איך:** לוח הטיסות של רשות שדות התעופה נדגם כל 15 דקות ונשמר עם כל שינוי, יחד עם מזג אוויר, תחזיות, מיקומי מטוסים ורשימות הטיסות של OpenSky. המחברת מתעדכנת אוטומטית כל יום מהדאטה העדכני.

קוד ודאטה: [github.com/RonSasson67/tlv-flight-delays](https://github.com/RonSasson67/tlv-flight-delays)

**תוכן:** 1. הדאטה · 2. יום בנתב״ג · 3. כמה טיסות מתעכבות · 4. מה הלוח יודע, ומתי · 5. אימות מול נתוני מטוסים · 6. עיכוב שמתגלגל · 7. מזג אוויר · 8. המודל · 9. מסקנות ביניים
""")

code("""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from nbstyle import setup, caption, rtl, done, time_axis, clean_name, BLUE, ORANGE, AQUA, TEXT2, DIR_COLOR, DIR_NAME, ROOT
from data import load_changes, build_flights, timeline, load_metar
setup()

ch = load_changes()
flights = build_flights(ch)
tl = timeline(ch)
fin = flights[flights["is_final"] & ~flights["canceled"]].copy()
fin["fid"] = fin["flight_ids"].str[0]
il = lambda s: s.dt.tz_convert("Asia/Jerusalem")
rtl(f\"\"\"**מצב הדאטה:** {ch['poll_ts'].nunique():,} דגימות של הלוח, מ-{il(ch['poll_ts']).min():%d.%m %H:%M} עד {il(ch['poll_ts']).max():%d.%m %H:%M} (שעון ישראל).
{len(flights):,} טיסות פיזיות (אחרי איחוד קוד-שייר), מתוכן **{len(fin):,}** עם זמן סופי ידוע ו-{int(flights['canceled'].sum())} שבוטלו.\"\"\")
""")

# ------------------------------------------------------------------ 1 data
md("""
## 1. הדאטה

| מקור | מה מקבלים | תדירות |
|---|---|---|
| רשות שדות התעופה (data.gov.il) | לוח הטיסות: זמן מתוכנן ומעודכן, סטטוס, טרמינל | כל 15 דקות |
| aviationweather.gov | דיווחי מזג אוויר (METAR) בנתב״ג וב-80 שדות מוצא ויעד | כל 15 דקות |
| Open-Meteo | תחזית מזג אוויר ל-48 שעות | פעם בשעה |
| OpenSky | מיקומי מטוסים סביב נתב״ג, ורשימת כל ההמראות והנחיתות עם מספר הזנב | כל 15 דקות / יומי |

הלוח של רשות שדות התעופה דורס את עצמו ואין לו ארכיון. לכן נשמרת כל גרסה של כל שורה, עם זמן הדגימה. כך אפשר לשחזר מה היה ידוע על כל טיסה בכל רגע — הבסיס לחיזוי ללא "הצצה לעתיד".
""")

code("""
polls = ch.groupby("poll_ts").size()
fig, ax = plt.subplots(figsize=(8, 2.8))
ax.bar(polls.index, polls.values, width=0.008, color=BLUE)
ax.set_yscale("log"); time_axis(ax)
ax.set_title("Board rows captured per poll (new or changed)")
ax.set_ylabel("rows (log scale)")
caption(ax, "First poll = full board (~2,000 rows); afterwards only rows that changed. Times: Israel.")
done()
""")

# ------------------------------------------------------------------ 2 day at TLV
md("""
## 2. יום בנתב״ג

כמה טיסות מתוכננות בכל שעה, בהמראות ובנחיתות. העומס בשדה הוא אחד המשתנים במודל.
""")

code("""
f = flights.copy()
f["hour"] = il(f["sched"]).dt.hour
per_day = f.groupby([il(f["sched"]).dt.date, "direction"]).size().unstack().mean()
g = f.groupby(["hour", "direction"]).size().unstack(fill_value=0) / f["sched"].dt.date.nunique()
fig, ax = plt.subplots()
w = 0.4
for i, d in enumerate(["D", "A"]):
    ax.bar(g.index + (i - 0.5) * w, g[d], width=w * 0.92, color=DIR_COLOR[d], label=DIR_NAME[d])
ax.set_title("Scheduled flights per hour of day (average day)")
ax.set_xlabel("hour (Israel time)"); ax.set_ylabel("flights"); ax.set_xticks(range(0, 24, 2)); ax.legend()
caption(ax, "Average over the days visible on the board so far (some only partly). Codeshares counted once.")
done()
top = flights["airline_name"].map(clean_name).value_counts().head(8)
rtl("**החברות עם הכי הרבה טיסות בלוח:** " + " · ".join(f"{n} ({c})" for n, c in top.items()))
""")

# ------------------------------------------------------------------ 3 delays
md("""
## 3. כמה טיסות מתעכבות

**עיכוב = הזמן בפועל פחות הזמן המתוכנן, בדקות.** חשוב: בהמראות, "בפועל" בלוח הוא רגע ההמראה מהמסלול (ראו פרק 5), בעוד שהזמן המתוכנן הוא היציאה מהשער. לכן גם טיסה שיצאה בדיוק בזמן תיראה "מאחרת" בזמן ההסעה למסלול, בערך 15–25 דקות.
""")

code("""
fig, axes = plt.subplots(1, 2, figsize=(8, 3.2), sharey=True)
bins = np.arange(-60, 181, 10)
for ax, d in zip(axes, ["D", "A"]):
    x = fin.loc[fin["direction"] == d, "delay_min"].clip(-60, 180)
    ax.hist(x, bins=bins, color=DIR_COLOR[d], edgecolor="white", linewidth=1)
    ax.axvline(x.median(), color=TEXT2, linestyle="--", linewidth=1)
    ax.text(x.median() + 4, ax.get_ylim()[1] * 0.92, f"median {x.median():.0f} min", fontsize=8, color=TEXT2)
    ax.set_title(f"{DIR_NAME[d]} (n={len(x):,})"); ax.set_xlabel("delay (min)")
axes[0].set_ylabel("flights")
caption(axes[0], "Clipped to [-60, 180] min. Departures: 'actual' = takeoff, so taxi time is included.")
done()

s = fin.groupby("direction")["delay_min"]
rtl(f\"\"\"- **המראות:** חציון עיכוב {s.median()['D']:.0f} דקות; {np.mean(fin.query('direction=="D"').delay_min > 30)*100:.0f}% מהטיסות מאחרות ביותר מחצי שעה.
- **נחיתות:** חציון {s.median()['A']:.0f} דקות; {np.mean(fin.query('direction=="A"').delay_min > 30)*100:.0f}% מאחרות ביותר מחצי שעה.\"\"\")
""")

code("""
fin["airline_clean"] = fin["airline_name"].map(clean_name)
k = fin.groupby(["airline_clean", "direction"])["delay_min"].agg(["median", "count"]).unstack()
k = k[(k["count"] >= 8).all(axis=1)].sort_values(("median", "D"))
fig, ax = plt.subplots(figsize=(8, 0.34 * len(k) + 1.4))
y = np.arange(len(k))
ax.hlines(y, k[("median", "A")], k[("median", "D")], color="#cfcfcf", linewidth=2)
for d in ["D", "A"]:
    ax.plot(k[("median", d)], y, "o", color=DIR_COLOR[d], label=DIR_NAME[d], markersize=7, markeredgecolor="white")
ax.set_yticks(y, k.index)
ax.axvline(0, color=TEXT2, linewidth=0.8)
ax.set_title("Median delay by airline and direction")
ax.set_xlabel("median delay (min)"); ax.grid(axis="y", visible=False); ax.legend(loc="lower right", fontsize=8)
caption(ax, "Airlines with at least 8 finished flights in each direction. Few days of data - not a ranking yet.")
done()
""")

# ------------------------------------------------------------------ 4 board knowledge
md("""
## 4. מה הלוח יודע, ומתי

זו השאלה שקובעת אם יש מוצר: הלוח עצמו הוא בעצם התחזית של חברת התעופה. אם הוא כבר מדויק, אין מה להוסיף.
לכל טיסה שהסתיימה בודקים מה הייתה ההערכה בלוח *H* שעות לפני הזמן המתוכנן, ומשווים לעיכוב בפועל.
""")

code("""
t = tl.merge(fin[["fid", "delay_min", "direction"]], left_on="flight_id", right_on="fid")
t["board_delay"] = (t["est"] - t["sched"]).dt.total_seconds() / 60
H = [0, 0.5, 1, 2, 3, 4, 6, 8, 12]
rows = []
for d in ["D", "A"]:
    td = t[t["direction"] == d]
    for h in H:
        s = td[td["poll_ts"] <= td["sched"] - pd.Timedelta(hours=h)].sort_values("poll_ts").groupby("fid").tail(1)
        if len(s) >= 20:
            e = s["board_delay"] - s["delay_min"]
            rows.append(dict(direction=d, h=h, n=len(s), mae=e.abs().mean(), bias=e.mean(),
                             mae_adj=(e - e.median()).abs().mean()))
B = pd.DataFrame(rows)
fig, ax = plt.subplots()
for d in ["D", "A"]:
    b = B[B["direction"] == d]
    ax.plot(b["h"], b["mae"], "-o", color=DIR_COLOR[d], label=f"{DIR_NAME[d]}")
b = B[B["direction"] == "D"]
ax.plot(b["h"], b["mae_adj"], "--o", color=DIR_COLOR["D"], alpha=0.55, label="Departures, constant offset removed")
ax.invert_xaxis()
ax.set_title("Board estimate error vs. hours before scheduled time")
ax.set_xlabel("hours before scheduled time"); ax.set_ylabel("mean absolute error (min)"); ax.set_ylim(bottom=0); ax.legend()
caption(ax, "Error = board's estimated delay at that moment minus the final delay. Points with n >= 20 flights.")
done()
last = B[B["h"] == 0].set_index("direction")
if {"D", "A"} <= set(last.index):
    rtl(f\"\"\"**ממצא:** ברגע האחרון לפני הזמן המתוכנן, הערכת הלוח טועה בממוצע ב-**{last.loc['D','mae']:.0f} דקות בהמראות** וב-**{last.loc['A','mae']:.0f} דקות בנחיתות**.

בהמראות רוב הטעות היא פער קבוע ({last.loc['D','bias']:+.0f} דקות בממוצע): הלוח מציג את זמן היציאה המתוכנן, ובסוף רושם את זמן ההמראה מהמסלול, אחרי ההסעה (פרק 5). אחרי שמורידים את הפער הקבוע נשארת טעות של **{last.loc['D','mae_adj']:.0f} דקות** (הקו המקווקו). את הפער הקבוע קל ללמוד; היתרון האמיתי של המודל ייבחן על השונות שנשארת.\"\"\")
""")

code("""
# How the board's estimate evolved for the most-delayed departures
# Departures the board tracked from >= 3h before departure, most delayed first
seen = tl.groupby("flight_id")["poll_ts"].min()
cand = fin[(fin["direction"] == "D") & (fin["fid"].map(seen) <= fin["sched"] - pd.Timedelta(hours=3))]
ex = cand.nlargest(4, "delay_min")
fig, ax = plt.subplots()
for (_, r), c in zip(ex.iterrows(), [BLUE, ORANGE, AQUA, "#f2a600"]):
    g = tl[(tl["flight_id"] == r["fid"]) & (tl["poll_ts"] <= r["sched"] + pd.Timedelta(minutes=r["delay_min"]))].sort_values("poll_ts")
    hrs = (g["poll_ts"] - r["sched"]).dt.total_seconds() / 3600
    est = (g["est"] - g["sched"]).dt.total_seconds() / 60
    ax.step(list(hrs) + [r["delay_min"] / 60], list(est) + [est.iloc[-1]], where="post", color=c,
            label=f"{r['codes'][0]}: final {r['delay_min']:.0f} min")
    ax.plot(r["delay_min"] / 60, r["delay_min"], "o", color=c, markersize=8, markeredgecolor="white")
ax.axvline(0, color=TEXT2, linewidth=0.8)
ax.set_title("What the board showed before departure - most delayed departures")
ax.set_xlabel("hours relative to scheduled time (0 = scheduled)"); ax.set_ylabel("delay shown on board (min)"); ax.legend(fontsize=8)
caption(ax, "Line = delay shown on the board at each poll. Dot = final delay (at the actual takeoff time).")
done()
""")

# ------------------------------------------------------------------ 5 adsb
md("""
## 5. אימות מול נתוני המטוסים (ADS-B)

מטוסים משדרים את המיקום, הגובה והמהירות שלהם. כשמזהים במיקומים רגע של המראה מנתב״ג ומחברים אותו לטיסה בלוח, אפשר לבדוק מה בדיוק הלוח מודד.
""")

code("""
import adsb
st = adsb.spoof_filter(adsb.load_states())
ev = adsb.detect_events(st)
lk = adsb.link_tails(st, flights, events=ev)
tk = ev[(ev["event"] == "takeoff") & (ev["airport"] == "LLBG")]
m = lk.merge(tk[["icao24", "time", "precision_min"]], on="icao24").merge(
    flights.assign(fid=flights["flight_ids"].str[0])[["fid", "sched", "est", "direction", "is_final"]], on="fid")
m = m[(m["direction"] == "D") & m["is_final"]]
m = m[(m["time"] - m["est"]).abs() < pd.Timedelta(hours=2)]
if len(m):
    m["ADS-B takeoff vs board 'actual' (min)"] = ((m["time"] - m["est"]).dt.total_seconds() / 60).round(1)
    show = m[["matched_code", "callsign", "ADS-B takeoff vs board 'actual' (min)", "precision_min"]].rename(
        columns={"matched_code": "flight", "precision_min": "ADS-B precision (min)"})
    display(show.reset_index(drop=True))
    rtl(f"**ממצא:** ב-{(show.iloc[:,2].abs() <= 2).sum()} מתוך {len(show)} טיסות, זמן ההמראה לפי המטוס עצמו נמצא בטווח של שתי דקות מהזמן \\"בפועל\\" בלוח. כלומר, הלוח מדווח זמן המראה מהמסלול, ולא יציאה מהשער.")
else:
    rtl("עוד אין מספיק נתוני מיקום מקושרים.")
""")

# ------------------------------------------------------------------ 6 propagation
md("""
## 6. עיכוב שמתגלגל: המטוס המגיע

מטוס שנוחת באיחור ממריא באיחור. מרשימות OpenSky לומדים אילו טיסות הן "זוג" של אותו מטוס (למשל LH680 נוחת, והמטוס ממריא כ-LH681), ומשווים בין העיכוב בנחיתה לעיכוב בהמראה שאחריה.
""")

code("""
import rotations
tu = rotations.turnarounds(rotations.load_os_flights())
x = fin.explode("codes"); x["code"] = x["codes"].map(rotations._norm_code); x["day"] = x["sched"].dt.floor("D")
tu["day"] = tu["avail"].dt.floor("D") - pd.Timedelta(days=1)
a = x[x["direction"] == "A"][["code", "day", "delay_min"]]
d = x[x["direction"] == "D"][["code", "day", "delay_min"]]
P = tu.merge(a, left_on=["in_code", "day"], right_on=["code", "day"]).merge(
    d, left_on=["out_code", "day"], right_on=["code", "day"], suffixes=("_in", "_out")).drop_duplicates(["icao24", "in_code"])
if len(P) >= 10:
    fig, ax = plt.subplots(figsize=(5.5, 4.2))
    ax.scatter(P["delay_min_in"], P["delay_min_out"], s=40, color=BLUE, edgecolor="white", linewidth=1.5, alpha=0.85)
    lim = [min(P[["delay_min_in", "delay_min_out"]].min().min(), -10) - 5, P[["delay_min_in", "delay_min_out"]].max().max() + 10]
    ax.plot(lim, lim, color=TEXT2, linewidth=0.8, linestyle="--")
    ax.set_xlim(lim); ax.set_ylim(lim)
    r = P[["delay_min_in", "delay_min_out"]].corr().iloc[0, 1]
    ax.set_title(f"Inbound arrival delay vs. next departure delay (r = {r:.2f})")
    ax.set_xlabel("inbound arrival delay (min)"); ax.set_ylabel("outbound departure delay (min)")
    caption(ax, f"{len(P)} same-aircraft turnarounds at TLV (OpenSky + IAA board). Dashed: equal delay.")
    done()
    rtl(f\"\"\"**ממצא:** מתאם של **{r:.2f}** בין העיכוב של המטוס המגיע לעיכוב ההמראה הבאה שלו, על {len(P)} סבבים.
בזמן חיזוי, ההערכה של הלוח לנחיתה של המטוס המגיע זמינה שעות לפני ההמראה. זה המשתנה `rot_in_delay` במודל.\"\"\")
else:
    rtl("עוד אין מספיק סבבים מזוהים.")
""")

# ------------------------------------------------------------------ 7 weather
md("""
## 7. מזג אוויר

מזג האוויר בנתב״ג לפי דיווחי ה-METAR (רוח ומשבים), לצד העיכוב הממוצע בהמראות באותה שעה.
""")

code("""
mt = load_metar()
dep = fin[fin["direction"] == "D"].copy()
dep["hour"] = dep["sched"].dt.floor("h")
hourly = dep.groupby("hour")["delay_min"].median()
hourly = hourly[hourly.index >= mt["obs_time"].min().floor("h")]
fig, axes = plt.subplots(2, 1, figsize=(8, 4.4), sharex=True)
axes[0].plot(mt["obs_time"], mt["wspd"], color=AQUA, label="wind")
if mt["wgst"].notna().any():
    axes[0].plot(mt["obs_time"], mt["wgst"], "o", color=ORANGE, label="gusts")
    axes[0].legend(fontsize=8)
axes[0].set_ylabel("wind (knots)"); axes[0].set_title("Wind at TLV and hourly median departure delay")
axes[1].bar(hourly.index, hourly.values, width=0.035, color=BLUE); time_axis(axes[1])
axes[1].set_ylabel("median delay (min)")
caption(axes[1], "Few days of data - this is a look at the signal, not evidence of an effect yet.")
done()
""")

# ------------------------------------------------------------------ 8 model
md("""
## 8. המודל

לכל טיסה ולכל אופק (24, 6, 2 ושעה לפני) נבנים משתנים **רק ממה שהיה ידוע באותו רגע**: הערכת הלוח, הערכת הלוח לטיסה של המטוס המגיע, עיכובים בשדה בשעתיים האחרונות, עומס, מזג אוויר ותחזית, היסטוריה של החברה והמסלול.
שלושה מודלי Gradient Boosting (scikit-learn, LightGBM, XGBoost) מושווים לשלושה רפים, כשהעיקרי הוא **הלוח עצמו**. החלוקה לאימון ובדיקה היא לפי זמן, ו-67 בדיקות אוטומטיות מוודאות שאין דליפת מידע מהעתיד.
""")

code("""
import evaluate
rows, notes = [], []
from features import build
for h in [24, 6, 2, 1]:
    r, err = evaluate.run_horizon(flights, tl, h, 0.3)
    if err:
        notes.append(f"אופק {'של שעה' if h == 1 else f'{h:g} שעות'}: {len(build(flights, tl, h))} טיסות"); continue
    res, info, _ = r
    rows.append(res)
if rows:
    R = pd.concat(rows).reset_index().rename(columns={"index": "method"})
    keep = ["B2 board", "B3 board+offset"] + [m for m in ["HGB", "LGBM", "XGB"] if m in set(R["method"])]
    P_ = R[R["method"].isin(keep)].pivot_table(index="horizon_h", columns="method", values="MAE").sort_index(ascending=False)
    fig, ax = plt.subplots()
    cols = {"B2 board": "#b3b3b3", "B3 board+offset": TEXT2, "HGB": BLUE, "LGBM": ORANGE, "XGB": AQUA}
    w = 0.8 / len(P_.columns)
    for i, c in enumerate(P_.columns):
        ax.bar(np.arange(len(P_)) + i * w, P_[c], width=w * 0.92, color=cols.get(c, BLUE), label=c)
    ax.set_xticks(np.arange(len(P_)) + w * (len(P_.columns) - 1) / 2, [f"{h:g}h" for h in P_.index])
    ax.set_title("Model vs. board: mean absolute error on the test period")
    ax.set_xlabel("hours before scheduled time"); ax.set_ylabel("MAE (min)"); ax.legend(fontsize=8, ncol=3)
    caption(ax, "Time-based split: train on earlier days, test on later ones. Grey = baselines from the board.")
    done()
    display(R.round(1))
    Rb = R.set_index(["horizon_h", "method"])["MAE"]
    lines = []
    for h in sorted(R["horizon_h"].unique(), reverse=True):
        best = min(Rb[h][m] for m in ["HGB", "LGBM", "XGB"] if m in Rb[h])
        b3 = Rb[h]["B3 board+offset"]
        verdict = "המודל טוב יותר" if best < b3 - 0.5 else ("תיקו" if abs(best - b3) <= 0.5 else "הלוח עם תיקון קבוע טוב יותר")
        lines.append(f"- **{'שעה' if h == 1 else f'{h:g} שעות'} לפני:** מודל {best:.1f} דקות · לוח עם תיקון קבוע {b3:.1f} דקות → {verdict}")
    rtl("**השוואה מול הרף האמיתי** (הלוח + תיקון קבוע שנלמד מהאימון):\\n" + "\\n".join(lines))
else:
    rtl("**המודל עוד לא רץ על דאטה אמיתי.** כדי להשוות באופן הוגן צריך לפחות 250 טיסות מתויגות לכל אופק, עם הפרדה בזמן בין אימון לבדיקה. כרגע יש: " +
        " · ".join(notes) + ".\\n\\nהקוד מוכן ונבדק על דאטה מדומה (ראו `tests/`). התוצאות יופיעו כאן אוטומטית כשיצטבר מספיק דאטה.")
""")

# ------------------------------------------------------------------ 9 conclusions
md("""
## 9. מסקנות ביניים ומה הלאה

- **הלוח מודד המראה, לא יציאה מהשער.** "עיכוב" בהמראות כולל את ההסעה למסלול, ולכן צריך להגדיר את מטרת החיזוי בזהירות.
- **הלוח אופטימי מדי, גם ברגע האחרון.** יש פער גדול ועקבי בין ההערכה בלוח לבין מה שקורה בפועל — הזדמנות למודל.
- **עיכוב מתגלגל ממטוס למטוס,** ואפשר לראות אותו מראש דרך ההערכה של הלוח לטיסה המגיעה.

**הבא בתור:** הרצת המודל על כמה ימים של דאטה אמיתי והשוואה ללוח בכל אופק; הורדת היסטוריה של חודשים מ-OpenSky (כשגישת המחקר תאושר); חיבור טיסות של חברות שסימני הקריאה שלהן כוללים אותיות (Wizz, Ryanair, easyJet).

*כל המספרים במחברת מחושבים מחדש בכל ריצה. בשלב הזה מדובר בימים ספורים של דאטה, ולכן הממצאים הם כיוון ולא הוכחה.*
""")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"] = {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
                  "language_info": {"name": "python"}}
nbf.write(nb, OUT)
print(f"wrote {OUT} ({len(cells)} cells)")
