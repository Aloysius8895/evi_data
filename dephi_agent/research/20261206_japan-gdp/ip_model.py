"""Mechanism model: how MOF's Financial Statements Statistics (法人企業統計) capex moves ESRI's second
preliminary capex and GDP, following ESRI's documented method.

ESRI QE methods guide (国民経済計算推計手法解説書 四半期別GDP速報(QE)編 2020年基準版, revised 2026-11-26,
section 3 民間企業設備): capex = parallel items (~60%) + common items (~40%: R&D, software, ...).
Parallel items in the 2nd QE = k*Ip + (1-k)*(It-Ig), k = 0.4901, where Ip (demand side) is extended by
the q/q change of an auxiliary series built from MOF quarterly capex (tangible fixed assets, i.e.
excluding software). In the 1st QE Ip is a placeholder. ESRI publishes Ip, the supply side and common
items (nominal, original series, gross of deductible consumption tax) in jkksuikei.csv with every release.

Usage:  python -I ip_model.py <research_dir> [--mof-exsw-q3 LEVEL] [--out-prefix P]
  LEVEL: MOF Jul-Sep 2026 capex excluding software, all industries excl. finance, 100 million yen
         (Table 5, figure in parentheses).

Steps, for each quarter 2019Q2-2026Q2 with a 1st and 2nd QE file and a MOF release:
  g1   = Ip(t)/Ip(t-1) - 1 in the 1st QE file (placeholder growth, original series)
  g2   = same in the 2nd QE file (actual)
  gm   = MOF capex excl. software, latest / previous quarter level in the MOF release - 1
  mechanical capex revision (pp of capex q/q) = k*Ip1(t-1)*(gm - g1) / [k*Ip1(t) + (1-k)*Is1(t) + Ic1(t)] * 100
  mechanical GDP revision (pp, annualised)    = 4 * mechanical capex revision * capex share of real GDP
Compared with the actual revisions computed from ESRI real seasonally adjusted levels.
Models for the 2026Q3 second preliminary SAAR:
  M1  calibrated: actual GDP rev = a + b*mechanical, OLS on all 29 quarters
  M1b same, excluding 2020;  M1c same, quarters with |mechanical| <= 1.2 pp
  M2  raw mechanism: GDP rev = mechanical + other, other ~ N(0, sd) with sd the larger of the all-quarter
      and Jul-Sep RMS of (actual - mechanical)
Probabilities are for an unrounded SAAR >= -0.05 (prints as -0.0 or higher) and >= 0.00.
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
from revisions import read_levels  # noqa: E402
from capex_model import meas, mof_quarter, ols, ncdf  # noqa: E402

K = 0.4901
SD_FLOOR = 0.77  # Jul-Sep RMS of (actual - mechanical), used as a floor for the calibrated models


def load_jkk(path):
    rows = list(csv.reader(open(path, "rb").read().decode("cp932", errors="replace").splitlines()))
    out, year = {}, None
    for r in rows:
        if not r:
            continue
        lab = r[0].replace(" ", "")
        m = re.match(r"^(\d{4})/(\d{1,2})-", lab)
        m2 = re.match(r"^(\d{1,2})-(\d{1,2})", lab)
        if m:
            year, a = int(m.group(1)), int(m.group(2))
        elif m2 and year:
            a = int(m2.group(1))
        else:
            continue
        q = {1: 1, 4: 2, 7: 3, 10: 4}[a]
        f = lambda s: float(s.replace(",", "")) if s.strip() else None
        out[(year, q)] = {"Ip": f(r[5]), "Is": f(r[6]), "Ic": f(r[7])}
    return out


def prev(y, q):
    return (y - 1, 4) if q == 1 else (y, q - 1)


def build(d):
    """Backtest rows, fitted variants and the 2026Q3 constants."""
    src = os.path.join(d, "sources")
    mof = {}
    for r in csv.DictReader(open(os.path.join(d, "mof_capex_first_release.csv"), encoding="utf-8")):
        if r["capex_exsw_raw_qoq"]:
            mof[mof_quarter(r["file"])] = (float(r["capex_exsw_raw_qoq"]), float(r["capex_exsw_level_prev"]),
                                           float(r["capex_exsw_level_latest"]))
    rows = []
    for y in range(2019, 2027):
        for q in (1, 2, 3, 4):
            if not ((2019, 2) <= (y, q) <= (2026, 2)) or (y, q) not in mof:
                continue
            tag = f"qe{y - 2000:02d}{q}"
            j1 = glob.glob(os.path.join(src, "jkk", f"jkksuikei_{y}_{tag}_retrieved*.csv"))
            j2 = glob.glob(os.path.join(src, "jkk", f"jkksuikei_{y}_{tag}_2_retrieved*.csv"))
            h1 = glob.glob(os.path.join(src, "history", f"{tag}_gaku-jk_retrieved*.csv"))
            h2 = glob.glob(os.path.join(src, "history", f"{tag}_2_gaku-jk_retrieved*.csv"))
            if not (j1 and j2 and h1 and h2):
                continue
            a, b = load_jkk(j1[0]), load_jkk(j2[0])
            p, t = prev(y, q), (y, q)
            g1 = a[t]["Ip"] / a[p]["Ip"] - 1
            g2 = b[t]["Ip"] / b[p]["Ip"] - 1
            gm = mof[t][0] / 100
            total1 = K * a[t]["Ip"] + (1 - K) * a[t]["Is"] + a[t]["Ic"]
            pred_cap = K * a[p]["Ip"] * (gm - g1) / total1 * 100
            m1, m2 = meas(read_levels(h1[0]), y, q), meas(read_levels(h2[0]), y, q)
            pred_gdp = 4 * pred_cap * m1["capex_share"]
            rows.append({"year": y, "q": q, "mof_exsw_level_prev": mof[t][1], "mof_exsw_level_latest": mof[t][2],
                         "mof_exsw_raw_growth": gm * 100, "ip_growth_1st_placeholder": g1 * 100,
                         "ip_growth_2nd": g2 * 100, "ip2_minus_mof": (g2 - gm) * 100,
                         "mech_capex_rev": pred_cap, "actual_capex_rev": m2["capex"] - m1["capex"],
                         "mech_gdp_rev": pred_gdp, "actual_gdp_rev": m2["saar"] - m1["saar"],
                         "gdp_saar_1st": m1["saar"], "gdp_saar_2nd": m2["saar"]})
    other = [r["actual_gdp_rev"] - r["mech_gdp_rev"] for r in rows]
    q3o = [o for r, o in zip(rows, other) if r["q"] == 3]
    sd_m2 = max(math.sqrt(sum(v * v for v in other) / len(other)), math.sqrt(sum(v * v for v in q3o) / len(q3o)))

    def calib(sel):
        a, b, s, se, r2, res = ols([r["mech_gdp_rev"] for r in sel], [r["actual_gdp_rev"] for r in sel])
        return {"a": a, "b": b, "sd": max(s, SD_FLOOR), "resid": res, "n": len(sel), "r2": r2, "se_b": se}
    variants = {
        "M1": calib(rows),
        "M1b": calib([r for r in rows if r["year"] != 2020]),
        "M1c": calib([r for r in rows if abs(r["mech_gdp_rev"]) <= 1.2]),
        "M2": {"a": 0.0, "b": 1.0, "sd": sd_m2, "resid": [o - st.mean(other) for o in other], "n": len(rows),
               "r2": None, "se_b": None},
    }
    j = load_jkk(glob.glob(os.path.join(src, "jkk", "jkksuikei_2026_qe263_retrieved*.csv"))[0])
    cur = meas(read_levels(glob.glob(os.path.join(src, "qe263_gaku-jk2631_retrieved*.csv"))[0]), 2026, 3)
    ip_p, ip_t = j[(2026, 2)]["Ip"], j[(2026, 3)]["Ip"]
    total1 = K * ip_t + (1 - K) * j[(2026, 3)]["Is"] + j[(2026, 3)]["Ic"]
    c = {"ip_q2": ip_p, "ip_q3": ip_t, "is_q3": j[(2026, 3)]["Is"], "ic_q3": j[(2026, 3)]["Ic"],
         "g1": ip_t / ip_p - 1, "total_q3": total1, "share": cur["capex_share"], "base": cur["saar"],
         "mof_q2": mof[(2026, 2)][2]}
    c["slope_mech"] = 4 * c["share"] * K * ip_p / total1 * 100  # pp SAAR per unit (fraction) of MOF growth
    return rows, variants, c, other


def score(variants, c, g):
    """g: MOF Jul-Sep/Apr-Jun growth (fraction). Returns mechanical revision and per-model results."""
    mech = c["slope_mech"] * (g - c["g1"])
    out = {}
    for k, v in variants.items():
        pred = c["base"] + v["a"] + v["b"] * mech
        out[k] = {"pred": pred,
                  "p_m005": 1 - ncdf((-0.05 - pred) / v["sd"]),
                  "p_0": 1 - ncdf((0.0 - pred) / v["sd"]),
                  "p_emp": sum(1 for e in v["resid"] if pred + e >= -0.05) / len(v["resid"])}
    return mech, out


def break_even(variants, c, target=-0.05):
    return {k: c["g1"] + (target - c["base"] - v["a"]) / (v["b"] * c["slope_mech"]) for k, v in variants.items()}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    d = sys.argv[1]
    lvl = float(sys.argv[sys.argv.index("--mof-exsw-q3") + 1]) if "--mof-exsw-q3" in sys.argv else None
    prefix = sys.argv[sys.argv.index("--out-prefix") + 1] if "--out-prefix" in sys.argv else None
    rows, variants, c, other = build(d)
    print(f"{'qtr':7} {'MOF g':>7} {'ph g1':>7} {'ESRI g2':>7} {'g2-MOF':>7} | {'mechCap':>7} {'actCap':>7} | "
          f"{'mechGDP':>7} {'actGDP':>7} {'other':>6}")
    for r in rows:
        print(f"{r['year']}Q{r['q']} {r['mof_exsw_raw_growth']:7.2f} {r['ip_growth_1st_placeholder']:7.2f} "
              f"{r['ip_growth_2nd']:7.2f} {r['ip2_minus_mof']:+7.2f} | {r['mech_capex_rev']:+7.2f} "
              f"{r['actual_capex_rev']:+7.2f} | {r['mech_gdp_rev']:+7.2f} {r['actual_gdp_rev']:+7.2f} "
              f"{r['actual_gdp_rev'] - r['mech_gdp_rev']:+6.2f}{'  Jul-Sep' if r['q'] == 3 else ''}")
    dif = [r["ip2_minus_mof"] for r in rows]
    print(f"\nn={len(rows)}. ESRI 2nd-QE Ip growth minus MOF raw growth: mean {st.mean(dif):+.2f} pp, "
          f"median {st.median(dif):+.2f}, sd {st.pstdev(dif):.2f}; |gap| <= 1 pp in "
          f"{sum(1 for x in dif if abs(x) <= 1)}/{len(dif)}")
    a_, b_, s_, se_, r2_, _ = ols([r["mech_capex_rev"] for r in rows], [r["actual_capex_rev"] for r in rows])
    print(f"actual capex rev = {a_:+.3f} + {b_:.3f}*mechanical (se {se_:.3f}), resid sd {s_:.2f}, R2 {r2_:.2f}")
    sign = sum(1 for r in rows if (r["mech_capex_rev"] > 0) == (r["actual_capex_rev"] > 0))
    print(f"sign of mechanical capex revision == sign of actual capex revision: {sign}/{len(rows)}")
    signg = sum(1 for r in rows if (r["mech_gdp_rev"] > 0) == (r["actual_gdp_rev"] > 0))
    print(f"sign of mechanical GDP revision == sign of actual GDP revision: {signg}/{len(rows)}")
    for k, v in variants.items():
        extra = f", R2 {v['r2']:.2f}, se(b) {v['se_b']:.3f}" if v["r2"] is not None else ""
        print(f"{k:4s}: GDP rev = {v['a']:+.3f} + {v['b']:.3f}*mechanical, sd used {v['sd']:.2f}, n {v['n']}{extra}")
    print(f"\n2026Q3 1st QE: Ip {c['ip_q2']:,.1f} -> {c['ip_q3']:,.1f} bn yen (placeholder growth {c['g1'] * 100:.2f}%), "
          f"supply side {c['is_q3']:,.1f}, common items {c['ic_q3']:,.1f}, gross total {c['total_q3']:,.1f}; "
          f"capex share of real GDP {c['share']:.4f}; SAAR {c['base']:+.3f}")
    print(f"MOF Apr-Jun 2026 capex excl. software: {c['mof_q2']:,.0f} (100 million yen); "
          f"mechanical sensitivity {c['slope_mech'] / 100:.4f} pp SAAR per 1 pp of MOF growth")
    be = break_even(variants, c)
    print("Break-even MOF growth (pred SAAR = -0.05): " + ", ".join(
        f"{k} {v * 100:.2f}% (level {c['mof_q2'] * (1 + v):,.0f})" for k, v in be.items()))
    grid = [g / 100 for g in range(5, 21)]
    if lvl:
        grid = sorted(set(grid + [lvl / c["mof_q2"] - 1]))
    out = []
    print(f"\n{'MOF g':>6} {'level':>8} {'mech':>6} | " + " | ".join(f"{k:3s} pred  P   Pemp" for k in variants))
    for g in grid:
        mech, pr = score(variants, c, g)
        rec = {"mof_exsw_growth_pct": round(g * 100, 2), "mof_exsw_level": round(c["mof_q2"] * (1 + g)),
               "mech_gdp_rev_pp": round(mech, 3)}
        for k, v in pr.items():
            rec.update({f"{k}_pred_saar": round(v["pred"], 3), f"{k}_p_ge_m005": round(v["p_m005"], 3),
                        f"{k}_p_ge_0": round(v["p_0"], 3), f"{k}_p_empirical": round(v["p_emp"], 3)})
        out.append(rec)
        print(f"{g * 100:6.2f} {c['mof_q2'] * (1 + g):8,.0f} {mech:+6.2f} | " + " | ".join(
            f"{v['pred']:+5.2f} {v['p_m005']:4.2f} {v['p_emp']:4.2f}" for v in pr.values()))
    if prefix:
        with open(prefix + "_backtest.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            for r in rows:
                w.writerow({k: (f"{v:.3f}" if isinstance(v, float) else v) for k, v in r.items()})
        with open(prefix + "_grid.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
            w.writeheader()
            w.writerows(out)
        print("wrote", prefix + "_backtest.csv", prefix + "_grid.csv")


if __name__ == "__main__":
    main()
