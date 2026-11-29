"""Map NBS ten-day market prices of means of production to the NBS PPI month-on-month change,
then to the November 2026 PPI year-on-year figure against the market's 6.0% line.

Usage: python -I ppi_model.py [--target 2026-11] [--csv <out.csv>] [--extra-xun <saved English ten-day page>]
           [--xun xun_prices.csv] [--ppi ppi_monthly.csv] [--from 2024-08]
  --extra-xun adds one more English ten-day page (e.g. November 21-30, 2026) on top of xun_prices.csv.

Definitions (inputs are the two CSVs built by build_data.py from NBS pages):
  A[p, M]   average price of product p over the ten-day periods NBS published for month M
            (3 periods; 2 where NBS published no release for one period around a holiday, e.g. October 1-10)
  X(M)      mean over products p present in M and M-1 of 100*ln(A[p,M] / A[p,M-1])     ("full")
  X_two(M)  same, but month M uses only its first two published periods                 ("two": what is known
            before the month's last ten-day release)
  variants  all = all 50 products; ind = without "Agricultural Products (Mainly Used for Processing)";
            cat = mean of category means, without that category
  models    lag:  PPI m/m(M) = a + b0*X(M) + b1*X(M-1)      (primary)
            now:  PPI m/m(M) = a + b0*X(M)
            OLS on every month with all values; rolling out-of-sample = fit on all earlier months (>= 12),
            predict the next month
  y/y       Y(M) = (1 + Y(M-1)) * (1 + m(M)) / (1 + m(M-12)) - 1 on published one-decimal figures; its error
            against the published Y(M) is measured on the same history
  P(Yes)    normal: Phi((pred - m*) / sqrt(max(resSD, oosRMSE)^2 + SD_identity^2)), m* = break-even m/m
            empirical: share of (rolling out-of-sample error, identity error) pairs that put the unrounded
            y/y at or above 5.95%
"""
import csv
import math
import os
import statistics as st
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

AG = ("Agricultural Products", "农产品")
LINE_RAW = 5.95     # lowest unrounded y/y that prints 6.0 (one decimal)
VARIANTS = ("all", "ind", "cat")


def ym_prev(ym, k=1):
    y, m = ym
    m -= k
    while m < 1:
        m += 12
        y -= 1
    return (y, m)


def load_xun(path, extra=None):
    """-> {(y,m): {xun: {product_key: (price, category)}}}"""
    d = {}
    for r in csv.DictReader(open(path, encoding="utf-8")):
        k = (int(r["year"]), int(r["month"]))
        d.setdefault(k, {}).setdefault(int(r["xun"]), {})[r["product_key"]] = (float(r["price"]), r["category"])
    if extra:
        import parse_xun
        from build_data import key_for
        e = parse_xun.parse(extra)
        if e["lang"] != "en":
            raise SystemExit("--extra-xun must be the English page (product keys are English names)")
        d.setdefault((e["year"], e["month"]), {})[e["xun"]] = {
            key_for(r["product"], "en"): (r["price"], r["category"]) for r in e["rows"]}
    return d


def load_ppi(path):
    return {(int(r["year"]), int(r["month"])): (float(r["yoy"]), float(r["mom"]))
            for r in csv.DictReader(open(path, encoding="utf-8"))}


def month_avg(periods, use=None):
    ks = sorted(periods)[:use] if use else sorted(periods)
    if not ks:
        return {}, ks
    prods = set.intersection(*(set(periods[k]) for k in ks))
    return {p: (sum(periods[k][p][0] for k in ks) / len(ks), periods[ks[0]][p][1]) for p in prods}, ks


def x_value(xun, ym, variant, two=False):
    if ym not in xun or ym_prev(ym) not in xun:
        return None
    cur, ks = month_avg(xun[ym], use=2 if two else None)
    prev, kp = month_avg(xun[ym_prev(ym)])
    if len(ks) < 2 or len(kp) < 2:   # at least two ten-day periods in each month
        return None
    common = [p for p in cur if p in prev]
    if variant in ("ind", "cat"):
        common = [p for p in common if not any(a in cur[p][1] for a in AG)]
    if len(common) < 25:
        return None
    r = {p: 100 * math.log(cur[p][0] / prev[p][0]) for p in common}
    if variant == "cat":
        cats = {}
        for p in common:
            cats.setdefault(cur[p][1].rstrip("s").lower(), []).append(r[p])
        return st.mean(st.mean(v) for v in cats.values())
    return st.mean(r.values())


def fit(cols, y):
    X = np.column_stack([np.ones(len(y))] + cols)
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    r = y - X @ b
    s = math.sqrt(float(r @ r) / (len(y) - X.shape[1]))
    r2 = 1 - float(r @ r) / float((y - y.mean()) @ (y - y.mean()))
    return b, s, r2, r


def rolling_oos(cols, y, start=12):
    e = []
    for i in range(start, len(y)):
        b, *_ = fit([c[:i] for c in cols], y[:i])
        e.append(float(y[i] - np.array([1.0] + [c[i] for c in cols]) @ b))
    return e


def phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def yoy_identity(ppi, ym, mom=None):
    p1, p12 = ym_prev(ym), ym_prev(ym, 12)
    if p1 not in ppi or p12 not in ppi:
        return None
    m = ppi[ym][1] if mom is None else mom
    return 100 * ((1 + ppi[p1][0] / 100) * (1 + m / 100) / (1 + ppi[p12][1] / 100) - 1)


def run(target=(2026, 11), extra=None, xun_csv="xun_prices.csv", ppi_csv="ppi_monthly.csv", start=None,
        verbose=True, xun_override=None):
    say = print if verbose else (lambda *a, **k: None)
    xun = xun_override if xun_override is not None else load_xun(os.path.join(HERE, xun_csv), extra)
    ppi = load_ppi(os.path.join(HERE, ppi_csv))
    T = target
    nper = len(xun.get(T, {}))
    full_ok = nper >= 3
    say(f"target {T[0]}-{T[1]:02d}: ten-day periods available {sorted(xun.get(T, {}))} -> "
        f"{'full month' if full_ok else 'first two periods only'}")

    # y/y identity
    errs = [(ym, ppi[ym][0] - yoy_identity(ppi, ym)) for ym in sorted(ppi) if yoy_identity(ppi, ym) is not None]
    e_id = [e for _, e in errs]
    e_26 = [e for ym, e in errs if ym[0] == 2026]
    sd_id = st.pstdev(e_id)
    say(f"\ny/y identity (published minus implied), {errs[0][0][0]}-{errs[0][0][1]:02d}..{errs[-1][0][0]}-"
        f"{errs[-1][0][1]:02d}: n={len(e_id)} mean {st.mean(e_id):+.3f} SD {sd_id:.3f} max|e| "
        f"{max(abs(e) for e in e_id):.2f}; 2026: n={len(e_26)} mean {st.mean(e_26):+.3f} SD {st.pstdev(e_26):.3f}")
    say("   2026: " + ", ".join(f"{y}-{m:02d} {e:+.2f}" for (y, m), e in errs if y == 2026))
    p1, p12 = ym_prev(T), ym_prev(T, 12)
    y_prev, m_base = ppi[p1][0], ppi[p12][1]
    m_star = 100 * ((1 + LINE_RAW / 100) * (1 + m_base / 100) / (1 + y_prev / 100) - 1)
    lo = 100 * ((1 + LINE_RAW / 100) * (1 + (m_base - 0.05) / 100) / (1 + (y_prev + 0.05) / 100) - 1)
    hi = 100 * ((1 + LINE_RAW / 100) * (1 + (m_base + 0.05) / 100) / (1 + (y_prev - 0.05) / 100) - 1)
    say(f"break-even: Y({p1[0]}-{p1[1]:02d}) {y_prev:.1f}%, m({p12[0]}-{p12[1]:02d}) {m_base:+.1f}% -> m/m needed "
        f"for unrounded y/y >= {LINE_RAW}%: {m_star:.3f}% (input rounding range {lo:.3f}% to {hi:.3f}%)")

    results, table = [], {}
    months = [ym for ym in sorted(ppi) if ym < T and (start is None or ym >= start)]
    for two in ((False, True) if full_ok else (True,)):
        for var in VARIANTS:
            rows = []
            for ym in months:
                x0 = x_value(xun, ym, var, two)
                x1 = x_value(xun, ym_prev(ym), var, False)
                if x0 is not None and x1 is not None:
                    rows.append((ym, x0, x1, ppi[ym][1]))
            y = np.array([r[3] for r in rows])
            x0 = np.array([r[1] for r in rows])
            x1 = np.array([r[2] for r in rows])
            xt0 = x_value(xun, T, var, two)
            xt1 = x_value(xun, ym_prev(T), var, False)
            for mname, cols, xt in (("lag", [x0, x1], [xt0, xt1]), ("now", [x0], [xt0])):
                b, s, r2, res = fit(cols, y)
                oos = rolling_oos(cols, y)
                rmse = math.sqrt(st.mean(e * e for e in oos))
                pred = float(np.array([1.0] + xt) @ b)
                sd = math.sqrt(max(s, rmse) ** 2 + sd_id ** 2)
                p_norm = 1 - phi((m_star - pred) / sd)
                hits = sum(yoy_identity(ppi, T, mom=pred + e1) + e2 >= LINE_RAW for e1 in oos for e2 in e_id)
                p_emp = hits / (len(oos) * len(e_id))
                name = f"{mname}-{var}-{'two' if two else 'full'}"
                results.append(dict(name=name, model=mname, var=var, two=two, n=len(y), first=rows[0][0],
                                    last=rows[-1][0], b=b, s=s, r2=r2, rmse=rmse, n_oos=len(oos), xt=xt, pred=pred,
                                    y_pred=yoy_identity(ppi, T, mom=pred), p_norm=p_norm, p_emp=p_emp,
                                    max_oos=max(oos), resid=list(zip([r[0] for r in rows], res))))
                for (ym, a0, a1, yy), f in zip(rows, y - res):
                    table.setdefault(ym, {})[f"X_{var}_{'two' if two else 'full'}"] = a0
                    table[ym].setdefault("ppi_mom", yy)
                    if mname == "lag":
                        table[ym][f"fit_lag_{var}_{'two' if two else 'full'}"] = float(f)
            table.setdefault(T, {})[f"X_{var}_{'two' if two else 'full'}"] = xt0
    for ym in list(table):                      # full-month X for every month (the lag term uses X(M-1) full)
        if ym == T and not full_ok:
            continue
        for var in VARIANTS:
            table[ym].setdefault(f"X_{var}_full", x_value(xun, ym, var, False))
    for var in VARIANTS:
        table.setdefault(ym_prev(T), {})[f"X_{var}_full"] = x_value(xun, ym_prev(T), var, False)

    say("\nmodel            n  sample            coefficients (a, b0[, b1])   R2   resSD  oosRMSE(n) maxOOS  "
        "X(T)    X(T-1)  m/m pred  y/y pred  P(Yes) normal/empirical")
    for r in results:
        co = ", ".join(f"{v:+.3f}" for v in r["b"])
        xt1 = f"{r['xt'][1]:+.2f}" if len(r["xt"]) > 1 else "   -  "
        say(f"{r['name']:15s} {r['n']:3d}  {r['first'][0]}-{r['first'][1]:02d}..{r['last'][0]}-{r['last'][1]:02d}  "
            f"{co:28s} {r['r2']:.2f}  {r['s']:.3f}  {r['rmse']:.3f}({r['n_oos']:2d}) {r['max_oos']:+.2f}  "
            f"{r['xt'][0]:+.2f}  {xt1}  {r['pred']:+.2f}%    {r['y_pred']:.2f}%    {r['p_norm']:.3f} / {r['p_emp']:.3f}")
    info = dict(m_star=m_star, lo=lo, hi=hi, sd_id=sd_id, e_id=e_id, n_id=len(e_id), y_prev=y_prev, m_base=m_base,
                full_ok=full_ok, periods=sorted(xun.get(T, {})), table=table, ppi=ppi,
                id_first=errs[0][0], id_last=errs[-1][0])
    return results, info


def write_csv(path, info, results):
    ppi = info["ppi"]
    keys = sorted({k for v in info["table"].values() for k in v if k != "ppi_mom"})
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["year", "month", "nbs_ppi_yoy_pct", "nbs_ppi_mom_pct"] + keys)
        for ym in sorted(info["table"]):
            row = info["table"][ym]
            yy = ppi.get(ym, ("", ""))
            w.writerow([ym[0], ym[1], yy[0], yy[1]] + [("" if row.get(k) is None else f"{row[k]:.3f}") for k in keys])


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    opt = {a[i].lstrip("-"): a[i + 1] for i in range(0, len(a) - 1, 2)}
    T = tuple(map(int, opt.get("target", "2026-11").split("-")))
    start = tuple(map(int, opt["from"].split("-"))) if "from" in opt else None
    results, info = run(T, opt.get("extra-xun"), opt.get("xun", "xun_prices.csv"), opt.get("ppi", "ppi_monthly.csv"),
                        start)
    if "csv" in opt:
        write_csv(os.path.join(HERE, opt["csv"]), info, results)
        print("wrote", opt["csv"])


if __name__ == "__main__":
    main()
