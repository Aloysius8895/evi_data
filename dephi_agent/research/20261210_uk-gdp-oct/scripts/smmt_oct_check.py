"""Check fill_smmt_oct.py inputs and the history of large SMMT SA production drops (session B, 2026-11-27).

Run: python -I scripts/smmt_oct_check.py  (from research/20261210_uk-gdp-oct)
1. Print ONS Table 3 (3.VehicleProd) header and the Sep/Oct rows 2022-2026: NSA, SA, NSA/SA.
2. Months (2018-05 on, excl. 2020-21 and 2022 Q1) where SMMT SA production MoM <= -10%:
   C29 MoM (low-level SA CVM, 2026-11-12 vintage), GDP first-estimate MoM (revision triangle).
3. Same-month share of GDP first estimate >= 0.1 when SMMT SA MoM <= -10% vs all months.
"""
import csv, datetime, os, sys
import openpyxl
sys.stdout.reconfigure(encoding="utf-8")
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sources")
p = lambda f: os.path.join(S, f)
vw = openpyxl.load_workbook(p("ons_smmt_vehicle_reg_prod_121126.xlsx"), read_only=True, data_only=True)
rows = list(vw["3.VehicleProd"].iter_rows(values_only=True))
for r in rows[:7]:
    print("HDR", [x for x in r if x is not None])
prod = {}
for x in rows[6:]:
    if isinstance(x[0], datetime.datetime):
        prod[x[0].strftime("%b %Y")] = x
for y in range(2022, 2027):
    for m in ("Sep", "Oct"):
        k = f"{m} {y}"
        if k in prod:
            x = prod[k]
            print(k, x[1:10])
wb = openpyxl.load_workbook(p("ons_mgdp_lowlevel_industry_20261112.xlsx"), read_only=True, data_only=True)
lr = list(wb["SA CVM"].iter_rows(values_only=True))
data = [x for x in lr[5:] if x[0]]
c29 = {x[0]: float(x[58]) for x in data}; tot = {x[0]: float(x[1]) for x in data}
fe = {}
for x in csv.DictReader(open(p("ons_mgdp_first_estimates_mom.csv"))):
    yy, mm = x["period"].split()
    fe[f"{mm} {yy}"] = float(x["first_estimate_mom"])
ok = lambda k: (int(k[-4:]) > 2018 or (k[-4:] == "2018" and k[:3] not in ("Jan", "Feb", "Mar", "Apr"))) \
    and int(k[-4:]) not in (2020, 2021) and k not in ("Jan 2022", "Feb 2022", "Mar 2022")
ks = list(prod); allm = []; big = []
for i in range(1, len(ks)):
    a, b = ks[i - 1], ks[i]
    sa_a, sa_b = prod[a][8], prod[b][8]
    if not (sa_a and sa_b) or not ok(b) or b not in fe:
        continue
    mom = (sa_b / sa_a - 1) * 100
    allm.append((b, mom, fe[b]))
    if mom <= -10:
        cm = (c29[b] / c29[a] - 1) * 100 if a in c29 and b in c29 else float("nan")
        gm = (tot[b] / tot[a] - 1) * 100 if a in tot and b in tot else float("nan")
        big.append((b, mom, cm, gm, fe[b]))
print("\nSMMT SA MoM <= -10%: month, SMMT SA MoM, C29 MoM (latest), GDP MoM (latest), GDP first estimate")
for r in big:
    print("  %s  %+.1f%%  C29 %+.1f%%  GDP %+.2f  FE %+.1f" % r)
n = len(big); k = sum(r[4] >= 0.1 - 1e-9 for r in big)
print("share FE >= 0.1: big drops %d/%d; all months %d/%d" % (k, n, sum(r[2] >= 0.1 - 1e-9 for r in allm), len(allm)))
