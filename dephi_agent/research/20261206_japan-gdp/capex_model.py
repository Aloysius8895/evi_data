"""How much does MOF's quarterly capex figure move ESRI's first -> second preliminary GDP revision?

Usage:  python -I capex_model.py <research_dir> [--mof X] [--out-prefix P]
  <research_dir> holds sources/history/*.csv (fetch_history.py --all), sources/qe263_gaku-jk2631_*.csv
  and mof_capex_first_release.csv (mof_parse.py).
  --mof X   MOF Jul-Sep 2026 capex, seasonally adjusted q/q % (incl. software), to score one value.

Definitions (all from ESRI real seasonally adjusted levels, chained yen):
  saar      = ((GDP_t / GDP_t-1)^4 - 1) * 100         ESRI's annualisation formula
  capex     = (capex_t / capex_t-1 - 1) * 100         private non-residential investment
  surprise  = MOF s.a. q/q capex (first release) - ESRI first preliminary capex q/q
  gdp_rev   = saar(2nd prelim) - saar(1st prelim)
Model A: gdp_rev = a + b * surprise   (OLS, all quarters 2016Q1-2026Q2)
Model B: same, quarters from 2019Q2 (MOF headline includes software)
Model C: same, excluding 2020 (pandemic quarters)
The Jul-Sep releases also carry the annual revision; their residuals are reported separately.
"""
import csv
import glob
import math
import os
import re
import statistics as st
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisions import read_levels, COL  # noqa: E402

FIRST_2026Q3 = dict(saar=None, capex=None)


def prev(y, q):
    return (y - 1, 4) if q == 1 else (y, q - 1)


def meas(lv, y, q):
    a, b = lv[prev(y, q)], lv[(y, q)]
    gdp = lambda d: d[COL["gdp"]]
    return {"saar": ((gdp(b) / gdp(a)) ** 4 - 1) * 100,
            "capex": (b[COL["capex"]] / a[COL["capex"]] - 1) * 100,
            "inv": (b[COL["inv"]] - a[COL["inv"]]) / gdp(a) * 100,
            "capex_share": b[COL["capex"]] / gdp(b)}


def mof_quarter(fname):
    m = re.search(r"mof_ssc_(h|r)?(\d+)\.(\d+)-", fname)
    era, n, mon = m.group(1), int(m.group(2)), int(m.group(3))
    y = n + (1988 if era == "h" else 2018 if era == "r" else 0)
    return y, {1: 1, 4: 2, 7: 3, 10: 4}[mon]


def ols(x, y):
    n = len(x)
    mx, my = st.mean(x), st.mean(y)
    sxx = sum((a - mx) ** 2 for a in x)
    b = sum((a - mx) * (c - my) for a, c in zip(x, y)) / sxx
    a = my - b * mx
    res = [c - (a + b * d) for d, c in zip(x, y)]
    s = math.sqrt(sum(r * r for r in res) / (n - 2))
    se_b = s / math.sqrt(sxx)
    ss_tot = sum((c - my) ** 2 for c in y)
    r2 = 1 - sum(r * r for r in res) / ss_tot
    return a, b, s, se_b, r2, res


def ncdf(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    d = sys.argv[1]
    mof_x = None
    if "--mof" in sys.argv:
        mof_x = float(sys.argv[sys.argv.index("--mof") + 1])
    prefix = sys.argv[sys.argv.index("--out-prefix") + 1] if "--out-prefix" in sys.argv else None
    hist = os.path.join(d, "sources", "history")
    mof, mofinv = {}, {}
    for r in csv.DictReader(open(os.path.join(d, "mof_capex_first_release.csv"), encoding="utf-8")):
        mof[mof_quarter(r["file"])] = (float(r["capex_sa_qoq_latest"]), r["software"], r["release_date"])
        if r.get("inv_wip_rm_yoy_latest"):
            mofinv[mof_quarter(r["file"])] = (float(r["inv_wip_rm_yoy_latest"]) / 1e4,
                                              float(r["inv_wip_rm_yoy_prev"]) / 1e4)  # trillion yen
    rows = []
    for y in range(2016, 2027):
        for q in (1, 2, 3, 4):
            if (y, q) > (2026, 2):
                continue
            tag = f"qe{y - 2000:02d}{q}"
            f1 = glob.glob(os.path.join(hist, f"{tag}_gaku-jk_retrieved*.csv"))
            f2 = glob.glob(os.path.join(hist, f"{tag}_2_gaku-jk_retrieved*.csv"))
            if not f1 or not f2 or (y, q) not in mof:
                print("skip", y, q); continue
            m1, m2 = meas(read_levels(f1[0]), y, q), meas(read_levels(f2[0]), y, q)
            x, sw, rel = mof[(y, q)]
            rows.append({"year": y, "q": q, "mof_capex_sa_qoq": x, "mof_software": sw, "mof_release": rel,
                         "esri1_capex_qoq": m1["capex"], "esri2_capex_qoq": m2["capex"],
                         "capex_rev": m2["capex"] - m1["capex"], "surprise": x - m1["capex"],
                         "esri1_saar": m1["saar"], "esri2_saar": m2["saar"], "gdp_rev": m2["saar"] - m1["saar"],
                         "inv_rev": m2["inv"] - m1["inv"], "capex_share": m1["capex_share"],
                         "mof_inv_yoy": mofinv.get((y, q), (None, None))[0],
                         "mof_inv_dyoy": (mofinv[(y, q)][0] - mofinv[(y, q)][1]) if (y, q) in mofinv else None})
    cur = meas(read_levels(glob.glob(os.path.join(d, "sources", "qe263_gaku-jk2631_retrieved*.csv"))[0]), 2026, 3)

    print(f"{'qtr':7} {'MOF':>6} {'E1cap':>6} {'E2cap':>6} {'surp':>6} {'caprev':>6} | {'E1saar':>6} {'E2saar':>6} {'gdprev':>6}")
    for r in rows:
        print(f"{r['year']}Q{r['q']} {r['mof_capex_sa_qoq']:6.1f} {r['esri1_capex_qoq']:6.2f} {r['esri2_capex_qoq']:6.2f} "
              f"{r['surprise']:+6.2f} {r['capex_rev']:+6.2f} | {r['esri1_saar']:6.2f} {r['esri2_saar']:6.2f} {r['gdp_rev']:+6.2f}"
              f"{'  <- Jul-Sep (annual revision)' if r['q'] == 3 else ''}")

    def fit(sel, label, yk="gdp_rev"):
        x = [r["surprise"] for r in sel]
        y = [r[yk] for r in sel]
        a, b, s, se, r2, res = ols(x, y)
        q3 = [e for r, e in zip(sel, res) if r["q"] == 3]
        print(f"{label:46s} n={len(sel):2d}  {yk} = {a:+.3f} + {b:.3f}*surprise (se {se:.3f})  "
              f"resid sd {s:.2f}  R2 {r2:.2f}  Jul-Sep resid: {' '.join(f'{e:+.2f}' for e in q3)}")
        return a, b, s, res

    print()
    print("Capex revision (pp of capex q/q):")
    fit(rows, "A  all 2016Q1-2026Q2", "capex_rev")
    fit([r for r in rows if (r["year"], r["q"]) >= (2019, 2)], "B  2019Q2-2026Q2 (MOF incl. software)", "capex_rev")
    print("GDP revision (pp of annualised growth):")
    models = {
        "A": fit(rows, "A  all 2016Q1-2026Q2"),
        "B": fit([r for r in rows if (r["year"], r["q"]) >= (2019, 2)], "B  2019Q2-2026Q2 (MOF incl. software)"),
        "C": fit([r for r in rows if r["year"] != 2020], "C  all, excluding 2020"),
    }
    # inventory signal from MOF (work in process + raw materials, y/y change of inventory investment, trn yen)
    inv_rows = [r for r in rows if r["mof_inv_yoy"] is not None]
    print(f"\nInventory signal, quarters with MOF table 6 parsed: n={len(inv_rows)}")
    for k in ("mof_inv_yoy", "mof_inv_dyoy"):
        x = [r[k] for r in inv_rows]
        for yk in ("inv_rev", "gdp_rev"):
            a, b, s, se, r2, _ = ols(x, [r[yk] for r in inv_rows])
            print(f"  {yk:8s} on {k:13s}: slope {b:+.3f} (se {se:.3f}, t {b / se:+.1f})  R2 {r2:.2f}")
    # two-regressor OLS gdp_rev = a + b1*surprise + b2*inv signal (normal equations)
    def ols2(x1, x2, y):
        n = len(y)
        m1, m2, my = st.mean(x1), st.mean(x2), st.mean(y)
        s11 = sum((a - m1) ** 2 for a in x1); s22 = sum((a - m2) ** 2 for a in x2)
        s12 = sum((a - m1) * (b - m2) for a, b in zip(x1, x2))
        s1y = sum((a - m1) * (c - my) for a, c in zip(x1, y)); s2y = sum((b - m2) * (c - my) for b, c in zip(x2, y))
        det = s11 * s22 - s12 * s12
        b1 = (s22 * s1y - s12 * s2y) / det; b2 = (s11 * s2y - s12 * s1y) / det
        a = my - b1 * m1 - b2 * m2
        res = [c - (a + b1 * u + b2 * v) for u, v, c in zip(x1, x2, y)]
        s = math.sqrt(sum(e * e for e in res) / (n - 3))
        r2 = 1 - sum(e * e for e in res) / sum((c - my) ** 2 for c in y)
        se1 = s * math.sqrt(s22 / det); se2 = s * math.sqrt(s11 / det)
        return a, b1, b2, s, r2, se1, se2, res
    for k in ("mof_inv_yoy", "mof_inv_dyoy"):
        a, b1, b2, s, r2, se1, se2, res = ols2([r["surprise"] for r in inv_rows], [r[k] for r in inv_rows],
                                              [r["gdp_rev"] for r in inv_rows])
        print(f"  D[{k}] gdp_rev = {a:+.3f} + {b1:.3f}*surprise (t {b1 / se1:+.1f}) + {b2:+.3f}*{k} (t {b2 / se2:+.1f}); "
              f"resid sd {s:.2f}, R2 {r2:.2f}")

    # Jul-Sep releases carry the annual revision: inflate the error with the Jul-Sep residual spread
    q3res = [e for r, e in zip(rows, models["A"][3]) if r["q"] == 3]
    sd_q3 = math.sqrt(sum(e * e for e in q3res) / len(q3res))
    print(f"\nJul-Sep residual RMS under model A: {sd_q3:.2f} (n={len(q3res)})")

    base, cap1 = cur["saar"], cur["capex"]
    print(f"\n2026Q3 first preliminary: SAAR {base:+.3f}, capex q/q {cap1:+.3f}, capex share of GDP {cur['capex_share']:.3f}")
    print("Threshold: printed figure >= 0.0 needs unrounded >= -0.05 (if '-0.0' counts as below zero, >= 0.00).")
    grid = [-4, -3, -2, -1, -0.5, 0, 0.5, 1, 1.5, 2, 2.5, 3, 4, 5, 6]
    if mof_x is not None and mof_x not in grid:
        grid = sorted(grid + [mof_x])
    out = []
    print(f"\n{'MOF':>5} | " + " | ".join(f"model {k}: pred SAAR  P(>=-0.05) P(>=0)" for k in models))
    for x in grid:
        cells, rec = [], {"mof_capex_sa_qoq": x}
        for k, (a, b, s, res) in models.items():
            pred = base + a + b * (x - cap1)
            sd = max(s, sd_q3)
            p05 = 1 - ncdf((-0.05 - pred) / sd)
            p0 = 1 - ncdf((0.0 - pred) / sd)
            emp = sum(1 for e in res if pred + e >= -0.05) / len(res)
            cells.append(f"{pred:+6.2f}  {p05:5.2f} {p0:5.2f} (emp {emp:4.2f})")
            rec.update({f"{k}_pred_saar": round(pred, 3), f"{k}_p_ge_m005_normal": round(p05, 3),
                        f"{k}_p_ge_0_normal": round(p0, 3), f"{k}_p_ge_m005_empirical": round(emp, 3)})
        out.append(rec)
        print(f"{x:5.1f} | " + " | ".join(cells))
    be = {k: cap1 + (-0.05 - base - a) / b for k, (a, b, s, res) in models.items()}
    print("\nBreak-even MOF capex (pred SAAR = -0.05): " + ", ".join(f"{k} {v:.2f}%" for k, v in be.items()))

    if prefix:
        with open(prefix + "_history.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            for r in rows:
                w.writerow({k: (f"{v:.3f}" if isinstance(v, float) else v) for k, v in r.items()})
        with open(prefix + "_grid.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
            w.writeheader()
            w.writerows(out)
        print("wrote", prefix + "_history.csv", prefix + "_grid.csv")


if __name__ == "__main__":
    main()
