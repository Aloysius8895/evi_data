"""US NFP (Nov 2026, BLS 2026-12-04) >= +90k: how much does the ADP first print tell us about the BLS first print?

Inputs (all in sources/, read 2026-11-27):
  phil/philfed_employMvMd_*.xlsx       Philadelphia Fed real-time data set, nonfarm payroll vintages (EMPLOY)
  bls_api_v1_CES0000000001_*.json      BLS API, current CES total nonfarm (gives the Oct-2026 first print)
  alfred_NPPTTL/*.csv                  ALFRED vintages of the old ADP series (2012-2022), as of the 15th of M+1
  alfred_ADPMNUSNERSA/*.csv            ALFRED vintages of the current ADP series (Aug-2022 on), as of the 15th of M+1
  fred/ICSA_*.csv, fred/JTSHIL_*.csv   current-vintage claims and JOLTS hires (secondary checks)

Usage:
  python -I nfp_model.py                 full analysis -> stdout (save as analysis_output_<date>.txt) + CSVs
  import nfp_model as nm; nm.prob_yes(adp_k)   probability used by fill_note.py

Everything is in thousands of jobs (k).
"""
import csv
import glob
import json
import math
import os
import statistics as st
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "sources")
sys.path.insert(0, HERE)
from xlsx_min import read_sheet  # noqa: E402

THRESH = 90.0
COVID = ("2020:01", "2021:12")  # excluded from all fits


def ym_add(ym, k):
    y, m = map(int, ym.split(":"))
    m0 = y * 12 + (m - 1) + k
    return f"{m0 // 12}:{m0 % 12 + 1:02d}"


# ---------------------------------------------------------------- data
def nfp_first_prints():
    """{YYYY:MM: (first_print_k, vintage)}; a month's first print is level(M)-level(M-1) in the first
    vintage that contains M (handles vintages that add two months at once, e.g. Oct+Nov 2025)."""
    path = sorted(glob.glob(os.path.join(SRC, "phil", "philfed_employMvMd_*.xlsx")))[-1]
    rows = read_sheet(path)
    hdr = rows[0]
    data = [r for r in rows[1:] if r]
    dates = [r[0] for r in data]
    out = {}
    for j in range(1, len(hdr)):
        col = [(r[j] if j < len(r) else None) for r in data]
        for i in range(1, len(col)):
            if isinstance(col[i], float) and isinstance(col[i - 1], float) and dates[i] not in out:
                out[dates[i]] = (col[i] - col[i - 1], hdr[j])
    # latest month(s) not yet in the Philadelphia file: take from the BLS API (current = first print
    # for the newest month only)
    bp = sorted(glob.glob(os.path.join(SRC, "bls_api_v1_CES0000000001_*.json")))[-1]
    ser = json.load(open(bp, encoding="utf-8"))["Results"]["series"][0]["data"]
    lv = {f"{d['year']}:{d['period'][1:]}": float(d["value"]) for d in ser}
    newest = max(lv)
    if newest not in out:
        out[newest] = (lv[newest] - lv[ym_add(newest, -1)], "BLS API " + os.path.basename(bp))
    return out


def adp_first_prints():
    """{YYYY:MM: (first_print_k, series, vintage_file)} from ALFRED vintage CSVs (last row of each vintage)."""
    out = {}
    for sid, scale in (("NPPTTL", 1.0), ("ADPMNUSNERSA", 1000.0)):
        for f in sorted(glob.glob(os.path.join(SRC, "alfred_" + sid, "*.csv"))):
            rows = list(csv.reader(open(f, encoding="utf-8")))[1:]
            rows = [r for r in rows if r[1] not in ("", ".")]
            if len(rows) < 2:
                continue
            ym = rows[-1][0][:7].replace("-", ":")
            vint = os.path.basename(f).split("_vintage")[1][:10]
            # vintage as of the 15th of M+1 must end at M; otherwise ADP was late/early, skip
            if ym_add(ym, 1) != vint[:7].replace("-", ":"):
                continue
            ch = (float(rows[-1][1]) - float(rows[-2][1])) / scale
            out[ym] = (ch, sid, os.path.basename(f))
    return out


def fred_series(sid):
    f = sorted(glob.glob(os.path.join(SRC, "fred", sid + "_*.csv")))[-1]
    rows = list(csv.reader(open(f, encoding="utf-8")))[1:]
    return [(r[0], float(r[1])) for r in rows if r[1] not in ("", ".")]


# ---------------------------------------------------------------- stats helpers
def ols(X, y):
    """X: list of rows (without intercept). Returns (coef incl. intercept, residuals)."""
    Xi = [[1.0] + list(r) for r in X]
    k = len(Xi[0])
    A = [[sum(r[a] * r[b] for r in Xi) for b in range(k)] for a in range(k)]
    v = [sum(r[a] * yy for r, yy in zip(Xi, y)) for a in range(k)]
    # gaussian elimination
    M = [A[i] + [v[i]] for i in range(k)]
    for c in range(k):
        p = max(range(c, k), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        for r in range(k):
            if r != c:
                f = M[r][c] / M[c][c]
                M[r] = [a - f * b for a, b in zip(M[r], M[c])]
    beta = [M[i][k] / M[i][i] for i in range(k)]
    res = [yy - sum(b * x for b, x in zip(beta, r)) for r, yy in zip(Xi, y)]
    return beta, res


def sd(res, p):
    return math.sqrt(sum(r * r for r in res) / (len(res) - p))


def phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def loo(X, y):
    """leave-one-out prediction errors"""
    errs = []
    for i in range(len(y)):
        b, _ = ols(X[:i] + X[i + 1:], y[:i] + y[i + 1:])
        pred = b[0] + sum(bb * x for bb, x in zip(b[1:], X[i]))
        errs.append(y[i] - pred)
    return errs


def corr(a, b):
    return st.correlation(a, b)


# ---------------------------------------------------------------- dataset
def build_pairs():
    nfp = nfp_first_prints()
    adp = adp_first_prints()
    rows = []
    for ym in sorted(adp):
        if ym not in nfp or COVID[0] <= ym <= COVID[1]:
            continue
        prev = [nfp.get(ym_add(ym, -k), (None,))[0] for k in (1, 2, 3)]
        if None in prev:
            continue
        rows.append({"month": ym, "adp_fp": adp[ym][0], "adp_series": adp[ym][1], "adp_vintage": adp[ym][2],
                     "nfp_fp": nfp[ym][0], "nfp_vintage": nfp[ym][1], "nfp_prev3_fp_mean": sum(prev) / 3})
    return rows, nfp, adp


ERA_NEW = "2022:08"   # ADP's current methodology (relaunched 2022-08-31)
SINCE = "2024:01"     # recent window used for the probability (see notes.md)


def fit(rows, start, end="9999:99", use_prev=False):
    sel = [r for r in rows if start <= r["month"] <= end]
    X = [[r["adp_fp"]] + ([r["nfp_prev3_fp_mean"]] if use_prev else []) for r in sel]
    y = [r["nfp_fp"] for r in sel]
    b, res = ols(X, y)
    e = loo(X, y)
    return sel, b, res, e


def in_pooled(m):
    # old ADP methodology 2012-04..2019-12, current methodology from 2022-11 (needs 3 prior ADP months;
    # ADP paused May-Jul 2022). COVID 2020-21 excluded.
    return ("2012:04" <= m <= "2019:12") or m >= "2022:11"


def _fit_level(rows, pred):
    sel = [r for r in rows if pred(r["month"])]
    X = [[r["adp_fp"], r["nfp_prev3_fp_mean"]] for r in sel]
    y = [r["nfp_fp"] for r in sel]
    b, _ = ols(X, y)
    e = loo(X, y)
    eb = loo([[x[1]] for x in X], y)  # same sample without ADP
    rm = lambda v: math.sqrt(sum(x * x for x in v) / len(v))  # noqa: E731
    return {"c": b[0], "b_adp": b[1], "b_prev3": b[2], "sd_loo": rm(e), "sd_loo_no_adp": rm(eb), "n": len(sel),
            "errors": e, "first": sel[0]["month"], "last": sel[-1]["month"]}


def model_params(target="2026:11"):
    """Decision models: NFP_fp(M) = c + b_adp*ADP_fp(M) + b_prev3*mean(NFP_fp(M-1..M-3)),
    fitted (1) on the pooled sample and (2) on 2024-01 on. prev3 for the target month uses first prints,
    as in the fit."""
    rows, nfp, _ = build_pairs()
    prev3 = sum(nfp[ym_add(target, -k)][0] for k in (1, 2, 3)) / 3
    return {"pooled": _fit_level(rows, in_pooled), "recent": _fit_level(rows, lambda m: m >= SINCE),
            "prev3": prev3, "prev3_months": [ym_add(target, -k) for k in (3, 2, 1)],
            "prev3_values": [nfp[ym_add(target, -k)][0] for k in (3, 2, 1)]}


def prob_yes(adp_k, params=None):
    """Returns (mu_pooled, p_pooled_normal, p_pooled_empirical, mu_recent, p_recent_normal)."""
    P = params or model_params()
    out = []
    for key in ("pooled", "recent"):
        p = P[key]
        mu = p["c"] + p["b_adp"] * adp_k + p["b_prev3"] * P["prev3"]
        pn = 1 - phi((THRESH - 0.5 - mu) / p["sd_loo"])  # BLS rounds to 1k; >= 90 means > 89.5
        pe = sum(1 for err in p["errors"] if mu + err >= THRESH - 0.5) / len(p["errors"])
        out.append((mu, pn, pe))
    return out[0][0], out[0][1], out[0][2], out[1][0], out[1][1]


def conditional_table(rows, start):
    """Empirical P(NFP_fp >= 90 | ADP bin) in a window"""
    bins = [(-1e9, 0), (0, 50), (50, 100), (100, 150), (150, 200), (200, 1e9)]
    out = []
    for lo, hi in bins:
        s = [r for r in rows if r["month"] >= start and lo <= r["adp_fp"] < hi]
        k = sum(1 for r in s if r["nfp_fp"] >= THRESH)
        out.append((lo, hi, len(s), k))
    return out


# ---------------------------------------------------------------- report
def main():
    rows, nfp, adp = build_pairs()
    with open(os.path.join(HERE, "adp_nfp_first_prints.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["month", "adp_first_print_k", "nfp_first_print_k", "nfp_ge_90k", "adp_source", "nfp_source"])
        for r in rows:
            w.writerow([r["month"].replace(":", "-"), round(r["adp_fp"], 1), round(r["nfp_fp"]),
                        int(r["nfp_fp"] >= THRESH),
                        f"ALFRED {r['adp_series']} vintage {r['adp_vintage'].split('_vintage')[1][:10]}",
                        f"Philadelphia Fed RTDSM EMPLOY {r['nfp_vintage']}" if r["nfp_vintage"].startswith("EMPLOY")
                        else r["nfp_vintage"]])
    print(f"pairs: {len(rows)} ({rows[0]['month']}..{rows[-1]['month']}), COVID {COVID} excluded")
    print("latest NFP first prints:", {k: round(v[0]) for k, v in sorted(nfp.items())[-14:]})
    print("latest ADP first prints:", {k: round(v[0], 1) for k, v in sorted(adp.items())[-14:]})
    print()
    for label, start, end in (("old ADP 2012-04..2019-12", "2012:04", "2019:12"),
                              ("new ADP 2022-08..", ERA_NEW, "9999"),
                              ("new ADP 2024-01..", SINCE, "9999")):
        for use_prev in (False, True):
            sel, b, res, e = fit(rows, start, end, use_prev)
            y = [r["nfp_fp"] for r in sel]
            s_y = st.pstdev(y)
            s_loo = math.sqrt(sum(x * x for x in e) / len(e))
            # baseline without ADP: prev-3 mean only (or constant)
            Xb = [[r["nfp_prev3_fp_mean"]] for r in sel]
            eb = loo(Xb, y)
            s_b = math.sqrt(sum(x * x for x in eb) / len(eb))
            ec = [yy - (sum(y) - yy) / (len(y) - 1) for yy in y]
            s_c = math.sqrt(sum(x * x for x in ec) / len(ec))
            print(f"{label:26s} prev3={use_prev!s:5s} n={len(sel):3d} coef={[round(c, 3) for c in b]} "
                  f"corr(adp,nfp)={corr([r['adp_fp'] for r in sel], y):.2f} SD(nfp)={s_y:.0f} "
                  f"LOO-RMSE={s_loo:.0f} | baseline prev3 LOO={s_b:.0f} const LOO={s_c:.0f}")
    print()
    # incremental test: does the indicator predict the NFP surprise (first print minus mean of the 3 prior
    # first prints) better than nothing? leave-one-out RMSE with vs without the indicator.
    def a3(ym):
        v = [adp.get(ym_add(ym, -k), (None,))[0] for k in (1, 2, 3)]
        return None if None in v else sum(v) / 3

    def series(sid):
        return {d[:7].replace("-", ":"): v for d, v in fred_series(sid)}

    hires, opens, lays = series("JTSHIL"), series("JTSJOL"), series("JTSLDL")
    icsa = fred_series("ICSA")

    def refwk(ym):
        y_, m_ = ym.split(":")
        w = [v for d, v in icsa if d[:7] == f"{y_}-{m_}" and 12 <= int(d[8:10]) <= 18]
        return w[0] / 1000 if w else None

    def d1(s, k):
        a, b = s.get(ym_add(k, -1)), s.get(ym_add(k, -2))
        return None if a is None or b is None else a - b

    inds = {
        "ADP_fp(M) minus mean ADP_fp(M-1..M-3)": lambda k: (adp[k][0] - a3(k)) if k in adp and a3(k) is not None
        and not ("2022:05" <= ym_add(k, -3) <= "2022:07") else None,
        "JOLTS hires change (M-1), current vintage": lambda k: d1(hires, k),
        "JOLTS openings change (M-1), current vintage": lambda k: d1(opens, k),
        "JOLTS layoffs change (M-1), current vintage": lambda k: d1(lays, k),
        "initial claims ref-week change, current vintage": lambda k: (refwk(k) - refwk(ym_add(k, -1)))
        if refwk(k) and refwk(ym_add(k, -1)) else None,
    }
    rm = lambda v: math.sqrt(sum(x * x for x in v) / len(v))  # noqa: E731
    print("incremental test on the NFP surprise (LOO RMSE, k):")
    for name, f in inds.items():
        for lab, pred in (("2012-04..2019-12", lambda m: "2012:04" <= m <= "2019:12"),
                          ("2022-11..2026-10", lambda m: m >= "2022:11"), ("2024-01..2026-10", lambda m: m >= SINCE)):
            X, Y = [], []
            for k in sorted(nfp):
                if not pred(k) or COVID[0] <= k <= COVID[1]:
                    continue
                pv = [nfp.get(ym_add(k, -j), (None,))[0] for j in (1, 2, 3)]
                x = f(k)
                if None in pv or x is None:
                    continue
                X.append([x])
                Y.append(nfp[k][0] - sum(pv) / 3)
            b, _ = ols(X, Y)
            e = loo(X, Y)
            e0 = [v - (sum(Y) - v) / (len(Y) - 1) for v in Y]
            print(f"  {name:48s} {lab} n={len(Y):3d} slope={b[1]:+.3f} corr={corr([x[0] for x in X], Y):+.2f} "
                  f"LOO with={rm(e):.1f} without={rm(e0):.1f}")
    print()
    P = model_params()
    for key in ("pooled", "recent"):
        p = P[key]
        print(f"DECISION MODEL {key}: NFP_fp = {p['c']:.1f} + {p['b_adp']:.3f}*ADP_fp + {p['b_prev3']:.3f}*prev3, "
              f"n={p['n']} ({p['first']}..{p['last']}), LOO SD {p['sd_loo']:.1f}k (same sample without ADP: "
              f"{p['sd_loo_no_adp']:.1f}k)")
    print(f"prev3 for 2026-11 = mean of first prints {P['prev3_months']} {[round(v) for v in P['prev3_values']]} "
          f"= {P['prev3']:.1f}k")
    print("pooled LOO residual deciles:", [round(q) for q in st.quantiles(P["pooled"]["errors"], n=10)])
    print()
    print("empirical P(NFP_fp>=90 | ADP_fp bin):")
    for start in ("2012:04", "2022:11", SINCE):
        print("  since", start, [(f"[{lo:g},{hi:g})", n, k, round(k / n, 2) if n else None)
                                  for lo, hi, n, k in conditional_table(rows, start)])
    print()
    with open(os.path.join(HERE, "adp_decision_grid.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["adp_first_print_k", "pooled_mean_k", "p_pooled_normal", "p_pooled_empirical",
                    "recent_mean_k", "p_recent_normal", "rule"])
        for a in range(-300, 401, 10):
            mu, pn, pe, mu2, pn2 = prob_yes(a, P)
            r_ = rule(pn, pe, pn2)
            w.writerow([a, round(mu, 1), round(pn, 3), round(pe, 3), round(mu2, 1), round(pn2, 3), r_])
            if a % 20 == 0 and -200 <= a <= 300:
                print(f"ADP {a:5d}k -> pooled mean {mu:6.1f}k P {pn:.2f}/{pe:.2f} | recent mean {mu2:6.1f}k "
                      f"P {pn2:.2f}  {r_}")


def rule(pn, pe, pn2):
    """Pre-registered 2026-11-27: all three probabilities must agree."""
    lo, hi = min(pn, pe, pn2), max(pn, pe, pn2)
    if lo >= 0.70:
        return "SEND YES"
    if hi <= 0.30:
        return "SEND NO"
    return "DO NOT SEND"


if __name__ == "__main__":
    main()
