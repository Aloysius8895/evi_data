"""Round-2 composite: SNIIM wholesale produce, 2nd vs 1st half of November, INEGI-weighted.

Usage: python -I composite_v2.py <sniim_raw_dir> <entidad_weights_xlsx> <last_day_2026> > sniim_q2nov_v2.csv

Main specification
- Product weights: INEGI effective weights = incidence / variation (bulletin 701/26 Cuadro 2 for 6 items,
  684/26 Cuadro 2 for 5 items), moved to the start of the 2nd half of November by the item's own
  published change: w * (1 + var/100) / (1 + headline change of that period).
- Market weights: each SNIIM destination market gets its state's INPC weight for "Alimentos y bebidas
  no alcoholicas" (INEGI ponderadores_inpc_2024_entidad.xlsx), split equally among that state's markets.
  INEGI's Ciudad de Mexico weight covers the metropolitan area incl. the conurbated Estado de Mexico
  municipalities (workbook Nota 1), so Ecatepec is counted with Ciudad de Mexico; Toluca stays in Mexico.
- Change per product: per series (market x origin x presentation) mean log price, Q2 minus Q1;
  averaged within market, then weighted across markets (geometric).
- History (2018-2025): Q2 = Nov 16-30. 2026: Q2 = Nov 16..last_day_2026 (last complete trading day).
"""
import csv, glob, math, os, sys, unicodedata
from collections import defaultdict

import openpyxl

SNIIM_URL = ("https://www.economia-sniim.gob.mx/NUEVO/Consultas/MercadosNacionales/PreciosDeMercado/Agricolas/"
             "ResultadosConsultaFechaFrutasYHortalizas.aspx?fechaInicio=01/11/2026&fechaFinal={end}/11/2026"
             "&ProductoId={pid}&OrigenId=-1&Origen=Todos&DestinoId=-1&Destino=Todos&PreciosPorId=2"
             "&RegistrosPorPagina=5000")

# generic -> (SNIIM product, SNIIM id, incidence pp, variation %, bulletin, headline change of that period %)
ITEMS = {
    "Jitomate":                ("Tomate Saladette", "839", 0.199, 28.95, "701/26", 0.54),
    "Tomate verde":            ("Tomate Verde", "842", 0.065, 39.31, "701/26", 0.54),
    "Chile serrano":           ("Chile Serrano", "246", 0.016, 17.20, "701/26", 0.54),
    "Chile poblano":           ("Chile Poblano", "242", 0.011, 26.97, "701/26", 0.54),
    "Cebolla":                 ("Cebolla Bola", "183", -0.062, -16.88, "701/26", 0.54),
    "Calabacita":              ("Calabacita Italiana", "170", -0.016, -11.81, "701/26", 0.54),
    "Papa y otros tuberculos": ("Papa Alpha", "740", -0.022, -6.29, "684/26", 0.65),
    "Limon":                   ("Limon s/semilla", "426", -0.019, -16.53, "684/26", 0.65),
    "Naranja":                 ("Naranja Valencia mediana", "551", -0.012, -8.90, "684/26", 0.65),
    "Platanos":                ("Platano Tabasco", "732", -0.010, -4.83, "684/26", 0.65),
    "Aguacate":                ("Aguacate Hass", "133", -0.009, -7.20, "684/26", 0.65),
}
HEADLINE_Q2NOV = {2018: 0.33, 2019: 0.09, 2020: -0.10, 2021: 0.51, 2022: -0.11, 2023: -0.10,
                  2024: -0.12, 2025: 0.24}
NOV25_M, Q1NOV26 = 142.645, 148.110


def norm(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().strip().lower()


def state_weights(xlsx):
    rows = list(openpyxl.load_workbook(xlsx, read_only=True, data_only=True).worksheets[0].iter_rows(values_only=True))
    hdr = rows[6]
    food = next(r for r in rows if r[0] and norm(str(r[0])).startswith("alimentos y bebidas no"))
    return {norm(h): v for h, v in zip(hdr[1:], food[1:]) if h and norm(h) != "nacional" and isinstance(v, float)}


def market_state(dest, sw):
    pre = norm(dest.split(":")[0])
    if pre == "df" or "ecatepec" in norm(dest):
        return "ciudad de mexico"
    if pre == "mexico":
        return "mexico"
    if pre in sw:
        return pre
    cands = [st for st in sw if st.startswith(pre)]
    return min(cands, key=len) if cands else None


def load(raw_dir):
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
            if v > 0:
                d[yy][r["sniim_product"]][key[2:]]["Q1" if dd <= 15 else "Q2"].append((dd, math.log(v)))
    return d


def change(series, q2_last, mode, sw):
    by_mkt = defaultdict(list)
    for (dest, _o, _p), per in series.items():
        a = [x for _, x in per["Q1"]]
        b = [x for dd, x in per["Q2"] if dd <= q2_last]
        if a and b:
            by_mkt[dest].append(sum(b) / len(b) - sum(a) / len(a))
    if not by_mkt:
        return None, 0
    n = sum(len(v) for v in by_mkt.values())
    if mode == "equal_series":
        diffs = [x for v in by_mkt.values() for x in v]
        return 100 * (math.exp(sum(diffs) / len(diffs)) - 1), n
    if mode == "cdmx_only":
        v = by_mkt.get("DF: Central de Abasto de Iztapalapa DF")
        return (100 * (math.exp(sum(v) / len(v)) - 1), len(v)) if v else (None, 0)
    st_mkts = defaultdict(list)
    for m in by_mkt:
        st = market_state(m, sw)
        if st:
            st_mkts[st].append(m)
    num = den = 0.0
    for st, ms in st_mkts.items():
        for m in ms:
            wm = sw[st] / len(ms)
            num += wm * sum(by_mkt[m]) / len(by_mkt[m])
            den += wm
    return 100 * (math.exp(num / den) - 1), n


def weight(item, updated):
    _p, _id, inc, var, _b, head = ITEMS[item]
    w = inc / var
    return w * (1 + var / 100) / (1 + head / 100) if updated else w


def composite(d, yy, q2_last, mode, sw, updated=True, items=None):
    tot, rows = 0.0, []
    for it in (items or ITEMS):
        c, n = change(d[yy][ITEMS[it][0]], q2_last, mode, sw)
        if c is None:
            continue
        w = weight(it, updated)
        tot += w * c
        rows.append((it, c, n, w, w * c))
    return tot, rows


def ols(xs, ys):
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    a = my - b * mx
    se = math.sqrt(sum((y - a - b * x) ** 2 for x, y in zip(xs, ys)) / (len(xs) - 2))
    r = b * math.sqrt(sxx) / math.sqrt(sum((y - my) ** 2 for y in ys))
    return a, b, r, se


def annual(q2chg):
    m = (Q1NOV26 + Q1NOV26 * (1 + q2chg / 100)) / 2
    return m, 100 * (m / NOV25_M - 1)


def run_variant(d, sw, last26, mode, updated=True, hist_last=30, items=None):
    yrs = sorted(HEADLINE_Q2NOV)
    xs = [composite(d, y, hist_last, mode, sw, updated, items)[0] for y in yrs]
    x26 = composite(d, 2026, last26, mode, sw, updated, items)[0]
    a, b, r, se = ols(xs, [HEADLINE_Q2NOV[y] for y in yrs])
    return xs, x26, a, b, r, se, a + b * x26


def main():
    raw_dir, xlsx, last26 = sys.argv[1], sys.argv[2], int(sys.argv[3])
    sw = state_weights(xlsx)
    d = load(raw_dir)
    w = csv.writer(sys.stdout)
    W = "INEGI ponderadores_inpc_2024_entidad.xlsx (Alimentos y bebidas no alcoholicas by state)"
    w.writerow(["section", "year", "item", "value", "unit", "n_series", "source"])
    # 1. 2026 products
    tot, rows = composite(d, 2026, last26, "state_weighted", sw)
    win = f"Nov 17-{last26} (Nov 16 holiday, no trading) vs Nov 1-15"
    for it, c, n, wt, inc in rows:
        p, pid, i0, v0, bl, hd = ITEMS[it]
        w.writerow(["2026_product", 2026, f"{it} (SNIIM {p})", f"{c:.2f}",
                    f"% {win}, state-weighted markets | weight {wt:.6f} pp per 1% = INEGI {bl} Cuadro 2 "
                    f"{i0}/{v0} x (1+{v0}/100)/(1+{hd}/100) | incidence {inc:.4f} pp",
                    n, SNIIM_URL.format(end=last26, pid=pid)])
    # 2. summary
    xs, x26, a, b, r, se, fit = run_variant(d, sw, last26, "state_weighted")
    m, ann = annual(fit)
    w.writerow(["2026_summary", 2026, "composite (11 generics, state-weighted markets)", f"{x26:.3f}", "pp", "", "computed"])
    w.writerow(["threshold", 2026, "Yes needs 2nd-half Nov INPC change >=", "-0.070", "%",
                "", "142.645 x 1.03795 = 148.058; 2 x 148.058 - 148.110 = 148.007 (INEGI 718/25, 701/26)"])
    w.writerow(["ols", "2018-2025", "headline_q2nov = a + b x composite",
                f"a={a:.3f} b={b:.3f} r={r:.2f} resid_se={se:.3f}", "", 8, "computed"])
    w.writerow(["2026_fit", 2026, "fitted 2nd-half Nov INPC change", f"{fit:.3f}", "%", "", "computed"])
    w.writerow(["2026_fit", 2026, "implied Nov 2026 monthly INPC / annual rate", f"{m:.3f} / {ann:.2f}%", "", "",
                "(148.110 + 2nd half)/2 vs 142.645"])
    # 3. variants
    variants = [("market weights equal per series (round-1 spec)", "equal_series", True, 30),
                ("Mexico City Central de Abasto only", "cdmx_only", True, 30),
                ("bulletin weights not moved to Q2 start", "state_weighted", False, 30),
                (f"history also Nov 16-{last26} only", "state_weighted", True, last26)]
    for name, mode, upd, hl in variants:
        vx, v26, va, vb, vr, vse, vfit = run_variant(d, sw, last26, mode, upd, hl)
        w.writerow(["variant", 2026, name, f"composite={v26:.3f} fit={vfit:.3f} annual={annual(vfit)[1]:.2f}%",
                    f"a={va:.3f} b={vb:.3f} r={vr:.2f} se={vse:.3f}", "",
                    "history composites " + " ".join(f"{y}:{x:.3f}" for y, x in zip(sorted(HEADLINE_Q2NOV), vx))])
    # 4. daily national table 2026 (equal series, geometric mean price)
    for it, (p, *_r) in ITEMS.items():
        days = defaultdict(list)
        for per in d[2026][p].values():
            for half in ("Q1", "Q2"):
                for dd, x in per[half]:
                    if 3 <= dd <= last26:
                        days[dd].append(x)
        for dd in sorted(days):
            v = days[dd]
            w.writerow(["2026_daily", f"2026-11-{dd:02d}", f"{it} (SNIIM {p})", f"{math.exp(sum(v) / len(v)):.2f}",
                        "MXN/kg geometric mean of all series that day", len(v), "SNIIM, all markets"])
    # 5. history
    for y, x in zip(sorted(HEADLINE_Q2NOV), xs):
        w.writerow(["history", y, "composite (state-weighted)", f"{x:.3f}", "pp", "", "SNIIM Nov 16-30 vs 1-15"])
        w.writerow(["history", y, "INEGI INPC 2nd half Nov vs 1st half", HEADLINE_Q2NOV[y], "%", "",
                    f"INEGI monthly INPC bulletin for November {y}"])
    w.writerow(["weights_source", "", "market weights", "", "", "", W])


if __name__ == "__main__":
    main()
