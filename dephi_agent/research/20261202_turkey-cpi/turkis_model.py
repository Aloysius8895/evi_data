"""Türk-İş Ankara kitchen inflation -> TurkStat food m/m -> TurkStat headline m/m -> P(Nov 2026 annual >= 30.00%).

Usage (python -I, from any directory):
  python -I turkis_model.py                 full analysis to stdout, writes turkis_paired_history.csv and
                                            turkis_decision_grid.csv next to this file
  python -I turkis_model.py --reading 0.59  probability and decision for one Türk-İş November reading

Inputs (saved primary records):
  second/turkis_food_monthly.csv        Türk-İş monthly "mutfak enflasyonu aylık" (verbatim, from the site's
                                        WordPress REST dump, category 500), with article links
  sources/turkis_history/index.csv      article:published_time of each Türk-İş article (pages fetched 2026-11-27)
  sources/tuik_food_history/tuik_food_monthly.csv
                                        TurkStat "Gıda ve alkolsüz içecekler" and headline CPI m/m as restated in
                                        CBRT "Aylık Fiyat Gelişmeleri" Table 1 (first release), one PDF per month
  monthly_pairs.csv                     TurkStat headline m/m from the CBRT Consumer Prices page (cross-check)

Model
  (a) F_t = a + b * TK_t + c * F_(t-1) + e_t (TurkStat food m/m on same-month Türk-İş m/m and last month's
      TurkStat food m/m), 2022-01..2026-10 (Türk-İş switched to a new nutrition basket in January 2022).
      Türk-İş month t correlates more with TurkStat food t-1 (0.46) than with t (0.41), so b is taken holding
      F_(t-1) fixed: October's TurkStat figure was public (3 Nov) before the CBRT survey (9-11 Nov).
      One-variable fits on other samples are printed for comparison. Rolling out-of-sample check from 2024-01.
  (b) Headline: H = S + w * (F_hat(x) - F_hat(x_ref)) + u.
      S = 1.09 (CBRT Survey of Market Participants, Nov 2026, expectation for November CPI m/m, survey 9-11 Nov).
      w = 1.61 / 6.59 = 0.2443: January 2026 (first month of the 2025=100 basket) food contributed 1.61 pt of the
          4.84% monthly rise on a 6.59% food increase (Ministry of Treasury and Finance "Update on Turkish Economy",
          2026-02-03, restating TurkStat; saved sources/tuik_food_history/hmb_update_cpi_jan2026_retrieved20261127.pdf).
          Press reports of the TurkStat weight table give 24.44%.
      x_ref = reading the survey implicitly assumed; unknown, so two variants: median Türk-İş m/m of the last
          12 months (2025-11..2026-10) and median of the November readings 2022-2025.
      u ~ Normal(0, sigma), sigma in {0.35, 0.45, 0.55} pt (consensus error for one month of Turkish CPI is not in
          our records, so a range is used). The food surprise is part of the survey's total error, so the SD given
          the reading is at most sigma; sigma itself is used (conservative).
  P(yes | x) = P(H >= 1.045) for each of the 6 variants (2 x_ref x 3 sigma). Decision uses the min and max.
"""
import argparse
import csv
import math
import pathlib
import statistics as st
import sys

HERE = pathlib.Path(__file__).resolve().parent
BE = 1.045          # Nov m/m needed for 30.00% (notes.md section 1)
S_SURVEY = 1.09     # CBRT SMP Nov 2026, current-month CPI expectation
W_FOOD = round(1.61 / 6.59, 4)  # 0.2443: Jan 2026 food contribution 1.61 pt on food m/m 6.59% (2026 basket weight)
SIGMAS = (0.35, 0.45, 0.55)
P_NO, P_YES = 0.35, 0.65
MAIN_START = (2022, 1)
EXCLUDE = {(2021, 12)}  # Türk-İş 25.75% in Dec 2021 (currency crash month); outside main sample anyway


def page_value(path):
    """Monthly kitchen inflation from a saved Türk-İş article: headline 'MUTFAK ENFLASYONU AYLIK %x' or the body
    sentence '... asgari harcama tutarındaki artış ... bir önceki aya göre (yüzde|%) x ...'. None if neither."""
    import html as _h
    import re
    raw = pathlib.Path(path).read_text(encoding="utf-8", errors="replace")
    t = re.sub(r"\s+", " ", _h.unescape(re.sub(r"<[^>]+>", " ", raw)))
    m = re.search(r"MUTFAK\s+ENFLASYONU\s+AYLIK\s*%\s*(-?\d+(?:,\d+)?)", t)
    if m:
        return float(m.group(1).replace(",", "."))
    m = re.search(r"asgari harcama tutarındaki (artış|azalış)[^.]{0,40}bir önceki aya göre\s*(?:yüzde|%)\s*(-?\d+,\d+)", t)
    if m:
        v = float(m.group(2).replace(",", "."))
        return -v if m.group(1) == "azalış" else v
    return None


def load():
    tk = {}
    for r in csv.DictReader(open(HERE / "second" / "turkis_food_monthly.csv", encoding="utf-8")):
        if r["food_mom_pct"]:
            tk[(int(r["year"]), int(r["month"]))] = dict(tk=float(r["food_mom_pct"]), tk_url=r["link"],
                                                          tk_sentence=r["sentence"])
    pub = {}
    p = HERE / "sources" / "turkis_history" / "index.csv"
    if p.exists():
        for r in csv.DictReader(open(p, encoding="utf-8")):
            k = (int(r["year"]), int(r["month"]))
            pub[k] = r["published_time"]
            if k not in tk and r["file"]:
                v = page_value(HERE / "sources" / "turkis_history" / r["file"])
                if v is not None:  # month the REST-dump parser missed; value read verbatim from the saved page
                    tk[k] = dict(tk=v, tk_url=r["link"], tk_sentence="(from saved page)")
    food = {}
    for r in csv.DictReader(open(HERE / "sources" / "tuik_food_history" / "tuik_food_monthly.csv", encoding="utf-8")):
        if r["tuik_food_mom"]:
            food[(int(r["year"]), int(r["month"]))] = dict(
                food=float(r["tuik_food_mom"]), food_yoy=float(r["tuik_food_yoy"]) if r["tuik_food_yoy"] else None,
                head_pdf=float(r["tuik_headline_mom"]) if r["tuik_headline_mom"] else None, food_url=r["pdf_url"])
    head = {}
    for r in csv.DictReader(open(HERE / "monthly_pairs.csv", encoding="utf-8")):
        head[(int(r["year"]), int(r["month"]))] = float(r["tuik_mom"])
    return tk, pub, food, head


def ols(x, y):
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x)
    b = sum((a - mx) * (c - my) for a, c in zip(x, y)) / sxx
    a = my - b * mx
    res = [c - (a + b * xx) for xx, c in zip(x, y)]
    s = math.sqrt(sum(r * r for r in res) / (n - 2))
    syy = sum((c - my) ** 2 for c in y)
    r2 = 1 - sum(r * r for r in res) / syy
    se_b = s / math.sqrt(sxx)
    return dict(a=a, b=b, s=s, r2=r2, n=n, t_b=b / se_b, mx=mx, sxx=sxx, res=res)


def phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def pairs(tk, food, start, end=(2026, 10), months=None, lag=0):
    ks = []
    for (y, m) in sorted(food):
        if not (start <= (y, m) <= end) or (y, m) in EXCLUDE:
            continue
        if months and m not in months:
            continue
        src = (y, m) if lag == 0 else ((y, m - 1) if m > 1 else (y - 1, 12))
        if src in tk:
            ks.append(((y, m), tk[src]["tk"], food[(y, m)]["food"]))
    return ks


def fit(tk, food, start, **kw):
    ps = pairs(tk, food, start, **kw)
    return ols([p[1] for p in ps], [p[2] for p in ps]), ps


def rolling_oos(tk, food, start=MAIN_START, first=(2024, 1)):
    errs, errs0 = [], []
    ps = pairs(tk, food, start)
    for i, (k, x, y) in enumerate(ps):
        if k < first:
            continue
        hist = [p for p in ps if p[0] < k]
        m = ols([p[1] for p in hist], [p[2] for p in hist])
        errs.append(y - (m["a"] + m["b"] * x))
        errs0.append(y - st.mean(p[2] for p in hist))  # no-information benchmark: past mean of TurkStat food
    rmse = lambda e: math.sqrt(sum(v * v for v in e) / len(e))
    return dict(n=len(errs), rmse=rmse(errs), rmse_mean=rmse(errs0), bias=st.mean(errs))


def refs(tk):
    last12 = [tk[(2025, 11)]["tk"], tk[(2025, 12)]["tk"]] + [tk[(2026, m)]["tk"] for m in range(1, 11)]
    novs = [tk[(y, 11)]["tk"] for y in (2022, 2023, 2024, 2025)]
    return {"median TK 2025-11..2026-10": st.median(last12), "median TK Novembers 2022-2025": st.median(novs)}


def probs(model, x, ref_vals):
    """P(yes) for each variant: (ref_name, sigma, mean_H, p)."""
    out = []
    for name, xr in ref_vals.items():
        mu = S_SURVEY + W_FOOD * model["b"] * (x - xr)
        for sg in SIGMAS:
            # sigma is the total one-month error of the survey mean; the food surprise is part of it, so the
            # conditional SD given the reading is at most sigma. Using sigma itself is the conservative choice.
            out.append((name, sg, mu, 1 - phi((BE - mu) / sg)))
    return out


def decide(model, x, ref_vals):
    ps = [p[3] for p in probs(model, x, ref_vals)]
    lo, hi = min(ps), max(ps)
    if hi <= P_NO:
        return "NO", lo, hi
    if lo >= P_YES:
        return "YES", lo, hi
    return "NONE", lo, hi


def prev_k(k):
    return (k[0], k[1] - 1) if k[1] > 1 else (k[0] - 1, 12)


def ols2(rows):
    """y = a + b*x1 + c*x2 by least squares; rows = [(x1, x2, y)]."""
    import numpy as np
    X = np.array([[1.0, r[0], r[1]] for r in rows])
    y = np.array([r[2] for r in rows])
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    res = y - X @ coef
    n = len(y)
    s = math.sqrt(float(res @ res) / (n - 3))
    cov = s * s * np.linalg.inv(X.T @ X)
    r2 = 1 - float(res @ res) / float(((y - y.mean()) ** 2).sum())
    return dict(a=float(coef[0]), b=float(coef[1]), c=float(coef[2]), s=s, r2=r2, n=n,
                t_b=float(coef[1] / math.sqrt(cov[1, 1])), t_c=float(coef[2] / math.sqrt(cov[2, 2])))


def pairs2(tk, food, start, end=(2026, 10)):
    out = []
    for k in sorted(food):
        if start <= k <= end and k not in EXCLUDE and k in tk and prev_k(k) in food:
            out.append((k, tk[k]["tk"], food[prev_k(k)]["food"], food[k]["food"]))
    return out


def rolling_oos2(tk, food, start=MAIN_START, first=(2024, 1)):
    ps = pairs2(tk, food, start)
    e2, e1, e0 = [], [], []
    for k, x, fp, y in ps:
        if k < first:
            continue
        hist = [p for p in ps if p[0] < k]
        m2 = ols2([(p[1], p[2], p[3]) for p in hist])
        e2.append(y - (m2["a"] + m2["b"] * x + m2["c"] * fp))
        m1 = ols([p[1] for p in hist], [p[3] for p in hist])
        e1.append(y - (m1["a"] + m1["b"] * x))
        m0 = ols([p[2] for p in hist], [p[3] for p in hist])  # previous month's TurkStat food only
        e0.append(y - (m0["a"] + m0["b"] * fp))
    rmse = lambda e: math.sqrt(sum(v * v for v in e) / len(e))
    return dict(n=len(e2), rmse=rmse(e2), rmse_tk_only=rmse(e1), rmse_prev_only=rmse(e0))


def main_model(tk, food):
    """TurkStat food_t = a + b*TK_t + c*food_(t-1), 2022-01..2026-10. b is the Türk-İş effect holding the previous
    month's TurkStat food fixed (October 2026 was public on 3 Nov, before the CBRT survey of 9-11 Nov)."""
    m = ols2([(p[1], p[2], p[3]) for p in pairs2(tk, food, MAIN_START)])
    m["f_prev"] = food[(2026, 10)]["food"]
    return m


def food_hat(m, x):
    return m["a"] + m["b"] * x + m.get("c", 0) * m.get("f_prev", 0)


def analysis(tk, pub, food, head):
    print("== data")
    allk = sorted(set(tk) & set(food))
    print(f"TurkStat food months parsed: {len(food)} ({min(food)}..{max(food)}); Türk-İş months with stated m/m: "
          f"{len([k for k in tk if k >= (2020, 1)])} since 2020; paired 2020-01..2026-10: {len(allk)}")
    bad = [(k, food[k]['head_pdf'], head.get(k)) for k in food if food[k]['head_pdf'] is not None and head.get(k) is not None
           and abs(food[k]['head_pdf'] - head[k]) > 0.001]
    print("headline in CBRT PDF Table 1 vs CBRT Consumer Prices page, mismatches:", bad or "none")
    print("\n== (a) TurkStat food m/m = a + b * Türk-İş m/m")
    rows = []
    for label, kw in [("2020-01..2026-10 (excl. 2021-12)", dict(start=(2020, 1))),
                      ("2022-01..2026-10 [MAIN]", dict(start=(2022, 1))),
                      ("2024-01..2026-10", dict(start=(2024, 1))),
                      ("2026-01..2026-10", dict(start=(2026, 1))),
                      ("Novembers 2020-2025", dict(start=(2020, 1), months={11})),
                      ("lag: food_t on TK_(t-1), 2022-01..", dict(start=(2022, 1), lag=1))]:
        m, ps = fit(tk, food, **kw)
        rows.append((label, m))
        print(f"{label:38s} n={m['n']:3d} a={m['a']:+.3f} b={m['b']:+.3f} (t={m['t_b']:+.2f}) "
              f"resid SD={m['s']:.3f} R2={m['r2']:.3f}")
    for start in [(2020, 1), (2022, 1)]:
        o = rolling_oos(tk, food, start=start)
        print(f"rolling OOS 2024-01..2026-10, fit from {start}: n={o['n']} RMSE={o['rmse']:.3f} "
              f"(past-mean benchmark {o['rmse_mean']:.3f}), mean error {o['bias']:+.3f}")
    m2 = main_model(tk, food)
    print(f"[MAIN, used for decisions] food_t = a + b*TK_t + c*food_(t-1), 2022-01..2026-10: n={m2['n']} "
          f"a={m2['a']:+.3f} b={m2['b']:+.3f} (t={m2['t_b']:+.2f}) c={m2['c']:+.3f} (t={m2['t_c']:+.2f}) "
          f"resid SD={m2['s']:.3f} R2={m2['r2']:.3f}")
    for st_ in [(2020, 1), (2022, 1)]:
        o2 = rolling_oos2(tk, food, start=st_)
        print(f"rolling OOS 2024-01..2026-10, fit from {st_}: n={o2['n']} RMSE two-var {o2['rmse']:.3f}, "
              f"TK only {o2['rmse_tk_only']:.3f}, previous-month TurkStat food only {o2['rmse_prev_only']:.3f}")
    print("\nNovember pairs (TK, TurkStat food, TurkStat headline):")
    for y in range(2020, 2026):
        k = (y, 11)
        print(" ", y, tk.get(k, {}).get("tk"), food.get(k, {}).get("food"), head.get(k))
    print("October 2026:", tk[(2026, 10)]["tk"], food[(2026, 10)]["food"], head[(2026, 10)])
    m = main_model(tk, food)
    rv = refs(tk)
    print("\n== (b) headline: H = S + w*b*(x - x_ref) + u;  S =", S_SURVEY, " w =", W_FOOD, " refs:", rv)
    print("break-even reading per variant (x where mean H = 1.045):")
    for name, xr in rv.items():
        print(f"  {name}: x = {xr + (BE - S_SURVEY) / (W_FOOD * m['b']):.2f}" if m['b'] > 0 else "  b<=0")
    return m, rv


def grid(m, rv, path):
    out = []
    x = -1.0
    while x <= 5.0001:
        ps = probs(m, round(x, 2), rv)
        d, lo, hi = decide(m, round(x, 2), rv)
        row = dict(turkis_reading=f"{x:.2f}", food_hat=f"{food_hat(m, x):.3f}")
        for name, sg, mu, p in ps:
            short = "ref12m" if "2025-11" in name else "refNov"
            row[f"meanH_{short}"] = f"{mu:.3f}"
            row[f"P_{short}_s{sg:.2f}"] = f"{p:.3f}"
        row.update(P_min=f"{lo:.3f}", P_max=f"{hi:.3f}", decision={"NO": "SEND NO", "YES": "SEND YES"}.get(d, "DO NOT SEND"))
        out.append(row)
        x += 0.05
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    return out


def paired_history(tk, pub, food, head, path):
    rows = []
    for k in sorted(set(tk) | set(food)):
        if k < (2020, 1) or k > (2026, 10):
            continue
        t, f_ = tk.get(k), food.get(k)
        rows.append(dict(month=f"{k[0]}-{k[1]:02d}",
                         turkis_ankara_food_mom_pct=t["tk"] if t else "",
                         turkis_published_utc=pub.get(k, ""),
                         turkstat_food_mom_pct=f_["food"] if f_ else "",
                         turkstat_food_yoy_pct=(f_["food_yoy"] if f_ and f_["food_yoy"] is not None else ""),
                         turkstat_headline_mom_pct=head.get(k, ""),
                         used_in_main_fit="yes" if (t and f_ and k >= MAIN_START and k not in EXCLUDE) else "no",
                         turkis_source=t["tk_url"] if t else "",
                         turkstat_food_source=f_["food_url"] if f_ else "",
                         turkstat_headline_source="https://www.tcmb.gov.tr/wps/wcm/connect/EN/TCMB+EN/Main+Menu/Statistics/Inflation+Data/Consumer+Prices"))
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reading", type=lambda s: float(s.replace(",", ".")))
    a = ap.parse_args()
    tk, pub, food, head = load()
    if a.reading is None:
        m, rv = analysis(tk, pub, food, head)
        g = grid(m, rv, HERE / "turkis_decision_grid.csv")
        paired_history(tk, pub, food, head, HERE / "turkis_paired_history.csv")
        sends = [r for r in g if r["decision"] != "DO NOT SEND"]
        no = [float(r["turkis_reading"]) for r in g if r["decision"] == "SEND NO"]
        yes = [float(r["turkis_reading"]) for r in g if r["decision"] == "SEND YES"]
        print(f"\ngrid -1..5: SEND NO at readings <= {max(no):.2f}" if no else "\ngrid: no SEND NO cell",
              f"; SEND YES at readings >= {min(yes):.2f}" if yes else "; no SEND YES cell")
        ext = next((v / 100 for v in range(500, 1501, 5) if decide(m, v / 100, rv)[0] == "YES"), None)
        print(f"  beyond the grid: first SEND YES reading = {ext}" if ext else "  no SEND YES reading up to 15%")
        extn = next((-v / 100 for v in range(100, 1501, 5) if decide(m, -v / 100, rv)[0] == "NO"), None)
        print(f"  beyond the grid: first SEND NO reading = {extn}" if extn else "  no SEND NO reading down to -15%")
        tks = [tk[k]["tk"] for k in tk if (2022, 1) <= k <= (2026, 10)]
        print(f"  Türk-İş m/m 2022-01..2026-10: n={len(tks)} min {min(tks)} max {max(tks)}; share in SEND NO zone: "
              f"{sum(v <= (extn if extn is not None else -99) for v in tks) / len(tks):.2f} (<= {extn}); share >= {ext}: {sum(v >= (ext or 99) for v in tks) / len(tks):.2f}")
        for x in ("-1.00", "0.00", "0.60", "1.00", "2.00", "3.00", "4.00", "5.00"):
            r = next(r for r in g if r["turkis_reading"] == x)
            print(f"  x={x}: P range {r['P_min']}..{r['P_max']} -> {r['decision']}")
    else:
        m = main_model(tk, food)
        rv = refs(tk)
        for name, sg, mu, p in probs(m, a.reading, rv):
            print(f"{name:32s} sigma={sg:.2f} mean H={mu:.3f} P(yes)={p:.3f}")
        print(decide(m, a.reading, rv))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
