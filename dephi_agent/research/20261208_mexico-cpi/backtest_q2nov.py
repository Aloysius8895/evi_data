"""SNIIM wholesale produce composite for the 2nd half of November vs INEGI's 2nd-half headline change.

Usage: python -I backtest_q2nov.py <sniim_raw_dir> [last_day_of_q2_window]
  last_day_of_q2_window (default 30): only use Nov 16..N in Q2 for every year (to mimic a partial month).

Weights are INEGI's own effective weights = published incidence (pp) / published variation (%),
from bulletin 701/26 (1st half Nov 2026, Cuadro 2) and 684/26 (Oct 2026, Cuadro 2).
"""
import csv, glob, math, os, sys
from collections import defaultdict

# generic -> (SNIIM product name, incidence pp, variation %, bulletin)
WEIGHTS = {
    "Jitomate":                ("Tomate Saladette", 0.199, 28.95, "701/26"),
    "Tomate verde":            ("Tomate Verde", 0.065, 39.31, "701/26"),
    "Chile serrano":           ("Chile Serrano", 0.016, 17.20, "701/26"),
    "Chile poblano":           ("Chile Poblano", 0.011, 26.97, "701/26"),
    "Cebolla":                 ("Cebolla Bola", -0.062, -16.88, "701/26"),
    "Calabacita":              ("Calabacita Italiana", -0.016, -11.81, "701/26"),
    "Papa y otros tuberculos": ("Papa Alpha", -0.022, -6.29, "684/26"),
    "Limon":                   ("Limon s/semilla", -0.019, -16.53, "684/26"),
    "Naranja":                 ("Naranja Valencia mediana", -0.012, -8.90, "684/26"),
    "Platanos":                ("Platano Tabasco", -0.010, -4.83, "684/26"),
    "Aguacate":                ("Aguacate Hass", -0.009, -7.20, "684/26"),
}

# INEGI headline INPC change, 2nd half of November vs 1st half (monthly bulletins, December of each year)
HEADLINE_Q2NOV = {2018: 0.33, 2019: 0.09, 2020: -0.10, 2021: 0.51, 2022: -0.11, 2023: -0.10,
                  2024: -0.12, 2025: 0.24}


def load(raw_dir):
    # year -> product -> series -> {"Q1": [logs], "Q2": [logs]}
    d = defaultdict(lambda: defaultdict(lambda: defaultdict(lambda: defaultdict(list))))
    seen = set()
    for p in sorted(glob.glob(os.path.join(raw_dir, "sniim_prices_*.csv"))):
        for r in csv.DictReader(open(p, encoding="utf-8")):
            dd, mm, yy = int(r["date"][:2]), int(r["date"][3:5]), int(r["date"][6:])
            if mm != 11:
                continue
            key = (r["sniim_product"], r["date"], r["destination_market"], r["origin"], r["presentation"])
            if key in seen:
                continue
            seen.add(key)
            try:
                v = float(r["price_frequent_mxn_kg"])
            except ValueError:
                continue
            if v <= 0:
                continue
            half = "Q1" if dd <= 15 else "Q2"
            d[yy][r["sniim_product"]][key[2:]][half].append((dd, math.log(v)))
    return d


def jevons(series, q2_last):
    diffs = []
    for per in series.values():
        a = [x for _, x in per["Q1"]]
        b = [x for dd, x in per["Q2"] if dd <= q2_last]
        if a and b:
            diffs.append(sum(b) / len(b) - sum(a) / len(a))
    if not diffs:
        return None, 0
    return 100 * (math.exp(sum(diffs) / len(diffs)) - 1), len(diffs)


def main():
    raw_dir = sys.argv[1]
    q2_last = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    d = load(raw_dir)
    w = csv.writer(sys.stdout)
    SN = "SNIIM ResultadosConsultaFechaFrutasYHortalizas.aspx, all markets, precio frecuente MXN/kg"
    w.writerow(["row_type", "year", "item", "value", "unit", "n_series", "source"])
    totals = {}
    for yy in sorted(d):
        tot = 0.0
        for gen, (prod, inc, var, src) in WEIGHTS.items():
            c, n = jevons(d[yy][prod], q2_last)
            wt = inc / var
            if c is None:
                continue
            tot += wt * c
            last_obs = max((dd for per in d[yy][prod].values() for dd, _ in per["Q2"] if dd <= q2_last), default=0)
            w.writerow(["sniim_change", yy, f"{gen} ({prod})", f"{c:.2f}",
                        f"% Nov 16-{last_obs} (last trading day with data) vs Nov 1-15, matched-series geometric mean",
                        n, SN])
            w.writerow(["weight", yy, gen, f"{wt:.6f}", "pp of INPC per 1% change",
                        "", f"INEGI bulletin {src} Cuadro 2: incidence {inc} / variation {var}"])
            w.writerow(["implied_incidence", yy, gen, f"{wt * c:.4f}", "pp", "", "weight x sniim_change"])
        totals[yy] = tot
    for yy, t in totals.items():
        w.writerow(["composite", yy, "sum of implied incidences (11 generics)", f"{t:.3f}", "pp", "", "computed"])
        if yy in HEADLINE_Q2NOV:
            w.writerow(["inegi_headline_q2nov", yy, "INPC 2nd half Nov vs 1st half Nov", HEADLINE_Q2NOV[yy], "%",
                        "", f"INEGI monthly INPC bulletin for November {yy} (published December {yy})"])
    xs = [totals[y] for y in HEADLINE_Q2NOV if y in totals]
    ys = [HEADLINE_Q2NOV[y] for y in HEADLINE_Q2NOV if y in totals]
    if len(xs) >= 3:
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        sxx = sum((x - mx) ** 2 for x in xs)
        b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
        a = my - b * mx
        res = [y - (a + b * x) for x, y in zip(xs, ys)]
        se = math.sqrt(sum(e * e for e in res) / (len(xs) - 2))
        r = b * math.sqrt(sxx) / math.sqrt(sum((y - my) ** 2 for y in ys))
        yrs = f"{min(HEADLINE_Q2NOV)}-{max(HEADLINE_Q2NOV)}"
        w.writerow(["ols", yrs, "headline = a + b*composite", f"a={a:.3f} b={b:.3f} r={r:.2f} resid_se={se:.3f}",
                    "", len(xs), "computed"])
        if 2026 in totals:
            w.writerow(["ols_fit_2026", 2026, "fitted 2nd-half Nov 2026 headline change", f"{a + b * totals[2026]:.3f}",
                        "%", "", "computed"])


if __name__ == "__main__":
    main()
