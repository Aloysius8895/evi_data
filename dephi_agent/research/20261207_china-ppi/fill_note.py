"""Build the China-PPI evidence note from the NBS ten-day price releases, apply the pre-registered send rule,
and write note + CSV only when the rule says SEND.

Draft A (Nov 1-20 only) was dropped in review round 1 (review_round1.md); the script now only builds draft B.

Usage (python -I; quote paths with spaces):
  after NBS publishes Nov 21-30 (expected 2026-12-04 09:30 Beijing = 01:30 UTC), with the saved English page:
    python -I fill_note.py --extra-xun "<sources/nbs_en_xun_2026-11-late_retrieved20261204.html>"
                           --extra-url "<https://www.stats.gov.cn/english/PressRelease/202612/t2026120x_xxxxxxx.html>"
                           --read-utc "2026-12-04 02:10"
  options: --out <dir> (default dephi_agent/submissions/20261127_china-ppi), --dry (print, write nothing)

Model sample: months from 2024-07 (English ten-day pages only, so every input can be read in English).
The Chinese pages for 2023-07..2024-04 are a robustness check in notes.md, not part of the note.

Send rule (fixed 2026-11-27, before the Nov 21-30 data exist). Models are the three "lag" variants
(all / ind / cat) on the full month when three November periods exist, otherwise on the first two periods:
  SEND NO   primary (lag-all) P_normal <= 0.05, every lag variant P_normal <= 0.15, every lag variant's
            predicted y/y <= 5.7%
  SEND YES  primary P_normal >= 0.75 and every lag variant P_normal >= 0.60
  otherwise DO NOT SEND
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

CUTOFF = dt.datetime(2026, 12, 7, 12, 0)
DEFAULT_OUT = os.path.normpath(os.path.join(HERE, "..", "..", "submissions", "20261127_china-ppi"))
T = (2026, 11)
START = (2024, 7)   # model sample starts with the English ten-day series (first full month June 2024)
MONTH_EN = {i + 1: m for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August",
                                            "September", "October", "November", "December"])}
PERIOD_EN = {1: "November 1-10", 2: "November 11-20", 3: "November 21-30"}
SHORT = {"Ferrous Metals": "ferrous metals", "Nonferrous Metals": "non-ferrous metals",
         "Chemical Products": "chemicals", "Petroleum and Gas": "oil and gas", "Coal": "coal",
         "Non-metallic Mineral Products": "non-metallic minerals",
         "Agricultural Products (Mainly Used for Processing)": "farm products",
         "Agricultural Means of Production": "farm inputs", "Forest Products": "forest products"}


def product_table(xun):
    """Per product: October periods, November periods, averages, log change (all 50 products)."""
    oct_, nov = xun[(2026, 10)], xun[T]
    ka, kb = sorted(oct_), sorted(nov)
    prods = set.intersection(*(set(oct_[k]) for k in ka), *(set(nov[k]) for k in kb))
    rows = []
    for p in prods:
        cat = nov[kb[0]][p][1]
        po = [oct_[k][p][0] for k in ka]
        pn = [nov[k][p][0] for k in kb]
        rows.append(dict(key=p, cat=cat, po=po, pn=pn, ao=st.mean(po), an=st.mean(pn),
                         lc=100 * math.log(st.mean(pn) / st.mean(po))))
    rows.sort(key=lambda r: r["lc"])
    return rows, ka, kb


def jump_needed(xun, m_star):
    """Uniform rise of every Nov 21-30 price over its Nov 11-20 level that would lift the primary full-month
    model (lag-all-full) to the break-even m/m. Returns (rise_pct, X_full at that rise)."""
    import copy
    base = xun[T][2]

    def pred(f):
        x2 = copy.deepcopy(xun)
        x2[T][3] = {p: (v[0] * f, v[1]) for p, v in base.items()}
        res, _ = pm.run(T, xun_override=x2, verbose=False, start=START)
        r = next(r for r in res if r["name"] == "lag-all-full")
        return r["pred"], r["xt"][0]

    lo, hi = 0.5, 2.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if pred(mid)[0] < m_star:
            lo = mid
        else:
            hi = mid
    return 100 * (hi - 1), pred(hi)[1]


def tenday_moves(xun):
    """Mean log change (log points) across products between consecutive published ten-day periods, English
    series from May 21-31, 2024: list of (value, (year, month), period)."""
    keys = [(ym, k) for ym in sorted(xun) if ym >= (2024, 5) for k in sorted(xun[ym])]
    out = []
    for (a, ka), (b, kb) in zip(keys, keys[1:]):
        A, B = xun[a][ka], xun[b][kb]
        c = [p for p in B if p in A]
        if len(c) >= 40:
            out.append((st.mean(100 * math.log(B[p][0] / A[p][0]) for p in c), b, kb))
    return out


def names(xun_csv):
    out = {}
    for r in csv.DictReader(open(os.path.join(HERE, xun_csv), encoding="utf-8")):
        out[r["product_key"]] = r["product"]
    return out


def urls(xun_csv):
    out = {}
    for r in csv.DictReader(open(os.path.join(HERE, xun_csv), encoding="utf-8")):
        out[(int(r["year"]), int(r["month"]), int(r["xun"]))] = (r["url"], r["page_time"])
    return out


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
    stop = []
    if "read-utc" not in opt:
        print("DO NOT SEND: --read-utc missing")
        return 2
    read = dt.datetime.strptime(opt["read-utc"].replace("T", " ").rstrip("Z"), "%Y-%m-%d %H:%M")
    if read >= CUTOFF:
        stop.append(f"read time {read} UTC is not before the evidence cutoff {CUTOFF} UTC")
    now_utc = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
    if read > now_utc + dt.timedelta(minutes=5):
        stop.append(f"read time {read} UTC is in the future (now {now_utc:%Y-%m-%d %H:%M} UTC); give the UTC time")

    extra = opt.get("extra-xun")
    U = urls("xun_prices.csv")
    if not extra:
        print("DO NOT SEND: draft A (Nov 1-20 only) was dropped in review; give --extra-xun with the Nov 21-30 page")
        return 2
    if True:
        e = parse_xun.parse(extra)
        import re as _re
        from html2text import page_text
        if not _re.search(r"Means of Production in Circulation\s*,\s*November 21-30, 2026", page_text(extra)):
            stop.append("page title is not 'Market Prices of Important Means of Production in Circulation, "
                        "November 21-30, 2026'")
        print(f"extra page: {e['year']}-{e['month']:02d} period {e['xun']} ({e['lang']}), page time {e['page_time']}, "
              f"{len(e['rows'])} rows\n   {e['summary']}\n   {e['prev_note']}")
        if (e["year"], e["month"], e["xun"]) != (2026, 11, 3):
            stop.append("extra page is not November 21-30, 2026")
        if e["lang"] != "en":
            stop.append("extra page must be the English release")
        if len(e["rows"]) != 50:
            stop.append(f"extra page has {len(e['rows'])} rows, expected 50")
        if "The previous period was November 11-20, 2026" not in e["prev_note"]:
            stop.append("extra page's previous period is not November 11-20, 2026")
        if "extra-url" not in opt:
            stop.append("--extra-url (the page's address) missing")
        U[(2026, 11, 3)] = (opt.get("extra-url", ""), e["page_time"])
        latest = e

    results, info = pm.run(T, extra, start=START)
    full = info["full_ok"]
    tag = "full" if full else "two"
    lag = {r["var"]: r for r in results if r["model"] == "lag" and r["two"] == (not full)}
    now = {r["var"]: r for r in results if r["model"] == "now" and r["two"] == (not full)}
    prim = lag["all"]
    pn = [lag[v]["p_norm"] for v in pm.VARIANTS]
    yy = [lag[v]["y_pred"] for v in pm.VARIANTS]
    if prim["p_norm"] <= 0.05 and max(pn) <= 0.15 and max(yy) <= 5.7:
        dec = "NO"
    elif prim["p_norm"] >= 0.75 and min(pn) >= 0.60:
        dec = "YES"
    else:
        dec = "DO NOT SEND"
    print(f"\nrule inputs ({tag}): primary P {prim['p_norm']:.3f}; lag variants P {', '.join(f'{p:.3f}' for p in pn)}; "
          f"y/y {', '.join(f'{v:.2f}' for v in yy)} -> {dec}")
    if dec == "DO NOT SEND" or stop:
        print("\nDO NOT SEND")
        for s in ([f"rule: {dec}"] if dec == "DO NOT SEND" else []) + stop:
            print("   - " + s)
        return 1

    # ---- product detail and note
    xun = pm.load_xun(os.path.join(HERE, "xun_prices.csv"), extra)
    rows, ka, kb = product_table(xun)
    nm = names("xun_prices.csv")
    from build_data import key_for
    nm.update({key_for(r["product"], "en"): r["product"] for r in latest["rows"]})
    cats = {}
    for r in rows:
        cats.setdefault(r["cat"], []).append(r["lc"])
    main_cats = ("Chemical Products", "Nonferrous Metals", "Ferrous Metals", "Petroleum and Gas", "Coal")
    cat_txt = ", ".join(f"{SHORT[c]} {st.mean(cats[c]):+.1f}" for c in main_cats if c in cats)
    X, Xp = prim["xt"]
    simple_pct = st.mean(100 * (r["an"] / r["ao"] - 1) for r in rows)
    prev_p = xun[T][latest["xun"] - 1]
    cur_p = xun[T][latest["xun"]]
    lp_keys = [p for p in cur_p if p in prev_p]
    late_lc = st.mean(100 * math.log(cur_p[p][0] / prev_p[p][0]) for p in lp_keys)
    late_pct = st.mean(r["pct"] for r in latest["rows"])
    lp = (2026, 11, latest["xun"])
    l_url, l_time = U[lp]
    oth = [lag["ind"], lag["cat"], now["all"], now["ind"], now["cat"]]
    lo_m, hi_m = min(r["pred"] for r in oth + [prim]), max(r["pred"] for r in oth + [prim])
    lo_y, hi_y = min(r["y_pred"] for r in oth + [prim]), max(r["y_pred"] for r in oth + [prim])
    b = prim["b"]
    gap = info["m_star"] - prim["pred"]
    sd = math.sqrt(max(prim["s"], prim["rmse"]) ** 2 + info["sd_id"] ** 2)
    moves = tenday_moves(xun)
    hist = [m for m in moves if (m[1][0], m[1][1], m[2]) != lp]
    mx = max(hist)
    fit_oct = info["table"][(2026, 10)][f"fit_lag_all_{tag}"]
    note = f"""Fact: NBS's ten-day release for {PERIOD_EN[latest['xun']]}, 2026 says: "{latest['summary']}" The mean log change across the 50 products from {PERIOD_EN[latest['xun'] - 1]} was {late_lc:+.2f} log points. Averaging November's three ten-day periods, prices were {X:+.2f} log points from October ({cat_txt}). On the 2024-2026 link between this survey and NBS's PPI, that gives a November PPI of {prim['pred']:+.2f}% month on month and {prim['y_pred']:.1f}% year on year; 6.0% needs at least {info['m_star']:+.2f}% month on month.

Source: National Bureau of Statistics, "Market Prices of Important Means of Production in Circulation, {PERIOD_EN[latest['xun']]}, 2026", published {l_time} Beijing time, read {read:%Y-%m-%d %H:%M} UTC: {l_url}
The attached CSV holds every product price used, the monthly index and NBS PPI series, every ten-day average change since mid-2024 and the URL of each NBS release (October 2026 PPI: +5.7% y/y, +0.7% m/m; November 2025: +0.1% m/m).

Relevance and direction: The market resolves Yes only if the NBS November 2026 PPI year-on-year figure in the 9 December release is 6.0% or higher. This points to {dec.title()}.

Working (log points = 100 x natural-log change):
1) y/y(Nov) = 1.057 x (1 + m) / 1.001 - 1 reaches 5.95% (prints 6.0) when m >= {info['m_star']:.2f}% ({info['lo']:.2f}% to {info['hi']:.2f}% with input rounding). On published figures this identity matches NBS's y/y with error SD {info['sd_id']:.2f} pt (largest {max(abs(e) for e in info['e_id']):.2f}), {info['id_first'][0]}-{info['id_first'][1]:02d} to {info['id_last'][0]}-{info['id_last'][1]:02d}.
2) X(M) = mean over products of 100 x ln(average price in M / average price in M-1).
3) {prim['first'][0]}-{prim['first'][1]:02d} to {prim['last'][0]}-{prim['last'][1]:02d} (n={prim['n']}): PPI m/m = {b[0]:.3f} + {b[1]:.3f} x X(M) + {b[2]:.3f} x X(M-1); R-squared {prim['r2']:.2f}, residual SD {prim['s']:.2f} pt, rolling out-of-sample RMSE {prim['rmse']:.2f} pt ({prim['n_oos']} months, largest under-prediction {prim['max_oos']:+.2f}). It fits October's +0.7% at {fit_oct:+.2f}%.
4) November: X = {X:+.2f}, X(October) = {Xp:+.2f} -> m/m {prim['pred']:+.2f}%, y/y {prim['y_pred']:.2f}%; the break-even is {abs(gap):.2f} pt {"higher" if gap > 0 else "lower"} ({abs(gap) / sd:.1f} x the combined SD of {sd:.2f}). Variants (no farm products; equal category weights; no lag) give m/m {lo_m:+.2f}% to {hi_m:+.2f}%, y/y {lo_y:.1f}% to {hi_y:.1f}%.
NBS notes that these market prices include circulation costs and can diverge from producer prices for a time.
"""
    problems = []
    if "{" in note or "}" in note:
        problems.append("note still contains a brace")
    if not 1800 <= len(note) <= 2600:
        problems.append(f"note is {len(note)} characters (target 2,000-2,500)")
    if not l_url:
        problems.append("no URL for the latest release")
    if problems:
        print("\nDO NOT SEND")
        for p in problems:
            print("   - " + p)
        return 1
    print(f"\nSEND {dec} ({len(note)} chars; latest period {late_lc:+.2f} log points, simple mean of NBS % "
          f"{late_pct:+.2f}%; Nov vs Oct simple mean % {simple_pct:+.2f}%; largest earlier ten-day mean "
          f"{mx[0]:+.2f} log points {mx[1][0]}-{mx[1][1]:02d} period {mx[2]}, {len(hist)} earlier pairs)\n")
    print(note)
    if opt.get("dry"):
        return 0

    out = opt.get("out", DEFAULT_OUT)
    os.makedirs(out, exist_ok=True)
    note_path = os.path.join(out, "note_final.txt")
    csv_path = os.path.join(out, "nbs_tenday_prices_vs_ppi_nov1-30.csv")
    open(note_path, "w", encoding="utf-8").write(note)
    ppi = info["ppi"]
    with open(csv_path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["# Table 1: NBS ten-day prices (yuan), October and November 2026, all products; "
                    "log_change = 100*ln(Nov average / Oct average) in log points; pct_change = simple percent"])
        w.writerow(["product", "category", "Oct_11-20", "Oct_21-31"] + [f"Nov_{PERIOD_EN[k].split()[1]}" for k in kb] +
                   ["Oct_avg", "Nov_avg", "log_change", "pct_change"])
        for r in rows:
            w.writerow([nm.get(r["key"], r["key"]), r["cat"]] + [f"{v:.1f}" for v in r["po"]] +
                       [f"{v:.1f}" for v in r["pn"]] +
                       [f"{r['ao']:.2f}", f"{r['an']:.2f}", f"{r['lc']:.3f}", f"{100 * (r['an'] / r['ao'] - 1):.3f}"])
        w.writerow([])
        w.writerow(["# Table 2: NBS PPI (published, %) 2023-02..2026-10 and the monthly ten-day index X in log points "
                    "(all / ind = without farm products / cat = equal category weights); "
                    f"fit = fitted m/m of the lag-all-{tag} model (sample {prim['first'][0]}-{prim['first'][1]:02d}.."
                    f"{prim['last'][0]}-{prim['last'][1]:02d}; it also uses X_all_full of the month before)"])
        cols = ["X_all_full", "X_ind_full", "X_cat_full", f"fit_lag_all_{tag}"]
        w.writerow(["year", "month", "nbs_ppi_yoy_pct", "nbs_ppi_mom_pct"] + cols)
        for ym in sorted(set(ppi) | {T}):
            vals = []
            for c in cols:
                if c.startswith("X_"):
                    v = pm.x_value(xun, ym, c.split("_")[1], False) if ym >= START else None
                else:
                    v = info["table"].get(ym, {}).get(c)
                vals.append("" if v is None else f"{v:.3f}")
            yv = ppi.get(ym, ("", ""))
            w.writerow([ym[0], ym[1], yv[0], yv[1]] + vals)
        w.writerow([])
        w.writerow(["# Table 3: mean log change across products between consecutive published ten-day periods "
                    "(log points), English series from May 21-31, 2024"])
        w.writerow(["year", "month", "period", "mean_log_change", "note"])
        for v, ym, k in moves:
            tm = "this release" if (ym[0], ym[1], k) == lp else ("largest before this release" if (v, ym, k) == mx else "")
            w.writerow([ym[0], ym[1], k, f"{v:.3f}", tm])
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
