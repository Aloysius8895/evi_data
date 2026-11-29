"""Service-industry 3rd-month surprise vs ESRI 1st -> 2nd preliminary revisions.

Usage:  python -I services_model.py "<this research dir>"
Inputs (all under <dir>/sources/):
  mbss/estat_mbss_2026{08,09}_timeseries_t1_retrieved20261127.xlsx   new survey (2025-), vintages Aug/Sep 2026
  mbss/estat_mbss_2025{08,09}_timeseries_t1_retrieved20261127.xlsx   vintages Aug/Sep 2025
  mbss/history/estat_mssi_202409_timeseries_t1_retrieved20261127.xlsx old survey, vintage Sep 2024 (2014-2024)
  history/qeYYQ[_2]_gaku-jk_*.csv   ESRI real s.a. levels, 1st and 2nd preliminary
  jkk/jkksuikei_YYYY_qeYYQ[_2]_*.csv ESRI parallel/common estimate items, 1st and 2nd preliminary
  qe263_gaku-mg2631_*.csv           ESRI nominal original series, 2026Q3 1st preliminary

Method (ESRI QE manual kaisetsu_q_20261126.pdf, 参考５ "基本的な欠落月補外方法 A"):
  1st QE lacks month 3 of the quarter; for method-A industries the missing month is set to
  last year's same month x (1 + y/y of months 1-2 combined).  2nd QE uses the published month 3.
  surprise_i = L3(t-1) * (yy3 - g12)  (million yen),   L3(t-1) = L3(t) / (1 + yy3)
  g12 = (L1(t)+L2(t)) / (L1(t)/(1+yy1) + L2(t)/(1+yy2)) - 1
  Household-weighted surprise = sum_i alloc_i * surprise_i, alloc_i = ESRI household allocation
  ratio of the matching 91-category (参考３付図, 2024 1st annual estimate).
"""
import csv
import glob
import os
import re
import statistics as st
import sys

import openpyxl

# survey major-group code -> (ESRI household allocation ratio, ESRI missing-month method)
# method A = y/y of months 1-2 ; G = industry data (JR, JF, hotel stats...) ; X = not used for HH supply side
IND = {
    "37": (0.4805, "A"), "38": (0.3437, "A"), "39": (0.1793, "A"), "40": (0.2356, "A"), "41": (0.1793, "A"),
    "42": (0.4602, "G"), "43": (0.4868, "A"), "44": (0.4868, "A"), "45": (0.0202, "A"), "47": (0.3674, "A"),
    "48": (0.3674, "A"), "4*": (0.3281, "X"), "68": (0.0274, "X"), "69": (0.0299, "A"), "70": (0.0392, "A"),
    "72": (0.0177, "A"), "73": (0.0004, "A"), "74": (0.0177, "A"), "75": (0.6790, "G"), "76": (0.8757, "G"),
    "77": (0.4710, "G"), "78": (0.7132, "A"), "79": (0.8206, "A"), "80": (0.8220, "G"), "82": (0.3478, "A"),
    "83": (0.0, "X"), "84": (0.0, "X"), "85": (0.0, "X"), "88": (0.0752, "A"), "89": (0.4264, "A"),
    "90": (0.0129, "A"), "91": (0.0177, "A"), "92": (0.0177, "A"), "95": (0.0, "A"),
}
SOFTWARE_GFCF = 0.4893   # 91-category 76 GFCF ratio, applied to survey group 39 (情報サービス業)


def load_vintage(path):
    """Return (levels, yoy, cols): dicts {(y,m): {colkey: value}}; colkey = major-group code or 'TOTAL'/'SVC'."""
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    out = []
    cols = None
    for name in ("月次・実数", "月次・前年同月比"):
        rows = list(wb[name].iter_rows(values_only=True))
        keys = {}
        for c in range(12, len(rows[15])):
            div, grp, lvl = rows[14][c], rows[15][c], rows[13][c]
            if lvl == 1:
                keys[c] = "TOTAL"
            elif lvl == 2 and div == "-":
                keys[c] = "SVC" if "サービス" in str(rows[16][c]) else "OTHER"
            elif lvl == 4:
                keys[c] = str(grp).strip()
        d = {}
        for r in rows:
            if isinstance(r[9], int) and isinstance(r[10], int):
                d[(r[9], r[10])] = {k: r[c] for c, k in keys.items() if isinstance(r[c], (int, float))}
        out.append(d)
        cols = keys
    return out[0], out[1]


def surprise(lv, yy, year, q, key):
    m1, m2, m3 = 3 * q - 2, 3 * q - 1, 3 * q
    try:
        L = [lv[(year, m)][key] for m in (m1, m2, m3)]
        Y = [yy[(year, m)][key] / 100 for m in (m1, m2, m3)]
    except KeyError:
        return None
    prev = [L[i] / (1 + Y[i]) for i in range(3)]
    g12 = (L[0] + L[1]) / (prev[0] + prev[1]) - 1
    s = prev[2] * (Y[2] - g12)
    return {"s": s, "qsum": sum(L), "g12": g12 * 100, "yy3": Y[2] * 100, "L3": L[2], "prev3": prev[2]}


def hh_surprise(lv, yy, year, q, methods=("A",)):
    tot = 0.0
    for k, (a, meth) in IND.items():
        if meth not in methods:
            continue
        r = surprise(lv, yy, year, q, k)
        if r is not None:
            tot += a * r["s"]
    return tot


def num(s):
    s = s.strip().replace(",", "").replace('"', "")
    try:
        return float(s)
    except ValueError:
        return None


def read_table(path, col):
    rows = list(csv.reader(open(path, "rb").read().decode("cp932", errors="replace").splitlines()))
    out, year = {}, None
    for r in rows:
        if not r or len(r) <= col:
            continue
        lab = r[0].replace(" ", "").replace("　", "")
        m = re.match(r"^(\d{4})/(\d{1,2})-(\d{1,2})\.?$", lab)
        m2 = re.match(r"^(\d{1,2})-(\d{1,2})\.?$", lab)
        if m:
            year, a = int(m.group(1)), int(m.group(2))
        elif m2 and year is not None:
            a = int(m2.group(1))
        else:
            continue
        qq = {1: 1, 4: 2, 7: 3, 10: 4}.get(a)
        v = num(r[col])
        if qq and v is not None and (year, qq) not in out:
            out[(year, qq)] = v
    return out


def prevq(y, q):
    return (y, q - 1) if q > 1 else (y - 1, 4)


def main():
    base = sys.argv[1]
    src = os.path.join(base, "sources")
    mb = os.path.join(src, "mbss")
    v2608 = load_vintage(os.path.join(mb, "estat_mbss_202608_timeseries_t1_retrieved20261127.xlsx"))
    v2609 = load_vintage(os.path.join(mb, "estat_mbss_202609_timeseries_t1_retrieved20261127.xlsx"))
    v2409 = load_vintage(os.path.join(mb, "history", "estat_mssi_202409_timeseries_t1_retrieved20261127.xlsx"))

    # ---- 2026Q3 ----
    print("== 2026 Jul-Sep: survey y/y (Aug-2026 vintage for Jul/Aug = what 1st QE had; Sep from Sep-2026 vintage)")
    for k in ("SVC",):
        for m in (7, 8, 9):
            a = v2608[1].get((2026, m), {}).get(k)
            b = v2609[1].get((2026, m), {}).get(k)
            print(f"  {k} 2026-{m:02d} y/y  Aug-vintage {a}  Sep-vintage {b}")
    lv, yy = v2609
    rows = []
    for k, (a, meth) in IND.items():
        r = surprise(lv, yy, 2026, 3, k)
        if r is None:
            continue
        rows.append((k, meth, a, r))
    svc = surprise(lv, yy, 2026, 3, "SVC")
    print(f"  SVC: g12 {svc['g12']:.3f}%  Sep y/y {svc['yy3']:.1f}%  surprise {svc['s']/1e3:,.1f} bn yen "
          f"= {100*svc['s']/(svc['qsum']-svc['s']):.3f}% of Q3 sales (Q3 sum {svc['qsum']/1e3:,.1f} bn)")
    hhA = sum(a * r["s"] for k, m, a, r in rows if m == "A")
    hhG = sum(a * r["s"] for k, m, a, r in rows if m == "G")
    sw = SOFTWARE_GFCF * [r for k, m, a, r in rows if k == "39"][0]["s"]
    print("  group meth alloc  g12%   Sep_yy%  surprise_bn  hh_weighted_bn")
    for k, m, a, r in sorted(rows, key=lambda x: x[3]["s"] * x[2]):
        print(f"  {k:>4} {m} {a:.4f} {r['g12']:6.2f} {r['yy3']:6.1f} {r['s']/1e3:9.1f} {a*r['s']/1e3:9.1f}")
    gdp_nom = read_table(glob.glob(os.path.join(src, "qe263_gaku-mg2631_*.csv"))[0], 1)[(2026, 3)]
    hh_nom = read_table(glob.glob(os.path.join(src, "qe263_gaku-mg2631_*.csv"))[0], 3)[(2026, 3)]
    print(f"  ESRI 1st QE nominal original 2026Q3: GDP {gdp_nom:,.1f} bn, household consumption {hh_nom:,.1f} bn")
    for lab, v in (("HH, method-A groups", hhA), ("HH, method-G groups if A applied", hhG),
                   ("software GFCF (group 39 x 0.4893)", sw)):
        print(f"  {lab}: {v/1e3:,.1f} bn yen = {100*v/1e3/hh_nom:.3f}% of HH cons, "
              f"{100*v/1e3/gdp_nom:.4f}% of GDP, x4 = {400*v/1e3/gdp_nom:.3f} pp annualized")

    # ---- backtest, every quarter ----
    hist = os.path.join(src, "history")
    jkk = os.path.join(src, "jkk")
    out = []
    for y in range(2015, 2027):
        for q in range(1, 5):
            if (y, q) > (2026, 2):
                continue
            vin = v2409 if (y, q) <= (2024, 3) else v2609
            svc = surprise(vin[0], vin[1], y, q, "SVC")
            if svc is None:
                continue
            hA = hh_surprise(vin[0], vin[1], y, q, ("A",))
            hAG = hh_surprise(vin[0], vin[1], y, q, ("A", "G"))
            yy2 = f"{y % 100:02d}{q}"
            f1 = glob.glob(os.path.join(hist, f"qe{yy2}_gaku-jk_*.csv"))
            f2 = glob.glob(os.path.join(hist, f"qe{yy2}_2_gaku-jk_*.csv"))
            cons = gdp = None
            if f1 and f2:
                c1, c2 = read_table(f1[0], 2), read_table(f2[0], 2)
                g1, g2 = read_table(f1[0], 1), read_table(f2[0], 1)
                p = prevq(y, q)
                cons = 100 * (c2[(y, q)] / c2[p] - c1[(y, q)] / c1[p])
                gdp = 100 * (((g2[(y, q)] / g2[p]) ** 4 - 1) - ((g1[(y, q)] / g1[p]) ** 4 - 1))
            com = None
            j1 = glob.glob(os.path.join(jkk, f"jkksuikei_{y}_qe{yy2}_retrieved*.csv"))
            j2 = glob.glob(os.path.join(jkk, f"jkksuikei_{y}_qe{yy2}_2_retrieved*.csv"))
            if j1 and j2:
                a1, a2 = read_table(j1[0], 3), read_table(j2[0], 3)
                p = prevq(y, q)
                com = a2[(y, q)] - a1[(y, q)] - (a2[p] - a1[p])   # bn yen, revision of q/q change
            out.append({"year": y, "q": q, "svc_g12": round(svc["g12"], 3), "svc_m3_yy": round(svc["yy3"], 2),
                        "svc_surprise_pct_of_q": round(100 * svc["s"] / (svc["qsum"] - svc["s"]), 4),
                        "hh_surprise_A_bn": round(hA / 1e3, 1), "hh_surprise_AG_bn": round(hAG / 1e3, 1),
                        "cons_qoq_rev_pp": None if cons is None else round(cons, 3),
                        "gdp_saar_rev_pp": None if gdp is None else round(gdp, 3),
                        "hh_common_qoq_change_rev_bn": None if com is None else round(com, 1),
                        "dec_annual_revision": q == 3, "survey_vintage": "2024-09" if vin is v2409 else "2026-09"})
    path = os.path.join(base, "services_backtest.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    print(f"\nwrote {path} ({len(out)} quarters)")

    def corr(xs, ys):
        mx, my = st.mean(xs), st.mean(ys)
        sxy = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
        sxx = sum((a - mx) ** 2 for a in xs)
        syy = sum((b - my) ** 2 for b in ys)
        return sxy / (sxx * syy) ** 0.5, sxy / sxx

    def report(lab, sub, xk, yk):
        pts = [(r[xk], r[yk]) for r in sub if r[xk] is not None and r[yk] is not None]
        if len(pts) < 4:
            return
        xs, ys = zip(*pts)
        c, b = corr(xs, ys)
        same = sum(1 for a, b_ in pts if a * b_ > 0)
        print(f"  {lab:38s} {xk:24s} -> {yk:28s} n={len(pts):2d} corr={c:+.2f} slope={b:+.4f} same-sign {same}/{len(pts)}")

    print("\n== backtest")
    for lab, sub in (("all quarters", out), ("Q3 only", [r for r in out if r["q"] == 3]),
                     ("non-Q3 (no annual revision)", [r for r in out if r["q"] != 3]),
                     ("excl. 2020-2021", [r for r in out if r["year"] not in (2020, 2021)]),
                     ("excl. 2020-2021 non-Q3", [r for r in out if r["year"] not in (2020, 2021) and r["q"] != 3])):
        for xk in ("svc_surprise_pct_of_q", "hh_surprise_A_bn", "hh_surprise_AG_bn"):
            for yk in ("cons_qoq_rev_pp", "hh_common_qoq_change_rev_bn", "gdp_saar_rev_pp"):
                report(lab, sub, xk, yk)
    print("\n== Q3 rows")
    for r in out:
        if r["q"] == 3:
            print("  ", r)


if __name__ == "__main__":
    main()
