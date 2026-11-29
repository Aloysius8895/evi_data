"""Oklahoma USDM D2+ weekly change vs. PRISM state-mean weekly precipitation.
Usage: python -I scripts/backtest.py <sources_dir> <out_csv>
USDM week for map date T (Tuesday) = PRISM days T-6..T (a PRISM day ends 12:00 UTC on its date).
"""
import csv, json, sys, datetime
sys.stdout.reconfigure(encoding="utf-8")
src, out = sys.argv[1], sys.argv[2]
rows = list(csv.DictReader(open(f"{src}/usdm_ok_state_pctarea_cumulative.csv", encoding="utf-8-sig")))
rows.sort(key=lambda r: r["MapDate"])
pr = json.load(open(f"{src}/acis_prism_ok_state_daily_pcpn_19991201_20261127.json"))["data"]
mean = {r[0]: r[1].get("OK") for r in pr}
mx = {r[0]: r[2].get("OK") for r in pr}
def d(s): return datetime.date(int(s[:4]), int(s[4:6]), int(s[6:]))
weeks = []
for a, b in zip(rows, rows[1:]):
    T = d(b["MapDate"])
    assert (T - d(a["MapDate"])).days == 7
    days = [(T - datetime.timedelta(days=k)).isoformat() for k in range(6, -1, -1)]
    if any(mean.get(x) is None for x in days):
        continue
    wk_mean = sum(mean[x] for x in days)
    wk_max_day = max(mx[x] for x in days)
    prev, cur = float(a["D2"]), float(b["D2"])
    weeks.append(dict(map_date=b["MapDate"], prev_d2plus=prev, d2plus=cur, change=round(cur - prev, 2),
                      prism_week_mean_in=round(wk_mean, 4), prism_max_cell_day_in=round(wk_max_day, 3)))
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(weeks[0].keys()) + ["source"])
    w.writeheader()
    for x in weeks:
        w.writerow({**x, "source": "USDM StateStatistics API aoi=40 statisticsType=1 (D2 column = D2-D4 cumulative %); ACIS GridData grid 21 (PRISM) state_mean/state_max pcpn, sum of 7 daily values ending on map date"})
print("weeks", len(weeks), weeks[0]["map_date"], weeks[-1]["map_date"])
def summ(sel, label):
    n = len(sel)
    if not n: print(label, "n=0"); return
    dn = [x for x in sel if x["change"] < -0.13]
    small = [x for x in sel if -0.13 <= x["change"] < 0]
    z = [x for x in sel if x["change"] == 0]
    up = [x for x in sel if x["change"] > 0]
    print(f"{label}: n={n} | fall>0.13: {len(dn)} ({len(dn)/n:.1%}) | fall<=0.13: {len(small)} | zero: {len(z)} ({len(z)/n:.1%}) | rise: {len(up)} ({len(up)/n:.1%}) | not below prev-0.13: {n-len(dn)} ({(n-len(dn))/n:.1%})")
    return dn
for lo in (20, 40):
    base = [x for x in weeks if x["prev_d2plus"] >= lo]
    summ(base, f"prev>={lo} all")
    for thr in (0.01, 0.02, 0.05, 0.10, 0.25):
        dn = summ([x for x in base if x["prism_week_mean_in"] <= thr], f"prev>={lo}, wk mean<={thr}")
    for a_, b_ in ((0.10, 0.25), (0.25, 0.5), (0.5, 1.0), (1.0, 99)):
        summ([x for x in base if a_ < x["prism_week_mean_in"] <= b_], f"prev>={lo}, wk mean ({a_},{b_}]")
print("--- dry weeks (mean<=0.05, prev>=20) with fall>0.13:")
for x in weeks:
    if x["prev_d2plus"] >= 20 and x["prism_week_mean_in"] <= 0.05 and x["change"] < -0.13: print(x)
print("--- last 8 weeks"); [print(x) for x in weeks[-8:]]
