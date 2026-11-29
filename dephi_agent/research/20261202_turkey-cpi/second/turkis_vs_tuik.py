"""Türk-İş Ankara food m/m vs TurkStat headline CPI m/m (and vs the ITO-model residual).

Usage:
  python -I turkis_vs_tuik.py <turkis_food_monthly.csv> <monthly_pairs.csv> [--nov-turkis X]

monthly_pairs.csv is the existing table built by ../cpi_model.py from the CBRT page and the ITO portal
(columns year,month,tuik_mom,tuik_yoy,ito1995_mom,ito2023_mom).
"""
import argparse
import csv
import statistics as st
import sys


def ols(x, y):
    mx, my = st.mean(x), st.mean(y)
    sxx = sum((a - mx) ** 2 for a in x)
    b = sum((a - mx) * (c - my) for a, c in zip(x, y)) / sxx
    a = my - b * mx
    res = [c - (a + b * v) for v, c in zip(x, y)]
    sd = (sum(r * r for r in res) / (len(x) - 2)) ** 0.5
    r = st.correlation(x, y)
    return a, b, sd, r, res


def ols2(x1, x2, y):
    """y = a + b1 x1 + b2 x2 via normal equations."""
    n = len(y)
    m1, m2, my = st.mean(x1), st.mean(x2), st.mean(y)
    s11 = sum((a - m1) ** 2 for a in x1)
    s22 = sum((a - m2) ** 2 for a in x2)
    s12 = sum((a - m1) * (b - m2) for a, b in zip(x1, x2))
    s1y = sum((a - m1) * (c - my) for a, c in zip(x1, y))
    s2y = sum((a - m2) * (c - my) for a, c in zip(x2, y))
    det = s11 * s22 - s12 * s12
    b1 = (s22 * s1y - s12 * s2y) / det
    b2 = (s11 * s2y - s12 * s1y) / det
    a = my - b1 * m1 - b2 * m2
    res = [c - (a + b1 * u + b2 * v) for u, v, c in zip(x1, x2, y)]
    sd = (sum(r * r for r in res) / (n - 3)) ** 0.5
    # t-stat of b2
    sigma2 = sum(r * r for r in res) / (n - 3)
    var_b2 = sigma2 * s11 / det
    return a, b1, b2, sd, b2 / var_b2 ** 0.5


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("turkis")
    ap.add_argument("pairs")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    tk = {}
    for r in csv.DictReader(open(a.turkis, encoding="utf-8")):
        if r["food_mom_pct"]:
            tk[(int(r["year"]), int(r["month"]))] = float(r["food_mom_pct"])
    pr = {}
    for r in csv.DictReader(open(a.pairs, encoding="utf-8")):
        pr[(int(r["year"]), int(r["month"]))] = r
    keys = sorted(k for k in tk if k in pr)
    print(f"matched months: {len(keys)} ({keys[0]}..{keys[-1]})")

    def run(label, ks):
        x = [tk[k] for k in ks]
        y = [float(pr[k]["tuik_mom"]) for k in ks]
        if len(ks) < 5:
            print(label, "n<5")
            return
        a_, b_, sd, r, _ = ols(x, y)
        print(f"{label}: n={len(ks)} TUIK = {a_:.3f} + {b_:.3f}*TurkIs  SD={sd:.2f}  r={r:.2f}")

    run("all months", keys)
    run("2022-2026 (new basket)", [k for k in keys if k[0] >= 2022])
    run("2024-01..2026-10", [k for k in keys if k[0] >= 2024])
    run("2026 only", [k for k in keys if k[0] == 2026])
    nov = [k for k in keys if k[1] == 11]
    print("Novembers:", [(k[0], tk[k], pr[k]["tuik_mom"], pr[k]["ito1995_mom"], pr[k]["ito2023_mom"]) for k in nov])

    # incremental info over ITO 2023 (2024-01..2026-10)
    ks = [k for k in keys if k[0] >= 2024 and pr[k]["ito2023_mom"]]
    x1 = [float(pr[k]["ito2023_mom"]) for k in ks]
    x2 = [tk[k] for k in ks]
    y = [float(pr[k]["tuik_mom"]) for k in ks]
    a1, b1, sd1, r1, res = ols(x1, y)
    print(f"ITO2023 only: n={len(ks)} a={a1:.3f} b={b1:.3f} SD={sd1:.3f}")
    print(f"corr(residual from ITO2023 model, TurkIs food) = {st.correlation(res, x2):.2f}")
    A, B1, B2, SD2, t2 = ols2(x1, x2, y)
    print(f"ITO2023 + TurkIs: TUIK = {A:.3f} + {B1:.3f}*ITO + {B2:.3f}*TurkIs  SD={SD2:.3f}  t(TurkIs)={t2:.2f}")
    # same with ITO1995 over long sample
    ks = [k for k in keys if pr[k]["ito1995_mom"]]
    x1 = [float(pr[k]["ito1995_mom"]) for k in ks]
    x2 = [tk[k] for k in ks]
    y = [float(pr[k]["tuik_mom"]) for k in ks]
    a1, b1, sd1, r1, res = ols(x1, y)
    print(f"ITO1995 only (TurkIs months): n={len(ks)} SD={sd1:.3f}; corr(resid, TurkIs)={st.correlation(res, x2):.2f}")
    A, B1, B2, SD2, t2 = ols2(x1, x2, y)
    print(f"ITO1995 + TurkIs: TUIK = {A:.3f} + {B1:.3f}*ITO + {B2:.3f}*TurkIs  SD={SD2:.3f}  t(TurkIs)={t2:.2f}")


if __name__ == "__main__":
    main()
