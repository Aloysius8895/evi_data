"""Does US Treasury DTS withheld-tax growth predict the BLS first-print NFP change?

Inputs (sources/dts/, read 2026-11-27 05:21 UTC from api.fiscaldata.treasury.gov):
  dts_federal_tax_deposits_withheld_*.json        old DTS Table IV "Withheld Income and Employment Taxes",
                                                    2005-10-03..2023-02-13 (field tax_deposit_today_amt, $ mn)
  dts_deposits_withheld_individual_fica_*.json     new DTS Table II deposits "Taxes - Withheld Individual/FICA",
                                                    2023-02-14.. (field transaction_today_amt, $ mn)
  NFP first prints: nfp_model.nfp_first_prints() (Philadelphia Fed RTDSM + BLS API for 2026-10).

The two DTS series are not spliced: at the 2023-02-14 switch the new table restated Feb-2023 month-to-date
at 123,123 vs 129,872 in the old table (ratio 0.948). Any y/y window that mixes the two series is dropped.

Signals for reference month M (deposit days = dates present in the DTS):
  cal  : sum over deposit days of M / same for M-12  - 1
  day  : (sum/ndays)(M) / (sum/ndays)(M-12) - 1
  wk   : sum over [first,last deposit day of M] / sum over the same window shifted -364 days (same weekdays) - 1
  wk2  : same with -728 days (two-year growth; skips the 2025 shutdown base in Nov 2026)
Predictor x(M) = g(M) - mean g(M-1..M-3)   (acceleration; level effects of tax law cancel within a year)
Target    y(M) = NFP_fp(M) - mean NFP_fp(M-1..M-3)   (k jobs)

Usage:  python -I dts_backtest.py            -> report to stdout (saved as dts_backtest_output_<date>.txt)
        import dts_backtest as db; db.model() -> decision model used by dts_fill.py
"""
import datetime as dt
import glob
import json
import math
import os
import statistics as st
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import nfp_model as nm  # noqa: E402

DTS = os.path.join(HERE, "sources", "dts")
THRESH = 90.0
COVID = ("2020:01", "2021:12")
SPLICE = dt.date(2023, 2, 14)


def load_daily(extra_new=None):
    """{date: (amount_mn, series)}; extra_new: optional list of new-table rows (dicts) to add/override."""
    out = {}
    fo = sorted(glob.glob(os.path.join(DTS, "dts_federal_tax_deposits_withheld_*.json")))[-1]
    for r in json.load(open(fo, encoding="utf-8"))["data"]:
        out[dt.date.fromisoformat(r["record_date"])] = (float(r["tax_deposit_today_amt"]), "old")
    fn = sorted(glob.glob(os.path.join(DTS, "dts_deposits_withheld_individual_fica_*.json")))[-1]
    rows = json.load(open(fn, encoding="utf-8"))["data"] + list(extra_new or [])
    for r in rows:
        out[dt.date.fromisoformat(r["record_date"])] = (float(r["transaction_today_amt"]), "new")
    return out


def ym(d):
    return f"{d.year}:{d.month:02d}"


def month_days(daily, m):
    return sorted(d for d in daily if ym(d) == m)


def window_sum(daily, a, b):
    days = [d for d in daily if a <= d <= b]
    ser = {daily[d][1] for d in days}
    return (sum(daily[d][0] for d in days), len(days), ser)


def signals(daily, m, last=None):
    """growth signals for month m; last: optional cut-off date inside m (partial month)."""
    days = month_days(daily, m)
    if last:
        days = [d for d in days if d <= last]
    if not days:
        return None
    f, l = days[0], days[-1]
    cur, n, s1 = window_sum(daily, f, l)
    out = {"first": f, "last": l, "n": n, "sum": cur}
    py = nm.ym_add(m, -12)
    pdays = month_days(daily, py)
    if last:  # same number of deposit days in last year's month
        pdays = pdays[:n]
    if pdays:
        p, pn, s2 = window_sum(daily, pdays[0], pdays[-1])
        if len(s1 | s2) == 1 and pn:
            out["cal"] = cur / p - 1
            out["day"] = (cur / n) / (p / pn) - 1
    for key, shift in (("wk", 364), ("wk2", 728)):
        a, b = f - dt.timedelta(days=shift), l - dt.timedelta(days=shift)
        p, pn, s2 = window_sum(daily, a, b)
        if pn and len(s1 | s2) == 1:
            out[key] = cur / p - 1
            out[key + "_base"] = (a, b, p, pn)
    return out


def excluded(m):
    return COVID[0] <= m <= COVID[1]


def build(daily=None):
    daily = daily or load_daily()
    nfp = nm.nfp_first_prints()
    months = sorted({ym(d) for d in daily})
    sig = {m: signals(daily, m) for m in months}
    rows = []
    for m in months:
        if m not in nfp or excluded(m) or m < "2007:01":
            continue
        prev = [nfp.get(nm.ym_add(m, -k), (None,))[0] for k in (1, 2, 3)]
        if None in prev:
            continue
        r = {"month": m, "nfp": nfp[m][0], "prev3": sum(prev) / 3, "y": nfp[m][0] - sum(prev) / 3}
        for key in ("cal", "day", "wk", "wk2"):
            g = sig[m] and sig[m].get(key)
            gp = [sig.get(nm.ym_add(m, -k)) and sig[nm.ym_add(m, -k)].get(key) for k in (1, 2, 3)]
            r[key] = g
            r["acc_" + key] = (g - sum(gp) / 3) if g is not None and None not in gp else None
            g1 = gp[0]
            r["d1_" + key] = (g - g1) if g is not None and g1 is not None else None
        rows.append(r)
    return rows, sig, nfp, daily


def rm(v):
    return math.sqrt(sum(x * x for x in v) / len(v))


def loo_test(rows, xkey, pred):
    sel = [r for r in rows if pred(r["month"]) and r.get(xkey) is not None]
    X = [[r[xkey] * 100] for r in sel]  # in percentage points
    Y = [r["y"] for r in sel]
    if len(Y) < 10:
        return None
    b, _ = nm.ols(X, Y)
    e = nm.loo(X, Y)
    e0 = [v - (sum(Y) - v) / (len(Y) - 1) for v in Y]
    return {"n": len(Y), "slope": b[1], "corr": st.correlation([x[0] for x in X], Y), "with": rm(e), "without": rm(e0)}


SAMPLES = {
    "2010-01..2019-12": lambda m: "2010:01" <= m <= "2019:12",
    "recent": lambda m: "2022:04" <= m and not ("2023:02" <= m <= "2024:05"),
    "pooled": lambda m: ("2010:01" <= m <= "2019:12") or ("2022:04" <= m and not ("2023:02" <= m <= "2024:05")),
    "pooled, Apr-Dec only": lambda m: (("2010:01" <= m <= "2019:12") or ("2022:04" <= m and not ("2023:02" <= m <= "2024:05")))
    and int(m[5:]) >= 4,
}


def model(daily=None, key="wk", target="2026:11", sample="pooled", built=None):
    """Decision model NFP_fp(M) = c + b*acc(M)[pp] + w*prev3(M), fitted on SAMPLES[sample], LOO errors."""
    rows, sig, nfp, daily = built or build(daily)
    pred = SAMPLES[sample]
    sel = [r for r in rows if pred(r["month"]) and r.get("acc_" + key) is not None]
    X = [[r["acc_" + key] * 100, r["prev3"]] for r in sel]
    Y = [r["nfp"] for r in sel]
    b, _ = nm.ols(X, Y)
    e = nm.loo(X, Y)
    eb = nm.loo([[x[1]] for x in X], Y)
    prev3 = sum(nfp[nm.ym_add(target, -k)][0] for k in (1, 2, 3)) / 3
    return {"c": b[0], "b_acc": b[1], "b_prev3": b[2], "sd": rm(e), "sd_no_dts": rm(eb), "errors": e, "n": len(Y),
            "prev3": prev3, "key": key, "sig": sig, "first": sel[0]["month"], "last": sel[-1]["month"]}


def prob(acc_pp, M):
    mu = M["c"] + M["b_acc"] * acc_pp + M["b_prev3"] * M["prev3"]
    pn = 1 - nm.phi((THRESH - 0.5 - mu) / M["sd"])
    pe = sum(1 for err in M["errors"] if mu + err >= THRESH - 0.5) / len(M["errors"])
    return mu, pn, pe


def main():
    rows, sig, nfp, daily = build()
    # sanity 1: daily sums reproduce month-to-date
    print("check: months =", len(sig), "deposit days =", len(daily))
    # sanity 2: does calendar-month y/y track 12-month employment growth at all? (it should, loosely)
    yy = [(r["cal"], (nfp_level_growth(nfp, r["month"]))) for r in rows
          if r["cal"] is not None and nfp_level_growth(nfp, r["month"]) is not None
          and SAMPLES["pooled"](r["month"])]
    print(f"sanity: corr(cal y/y, sum of 12 NFP first prints) = {st.correlation(*zip(*yy)):+.2f} (n={len(yy)})")
    # robustness: drop months with |acc_wk| >= 10pp (mostly payday-timing artefacts)
    for xk in ("acc_wk", "acc_wk2"):
        t = [r for r in rows if SAMPLES["pooled"](r["month"]) and r.get(xk) is not None and abs(r[xk]) < 0.10]
        print(f"robustness: {xk} pooled, |acc|<10pp: n={len(t)} corr={st.correlation([r[xk] for r in t], [r['y'] for r in t]):+.2f}")
    print()
    print("Signal levels, last 16 months (y/y %, n deposit days):")
    for m in sorted(sig)[-16:]:
        s = sig[m]
        print(f"  {m} n={s['n']:2d} sum={s['sum']:9.0f} cal={_p(s.get('cal'))} day={_p(s.get('day'))} "
              f"wk={_p(s.get('wk'))} wk2={_p(s.get('wk2'))}")
    print()
    print("Incremental test: target = NFP_fp(M) - mean NFP_fp(M-1..M-3); LOO RMSE (k) with vs without predictor")
    for xk in ("acc_cal", "acc_day", "acc_wk", "acc_wk2", "d1_wk", "wk"):
        for lab, pred in SAMPLES.items():
            t = loo_test(rows, xk, pred)
            if t:
                print(f"  {xk:8s} {lab:40s} n={t['n']:3d} slope={t['slope']:+6.1f}k/pp corr={t['corr']:+.2f} "
                      f"LOO with={t['with']:6.1f} without={t['without']:6.1f}")
    print()
    print("November rows (acc_wk in pp; NFP first print k):")
    for r in rows:
        if r["month"].endswith(":11"):
            print(f"  {r['month']} wk={_p(r['wk'])} acc_wk={_pp(r['acc_wk'])} acc_wk2={_pp(r['acc_wk2'])} "
                  f"prev3={r['prev3']:6.1f} NFP_fp={r['nfp']:6.0f} >=90:{int(r['nfp'] >= 90)}")
    print()
    # hit rate: sign of acc vs sign of surprise
    for xk in ("acc_wk", "acc_wk2"):
        s = [r for r in rows if SAMPLES["pooled"](r["month"]) and r.get(xk) is not None]
        agree = sum(1 for r in s if (r[xk] > 0) == (r["y"] > 0))
        print(f"sign agreement {xk}: {agree}/{len(s)} = {agree / len(s):.2f}")
        # terciles
        q = st.quantiles([r[xk] for r in s], n=3)
        for lo, hi, lab in ((-9, q[0], "low"), (q[0], q[1], "mid"), (q[1], 9, "high")):
            t = [r for r in s if lo <= r[xk] < hi]
            print(f"   {xk} {lab:4s} tercile [{lo * 100:+.2f},{hi * 100:+.2f})pp n={len(t)} mean surprise "
                  f"{st.mean(r['y'] for r in t):+6.1f}k  share NFP_fp>=90: {sum(r['nfp'] >= 90 for r in t) / len(t):.2f}")
    print()
    for key, smp in (("wk", "pooled"), ("wk", "recent"), ("wk2", "pooled")):
        M = model(key=key, sample=smp, built=(rows, sig, nfp, daily))
        print(f"DECISION MODEL ({key}, {smp}): NFP_fp = {M['c']:.1f} + {M['b_acc']:+.2f}*acc_{key}[pp] + {M['b_prev3']:.3f}*prev3 "
              f"n={M['n']} ({M['first']}..{M['last']}) LOO SD {M['sd']:.1f}k (without DTS {M['sd_no_dts']:.1f}k); "
              f"prev3(2026-11)={M['prev3']:.1f}k")
        for a in (-3, -2, -1.5, -1, -0.5, 0, 0.5, 1, 1.5, 2, 3):
            mu, pn, pe = prob(a, M)
            print(f"   acc {a:+.1f}pp -> mean {mu:6.1f}k P(>=90k) normal {pn:.2f} empirical {pe:.2f}")
        # thresholds for the pre-registered rule
        hi = next((a / 10 for a in range(0, 200) if min(prob(a / 10, M)[1:]) >= 0.70), None)
        lo = next((-a / 10 for a in range(0, 200) if max(prob(-a / 10, M)[1:]) <= 0.30), None)
        print(f"   rule thresholds: SEND YES if acc >= {hi}pp ; SEND NO if acc <= {lo}pp")
        accs = [r["acc_" + key] * 100 for r in rows if SAMPLES["pooled"](r["month"]) and r.get("acc_" + key) is not None]
        if hi is not None:
            print(f"   historical share of months with acc >= {hi}: {sum(a >= hi for a in accs) / len(accs):.3f}; "
                  f"acc <= {lo}: {sum(a <= lo for a in accs) / len(accs) if lo is not None else 0:.3f}; "
                  f"SD of acc {st.pstdev(accs):.2f}pp")
    # export pairs
    import csv
    with open(os.path.join(HERE, "dts_nfp_backtest.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["month", "dts_withheld_sum_mn", "deposit_days", "yoy_cal", "yoy_wk364", "yoy_wk728",
                    "acc_wk364_pp", "acc_wk728_pp", "nfp_first_print_k", "nfp_prev3_first_print_mean_k",
                    "nfp_surprise_k", "source"])
        for r in rows:
            s = sig[r["month"]]
            w.writerow([r["month"].replace(":", "-"), round(s["sum"]), s["n"], _r(r["cal"]), _r(r["wk"]), _r(r["wk2"]),
                        _r(r["acc_wk"], 100), _r(r["acc_wk2"], 100), round(r["nfp"]), round(r["prev3"], 1),
                        round(r["y"], 1), "Fiscal Data DTS API (withheld line) / Philadelphia Fed RTDSM EMPLOY"])


def nfp_level_growth(nfp, m):
    v = [nfp.get(nm.ym_add(m, -k), (None,))[0] for k in range(12)]
    return None if None in v else sum(v)


def _p(x):
    return "   n/a" if x is None else f"{x * 100:+6.2f}"


def _pp(x):
    return "  n/a" if x is None else f"{x * 100:+5.2f}"


def _r(x, k=1):
    return "" if x is None else round(x * k, 5 if k == 1 else 3)


if __name__ == "__main__":
    main()
