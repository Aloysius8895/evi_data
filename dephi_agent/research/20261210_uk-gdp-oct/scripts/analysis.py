"""Reproduce the numbers in notes.md from the files in ../sources/.

Run:  python -I scripts/analysis.py   (from research/20261210_uk-gdp-oct)
Sections:
  1. Base rates of ONS first-estimate monthly GDP MoM (revision triangle, 2026-11-12)
  2. Conditional base rate: month after a first estimate >= 0.2
  3. First-estimate MoM vs retail sales volume MoM (J5EK)
  4. SMMT production -> ONS C29; SMMT registrations -> ONS G45
  5. Section-level AR(1) mean-reversion bottom-up for October 2026
  6. Elexon transmission generation vs ONS D35.1 (rejected proxy)
"""
import csv, json, datetime, collections, os
from math import erf, sqrt
import numpy as np
import openpyxl

S = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sources")
p = lambda f: os.path.join(S, f)


def prob_ge(mu, sd, cut=0.05):
    return 0.5 * (1 - erf((cut - mu) / (sd * sqrt(2))))


# 1-2 ---------------------------------------------------------------
r = list(csv.DictReader(open(p("ons_mgdp_first_estimates_mom.csv"))))
per = [x["period"] for x in r]
fe = np.array([float(x["first_estimate_mom"]) for x in r])
real_time = lambda q: (int(q[:4]) > 2018 or (q[:4] == "2018" and q[5:] not in ("Jan", "Feb", "Mar", "Apr"))) \
    and int(q[:4]) not in (2020, 2021) and q not in ("2022 Jan", "2022 Feb", "2022 Mar")
idx = [i for i, q in enumerate(per) if real_time(q)]
print("1) first estimates May2018-Sep2026 excl 2020-21 & Q1 2022: n=%d, share >=0.1 = %.3f" %
      (len(idx), np.mean(fe[idx] >= 0.1 - 1e-9)))
print("   2026 Jan-Sep first estimates:", fe[-9:].tolist())
print("   Octobers (first, latest):", [(x["period"], x["first_estimate_mom"], x["latest_vintage_mom"])
                                      for x in r if x["period"].endswith("Oct") and int(x["period"][:4]) >= 2015])
cases = [(per[i - 1], fe[i - 1], per[i], fe[i]) for i in idx if i - 1 in idx and fe[i - 1] >= 0.2 - 1e-9]
k = sum(c[3] >= 0.1 - 1e-9 for c in cases)
print("2) after a first estimate >=0.2: next first estimate >=0.1 in %d of %d (%.3f)" % (k, len(cases), k / len(cases)))

# 3 -----------------------------------------------------------------
d = json.load(open(p("ons_rsi_j5ek_20261120.json"), encoding="utf-8"))
rsi = {m["date"]: float(m["value"]) for m in d["months"]}
keys = list(rsi)
rsim = {keys[i]: (rsi[keys[i]] / rsi[keys[i - 1]] - 1) * 100 for i in range(1, len(keys))}
X, Y = [], []
for i in idx:
    kk = per[i][:4] + " " + per[i][5:].upper()
    if kk in rsim:
        X.append(rsim[kk]); Y.append(fe[i])
X, Y = np.array(X), np.array(Y)
b = np.polyfit(X, Y, 1); sd = np.std(Y - np.polyval(b, X), ddof=2)
mu = np.polyval(b, rsim["2026 OCT"])
print("3) FE = %.3f + %.3f*RSI_MoM, n=%d, corr=%.2f, resid sd=%.2f; Oct RSI %+.2f -> %.2f, P(>=0.05)=%.2f" %
      (b[1], b[0], len(X), np.corrcoef(X, Y)[0, 1], sd, rsim["2026 OCT"], mu, prob_ge(mu, sd)))

# 4 -----------------------------------------------------------------
wb = openpyxl.load_workbook(p("ons_mgdp_lowlevel_industry_20261112.xlsx"), read_only=True, data_only=True)
rows = list(wb["SA CVM"].iter_rows(values_only=True))
hdr, data = rows[4], [x for x in rows[5:] if x[0]]
col = {h.strip() if h else h: j for j, h in enumerate(hdr)}
lvl = lambda j: {x[0]: float(x[j]) for x in data}
tot = lvl(1)
vw = openpyxl.load_workbook(p("ons_smmt_vehicle_reg_prod_121126.xlsx"), read_only=True, data_only=True)


def smmt(sheet, c):
    out = {}
    for x in list(vw[sheet].iter_rows(values_only=True))[6:]:
        if isinstance(x[0], datetime.datetime):
            out[x[0].strftime("%b %Y")] = x[c]
    return out


for name, sheet, c, j in (("C29 vs SMMT production SA", "3.VehicleProd", 8, 58),
                          ("G45 vs SMMT registrations SA", "1.RegBySaleType", 7, 85)):
    sa, ind = smmt(sheet, c), lvl(j)
    ks = list(sa); xs, ys = [], []
    for i in range(1, len(ks)):
        a, bb = ks[i - 1], ks[i]
        if bb in ind and a in ind and bb[-4:] not in ("2020", "2021") and sa[a] and sa[bb]:
            xs.append((sa[bb] / sa[a] - 1) * 100); ys.append((ind[bb] / ind[a] - 1) * 100)
    cf = np.polyfit(xs, ys, 1)
    print("4) %s: n=%d corr=%.2f  ind = %.3f + %.3f*x ; share of GVA Sep26 %.3f%%" %
          (name, len(xs), np.corrcoef(xs, ys)[0, 1], cf[1], cf[0], ind["Sep 2026"] / tot["Sep 2026"] * 100))
    if sheet == "1.RegBySaleType":
        x = (sa["Oct 2026"] / sa["Sep 2026"] - 1) * 100
        g = np.polyval(cf, x)
        print("   Oct regs SA MoM %+.2f%% -> G45 %+.2f%% -> %+.3f pp of GVA" % (x, g, g * ind["Sep 2026"] / tot["Sep 2026"]))

# 5 -----------------------------------------------------------------
secs = [2, 5, 8, 71, 75, 81, 84, 88, 96, 99, 110, 115, 120, 135, 144, 146, 148, 155, 161, 165]
pers = [x[0] for x in data]
okp = lambda q: int(q[-4:]) >= 2010 and int(q[-4:]) not in (2020, 2021) and q not in ("Jan 2022", "Feb 2022", "Mar 2022")
tp = tt = 0
for j in secs:
    lv = np.array([float(x[j]) for x in data]); m = (lv[1:] / lv[:-1] - 1) * 100
    xs = [m[i - 1] for i in range(1, len(m)) if okp(pers[i + 1]) and okp(pers[i])]
    ys = [m[i] for i in range(1, len(m)) if okp(pers[i + 1]) and okp(pers[i])]
    rho = np.polyfit(xs, ys, 1)[0]; trend = m[-12:].mean(); w = lv[-1] / data[-1][1]
    tp += w * (trend + rho * (m[-1] - trend)); tt += w * trend
print("5) section AR(1) bottom-up Oct MoM = %+.3f (12-month trend only %+.3f)" % (tp, tt))

# 6 -----------------------------------------------------------------
dom = collections.defaultdict(float); hh = {}
for x in csv.DictReader(open(p("elexon_fuelhh_sepoct_2016_2026_monthly.csv"))):
    kk = (int(x["year"]), int(x["month"])); hh[kk] = int(x["n_halfhours_in_month"])
    if not x["fuel"].startswith("INT"):
        dom[kk] += float(x["mwh"])
d351 = lvl(73); xs, ys = [], []
for y in range(2016, 2026):
    if y in (2020, 2021):
        continue
    xs.append((dom[(y, 10)] / hh[(y, 10)] / (dom[(y, 9)] / hh[(y, 9)]) - 1) * 100)
    ys.append((d351["Oct %d" % y] / d351["Sep %d" % y] - 1) * 100)
print("6) Elexon domestic transmission gen Oct/Sep vs ONS D35.1 SA Oct MoM: corr=%.2f (n=%d) -> rejected" %
      (np.corrcoef(xs, ys)[0, 1], len(xs)))
