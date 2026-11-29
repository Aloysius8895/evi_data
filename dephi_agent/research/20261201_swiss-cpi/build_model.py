"""Swiss CPI (LIK) November 2026: threshold, petroleum-product effect, analog-year check.

Inputs (all in ./sources, retrieved 2026-11-26):
  bfs_su-d-05.02.66_lik_detail_index_retrieved20261126.xlsx   BFS LIK detail table, Dec 2025 = 100
  bfs_su-d-05.02.91_energy_avg_prices_retrieved20261126.xlsx  BFS LIK average energy prices
  heizoel24_ch_daily_quotes_retrieved20261126.csv             HeizOel24 daily CH heating-oil quote
  tcs_benzinpreise-schweiz_retrieved20261126.html             TCS table of average pump prices 2026

Output: <out_csv> (default ../../submissions/20261126_swiss-cpi/swiss_cpi_nov2026_working.csv)

Run: python -I build_model.py [out_csv]
"""
import csv
import html as htmlmod
import itertools
import os
import re
import statistics
import sys
from datetime import date

import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "sources")
OUT = (sys.argv[1] if len(sys.argv) > 1 else
       os.path.join(HERE, "..", "..", "submissions", "20261126_swiss-cpi", "swiss_cpi_nov2026_working.csv"))

ROWS = []  # (section, key, value, note)


def out(section, key, value, note=""):
    ROWS.append((section, key, value, note))


for k, u in (
    ("BFS LIK detail table su-d-05.02.66 (Dec 2025=100), published 2026-11-03",
     "https://dam-api.bfs.admin.ch/hub/api/dam/assets/36970582/master"),
    ("BFS LIK press release Oct 2026 (PDF), 2026-11-03",
     "https://dam-api.bfs.admin.ch/hub/api/dam/assets/36894294/master"),
    ("BFS LIK average energy prices su-d-05.02.91", "https://dam-api.bfs.admin.ch/hub/api/dam/assets/36970598/master"),
    ("BFS LIK Methodische Grundlagen (Dec 2020=100), 2022, p.15: petroleum priced on a fixed day at the start and in the middle of the month",
     "https://dam-api.bfs.admin.ch/hub/api/dam/assets/20984927/master"),
    ("TCS average pump prices 2026 table",
     "https://www.tcs.ch/de/camping-reisen/reiseinformationen/wissenswertes/fahrkosten-gebuehren/benzinpreise-schweiz.php"),
    ("AWP via cash.ch 2026-11-06: BF95 -12 Rp, diesel -6 Rp within the week to 06.11",
     "https://www.cash.ch/news/benzinpreis-in-der-schweiz-sinkt-wieder-unter-2-franken-983271"),
    ("HeizOel24 daily CH heating-oil quote (one article per weekday; URLs in section H)", "https://www.heizoel24.ch/news"),
    ("BWO reference rate 1.25% unchanged, 2026-09-01", "https://www.admin.ch/de/newnsb/Ozmbl-Ca5Ee4"),
):
    out("0_sources", k, "", u)


# ---------------------------------------------------------------- BFS detail table
wb = openpyxl.load_workbook(os.path.join(SRC, "bfs_su-d-05.02.66_lik_detail_index_retrieved20261126.xlsx"),
                            read_only=True, data_only=True)


def sheet_rows(name):
    rows = list(wb[name].iter_rows(values_only=True))
    hdr = rows[3]
    col = {(d.strftime("%Y-%m") if hasattr(d, "strftime") else d): i for i, d in enumerate(hdr)}
    by_code, order, seen = {}, [], set()
    for r in rows[4:]:
        if not r[0]:
            continue
        if r[0] in by_code and str(r[0]).startswith("100_"):
            continue  # second listing of the main groups
        by_code[r[0]] = r
        if str(r[0]).startswith("100_") and r[0] not in seen:
            order.append(r[0])
            seen.add(r[0])
    return col, by_code, order


COL, IDX, ORDER = sheet_rows("INDEX_m")
COLY, YOY, _ = sheet_rows("VAR_m-12")


def ix(code, ym):
    v = IDX[code][COL[ym]]
    return float(v) if isinstance(v, (int, float)) else None


def w(code):
    return float(IDX[code][13])


TOT, OIL, EXOIL, RENT = "100_100", "112_101", "112_102", "113_101"
HEIZOEL, BENZIN, DIESEL = "100_4541", "100_7253", "100_7251"
RENT_LEAVES = ["100_4102", "100_4202"]  # rent index + imputed rent = special aggregate 'Wohnungsmiete'

# --- A. threshold and rounding rule
i_nov25, i_oct26 = ix(TOT, "2025-11"), ix(TOT, "2026-10")
i_req = i_nov25 * 1.0155
mm_req = (i_req / i_oct26 - 1) * 100
out("A_threshold", "LIK total Nov 2025 (Dec 2025=100)", i_nov25, "BFS su-d-05.02.66 INDEX_m")
out("A_threshold", "LIK total Oct 2026", i_oct26, "BFS su-d-05.02.66 INDEX_m")
out("A_threshold", "Oct 2026 y/y unrounded %", round((i_oct26 / ix(TOT, "2025-10") - 1) * 100, 4), "published +1.5")
out("A_threshold", "Nov 2026 index needed for y/y >= 1.55% (prints 1.6)", round(i_req, 4), "= Nov2025 x 1.0155")
out("A_threshold", "Nov 2026 m/m needed %", round(mm_req, 4), "")
out("A_threshold", "Nov 2025 m/m %", round((i_nov25 / ix(TOT, "2025-10") - 1) * 100, 4), "")
out("A_threshold", "Nov 2026 y/y if m/m repeats Nov 2025 %",
    round((i_oct26 * i_nov25 / ix(TOT, "2025-10") / i_nov25 - 1) * 100, 4), "")
ok = 0
months = [f"{y}-{m:02d}" for y in (2024, 2025, 2026) for m in range(1, 13)]
months = [m for m in months if "2024-11" <= m <= "2026-10"]
for m in months:
    prev = f"{int(m[:4]) - 1}{m[4:]}"
    calc = (ix(TOT, m) / ix(TOT, prev) - 1) * 100
    pub = YOY[TOT][COLY[m]]
    match = round(calc + 1e-9, 1) == round(float(pub), 1)
    ok += match
    out("A_rounding_check", m, round(calc, 4), f"published {pub}; match={match}")
out("A_rounding_check", "months where round(unrounded y/y,1) = published", f"{ok}/{len(months)}", "")

# --- B. Oct 2026 effective shares (w x I_Oct / I_total_Oct)
def share(code):
    """Share of the Oct 2026 total (fraction): weight(%)/100 x item index / total index."""
    return w(code) / 100 * ix(code, "2026-10") / i_oct26


for c in (HEIZOEL, BENZIN, DIESEL, OIL, RENT):
    out("B_oct2026_share", IDX[c][6], round(share(c) * 100, 4),
        f"weight {w(c)} x index {ix(c, '2026-10')} / {i_oct26}")
out("B_oct2026_share", "check: 0.02099*Oil + 0.97901*ExOil = total",
    round(w(OIL) / 100 * ix(OIL, "2026-10") + w(EXOIL) / 100 * ix(EXOIL, "2026-10"), 4), f"total {i_oct26}")

# ---------------------------------------------------------------- petroleum prices
# BFS average prices (by-product of LIK collection)
wb2 = openpyxl.load_workbook(os.path.join(SRC, "bfs_su-d-05.02.91_energy_avg_prices_retrieved20261126.xlsx"),
                             read_only=True, data_only=True)
avg = {}
for r in wb2["Monat - Mois"].iter_rows(values_only=True):
    if r and hasattr(r[0], "year") and r[0].year == 2026 and r[21] is not None:
        avg[r[0].strftime("%Y-%m")] = {"HO_1501_3000": r[14], "HO_3001_6000": r[15],
                                       "BF95": r[21], "Diesel": r[23]}
for m in sorted(avg):
    out("C_bfs_avg_prices", m, "", "; ".join(f"{k}={v}" for k, v in avg[m].items()))

# TCS table (parse from saved page)
t = open(os.path.join(SRC, "tcs_benzinpreise-schweiz_retrieved20261126.html"), encoding="utf-8", errors="replace").read()
s = re.sub(r"<script.*?</script>", "", t, flags=re.S)
s = htmlmod.unescape(re.sub(r"<[^>]+>", " ", s))
s = re.sub(r"\s+", " ", s)
seg = s[s.find("Entwicklung des durchschnittlichen Benzinpreises im 2026"):]
seg = seg[:seg.find("Datum 01.01.2026")]
tcs = [(f"{m[2]}-{m[1]}-{m[0]}", float(m[3]), float(m[4]), float(m[5]))
       for m in re.findall(r"(\d\d)\.(\d\d)\.(2026) (\d\.\d\d) (\d\.\d\d) (\d\.\d\d)", seg)]
for d, b95, b98, dsl in tcs:
    out("C_tcs_readings", d, "", f"BF95={b95}; BF98={b98}; Diesel={dsl}")
T = {d: (b95, dsl) for d, b95, _, dsl in tcs}
for m in ("2026-08", "2026-09", "2026-10"):
    vals = [v for d, v in T.items() if d.startswith(m)]
    out("C_tcs_vs_bfs_level", m, "", f"TCS mean BF95 {statistics.mean(v[0] for v in vals):.3f} vs BFS {avg[m]['BF95']}; "
        f"TCS mean diesel {statistics.mean(v[1] for v in vals):.3f} vs BFS {avg[m]['Diesel']}")

# Nov fixed-day bounds. BFS collects petroleum products on a fixed day at the beginning
# and one in the middle of the month (Methodische Grundlagen LIK, BFS 2022, p.15).
# Early-Nov day lies between the level one week before 06.11 (AWP/cash.ch 06.11: BF95 -12 Rp,
# diesel -6 Rp within a week) and the 06.11 TCS reading; mid-Nov day between 11.11 and 18.11.
tcs_oct_b95 = statistics.mean([T["2026-10-04"][0], T["2026-10-23"][0]])
tcs_oct_dsl = statistics.mean([T["2026-10-04"][1], T["2026-10-23"][1]])
early_b95 = (T["2026-11-06"][0], T["2026-11-06"][0] + 0.12)
early_dsl = (T["2026-11-06"][1], T["2026-11-06"][1] + 0.06)
mid_b95 = (T["2026-11-18"][0], T["2026-11-11"][0])
mid_dsl = (T["2026-11-18"][1], T["2026-11-11"][1])
fuel = {}
for name, e, mdd, base in (("BF95", early_b95, mid_b95, tcs_oct_b95), ("Diesel", early_dsl, mid_dsl, tcs_oct_dsl)):
    lo = (e[0] + mdd[0]) / 2 / base - 1
    hi = (e[1] + mdd[1]) / 2 / base - 1
    fuel[name] = {"low": lo, "central": (lo + hi) / 2, "high": hi}
    out("C_fuel_nov_vs_oct", name, "", f"Oct TCS base {base:.3f}; Nov low {lo*100:.2f}% / central {(lo+hi)/2*100:.2f}% / high {hi*100:.2f}%")

# heating oil: HeizOel24 daily national average (CHF/100 l, 3000 l)
ho = {}
with open(os.path.join(SRC, "heizoel24_ch_daily_quotes_retrieved20261126.csv"), encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        ho[r["date"]] = float(r["ch_chf_per_100l"])
        out("H_heizoel24_daily", r["date"], r["ch_chf_per_100l"], r["url"])


def workdays(ym):
    return sorted(d for d in ho if d.startswith(ym))


def rule_value(ym, k_early, mid_day):
    days = workdays(ym)
    early = days[k_early]
    mids = [d for d in days if int(d[8:]) >= mid_day]
    return (ho[early] + ho[mids[0]]) / 2, early, mids[0]


bfs_ho_mm = {m: (ix(HEIZOEL, m) / ix(HEIZOEL, p) - 1) for m, p in
             (("2026-09", "2026-08"), ("2026-10", "2026-09"))}
rules = []
for k_early, mid_day in itertools.product(range(3), range(12, 17)):
    vals = {m: rule_value(m, k_early, mid_day) for m in ("2026-08", "2026-09", "2026-10", "2026-11")}
    mm = {m: vals[m][0] / vals[p][0] - 1 for m, p in
          (("2026-09", "2026-08"), ("2026-10", "2026-09"), ("2026-11", "2026-10"))}
    err = ((mm["2026-09"] - bfs_ho_mm["2026-09"]) ** 2 + (mm["2026-10"] - bfs_ho_mm["2026-10"]) ** 2) ** 0.5
    rules.append((err, k_early, mid_day, mm, vals))
rules.sort(key=lambda x: x[0])
for err, k, md, mm, vals in rules:
    out("C_heating_oil_rules", f"early=workday#{k+1}, mid=first workday>= {md}th",
        round(mm["2026-11"] * 100, 2),
        f"Nov days {vals['2026-11'][1]},{vals['2026-11'][2]}; fit Sep {mm['2026-09']*100:.2f}% vs BFS "
        f"{bfs_ho_mm['2026-09']*100:.2f}%, Oct {mm['2026-10']*100:.2f}% vs BFS {bfs_ho_mm['2026-10']*100:.2f}%; rms err {err*100:.2f}pp")
ho_all = [r[3]["2026-11"] for r in rules]
ho_best5 = [r[3]["2026-11"] for r in rules[:5]]
heat = {"low": min(ho_all), "central": statistics.median(ho_best5), "high": max(ho_all)}
out("C_heating_oil_nov_vs_oct", "range over 15 day rules (min/median best-5 fit/max) %", "",
    f"{heat['low']*100:.2f} / {heat['central']*100:.2f} / {heat['high']*100:.2f}")

# --- D. petroleum contribution to Nov m/m (pp)
oil_mm, oil_pp = {}, {}
for sc in ("high", "central", "low"):
    r = {HEIZOEL: heat[sc], BENZIN: fuel["BF95"][sc], DIESEL: fuel["Diesel"][sc]}
    pp = sum(share(c) * r[c] for c in r) * 100
    oil_nov = sum(w(c) * ix(c, "2026-10") * (1 + r[c]) for c in r) / w(OIL)
    oil_mm[sc], oil_pp[sc] = r, pp
    exoil_req = (i_req - w(OIL) / 100 * oil_nov) / (w(EXOIL) / 100)
    out("D_oil_contribution", f"scenario {sc}", round(pp, 4),
        f"heating oil {r[HEIZOEL]*100:.2f}%, petrol {r[BENZIN]*100:.2f}%, diesel {r[DIESEL]*100:.2f}%; "
        f"ex-oil m/m needed {(exoil_req / ix(EXOIL, '2026-10') - 1) * 100:.3f}%")

# ---------------------------------------------------------------- E. analog years (2026 basket)
parent = {}
stack = []
for code in ORDER:
    lvl = IDX[code][3]
    while stack and IDX[stack[-1]][3] >= lvl:
        stack.pop()
    parent[code] = stack[-1] if stack else None
    stack.append(code)
leaves = [c for c in ORDER if IDX[c][2] == 4]


def leaf_mm(code, y):
    c = code
    while c:
        a, b = ix(c, f"{y}-10"), ix(c, f"{y}-11")
        if a and b:
            return b / a - 1, c
        c = parent[c]
    return None, None


def exoil_yoy_oct(y):
    return (ix(EXOIL, f"{y}-10") / ix(EXOIL, f"{y-1}-10") - 1) * 100


trend26 = exoil_yoy_oct(2026)
RENT_SC = {"rent_hist": None, "rent+0.22": 0.0022, "rent+0.45": 0.0045, "rent+0.70": 0.0070}
results = []
for y in range(2008, 2026):
    base = {c: leaf_mm(c, y) for c in leaves}
    pure = sum(share(c) * base[c][0] for c in leaves) * 100
    actual = (ix(TOT, f"{y}-11") / ix(TOT, f"{y}-10") - 1) * 100
    out("E_analog_reweight_check", str(y), round(pure, 4), f"actual published-basket m/m {actual:.4f}")
    for sc, rpp in oil_pp.items():
        for rs, rv in RENT_SC.items():
            for trend in (False, True):
                mm = 0.0
                for c in leaves:
                    if c in (HEIZOEL, BENZIN, DIESEL):
                        r = oil_mm[sc][c]
                    elif c in RENT_LEAVES and rv is not None:
                        r = rv
                    else:
                        r = base[c][0]
                        if trend:
                            r -= (exoil_yoy_oct(y) - trend26) / 1200
                    mm += share(c) * r
                yoy = (i_oct26 * (1 + mm) / i_nov25 - 1) * 100
                results.append((y, sc, rs, trend, mm * 100, yoy))
with open(OUT, "w", newline="", encoding="utf-8") as fh:
    wr = csv.writer(fh)
    wr.writerow(["section", "key", "value", "note"])
    for r in ROWS:
        if not r[0].startswith("H_"):
            wr.writerow(r)
    wr.writerow([])
    wr.writerow(["E_analog_scenarios", "analog_year", "oil_scenario", "rent_scenario", "trend_adjusted",
                 "nov_mm_pct", "nov_yoy_pct", "prints"])
    for y, sc, rs, tr, mm, yoy in results:
        wr.writerow(["E_analog_scenarios", y, sc, rs, tr, round(mm, 4), round(yoy, 4), round(yoy + 1e-9, 1)])

# ---------------------------------------------------------------- summary
print(f"threshold: Nov index >= {i_req:.4f}; m/m >= {mm_req:.4f}%")
for k, v in oil_pp.items():
    print(f"oil contribution {k}: {v:.4f} pp")
print(f"heating oil Nov vs Oct: {heat}")
print(f"fuel: {fuel}")


def count(filter_fn):
    sel = [r for r in results if filter_fn(r)]
    hit = sum(1 for r in sel if round(r[5] + 1e-9, 1) >= 1.6)
    return hit, len(sel)


for years, label in ((range(2008, 2026), "2008-2025"), (range(2016, 2026), "2016-2025"), (range(2021, 2026), "2021-2025")):
    for sc in ("high", "central", "low"):
        for rs in RENT_SC:
            for tr in (False, True):
                h, n = count(lambda r: r[0] in years and r[1] == sc and r[2] == rs and r[3] == tr)
                print(f"{label} oil={sc:7s} {rs:10s} trend={tr!s:5s}: {h}/{n} analog years print >= 1.6")
h, n = count(lambda r: True)
print(f"all variants: {h}/{n}")
for lo_y, hi_y in ((2016, 2025), (2008, 2015), (2008, 2025)):
    sel = [r for r in results if lo_y <= r[0] <= hi_y]
    hit = [r for r in sel if round(r[5] + 1e-9, 1) >= 1.6]
    print(f"{lo_y}-{hi_y}: {len(hit)}/{len(sel)} variants print >= 1.6; Nov y/y range "
          f"{min(r[5] for r in sel):.2f}..{max(r[5] for r in sel):.2f}; hits: "
          f"{sorted(set((r[0], r[1], r[2], r[3]) for r in hit))[:12]}")
# pure analog (historical petroleum and rent changes, 2026 basket)
for lo_y, hi_y in ((2016, 2025), (2008, 2025)):
    pure = []
    for y in range(lo_y, hi_y + 1):
        mm = sum(share(c) * leaf_mm(c, y)[0] for c in leaves) * 100
        pure.append((y, mm))
    print(f"pure analog {lo_y}-{hi_y}: {sum(1 for _, m in pure if m >= mm_req)}/{len(pure)} years with m/m >= {mm_req:.3f}")
# gas sensitivity: add a uniform Nov 2026 gas tariff change on top of each 2016-2025 variant
gas_share = share("100_4521")
for g in (0.05, 0.10):
    sel = [r for r in results if 2016 <= r[0] <= 2025]
    best = max(r[5] + gas_share * g * 100 * i_oct26 / i_nov25 for r in sel)
    hits = sum(1 for r in sel if round(r[5] + gas_share * g * 100 * i_oct26 / i_nov25 + 1e-9, 1) >= 1.6)
    out("G_gas_sensitivity", f"gas +{g*100:.0f}% in Nov 2026 (share {gas_share*100:.3f}%)", round(best, 4),
        f"max Nov y/y over 2016-2025 variants; {hits}/{len(sel)} variants print >= 1.6")
    print(f"gas +{g*100:.0f}%: max y/y {best:.3f}, {hits}/{len(sel)} variants >= 1.6 (2016-2025)")
# summary ranges written to CSV
for sc in ("high", "central", "low"):
    for rs in RENT_SC:
        for tr in (False, True):
            sel = [r for r in results if 2016 <= r[0] <= 2025 and r[1] == sc and r[2] == rs and r[3] == tr]
            out("E_summary_2016_2025", f"oil={sc} {rs} trend={tr}",
                f"{min(r[5] for r in sel):.2f}..{max(r[5] for r in sel):.2f}",
                f"{sum(1 for r in sel if round(r[5] + 1e-9, 1) >= 1.6)}/10 years print >= 1.6")
for lo_y, hi_y in ((2016, 2025), (2008, 2015)):
    sel = [r for r in results if lo_y <= r[0] <= hi_y]
    out("E_summary_counts", f"{lo_y}-{hi_y}", f"{sum(1 for r in sel if round(r[5] + 1e-9, 1) >= 1.6)}/{len(sel)}",
        f"variants printing >= 1.6; y/y range {min(r[5] for r in sel):.2f}..{max(r[5] for r in sel):.2f}")
for y in range(2008, 2026):
    mm = sum(share(c) * leaf_mm(c, y)[0] for c in leaves) * 100
    out("E_pure_analog", str(y), round(mm, 4), f">= threshold {mm_req:.3f}: {mm >= mm_req}")
# item-level November history for the items cited in the note
for c in ("100_9803", "100_11502", "100_3", HEIZOEL, BENZIN, DIESEL, "100_4521"):
    for y in range(2008, 2026):
        a, b = ix(c, f"{y}-10"), ix(c, f"{y}-11")
        if a and b:
            out("F_item_nov_history", f"{IDX[c][6]} {y}", round((b / a - 1) * 100, 3), "Oct->Nov m/m %")
for a_, b_ in (("2025-08", "2025-11"), ("2025-11", "2026-02"), ("2026-02", "2026-05"), ("2026-05", "2026-08")):
    out("F_rent_quarterly", f"Wohnungsmiete {a_}->{b_}", round((ix(RENT, b_) / ix(RENT, a_) - 1) * 100, 3), "%")
# published ex-oil November m/m history
for y in range(2008, 2026):
    out("F_exoil_nov_history", str(y), round((ix(EXOIL, f"{y}-11") / ix(EXOIL, f"{y}-10") - 1) * 100, 4),
        f"rent {(ix(RENT, f'{y}-11') / ix(RENT, f'{y}-10') - 1) * 100:.3f}%; total {(ix(TOT, f'{y}-11') / ix(TOT, f'{y}-10') - 1) * 100:.3f}%")
with open(OUT, "a", newline="", encoding="utf-8") as fh:
    wr = csv.writer(fh)
    wr.writerow([])
    for r in ROWS:
        if r[0].startswith(("E_summary", "E_pure", "F_", "G_", "H_")):
            wr.writerow(r)
print(f"-> {OUT}")
