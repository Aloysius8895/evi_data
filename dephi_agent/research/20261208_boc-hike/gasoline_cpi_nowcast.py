"""November 2026 CPI nowcast from NRCan weekday gasoline prices vs the BoC October 2026 MPR.

Reads only files in sources/. Run: python -I gasoline_cpi_nowcast.py
Writes gasoline_cpi_nowcast.csv (every input row with its source) and prints the numbers used in notes.md.
"""
import csv, html, json, re, statistics, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
SRC = HERE / "sources"
ROWS = []  # section,item,period,value,unit,source


def add(section, item, period, value, unit, source):
    ROWS.append([section, item, period, value, unit, source])


def nrcan_table(fname):
    t = (SRC / fname).read_text(encoding="utf-8", errors="replace")
    out = []
    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S):
        cells = [html.unescape(re.sub("<[^>]+>", "", c)).strip()
                 for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, re.S)]
        if cells and re.match(r"20\d\d-\d\d", cells[0]) and len(cells) >= 2 and re.match(r"[\d.]+$", cells[1]):
            out.append(cells)
    return out


def pct(a, b):
    return (a / b - 1) * 100


NR_M = "https://www2.nrcan.gc.ca/eneene/sources/pripri/prices_bycity_e.cfm?productID=1&locationID=66&frequency=M&priceYear={y}"
NR_W = "https://www2.nrcan.gc.ca/eneene/sources/pripri/prices_bycity_e.cfm?productID=1&locationID=66&frequency=W&priceYear=2026"
NR_D = "https://www2.nrcan.gc.ca/eneene/sources/pripri/prices_bycity_e.cfm?productID=1&locationID=66&frequency=D"
WDS = "StatCan WDS table 18-10-0004-01 (Canada, not seasonally adjusted)"

# ---- NRCan
nr = {}
for y in (2025, 2026):
    for c in nrcan_table(f"nrcan_regular_gasoline_canada_monthly_{y}_retrieved20261126.html"):
        nr[c[0]] = float(c[1])
        add("nrcan_monthly", "regular gasoline pump price Canada (price|taxes|marketing margin|refining margin)",
            c[0], "|".join(c[1:]), "cents/litre", NR_M.format(y=y))
weekly = nrcan_table("nrcan_regular_gasoline_canada_weekly_2026_retrieved20261126.html")
for c in weekly:
    add("nrcan_weekly", "regular gasoline Canada, week ending (price|taxes|marketing|refining)", c[0], "|".join(c[1:]),
        "cents/litre", NR_W)
daily = nrcan_table("nrcan_regular_gasoline_canada_daily_retrieved20261126.html")
for c in daily:
    add("nrcan_daily", "regular gasoline Canada (price|taxes|marketing|refining)", c[0], "|".join(c[1:]), "cents/litre", NR_D)
nov_days = [float(c[1]) for c in daily if c[0].startswith("2026-11")]
last_day, last_px = daily[-1][0], float(daily[-1][1])

# ---- StatCan CPI
wds = json.loads((SRC / "wds_18100004_cpi_allitems_gasoline_exgasoline_retrieved20261126.json").read_text(encoding="utf-8"))
ser = {}
for x in wds:
    o = x["object"]
    ser[o["coordinate"].split(".")[1]] = {p["refPer"][:7]: p["value"] for p in o["vectorDataPoint"]}
ALL, GAS, EXG = ser["2"], ser["184"], ser["302"]
for k, name in (("2", "CPI All-items"), ("184", "CPI Gasoline"), ("302", "CPI All-items excluding gasoline")):
    for per in sorted(ser[k]):
        if per >= "2013-10":
            add("cpi", name, per, ser[k][per], "index 2002=100", WDS)

print("== 1. NRCan monthly average vs CPI gasoline index (validation)")
gaps_mm, gaps_yy = [], []
for m in sorted(m for m in nr if m in GAS):
    y, mo = int(m[:4]), int(m[5:])
    prev = f"{y}-{mo-1:02d}" if mo > 1 else f"{y-1}-12"
    ly = f"{y-1}-{mo:02d}"
    if prev in nr:
        gaps_mm.append(pct(nr[m], nr[prev]) - pct(GAS[m], GAS[prev]))
    if ly in nr:
        gaps_yy.append(pct(nr[m], nr[ly]) - pct(GAS[m], GAS[ly]))
        print(f"  {m}: NRCan y/y {pct(nr[m], nr[ly]):6.1f}%   CPI gasoline y/y {pct(GAS[m], GAS[ly]):6.1f}%")
print(f"  m/m gap (NRCan - CPI): n={len(gaps_mm)}, mean {statistics.mean(gaps_mm):+.2f} pp, "
      f"mean abs {statistics.mean(map(abs, gaps_mm)):.2f} pp, max abs {max(map(abs, gaps_mm)):.2f} pp")
print(f"  y/y gap (NRCan - CPI): n={len(gaps_yy)}, mean abs {statistics.mean(map(abs, gaps_yy)):.2f} pp, max abs {max(map(abs, gaps_yy)):.2f} pp")

print("== 2. November 2026 to date (NRCan)")
print(f"  Oct-2026 monthly avg {nr['2026-10']}; Nov-2026 monthly page {nr['2026-11']}; mean of {len(nov_days)} Nov weekdays to {last_day} = {statistics.mean(nov_days):.2f}")
print(f"  Nov/Oct {pct(nr['2026-11'], nr['2026-10']):+.2f}%; latest day {last_day} {last_px} vs Oct avg {pct(last_px, nr['2026-10']):+.2f}%")
print(f"  y/y: Oct-2026 {pct(nr['2026-10'], nr['2025-10']):.1f}%, Nov-2026 to date {pct(nr['2026-11'], nr['2025-11']):.1f}%")
print("  refining margin weekly (c/L):", [(c[0], c[4]) for c in weekly if c[0] >= "2026-09-01"])

print("== 3. Aggregation check: All = s*Gas + (1-s)*ExGas from link month 2025-03 (best fit of 2025-03..06)")
w = json.loads((SRC / "wds_18100007_gasoline_basket_weight_retrieved20261126.json").read_text(encoding="utf-8"))
s = [p["value"] for p in w[0]["object"]["vectorDataPoint"] if p["refPer"].startswith("2025")][0] / 100
add("weight", "gasoline basket weight, 2025 basket, at link-month prices", "2025", round(s * 100, 2), "%", "StatCan WDS table 18-10-0007-01")
L = "2025-03"


def agg(gas, exg):
    return ALL[L] * (s * gas / GAS[L] + (1 - s) * exg / EXG[L])


errs = [agg(GAS[m], EXG[m]) - ALL[m] for m in sorted(ALL) if m > L]
print(f"  s={s:.4f}; {len(errs)} months after {L}; error mean {statistics.mean(errs):+.3f}, max abs {max(map(abs, errs)):.3f} index pts")
scale = ALL["2026-10"] / agg(GAS["2026-10"], EXG["2026-10"])

print("== 4. November 2026 all-items CPI nowcast")
yrs = range(2014, 2026)
nov_exg = [pct(EXG[f"{y}-11"], EXG[f"{y}-10"]) for y in yrs]
dec_exg = [pct(EXG[f"{y}-12"], EXG[f"{y}-11"]) for y in yrs]
nov_all_hist = [pct(ALL[f"{y}-11"], ALL[f"{y}-10"]) for y in yrs]
print("  ex-gasoline Nov m/m 2014-2025:", [round(v, 2) for v in nov_exg])
print("  ex-gasoline Dec m/m 2014-2025:", [round(v, 2) for v in dec_exg])
print("  all-items Nov m/m 2014-2025:", [round(v, 2) for v in nov_all_hist], "max", round(max(nov_all_hist), 2))
gas_nov = GAS["2026-10"] * nr["2026-11"] / nr["2026-10"]
print(f"  gasoline index Nov-2026 implied {gas_nov:.1f} (Oct {GAS['2026-10']}), contribution to all-items m/m ~ {s*GAS['2026-10']/GAS[L]/(ALL['2026-10']/ALL[L])*pct(gas_nov, GAS['2026-10']):+.2f} pp")
scen = {"min": min(nov_exg), "median": statistics.median(nov_exg), "max": max(nov_exg)}
res = {}
for lab, m in scen.items():
    exg_nov = EXG["2026-10"] * (1 + m / 100)
    a = agg(gas_nov, exg_nov) * scale
    res[lab] = (a, exg_nov)
    print(f"  ex-gas Nov m/m {lab:6s} {m:+.2f}% -> All-items Nov {a:.2f}, m/m {pct(a, ALL['2026-10']):+.2f}%, y/y {pct(a, ALL['2025-11']):.2f}%")
    add("nowcast", f"CPI All-items Nov-2026, ex-gasoline Nov m/m = {lab} 2014-2025 ({m:+.2f}%)", "2026-11", round(a, 3), "index", "computed: see script")

print("== 5. MPR Table 3 Q4-2026 CPI 3.4% y/y")
q4_25 = (ALL["2025-10"] + ALL["2025-11"] + ALL["2025-12"]) / 3
need = 3 * q4_25 * 1.0335 - ALL["2026-10"]
print(f"  Q4-2025 avg {q4_25:.3f}; Q4-2026 avg needed for >=3.35% {q4_25*1.0335:.3f}; Nov+Dec sum needed {need:.2f} (avg {need/2:.2f}, Oct {ALL['2026-10']})")
gas_dec = GAS["2026-10"] * last_px / nr["2026-10"]
for lab in scen:
    a_nov, exg_nov = res[lab]
    a_dec = agg(gas_dec, exg_nov * (1 + statistics.median(dec_exg) / 100)) * scale
    q4 = (ALL["2026-10"] + a_nov + a_dec) / 3
    print(f"  [{lab}] Dec {a_dec:.2f} (y/y {pct(a_dec, ALL['2025-12']):.2f}%), Q4-2026 avg y/y {pct(q4, q4_25):.2f}%")

with open(HERE / "gasoline_cpi_nowcast.csv", "w", newline="", encoding="utf-8") as f:
    wr = csv.writer(f)
    wr.writerow(["section", "item", "period", "value", "unit", "source"])
    wr.writerows(ROWS)
print("wrote gasoline_cpi_nowcast.csv,", len(ROWS), "rows")
