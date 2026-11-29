"""Turkey CPI Nov 2026 >= 30.00% : break-even and ITO -> TurkStat mapping.

Usage (from any directory; run with python -I):
  python -I cpi_model.py <sources_dir>                 # full analysis, writes CSVs into <sources_dir>/..
  python -I cpi_model.py <sources_dir> --ito2023 1.40   # Phase 2: plug in ITO Nov 2026 m/m (2023=100 headline)
  python -I cpi_model.py <sources_dir> --ito2023 1.40 --ito1995 1.80   # both ITO indices

Inputs (all saved copies of primary records, retrieved 2026-11-26):
  tcmb_consumer_prices_en_retrieved20261126.html             CBRT table of TurkStat CPI y/y and m/m (01-2005..10-2026)
  ito_portal_rapor03_gecinme1995_aylik_retrieved20261126.html ITO Wage-Earners Cost of Living Index 1995=100, m/m (1996..2026-10)
  ito_portal_rapor03_ist_tufe2023_aylik_retrieved20261126.html ITO Istanbul CPI 2023=100, m/m (2024-01..2026-10)
"""
import math
import os
import re
import statistics as st
import sys


def _cells(tr):
    return [re.sub(r"<[^>]+>", "", c).replace("&nbsp;", " ").strip()
            for c in re.findall(r"(?s)<t[dh][^>]*>(.*?)</t[dh]>", tr)]


def load_tuik(path):
    """{(y,m): (yoy, mom)} from the CBRT consumer prices page."""
    h = open(path, encoding="utf-8", errors="replace").read()
    out = {}
    for tr in re.findall(r"(?s)<tr.*?</tr>", h):
        c = _cells(tr)
        if c and re.match(r"^\d{2}-\d{4}$", c[0]):
            m, y = c[0].split("-")
            out[(int(y), int(m))] = (float(c[1]), float(c[2]))
    return out


def load_ito(path):
    """{(y,m): mom} from an ITO portal 'Aylik Degisim Oranlari' table."""
    h = open(path, encoding="utf-8", errors="replace").read()
    out = {}
    for tr in re.findall(r"(?s)<tr.*?</tr>", h):
        c = _cells(tr)
        if c and re.match(r"^\d{4}$", c[0]):
            y = int(c[0])
            for m, v in enumerate(c[1:13], start=1):
                v = v.replace(",", ".")
                if v not in ("-", ""):
                    out[(y, m)] = float(v)
    return out


def ols(x, y):
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    b = sxy / sxx
    a = my - b * mx
    res = [yy - (a + b * xx) for xx, yy in zip(x, y)]
    s = math.sqrt(sum(r * r for r in res) / (n - 2)) if n > 2 else float("nan")
    syy = sum((b_ - my) ** 2 for b_ in y)
    r2 = 1 - sum(r * r for r in res) / syy if syy else float("nan")
    return a, b, s, r2, res, mx, sxx


def norm_cdf(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


# ---------------------------------------------------------------- break-even
THRESH = 29.995  # TurkStat rounds to 2 dp; 29.995 and above prints 30.00


def breakeven(tuik):
    yoy_oct, _ = tuik[(2026, 10)]
    _, mom_nov25 = tuik[(2025, 11)]
    def be(yoy, mom):
        return ((1 + THRESH / 100) * (1 + mom / 100) / (1 + yoy / 100) - 1) * 100
    central = be(yoy_oct, mom_nov25)
    lo = be(yoy_oct + 0.005, mom_nov25 - 0.005)
    hi = be(yoy_oct - 0.005, mom_nov25 + 0.005)
    return central, lo, hi, yoy_oct, mom_nov25


def annual_from_mom(tuik, mom_nov26):
    yoy_oct, _ = tuik[(2026, 10)]
    _, mom_nov25 = tuik[(2025, 11)]
    return ((1 + yoy_oct / 100) * (1 + mom_nov26 / 100) / (1 + mom_nov25 / 100) - 1) * 100


# ---------------------------------------------------------------- models
def nov_pairs(tuik, ito, years):
    return [(y, ito[(y, 11)], tuik[(y, 11)][1]) for y in years if (y, 11) in ito and (y, 11) in tuik]


def all_pairs(tuik, ito, start, end):
    out = []
    for (y, m), v in sorted(ito.items()):
        if start <= (y, m) <= end and (y, m) in tuik:
            out.append((y, m, v, tuik[(y, m)][1]))
    return out


def build_models(tuik, ito95, ito23):
    """Each model: name, index used, a, b, s (resid sd), n, r2, residuals, description."""
    models = []
    yrs_all = list(range(2005, 2026))
    yrs_ex = [y for y in yrs_all if y not in (2018, 2021)]
    yrs_recent = list(range(2016, 2026))
    for label, yrs in (("Nov 2005-2025", yrs_all),
                       ("Nov 2005-2025 excl. 2018, 2021 (FX-crisis Novembers)", yrs_ex),
                       ("Nov 2016-2025", yrs_recent)):
        p = nov_pairs(tuik, ito95, yrs)
        x = [a for _, a, _ in p]; y = [b for _, _, b in p]
        a, b, s, r2, res, mx, sxx = ols(x, y)
        models.append(dict(name="OLS TurkStat_Nov on ITO1995_Nov, " + label, idx="ito1995",
                           a=a, b=b, s=s, n=len(p), r2=r2, res=res, mx=mx, sxx=sxx, rows=p))
        d = [yy - xx for _, xx, yy in p]
        models.append(dict(name="Gap TurkStat_Nov - ITO1995_Nov, " + label, idx="ito1995",
                           a=st.mean(d), b=1.0, s=st.stdev(d), n=len(d), r2=float("nan"),
                           res=[v - st.mean(d) for v in d], rows=p, gap=True))
    # all months, ITO 1995 index, 2005-01..2026-10
    p = all_pairs(tuik, ito95, (2005, 1), (2026, 10))
    a, b, s, r2, res, mx, sxx = ols([r[2] for r in p], [r[3] for r in p])
    models.append(dict(name="OLS all months ITO1995 2005-01..2026-10", idx="ito1995",
                       a=a, b=b, s=s, n=len(p), r2=r2, res=res, mx=mx, sxx=sxx, rows=p))
    # all months, ITO 2023 index (the headline since Feb 2025): 2024-01..2026-10 (model 2a),
    # and 2026-01..2026-10 only, i.e. after TurkStat rebased its CPI to 2025=100 (model 2b-2026).
    # rule=key marks the four models used by the send/no-send decision rule.
    for key, lab, start in (("2a", "2024-01..2026-10", (2024, 1)), ("2026", "2026-01..2026-10", (2026, 1))):
        p = all_pairs(tuik, ito23, start, (2026, 10))
        a, b, s, r2, res, mx, sxx = ols([r[2] for r in p], [r[3] for r in p])
        models.append(dict(name=f"OLS all months ITO2023 {lab}", idx="ito2023", rule=f"{key}_ols",
                           a=a, b=b, s=s, n=len(p), r2=r2, res=res, mx=mx, sxx=sxx, rows=p))
        d = [r[3] - r[2] for r in p]
        models.append(dict(name=f"Gap all months TurkStat - ITO2023 {lab}", idx="ito2023", rule=f"{key}_gap",
                           a=st.mean(d), b=1.0, s=st.stdev(d), n=len(d), r2=float("nan"),
                           res=[v - st.mean(d) for v in d], rows=p, gap=True))
    p = all_pairs(tuik, ito23, (2024, 1), (2026, 10))
    d = [r[3] - r[2] for r in p if r[1] == 11]
    models.append(dict(name="Gap Nov only TurkStat - ITO2023 (2024, 2025; n=2)", idx="ito2023",
                       a=st.mean(d), b=1.0, s=float("nan"), n=len(d), r2=float("nan"),
                       res=[], rows=[r for r in p if r[1] == 11], gap=True))
    return models


def predict(m, v):
    return m["a"] + m["b"] * v


def ito_breakeven(m, be):
    return (be - m["a"]) / m["b"]


def p_yes(m, v, be):
    """P(TurkStat m/m >= be | ITO=v): normal with resid sd (and empirical residual share)."""
    mu = predict(m, v)
    if not m["s"] or math.isnan(m["s"]):
        return mu, float("nan"), float("nan")
    pn = 1 - norm_cdf((be - mu) / m["s"])
    pe = sum(1 for r in m["res"] if mu + r >= be) / len(m["res"]) if m["res"] else float("nan")
    return mu, pn, pe


def rolling_oos(tuik, ito23, first=(2025, 7), last=(2026, 10)):
    """Rolling out-of-sample test of model 2a: for each target month from `first` to `last`,
    fit OLS and mean gap on every ITO2023 month from 2024-01 up to the month before, predict
    the target. Returns (rmse_ols, mean_err_ols, rmse_gap, mean_err_gap, n, rows)."""
    keys = sorted(k for k in ito23 if k in tuik and k <= last)
    eo, eg, rows = [], [], []
    for k in keys:
        if k < first:
            continue
        tr = [j for j in keys if j < k]
        x = [ito23[j] for j in tr]; y = [tuik[j][1] for j in tr]
        a, b, *_ = ols(x, y)
        g = st.mean([c - v for v, c in zip(x, y)])
        xi, yt = ito23[k], tuik[k][1]
        eo.append(yt - (a + b * xi)); eg.append(yt - (xi + g))
        rows.append((k, xi, yt, a + b * xi, xi + g))
    rm = lambda e: math.sqrt(sum(v * v for v in e) / len(e))
    return rm(eo), st.mean(eo), rm(eg), st.mean(eg), len(eo), rows


RULE_KEYS = ("2a_ols", "2a_gap", "2026_ols", "2026_gap")


def decide(models, v, be):
    """Send/no-send rule (review_preround.md, change 7). Uses EMPIRICAL P(yes) of the four
    ITO2023 rule models (2a OLS, 2a gap, 2026 OLS, 2026 gap):
      NO  : ITO2023 <= 0.8 and every rule model P <= 0.30
      YES : ITO2023 >= 2.0 and every rule model P >= 0.70 (clear case)
            1.8 <= ITO2023 < 2.0 only if every rule model P >= 0.80
      otherwise DO NOT SEND.
    Returns (decision, reasons, results) with decision in {"NO", "YES", "DO NOT SEND"}."""
    rule = {m["rule"]: m for m in models if m.get("rule") in RULE_KEYS}
    res = {}
    for k in RULE_KEYS:
        mu, pn, pe = p_yes(rule[k], v, be)
        res[k] = dict(name=rule[k]["name"], pred=mu, p_norm=pn, p_emp=pe, be_ito=ito_breakeven(rule[k], be))
    pe = [res[k]["p_emp"] for k in RULE_KEYS]
    reasons = []
    if v <= 0.8:
        if all(p <= 0.30 for p in pe):
            return "NO", ["ITO2023 <= 0.8 and every rule model has empirical P(yes) <= 0.30"], res
        reasons.append("ITO2023 <= 0.8 but some rule model has empirical P(yes) > 0.30: "
                       + ", ".join(f"{k}={res[k]['p_emp']:.2f}" for k in RULE_KEYS if res[k]["p_emp"] > 0.30))
    elif v >= 2.0:
        if all(p >= 0.70 for p in pe):
            return "YES", ["ITO2023 >= 2.0 and every rule model has empirical P(yes) >= 0.70"], res
        reasons.append("ITO2023 >= 2.0 but some rule model has empirical P(yes) < 0.70: "
                       + ", ".join(f"{k}={res[k]['p_emp']:.2f}" for k in RULE_KEYS if res[k]["p_emp"] < 0.70))
    elif v >= 1.8:
        if all(p >= 0.80 for p in pe):
            return "YES", ["1.8 <= ITO2023 < 2.0 and every rule model has empirical P(yes) >= 0.80"], res
        reasons.append("1.8 <= ITO2023 < 2.0 needs every rule model P(yes) >= 0.80; failing: "
                       + ", ".join(f"{k}={res[k]['p_emp']:.2f}" for k in RULE_KEYS if res[k]["p_emp"] < 0.80))
    else:
        reasons.append(f"ITO2023 = {v:.2f} lies in the ambiguous band (0.8, 1.8); rule models empirical P(yes): "
                       + ", ".join(f"{k}={res[k]['p_emp']:.2f}" for k in RULE_KEYS))
    return "DO NOT SEND", reasons, res


TUIK_FILE = "tcmb_consumer_prices_en_retrieved20261126.html"
ITO95_FILE = "ito_portal_rapor03_gecinme1995_aylik_retrieved20261126.html"
ITO23_FILE = "ito_portal_rapor03_ist_tufe2023_aylik_retrieved20261126.html"


def load_all(src):
    return (load_tuik(os.path.join(src, TUIK_FILE)), load_ito(os.path.join(src, ITO95_FILE)),
            load_ito(os.path.join(src, ITO23_FILE)))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    if not args:
        print(__doc__); sys.exit(1)
    src = args[0]
    opt = {}
    i = 1
    while i < len(args):
        opt[args[i].lstrip("-")] = float(args[i + 1].replace(",", ".")); i += 2
    tuik, ito95, ito23 = load_all(src)

    be, be_lo, be_hi, yoy_oct, mom_nov25 = breakeven(tuik)
    print(f"Inputs: TurkStat Oct-2026 y/y {yoy_oct:.2f}%, Nov-2025 m/m {mom_nov25:.2f}%")
    print(f"Break-even Nov-2026 m/m for >=30.00% (unrounded >= {THRESH}): {be:.3f}% "
          f"(rounding range {be_lo:.3f}..{be_hi:.3f})")
    for t in (0.90, 1.00, 1.03, 1.04, 1.05, 1.09, 1.10, 1.20, 1.50):
        print(f"   Nov m/m {t:.2f}% -> annual {annual_from_mom(tuik, t):.2f}%")

    models = build_models(tuik, ito95, ito23)

    if not opt:
        # --- November history
        print("\nTurkStat November m/m, 2005-2025 (and Nov minus Oct):")
        rows = []
        for y in range(2005, 2026):
            nov = tuik[(y, 11)][1]; oct_ = tuik[(y, 10)][1]
            rows.append((y, nov, oct_, nov - oct_, ito95.get((y, 11)), ito95.get((y, 10)), ito23.get((y, 11))))
            print(f"   {y}: Nov {nov:5.2f}  Oct {oct_:5.2f}  Nov-Oct {nov - oct_:+5.2f}  "
                  f"ITO1995 Nov {ito95.get((y, 11))}  ITO2023 Nov {ito23.get((y, 11))}")
        for lab, yrs in (("2005-2025", range(2005, 2026)), ("2016-2025", range(2016, 2026)),
                         ("2021-2025", range(2021, 2026))):
            v = [tuik[(y, 11)][1] for y in yrs]
            print(f"   {lab}: Nov m/m >= {be:.2f}% in {sum(1 for x in v if x >= be)}/{len(v)} years; "
                  f"median {st.median(v):.2f}")
        out = os.path.join(src, "..", "nov_history.csv")
        with open(out, "w", encoding="utf-8") as f:
            f.write("year,tuik_nov_mom,tuik_oct_mom,nov_minus_oct,ito1995_nov_mom,ito1995_oct_mom,ito2023_nov_mom\n")
            for r in rows:
                f.write(",".join("" if v is None else (f"{v:.2f}" if isinstance(v, float) else str(v)) for v in r) + "\n")
        out = os.path.join(src, "..", "monthly_pairs.csv")
        with open(out, "w", encoding="utf-8") as f:
            f.write("year,month,tuik_mom,tuik_yoy,ito1995_mom,ito2023_mom\n")
            for (y, m) in sorted(tuik):
                f.write(f"{y},{m},{tuik[(y, m)][1]:.2f},{tuik[(y, m)][0]:.2f},"
                        f"{'' if (y, m) not in ito95 else f'{ito95[(y, m)]:.2f}'},"
                        f"{'' if (y, m) not in ito23 else f'{ito23[(y, m)]:.2f}'}\n")
        # --- model table
        print("\nModels (TurkStat m/m = a + b*ITO m/m):")
        for m in models:
            ib = ito_breakeven(m, be)
            print(f" - {m['name']}: n={m['n']} a={m['a']:.3f} b={m['b']:.3f} resid_sd={m['s']:.3f} "
                  f"R2={m['r2']:.2f} -> break-even ITO = {ib:.2f}%")
        p = nov_pairs(tuik, ito95, range(2005, 2026))
        print("\nNovember gaps TurkStat - ITO1995:", ", ".join(f"{y}:{b - a:+.2f}" for y, a, b in p))
        p = all_pairs(tuik, ito23, (2024, 1), (2026, 10))
        print("Monthly gaps TurkStat - ITO2023 2024-2026:", ", ".join(f"{y}-{m:02d}:{t - v:+.2f}" for y, m, v, t in p))
        # --- probability grid
        print("\nP(TurkStat Nov m/m >= break-even | ITO reading), normal approx / empirical residuals:")
        grid = [0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0, 2.2, 2.5]
        for m in models:
            if not m["res"]:
                continue
            cells = []
            for v in grid:
                mu, pn, pe = p_yes(m, v, be)
                cells.append(f"{v:.1f}:{pn:.2f}")
            print(f" - {m['name'][:70]:70s} " + " ".join(cells))
        # --- out-of-sample test of model 2a
        ro, mo, rg, mg, n_oos, oos_rows = rolling_oos(tuik, ito23)
        print(f"\nRolling out-of-sample test, model 2a (fit on 2024-01..t-1, predict t), t = 2025-07..2026-10, n={n_oos}:")
        print(f"   OLS: RMSE {ro:.3f}, mean error (actual - predicted) {mo:+.3f}")
        print(f"   Gap: RMSE {rg:.3f}, mean error {mg:+.3f}")
        print("   " + ", ".join(f"{k[0]}-{k[1]:02d}: ito {xi:.2f} tk {yt:.2f} ols {po:.2f} gap {pg:.2f}"
                                for k, xi, yt, po, pg in oos_rows))
        # --- decision rule on a grid (empirical P, the four rule models)
        print("\nDecision rule grid (empirical P(yes): 2a_ols 2a_gap 2026_ols 2026_gap -> decision):")
        for k in range(4, 26):
            v = k / 10
            dec, _, res = decide(models, v, be)
            print(f"   ITO2023 {v:.1f}: " + " ".join(f"{res[q]['p_emp']:.2f}" for q in RULE_KEYS) + f" -> {dec}")
        out = os.path.join(src, "..", "ito_decision_grid.csv")
        usable = [m for m in models if m["res"]]
        with open(out, "w", encoding="utf-8") as f:
            f.write("ito_mom," + ",".join('"' + m["name"].replace('"', "'") + " [" + m["idx"] + "] P(yes) " + kind + '"'
                                          for m in usable for kind in ("normal", "empirical")) + ",decision_rule\n")
            for k in range(0, 31):
                v = k / 10
                cells = []
                for m in usable:
                    _, pn, pe = p_yes(m, v, be)
                    cells += [f"{pn:.3f}", f"{pe:.3f}"]
                f.write(f"{v:.1f}," + ",".join(cells) + f",{decide(models, v, be)[0]}\n")
        print("\nwrote nov_history.csv, monthly_pairs.csv, ito_decision_grid.csv next to sources/")
        return

    # ---------------- Phase 2 projection
    print("\nPhase 2 projection")
    for key in ("ito2023", "ito1995"):
        if key not in opt:
            continue
        v = opt[key]
        print(f"\nITO Nov-2026 m/m ({key}) = {v:.2f}%")
        for m in models:
            if m["idx"] != key:
                continue
            mu, pn, pe = p_yes(m, v, be)
            print(f" - {m['name'][:72]:72s} pred m/m {mu:5.2f}% -> annual {annual_from_mom(tuik, mu):5.2f}% | "
                  f"P(>=30.00) normal {pn:.2f} empirical {pe:.2f} | ITO break-even {ito_breakeven(m, be):.2f}%")
    if "ito2023" in opt:
        dec, why, _ = decide(models, opt["ito2023"], be)
        print(f"\nDecision rule (ITO2023 only; ITO1995 is context): {dec}")
        for w in why:
            print("   " + w)


if __name__ == "__main__":
    main()
