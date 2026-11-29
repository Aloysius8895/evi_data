"""Draft A (November 1-20 only), revised after review round 1 for the lowered 7.0 bar:
units as log points with the percent equivalent, and a CSV that reproduces every number in the note
(including the table of 84 ten-day average changes behind "largest earlier rise").

Usage: python -I fill_note_A.py --read-utc "2026-11-26 16:12" [--out <dir>] [--dry]
Writes <out>/note_A_final.txt and <out>/nbs_tenday_prices_vs_ppi_A_nov1-20.csv
(default out: dephi_agent/submissions/20261127_china-ppi). Same model and send rule as fill_note.py.
"""
import csv
import datetime as dt
import math
import os
import statistics as st
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_xun  # noqa: E402
import ppi_model as pm  # noqa: E402
from fill_note import (T, START, MONTH_EN, PERIOD_EN, SHORT, DEFAULT_OUT, CUTOFF,  # noqa: E402
                       product_table, jump_needed, tenday_moves, names, urls)

MID_PAGE = os.path.join(HERE, "sources", "nbs_en_xun_2026-11-mid_retrieved20261127.html")


def pct(lp):
    """percent equivalent of a change in log points"""
    return 100 * (math.exp(lp / 100) - 1)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    opt, i = {}, 0
    while i < len(a):
        k = a[i].lstrip("-")
        if k == "dry":
            opt[k] = True
            i += 1
        else:
            opt[k] = a[i + 1]
            i += 2
    read = dt.datetime.strptime(opt["read-utc"], "%Y-%m-%d %H:%M")
    now_utc = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
    if read >= CUTOFF or read > now_utc + dt.timedelta(minutes=5):
        print("DO NOT SEND: read time must be a past UTC time before the cutoff")
        return 1

    latest = parse_xun.parse(MID_PAGE)
    results, info = pm.run(T, None, start=START, verbose=False)
    if info["full_ok"]:
        print("DO NOT SEND: November 21-30 is already in the data; use fill_note.py (draft B)")
        return 1
    lag = {r["var"]: r for r in results if r["model"] == "lag" and r["two"]}
    now = {r["var"]: r for r in results if r["model"] == "now" and r["two"]}
    prim = lag["all"]
    pn = [lag[v]["p_norm"] for v in pm.VARIANTS]
    yy = [lag[v]["y_pred"] for v in pm.VARIANTS]
    if not (prim["p_norm"] <= 0.05 and max(pn) <= 0.15 and max(yy) <= 5.7):
        print("DO NOT SEND: send rule for No not met", pn, yy)
        return 1

    xun = pm.load_xun(os.path.join(HERE, "xun_prices.csv"))
    U = urls("xun_prices.csv")
    nm = names("xun_prices.csv")
    rows, ka, kb = product_table(xun)
    cats = {}
    for r in rows:
        cats.setdefault(r["cat"], []).append(r["lc"])
    main_cats = ("Chemical Products", "Nonferrous Metals", "Ferrous Metals", "Petroleum and Gas", "Coal")
    cat_txt = ", ".join(f"{SHORT[c]} {st.mean(cats[c]):+.2f} ({pct(st.mean(cats[c])):+.1f}%)" for c in main_cats)
    X, Xp = prim["xt"]
    b = prim["b"]
    gap = info["m_star"] - prim["pred"]
    sd = math.sqrt(max(prim["s"], prim["rmse"]) ** 2 + info["sd_id"] ** 2)
    oth = [lag["ind"], lag["cat"], now["all"], now["ind"], now["cat"]]
    lo_m, hi_m = min(r["pred"] for r in oth + [prim]), max(r["pred"] for r in oth + [prim])
    lo_y, hi_y = min(r["y_pred"] for r in oth + [prim]), max(r["y_pred"] for r in oth + [prim])
    moves = tenday_moves(xun)
    mx = max(moves)
    jump, _ = jump_needed(xun, info["m_star"])
    fit_oct = info["table"][(2026, 10)]["fit_lag_all_two"]
    x_sep = pm.x_value(xun, (2026, 9), "all")
    l_url, l_time = U[(2026, 11, 2)]
    pub1 = U[(2026, 11, 1)][1][:10]

    note = f"""NBS's ten-day release for November 11-20, 2026 (published {l_time} Beijing time) says: "{latest['summary']}" Averaged over November 1-20, the 50 prices were {X:+.2f} log points ({pct(X):+.2f}%) from their October average: {cat_txt}. On the 2024-2026 link between this survey and NBS's PPI, that gives a November PPI of {prim['pred']:+.2f}% month on month and {prim['y_pred']:.1f}% year on year; 6.0% needs at least {info['m_star']:+.2f}% month on month.

Source: National Bureau of Statistics, "Market Prices of Important Means of Production in Circulation, November 11-20, 2026", read {read:%Y-%m-%d %H:%M} UTC: {l_url}
The attached CSV has every product price used (with the November 1-10 release of {pub1} and the October 11-20 and 21-31 releases; NBS issued no October 1-10 release), the monthly index and NBS PPI series, all 84 ten-day average changes since June 2024, and each release URL (October 2026 PPI +5.7% y/y, +0.7% m/m; November 2025 +0.1% m/m).

Relevance and direction: The market resolves Yes only if the NBS November 2026 PPI year-on-year figure in the 9 December release is 6.0% or higher. This points to No.

Working (log points = 100 x ln change; % = exp(log points/100) - 1):
1) y/y(Nov) = 1.057 x (1 + m) / 1.001 - 1 reaches 5.95% (prints 6.0) when m >= {info['m_star']:.2f}% ({info['lo']:.2f}% to {info['hi']:.2f}% with input rounding). On published figures this identity matches NBS's y/y with error SD {info['sd_id']:.2f} pt (largest {max(abs(e) for e in info['e_id']):.2f}), {info['id_first'][0]}-{info['id_first'][1]:02d} to {info['id_last'][0]}-{info['id_last'][1]:02d}.
2) X(M) = mean over products of 100 x ln(average price in M / average price in M-1); month M uses its first two ten-day periods, as for every past month.
3) {prim['first'][0]}-{prim['first'][1]:02d} to {prim['last'][0]}-{prim['last'][1]:02d} (n={prim['n']}): PPI m/m = {b[0]:.3f} + {b[1]:.3f} x X(M) + {b[2]:.3f} x X(M-1); R-squared {prim['r2']:.2f}, residual SD {prim['s']:.2f} pt, rolling out-of-sample RMSE {prim['rmse']:.2f} pt ({prim['n_oos']} months, largest under-prediction {prim['max_oos']:+.2f}). It fits October's +0.7% at {fit_oct:+.2f}% after September's X of {x_sep:+.2f}.
4) November: X = {X:+.2f}, X(October) = {Xp:+.2f} -> m/m {prim['pred']:+.2f}%, y/y {prim['y_pred']:.2f}%; the break-even is {gap:.2f} pt higher ({gap / sd:.1f} x the combined SD of {sd:.2f}). Variants (no farm products; equal category weights; no lag) give m/m {lo_m:+.2f}% to {hi_m:+.2f}%, y/y {lo_y:.1f}% to {hi_y:.1f}%.
5) For the full-month model to reach {info['m_star']:+.2f}%, every November 21-30 price would have to be about {jump:.0f}% above November 11-20; the largest rise among the 84 ten-day average changes in the CSV is {mx[0]:+.2f} log points ({pct(mx[0]):+.1f}%, {MONTH_EN[mx[1][1]]} {['1-10', '11-20', '21-end'][mx[2] - 1]}, {mx[1][0]}).
NBS notes that these market prices include circulation costs and can diverge from producer prices for a time.
"""
    if len(moves) != 84:
        print(f"DO NOT SEND: expected 84 ten-day pairs, found {len(moves)}")
        return 1
    if len(note) > 3000 or "{" in note or "}" in note:
        print(f"DO NOT SEND: note length {len(note)} or stray brace")
        print(note)
        return 1
    print(f"SEND NO ({len(note)} chars)\n")
    print(note)
    if opt.get("dry"):
        return 0

    out = opt.get("out", DEFAULT_OUT)
    os.makedirs(out, exist_ok=True)
    note_path = os.path.join(out, "note_A_final.txt")
    csv_path = os.path.join(out, "nbs_tenday_prices_vs_ppi_A_nov1-20.csv")
    open(note_path, "w", encoding="utf-8").write(note)
    ppi = info["ppi"]
    with open(csv_path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["# Table 1: NBS ten-day prices (yuan), October and November 1-20, 2026, all 50 products; "
                    "log_change = 100*ln(Nov average / Oct average) in log points; pct_change = simple percent change "
                    "of the averages"])
        w.writerow(["product", "category", "Oct_11-20", "Oct_21-31", "Nov_1-10", "Nov_11-20", "Oct_avg", "Nov_avg",
                    "log_change", "pct_change"])
        for r in rows:
            w.writerow([nm.get(r["key"], r["key"]), r["cat"]] + [f"{v:.1f}" for v in r["po"]] +
                       [f"{v:.1f}" for v in r["pn"]] +
                       [f"{r['ao']:.2f}", f"{r['an']:.2f}", f"{r['lc']:.3f}", f"{100 * (r['an'] / r['ao'] - 1):.3f}"])
        w.writerow(["# category means of log_change (log points): " +
                    "; ".join(f"{c} {st.mean(v):+.3f}" for c, v in sorted(cats.items())) +
                    f"; all 50 products {X:+.3f}"])
        w.writerow([])
        w.writerow(["# Table 2: NBS PPI (published, %) 2023-02..2026-10; ten-day index X in log points: *_two = month "
                    "uses its first two ten-day periods (model input X(M)), *_full = all periods of the month (lag "
                    "input X(M-1)); all / ind = without farm products / cat = equal category weights; fit = fitted m/m "
                    f"of the lag-all-two model, sample {prim['first'][0]}-{prim['first'][1]:02d}.."
                    f"{prim['last'][0]}-{prim['last'][1]:02d}"])
        cols = ["X_all_two", "X_ind_two", "X_cat_two", "X_all_full", "X_ind_full", "X_cat_full", "fit_lag_all_two"]
        w.writerow(["year", "month", "nbs_ppi_yoy_pct", "nbs_ppi_mom_pct"] + cols)
        for ym in sorted(set(ppi) | {T}):
            vals = []
            for c in cols:
                if c.startswith("X_"):
                    _, var, kind = c.split("_")
                    v = None
                    if ym >= START and not (ym == T and kind == "full"):
                        v = pm.x_value(xun, ym, var, kind == "two")
                else:
                    v = info["table"].get(ym, {}).get(c)
                vals.append("" if v is None else f"{v:.3f}")
            yv = ppi.get(ym, ("", ""))
            w.writerow([ym[0], ym[1], yv[0], yv[1]] + vals)
        w.writerow([])
        w.writerow(["# Table 3: mean log change across products between consecutive published ten-day periods "
                    "(log points), English series, June 2024 to November 11-20, 2026 (84 pairs)"])
        w.writerow(["year", "month", "period", "mean_log_change", "pct_equivalent", "note"])
        for v, ym, k in moves:
            w.writerow([ym[0], ym[1], k, f"{v:.3f}", f"{pct(v):.3f}",
                        "largest" if (v, ym, k) == mx else ""])
        w.writerow([])
        w.writerow(["# Table 4: source pages"])
        w.writerow(["series", "year", "month", "period", "published_beijing", "url"])
        for k in sorted(U):
            if (k[0], k[1]) >= (2024, 5):
                w.writerow(["ten-day prices (English)", k[0], k[1], k[2], U[k][1], U[k][0]])
        w.writerow(["PPI release (English)", 2026, 10, "", "2026-11-10 09:30",
                    "https://www.stats.gov.cn/english/PressRelease/202611/t20261111_1965806.html"])
        w.writerow(["PPI release (English)", 2025, 11, "", "2025-12-11 09:30",
                    "https://www.stats.gov.cn/english/PressRelease/202512/t20251211_1962018.html"])
        idx = {x["url"].rsplit("/", 1)[1]: x["url"] for x in
               csv.DictReader(open(os.path.join(HERE, "release_index.csv"), encoding="utf-8"))}
        for r in csv.DictReader(open(os.path.join(HERE, "ppi_monthly.csv"), encoding="utf-8")):
            base = os.path.basename(r["file"]).split("_", 1)[1]
            w.writerow(["PPI release (Chinese)", r["year"], r["month"], "", r["page_time"], idx.get(base, r["file"])])
    print(f"wrote {note_path}\nwrote {csv_path}")
    print(f"Submit 3 items: the note text, links[] = {l_url}, the CSV file.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
