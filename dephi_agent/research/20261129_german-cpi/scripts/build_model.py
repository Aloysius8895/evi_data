"""Nov 2026 German CPI (VPI) threshold model, round 2 (after review_round1.md).

Run: python -I build_model.py <sources_dir> <out_csv>
Inputs (all in sources_dir, retrieved 2026-11-26):
  bbk_vpi_index_2020eq100_retrieved20261126.csv  Bundesbank API copy of Destatis CPI 2020=100
  destatis_preismonitor_auto-verkehr.csv         Destatis Preismonitor (CPI sub-indices, % vs 2020 avg)
  destatis_preismonitor_energie-wasser.csv
  eu_wob_germany_prices_with_taxes_weekly.csv    EU Weekly Oil Bulletin, Germany rows
Weights: Destatis Waegungsschema 2020 (super 23.19, diesel 6.92, other fuels 0.35, light heating oil 1.70 per mille)
         Destatis Waegungsschema 2015 (petrol 25.66, diesel 8.64, other fuels 0.71, light heating oil 7.01 per mille)
ADAC figures are typed in from the ADAC press releases (copies in sources_dir).
"""
import csv
import statistics as st
import sys
from collections import defaultdict

sys.stdout.reconfigure(encoding="utf-8")
S, OUT = sys.argv[1], sys.argv[2]

# ---------------- data
T = {}
for r in csv.reader(open(S + "/bbk_vpi_index_2020eq100_retrieved20261126.csv", encoding="utf-8-sig")):
    if len(r) > 1 and len(r[0]) == 7 and r[0][4] == "-":
        T[r[0]] = float(r[1])

pm = {}
for f, keys in (("destatis_preismonitor_auto-verkehr.csv", ("super", "diesel")),
                ("destatis_preismonitor_energie-wasser.csv", ("heizoel", "gas", "strom"))):
    for r in csv.DictReader(open(S + "/" + f, encoding="utf-8")):
        m = r["Datum"][:7].replace("/", "-")
        for k in keys:
            pm.setdefault(m, {})[k] = round(100 + float(r[k]), 1)

wob = defaultdict(list)
wob_rows = []
for r in csv.DictReader(open(S + "/eu_wob_germany_prices_with_taxes_weekly.csv")):
    v = (float(r["DE_euro95_eur_per_1000l"]), float(r["DE_diesel_eur_per_1000l"]), float(r["DE_heating_oil_eur_per_1000l"]))
    wob[r["date_monday"][:7]].append(v)
    wob_rows.append((r["date_monday"], *v))
wavg = {m: [st.mean(x[i] for x in v) for i in range(3)] for m, v in wob.items()}

ADAC_OCT = (2.114, 2.261)                     # ADAC 2026-11-02: October monthly averages E10, diesel
ADAC_SEP = (2.114 + 0.152, 2.261 + 0.125)     # same release: Oct was "rund 15,2 Cent" (E10) and "12,5 Cent" (diesel) below the previous month
ADAC_NOV = {"2026-11-04": (2.041, 2.260), "2026-11-11": (1.978, 2.217),
            "2026-11-18": (1.938, 2.181), "2026-11-25": (1.866, 2.085)}

WS, WD, WH = 23.19 + 0.35, 6.92, 1.70
WR = 1000 - WS - WD - WH  # 967.84 = CPI excluding heating oil and motor fuels
W15S, W15D, W15H = 25.66 + 0.71, 8.64, 7.01


def prev(m):
    y, mo = map(int, m.split("-"))
    return f"{y - 1}-12" if mo == 1 else f"{y}-{mo - 1:02d}"


def pct(a, b):
    return (a / b - 1) * 100


def oil(m):
    return WS * pm[m]["super"] + WD * pm[m]["diesel"] + WH * pm[m]["heizoel"]


def rest(m):
    return (1000 * T[m] - oil(m)) / WR


O = "2026-10"
EW = {k: w * pm[O][k] / (1000 * T[O]) for k, w in (("super", WS), ("diesel", WD), ("heizoel", WH))}  # effective weights (share)


def pull(s, d, h):
    """pp contribution to CPI m/m of super/diesel/heating-oil % changes (Oct 2026 weights)."""
    return EW["super"] * s + EW["diesel"] * d + EW["heizoel"] * h


out = csv.writer(open(OUT, "w", newline="", encoding="utf-8"))
W = out.writerow
for line in (
    "German CPI (VPI) November 2026 threshold working; all inputs read 2026-11-26 UTC; built by build_model.py",
    "CPI index: https://api.statistiken.bundesbank.de/rest/data/BBDP1/M.DE.N.VPI.C.A00000.I20.A?format=csv&lang=en (Destatis data; last update 2026-11-17)",
    "CPI sub-indices: https://www.destatis.de/DE/Themen/Wirtschaft/Konjunkturindikatoren/Preismonitor/_Grafik/_Interaktiv/auto-verkehr.html?showChartData=1 and .../energie-wasser.html?showChartData=1 (value + 100 = index 2020=100)",
    "Weights: Waegungsschema 2020 https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/Methoden/Downloads/waegungsschema-2020.pdf?__blob=publicationFile&v=3 ; Waegungsschema 2015 https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/Methoden/Downloads/waegungsschema-2015.pdf?__blob=publicationFile&v=4 ; vpi142a",
    "Weekly Oil Bulletin: https://energy.ec.europa.eu/document/download/906e60ca-8b6a-44e7-8589-652854d2fd3f_en?filename=Weekly_Oil_Bulletin_Prices_History_maticni_4web.xlsx (sheet Prices with taxes, columns DE_price_with_tax_*)",
    "ADAC: presse.adac.de/meldungen/adac-ev/verkehr/ releases of 2026-11-02, -04, -11, -18, -25",
    "Destatis PR 392 (11 Nov 2026, corrected 17 Nov): 'Motor fuels | 30.46 | 175.4 | 28.9 | -5.5'; text 'motor fuels (-5.5%, including supergrade petrol: -5.8%; diesel: -5.1%)'",
):
    W(["META", line])
W([])

# ---------------- A inputs
W(["A_inputs", "item", "value", "source"])
for k, src in (("2025-10", "Bundesbank BBDP1 series (Destatis)"), ("2025-11", "same; Destatis PR 447 table"),
               ("2026-09", "same"), ("2026-10", "same; Destatis PR 392 table")):
    W(["A_inputs", f"CPI index {k}", T[k], src])
for m in ("2026-09", "2026-10"):
    for k in ("super", "diesel", "heizoel"):
        W(["A_inputs", f"CPI sub-index {k} {m}", pm[m][k], "Destatis Preismonitor (value+100)"])
W(["A_inputs", "2020 weights super+other / diesel / light heating oil / rest (per mille)", f"{WS:.2f} / {WD} / {WH} / {WR:.2f}", "Waegungsschema 2020; vpi142a"])
W(["A_inputs", "effective weights Oct 2026 super / diesel / heating oil (%)", " / ".join(f"{EW[k] * 100:.3f}" for k in ("super", "diesel", "heizoel")), "weight x sub-index / (1000 x 126.5)"])
W(["A_inputs", "check: motor fuels 30.46 x 175.4 / 126.5 (%)", round(30.46 * 175.4 / 1265, 3), "PR 392 row; equals super+diesel effective weights"])
W(["A_inputs", "ADAC Oct avg E10 / diesel", f"{ADAC_OCT[0]} / {ADAC_OCT[1]}", "ADAC 2026-11-02"])
W(["A_inputs", "ADAC Sep avg implied E10 / diesel", f"{ADAC_SEP[0]:.3f} / {ADAC_SEP[1]:.3f}", "ADAC 2026-11-02: Oct 15.2 ct / 12.5 ct below previous month"])
for d, (e, di) in ADAC_NOV.items():
    W(["A_inputs", f"ADAC reading {d} E10 / diesel", f"{e} / {di}", f"ADAC {d}"])
W([])

W(["B_wob_weekly_germany", "monday", "euro95_eur_per_1000l", "diesel_eur_per_1000l", "heating_oil_eur_per_1000l"])
for r in wob_rows:
    if r[0] >= "2026-09-01":
        W(["B_wob_weekly_germany", *r])
W([])

# ---------------- C calibration (all months) + October 2026 check
W(["C_calibration", "series", "n_months", "corr", "mean(CPI_mm - WOB_mm)", "sd", "max_abs"])
for i, k in enumerate(("super", "diesel", "heizoel")):
    pairs = [(pct(wavg[m][i], wavg[prev(m)][i]), pct(pm[m][k], pm[prev(m)][k]))
             for m in sorted(pm) if prev(m) in pm and m in wavg and prev(m) in wavg]
    d = [b - a for a, b in pairs]
    W(["C_calibration", k, len(pairs), round(st.correlation(*zip(*pairs)), 3), round(st.mean(d), 2), round(st.stdev(d), 2), round(max(map(abs, d)), 2)])
cpi_oct = {k: pct(pm[O][k], pm["2026-09"][k]) for k in ("super", "diesel", "heizoel")}
wob_oct = dict(zip(("super", "diesel", "heizoel"), (pct(wavg[O][i], wavg["2026-09"][i]) for i in range(3))))
adac_oct = {"super": pct(ADAC_OCT[0], ADAC_SEP[0]), "diesel": pct(ADAC_OCT[1], ADAC_SEP[1])}
W(["C_oct2026_check", "item", "CPI (Preismonitor)", "CPI (PR 392 text)", "WOB", "ADAC", "gap CPI-WOB", "gap CPI-ADAC"])
W(["C_oct2026_check", "super", round(cpi_oct["super"], 2), -5.8, round(wob_oct["super"], 2), round(adac_oct["super"], 2),
   round(cpi_oct["super"] - wob_oct["super"], 2), round(cpi_oct["super"] - adac_oct["super"], 2)])
W(["C_oct2026_check", "diesel", round(cpi_oct["diesel"], 2), -5.1, round(wob_oct["diesel"], 2), round(adac_oct["diesel"], 2),
   round(cpi_oct["diesel"] - wob_oct["diesel"], 2), round(cpi_oct["diesel"] - adac_oct["diesel"], 2)])
W(["C_oct2026_check", "heating oil", round(cpi_oct["heizoel"], 2), 4.6, round(wob_oct["heizoel"], 2), "", round(cpi_oct["heizoel"] - wob_oct["heizoel"], 2), ""])
print("Oct check CPI", {k: round(v, 2) for k, v in cpi_oct.items()}, "WOB", {k: round(v, 2) for k, v in wob_oct.items()}, "ADAC", {k: round(v, 2) for k, v in adac_oct.items()})
W([])

# ---------------- D Nov 2026 fuel pulls
wob_nov = [pct(wavg["2026-11"][i], wavg[O][i]) for i in range(3)]
ad_nov = [pct(st.mean(v[0] for v in ADAC_NOV.values()), ADAC_OCT[0]), pct(st.mean(v[1] for v in ADAC_NOV.values()), ADAC_OCT[1])]
# end-of-month variant: WOB with a 30 Nov row equal to 23 Nov
last = wob["2026-11"][-1]
wob_nov5 = [pct((sum(x[i] for x in wob["2026-11"]) + last[i]) / (len(wob["2026-11"]) + 1), wavg[O][i]) for i in range(3)]
scen = {
    "WOB": (wob_nov[0], wob_nov[1], wob_nov[2]),
    "ADAC": (ad_nov[0], ad_nov[1], wob_nov[2]),
    "WOB_oct_discounted": (wob_nov[0] + cpi_oct["super"] - wob_oct["super"], wob_nov[1] + cpi_oct["diesel"] - wob_oct["diesel"], wob_nov[2]),
    "ADAC_oct_discounted": (ad_nov[0] + cpi_oct["super"] - adac_oct["super"], ad_nov[1] + cpi_oct["diesel"] - adac_oct["diesel"], wob_nov[2]),
    "WOB_30Nov_at_23Nov_level": tuple(wob_nov5),
}
pulls = {}
W(["D_fuel_nov2026", "scenario", "super_mm_pct", "diesel_mm_pct", "heating_oil_mm_pct", "motor_fuel_mm_pct(weighted)", "pull_pp", "pull_pp_heating_oil_flat"])
for k, (s, d, h) in scen.items():
    pulls[k] = pull(s, d, h)
    mf = (EW["super"] * s + EW["diesel"] * d) / (EW["super"] + EW["diesel"])
    W(["D_fuel_nov2026", k, round(s, 2), round(d, 2), round(h, 2), round(mf, 2), round(pulls[k], 3), round(pull(s, d, 0), 3)])
    print(f"{k:26s} super {s:6.2f} diesel {d:6.2f} heat {h:6.2f} motor-fuel {mf:6.2f} pull {pulls[k]:.3f} (heat flat {pull(s, d, 0):.3f})")
ad_mean = (st.mean(v[0] for v in ADAC_NOV.values()), st.mean(v[1] for v in ADAC_NOV.values()))
W(["D_end_of_month", "ADAC 25 Nov minus Nov mean, E10 / diesel (EUR/l)", f"{ADAC_NOV['2026-11-25'][0] - ad_mean[0]:.4f} / {ADAC_NOV['2026-11-25'][1] - ad_mean[1]:.4f}"])
W(["D_end_of_month", "WOB 23 Nov minus Nov mean, euro95 / diesel / heating oil (EUR/1000 l)", " / ".join(f"{last[i] - wavg['2026-11'][i]:.2f}" for i in range(3))])
print("end of month ADAC", [round(ADAC_NOV['2026-11-25'][i] - ad_mean[i], 4) for i in range(2)], "WOB", [round(last[i] - wavg['2026-11'][i], 2) for i in range(3)])
W([])

# ---------------- E threshold
base = T["2025-11"]
W(["E_threshold", "item", "value"])
W(["E_threshold", "126.1/122.7-1 (%)", round(pct(126.1, base), 3)])
W(["E_threshold", "126.0/122.7-1 (%)", round(pct(126.0, base), 3)])
for ou in (126.45, 126.5, 126.55):
    thr = pct(126.05, ou)
    W(["E_threshold", f"CPI m/m needed if Oct unrounded = {ou}", round(thr, 3)])
    for k, pp in pulls.items():
        W(["E_threshold", f"  rest m/m needed (%), fuel={k}", round((thr - pp) / (WR * rest(O) / (1000 * T[O])), 3)])
W([])

# ---------------- F history 2020-2025 (exact 2020 basket)
ryoy26 = pct(rest(O), rest("2025-10"))
share = WR * rest(O) / (1000 * T[O])
hist = []
W(["F_history_nov", "year", "oct_idx", "nov_idx", "cpi_mm_pct", "fuel_pp", "heating_oil_pp", "rest_pp", "rest_mm_pct", "rest_yoy_nov_pct", "rest_mm_minus_yoy/12", "note"])
for y in range(2020, 2026):
    a, n = f"{y}-10", f"{y}-11"
    tm = pct(T[n], T[a])
    fpp = (WS * (pm[n]["super"] - pm[a]["super"]) + WD * (pm[n]["diesel"] - pm[a]["diesel"])) / (10 * T[a])
    hpp = WH * (pm[n]["heizoel"] - pm[a]["heizoel"]) / (10 * T[a])
    rmm = pct(rest(n), rest(a))
    ry = pct(rest(n), rest(f"{y - 1}-11")) if f"{y - 1}-11" in pm else None
    sea = rmm - ry / 12 if ry is not None else None
    hist.append((y, rmm, sea))
    note = "temporary VAT cut from 1 Jul 2020; corona restrictions from 2 Nov 2020 (Destatis PR 496/2020)" if y == 2020 else ""
    W(["F_history_nov", y, T[a], T[n], round(tm, 3), round(fpp, 3), round(hpp, 3), round(tm - fpp - hpp, 3), round(rmm, 3),
       "" if ry is None else round(ry, 3), "" if sea is None else round(sea, 3), note])
W(["F_history_nov", "2026-10 rest y/y (Destatis publishes +1.7%)", round(ryoy26, 3), "rest share of CPI", round(share, 4)])
W([])

# ---------------- F2 approximate 2015-2019 (2015 basket, WOB prices as sub-index proxy)
cpi15 = st.mean(T[f"2015-{m:02d}"] for m in range(1, 13))
wob15 = [st.mean(wavg[f"2015-{m:02d}"][i] for m in range(1, 13)) for i in range(3)]
W15 = (W15S, W15D, W15H)
hist15 = []
W(["F2_approx_2015_2019", "year", "cpi_mm_pct", "oil_pp_approx", "rest_mm_approx_pct", "rest_yoy_approx_pct", "rest_seasonal_approx", "note"])


def rel(m, i):
    return 100 * wavg[m][i] / wob15[i]


def cpi_15(m):
    return 100 * T[m] / cpi15


def rest15(m):
    return (1000 * cpi_15(m) - sum(W15[i] * rel(m, i) for i in range(3))) / (1000 - sum(W15))


for y in range(2015, 2020):
    a, n = f"{y}-10", f"{y}-11"
    tm = pct(T[n], T[a])
    opp = sum(W15[i] * (rel(n, i) - rel(a, i)) for i in range(3)) / (10 * cpi_15(a))
    rmm = pct(rest15(n), rest15(a))
    ry = pct(rest15(n), rest15(f"{y - 1}-11")) if y > 2015 else None
    sea = rmm - ry / 12 if ry is not None else None
    hist15.append((y, rmm, sea))
    W(["F2_approx_2015_2019", y, round(tm, 3), round(opp, 3), round(rmm, 3), "" if ry is None else round(ry, 3), "" if sea is None else round(sea, 3),
       "approx: 2015 basket (package holidays 26.62 per mille vs 13.22 in 2020), WOB monthly averages as fuel/heating-oil sub-index proxy"])
    print(f"{y} cpi m/m {tm:.3f} oil pp {opp:.3f} rest m/m {rmm:.3f} rest y/y {ry} seasonal {sea}")
W([])

# ---------------- G scenarios
results = []
W(["G_scenarios", "fuel", "analog_year", "method", "rest_mm_pct", "extra_household_energy_pp", "cpi_mm_pct", "nov_idx_unrounded", "nov_idx", "yoy_pct", "oct_unrounded_needed_for_126.1"])
for k, pp in pulls.items():
    for src, hh in (("2020basket", hist), ("2015basket_approx", hist15)):
        for (y, rmm, sea) in hh:
            for lab, rm in (("raw", rmm), ("trend_adj", None if sea is None else sea + ryoy26 / 12)):
                if rm is None:
                    continue
                for extra in (0.0, 0.05):
                    tot = pp + rm * share + extra
                    lvl = 126.5 * (1 + tot / 100)
                    lr = round(lvl, 1)
                    need = 126.05 / (1 + tot / 100)
                    results.append(dict(fuel=k, src=src, year=y, method=lab, extra=extra, idx=lvl, yoy=round(pct(lr, base), 1), need=need))
                    W(["G_scenarios", k, y, lab, round(rm, 3), extra, round(tot, 3), round(lvl, 3), lr, round(pct(lr, base), 1), round(need, 3)])
W([])


def summarise(label, sel):
    ys = [r["yoy"] for r in sel]
    n_yes = sum(y >= 2.8 for y in ys)
    best = max(sel, key=lambda r: r["idx"])
    W(["G_summary", label, len(sel), n_yes, min(ys), max(ys), round(best["idx"], 3), round(best["need"], 3), f"{best['fuel']} {best['year']} {best['method']} +{best['extra']}"])
    print(f"{label:60s} n={len(sel):3d} yes={n_yes:3d} range {min(ys)}-{max(ys)} best idx {best['idx']:.3f} needs Oct>={best['need']:.3f} ({best['fuel']} {best['year']} {best['method']} +{best['extra']})")


W(["G_summary", "group", "n_variants", "n_yes(>=2.8)", "min_yoy", "max_yoy", "best_nov_idx_unrounded", "oct_unrounded_needed_for_best", "best_variant"])
F_ALL = list(pulls)
F_MAIN = ["WOB", "ADAC", "WOB_oct_discounted", "ADAC_oct_discounted"]
summarise("2023-2025 analogs, 4 fuel cases", [r for r in results if r["src"] == "2020basket" and r["year"] >= 2023 and r["fuel"] in F_MAIN])
summarise("2023-2025 analogs, WOB/ADAC undiscounted", [r for r in results if r["src"] == "2020basket" and r["year"] >= 2023 and r["fuel"] in ("WOB", "ADAC")])
summarise("2023-2025 analogs, discounted only", [r for r in results if r["src"] == "2020basket" and r["year"] >= 2023 and r["fuel"].endswith("discounted")])
summarise("2021-2022 analogs, 4 fuel cases", [r for r in results if r["src"] == "2020basket" and r["year"] in (2021, 2022) and r["fuel"] in F_MAIN])
summarise("2021-2022 analogs trend_adj, 4 fuel cases", [r for r in results if r["src"] == "2020basket" and r["year"] in (2021, 2022) and r["method"] == "trend_adj" and r["fuel"] in F_MAIN])
summarise("2020 analog, 4 fuel cases", [r for r in results if r["src"] == "2020basket" and r["year"] == 2020 and r["fuel"] in F_MAIN])
summarise("2021-2025 trend_adj, 4 fuel cases", [r for r in results if r["src"] == "2020basket" and r["year"] >= 2021 and r["method"] == "trend_adj" and r["fuel"] in F_MAIN])
summarise("2015-2019 approx analogs, 4 fuel cases", [r for r in results if r["src"] == "2015basket_approx" and r["fuel"] in F_MAIN])
summarise("all 2020-basket analogs, WOB_30Nov_at_23Nov_level", [r for r in results if r["src"] == "2020basket" and r["fuel"] == "WOB_30Nov_at_23Nov_level"])
W([])

# ---------------- H break-even (heating oil m/m = 0), Oct index 126.5
fw = (EW["super"] + EW["diesel"])  # pp of CPI m/m per 1% motor-fuel change
thr = pct(126.05, 126.5)
W(["H_breakeven", "analog_year", "method", "rest_pp(+0.05 extra)", "motor_fuel_mm_needed_for_yes_pct (heating oil m/m assumed 0)"])
for (y, rmm, sea) in hist:
    for lab, rm in (("raw", rmm), ("trend_adj", None if sea is None else sea + ryoy26 / 12)):
        if rm is None:
            continue
        rp = rm * share + 0.05
        W(["H_breakeven", y, lab, round(rp, 3), round((thr - rp) / fw, 2)])
        if y >= 2023 and lab == "raw":
            print("breakeven", y, lab, round((thr - rp) / fw, 2))
