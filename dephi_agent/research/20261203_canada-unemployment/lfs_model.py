"""Canada LFS November 2026 unemployment rate >= 6.8% : break-even and base rates.

Inputs (all saved under sources/, read 2026-11-26):
  sources/wds_14100287_canada_series_retrieved20261126.json   WDS, table 14-10-0287-01, Canada 15+
  sources/wds_14100287_components_retrieved20261126.json      WDS, youth / 25+ / Alberta / Ontario, SE of level
  daily_first_release.csv   first-release national figures from 64 LFS releases in The Daily
                            (2021-08 .. 2026-10), built by scrape_daily_archive.py

Usage:
  python -I lfs_model.py              # prints everything, writes CSVs next to this file
Outputs:
  analysis_output_20261126.txt (redirect stdout yourself if wanted)
  realtime_changes.csv         first-release monthly changes used in section B
  threshold_analog.csv         month pairs used in section D
"""
import json
import math
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "sources")
THRESH = 6.75  # unrounded rate that StatCan prints as 6.8 (rounded to nearest tenth)


def load_wds(path):
    d = json.load(open(path, encoding="utf-8"))
    out = {}
    for o in d:
        ob = o["object"]
        if not isinstance(ob, dict) or not ob.get("vectorDataPoint"):
            continue
        s = pd.Series({p["refPer"][:7]: p["value"] for p in ob["vectorDataPoint"]}, dtype=float)
        s.index = pd.PeriodIndex(s.index, freq="M")
        out[ob["coordinate"][:12].rstrip(".")] = s
    return out


def ncdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def rnd1(x):
    # StatCan rounds to nearest tenth; ties are measure-zero here
    return np.floor(x * 10 + 0.5 + 1e-9) / 10


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    A = load_wds(os.path.join(SRC, "wds_14100287_canada_series_retrieved20261126.json"))
    B = load_wds(os.path.join(SRC, "wds_14100287_components_retrieved20261126.json"))
    df = pd.DataFrame({
        "U": A["1.6.1.1.1.1"], "LF": A["1.2.1.1.1.1"], "R_pub": A["1.7.1.1.1.1"],
        "SE_mm_U": A["1.6.1.1.3.1"], "SE_lvl_U": B["1.6.1.1.2.1"],
        "U_y": B["1.6.1.2.1.1"], "LF_y": B["1.2.1.2.1.1"], "SE_mm_Uy": B["1.6.1.2.3.1"],
        "U_25": B["1.6.1.5.1.1"], "LF_25": B["1.2.1.5.1.1"],
        "U_ab": B["10.6.1.1.1.1"], "LF_ab": B["10.2.1.1.1.1"],
    })
    df["r"] = 100 * df.U / df.LF
    df["d"] = df.r.diff()
    df["d_prev"] = df.d.shift(1)
    df["dU_y"] = df.U_y.diff()
    df["r_ab"] = 100 * df.U_ab / df.LF_ab
    covid = (df.index >= pd.Period("2020-03", "M")) & (df.index <= pd.Period("2021-12", "M"))
    df["covid"] = covid

    # consistency: our rounded rate vs published rate
    chk = df.dropna(subset=["r", "R_pub"])
    mism = chk[(rnd1(chk.r) - chk.R_pub).abs() > 0.01]
    print(f"[check] months where round(100*U/LF,1) != published rate: {len(mism)} of {len(chk)}")
    if len(mism):
        print(mism[["U", "LF", "r", "R_pub"]].tail(10).to_string())

    last = df.index[-1]
    U, LF, r = df.U.iloc[-1], df.LF.iloc[-1], df.r.iloc[-1]
    need = THRESH - r
    print("\n=== A. Break-even ===")
    print(f"{last}: unemployed {U:.1f}k, labour force {LF:.1f}k, unrounded rate {r:.4f}% (published {df.R_pub.iloc[-1]})")
    print(f"required rise to reach {THRESH:.2f}%: {need:.4f} pp")
    dU_fixedLF = THRESH / 100 * LF - U
    dU_entrants = dU_fixedLF / (1 - THRESH / 100)
    print(f"extra unemployed needed: {dU_fixedLF:.1f}k if they come from employment (LF fixed); "
          f"{dU_entrants:.1f}k if they are new labour-force entrants")
    lf12 = df.LF.diff().iloc[-12:].mean()
    dU_trendLF = THRESH / 100 * (LF + lf12) - U
    print(f"avg monthly LF change last 12 months: {lf12:+.1f}k -> needed extra unemployed with that LF growth: {dU_trendLF:.1f}k")
    se_mm = df.SE_mm_U.iloc[-1]
    se_lvl = df.SE_lvl_U.iloc[-1]
    print(f"StatCan SE of month-to-month change in unemployment ({last}): {se_mm}k  -> as rate: {100*se_mm/LF:.3f} pp")
    print(f"StatCan SE of level of unemployment ({last}): {se_lvl}k ; implied corr of consecutive sampling errors "
          f"= 1 - SEmm^2/(2 SElvl^2) = {1 - se_mm**2/(2*se_lvl**2):.2f}")
    print(f"needed / SE(change) = {dU_fixedLF/se_mm:.2f} ; P(Z >= that) = {1-ncdf(dU_fixedLF/se_mm):.3f} "
          "(pure sampling noise around a zero true change)")

    print("\n=== B. Real-time (first-release) monthly changes from The Daily, Table 1 ===")
    rt = pd.read_csv(os.path.join(HERE, "daily_first_release.csv"))
    rt["r_prev"] = 100 * rt.unemp_prev / rt.lf_prev
    rt["r_cur"] = 100 * rt.unemp_cur / rt.lf_cur
    rt["d_rt"] = rt.r_cur - rt.r_prev
    rt = rt.sort_values("ref_month").reset_index(drop=True)
    # revision check: previous month as shown vs its own first release
    fr = dict(zip(rt.ref_month, zip(rt.lf_cur, rt.unemp_cur)))
    revs = []
    for _, x in rt.iterrows():
        if x.prev_month in fr:
            lf0, u0 = fr[x.prev_month]
            revs.append((x.release_date, x.prev_month, x.lf_prev - lf0, x.unemp_prev - u0,
                         x.r_prev - 100 * u0 / lf0))
    rv = pd.DataFrame(revs, columns=["release", "prev_month", "dLF", "dU", "dr"])
    nz = rv[(rv.dLF.abs() > 0.05) | (rv.dU.abs() > 0.05)]
    print(f"releases where the previous month differs from its first release: {len(nz)} of {len(rv)}")
    print(nz.to_string(index=False))
    rt.to_csv(os.path.join(HERE, "realtime_changes.csv"), index=False)
    for a, b in [("2022-04", "2026-10"), ("2023-01", "2026-10"), ("2024-01", "2026-10"), ("2025-01", "2026-10")]:
        x = rt[(rt.ref_month >= a) & (rt.ref_month <= b)].d_rt
        k = int((x >= need - 1e-9).sum())
        print(f"{a}..{b}: n={len(x)}, mean {x.mean():+.3f}, sd {x.std():.3f}, "
              f"changes >= +{need:.3f}: {k}/{len(x)} = {k/len(x):.2f}")
    x = rt[(rt.ref_month >= "2022-04")]
    nov = x[x.ref_month.str.endswith("-11")]
    print("Novembers (first release):", ", ".join(f"{m}: {v:+.3f}" for m, v in zip(nov.ref_month, nov.d_rt)))

    print("\n=== C. Current-vintage history (table 14-10-0287-01), share of months with change >= need ===")
    wins = [("1976-02", "2019-12"), ("2000-01", "2019-12"), ("2010-01", "2019-12"),
            ("2022-04", "2026-10"), ("1976-02", "2026-10")]
    for a, b in wins:
        m = (df.index >= pd.Period(a, "M")) & (df.index <= pd.Period(b, "M")) & ~covid
        x = df.d[m].dropna()
        k = int((x >= need).sum())
        xn = x[x.index.month == 11]
        kn = int((xn >= need).sum())
        print(f"{a}..{b} exCOVID: all months {k}/{len(x)} = {k/len(x):.2f} (sd {x.std():.3f}); "
              f"Novembers {kn}/{len(xn)} = {kn/len(xn):.2f}")

    print("\n=== D. Analog: months whose unrounded rate sat far below the next rounding line ===")
    # event: next month's rounded rate >= this month's rounded rate + 0.1
    g = df.copy()
    g["R_r"] = rnd1(g.r)
    g["gap"] = (g.R_r + 0.05) - g.r          # distance to the next rounding line (0..0.1)
    g["R_next"] = g.R_r.shift(-1)
    g["up"] = (g.R_next >= g.R_r + 0.1 - 1e-9).astype(float)
    g["d_next"] = g.d.shift(-1)
    g.loc[g.R_next.isna(), "up"] = np.nan
    ok = ~g.covid & ~g.covid.shift(-1, fill_value=False) & g.up.notna()
    rows = []
    for a, b in [("1976-01", "2019-11"), ("2000-01", "2019-11"), ("2010-01", "2019-11"), ("2022-03", "2026-09")]:
        m = ok & (g.index >= pd.Period(a, "M")) & (g.index <= pd.Period(b, "M"))
        sub = g[m]
        hi = sub[sub.gap >= 0.075]
        lo = sub[sub.gap <= 0.025]
        mid = sub[(sub.gap > 0.025) & (sub.gap < 0.075)]
        print(f"{a}..{b}: P(next rounded >= +0.1) all {sub.up.mean():.2f} (n={len(sub)}); "
              f"gap>=0.075 (like Oct-2026, gap {need:.3f}): {int(hi.up.sum())}/{len(hi)} = {hi.up.mean():.2f}; "
              f"gap 0.025-0.075: {mid.up.mean():.2f} (n={len(mid)}); gap<=0.025: {lo.up.mean():.2f} (n={len(lo)})")
        rows.append(sub.assign(window=f"{a}..{b}"))
    # real-time version
    rt["R_prev_pub"] = rt.rate_prev_pub
    rt["gap"] = (rt.rate_prev_pub + 0.05) - rt.r_prev
    rt["up"] = (rt.rate_cur_pub >= rt.rate_prev_pub + 0.1 - 1e-9).astype(float)
    srt = rt[rt.ref_month >= "2022-04"]
    hi = srt[srt.gap >= 0.075]
    print(f"real-time 2022-04..2026-10: P(published rate up >= 0.1) all {srt.up.mean():.2f} (n={len(srt)}); "
          f"gap>=0.075: {int(hi.up.sum())}/{len(hi)}; gap<0.075: {srt[srt.gap<0.075].up.mean():.2f} (n={len(srt[srt.gap<0.075])})")
    pd.concat(rows)[["U", "LF", "r", "R_r", "gap", "R_next", "up", "window"]].to_csv(
        os.path.join(HERE, "threshold_analog.csv"))

    print("\n=== E. Mean reversion: AR(1) on monthly changes ===")
    d_oct = df.d.iloc[-1]
    for a, b in [("1976-03", "2019-12"), ("2000-01", "2019-12"), ("2010-01", "2019-12"), ("2022-05", "2026-10")]:
        m = (df.index >= pd.Period(a, "M")) & (df.index <= pd.Period(b, "M")) & ~covid
        y = df[m][["d", "d_prev"]].dropna()
        X = np.column_stack([np.ones(len(y)), y.d_prev.values])
        beta, *_ = np.linalg.lstsq(X, y.d.values, rcond=None)
        res = y.d.values - X @ beta
        sd = res.std(ddof=2)
        mu = beta[0] + beta[1] * d_oct
        p_norm = 1 - ncdf((need - mu) / sd)
        p_emp = float(np.mean(mu + res >= need))
        after = y[y.d_prev >= 0.10].d
        print(f"{a}..{b}: d = {beta[0]:+.3f} {beta[1]:+.3f}*d_prev, resid sd {sd:.3f}; "
              f"Nov mean change given Oct {d_oct:+.3f}: {mu:+.3f}; P(>= need) normal {p_norm:.2f}, empirical {p_emp:.2f}; "
              f"after a rise >= 0.10: next change >= need in {int((after>=need).sum())}/{len(after)}")
    x = rt[rt.ref_month >= "2022-05"].copy()
    x["d_prev"] = x.d_rt.shift(1)
    x = x.dropna(subset=["d_prev"])
    X = np.column_stack([np.ones(len(x)), x.d_prev.values])
    beta, *_ = np.linalg.lstsq(X, x.d_rt.values, rcond=None)
    res = x.d_rt.values - X @ beta
    mu = beta[0] + beta[1] * d_oct
    print(f"real-time 2022-05..2026-10: d = {beta[0]:+.3f} {beta[1]:+.3f}*d_prev, resid sd {res.std(ddof=2):.3f}; "
          f"Nov mean {mu:+.3f}; P normal {1-ncdf((need-mu)/res.std(ddof=2)):.2f}, empirical {np.mean(mu+res>=need):.2f}")

    print("\n=== E2. Momentum check: after two consecutive rises (Sep +0.083, Oct +0.137) ===")
    df["d_prev2"] = df.d.shift(2)
    for a, b in [("1976-03", "2019-12"), ("2000-01", "2019-12"), ("2010-01", "2019-12"), ("2022-05", "2026-10")]:
        m = (df.index >= pd.Period(a, "M")) & (df.index <= pd.Period(b, "M")) & ~covid
        y = df[m].dropna(subset=["d", "d_prev", "d_prev2"])
        two = y[(y.d_prev > 0) & (y.d_prev2 > 0)]
        two_b = y[(y.d_prev >= 0.05) & (y.d_prev2 >= 0.05)]
        print(f"{a}..{b}: after 2 rises n={len(two)}, next >= need {int((two.d>=need).sum())}/{len(two)} = {np.mean(two.d>=need):.2f}; "
              f"after 2 rises each >= 0.05: {int((two_b.d>=need).sum())}/{len(two_b)} = {np.mean(two_b.d>=need):.2f}")
    x = rt[rt.ref_month >= "2022-04"].copy().reset_index(drop=True)
    x["p1"], x["p2"] = x.d_rt.shift(1), x.d_rt.shift(2)
    x = x.dropna(subset=["p1", "p2"])
    two = x[(x.p1 > 0) & (x.p2 > 0)]
    print(f"real-time 2022-06..2026-10: after 2 rises n={len(two)}, next >= need {int((two.d_rt>=need).sum())}/{len(two)}")

    print("\n=== F. Youth share of the October rise ===")
    print(f"Oct national unemployment change {df.U.diff().iloc[-1]:+.1f}k; youth 15-24 {df.dU_y.iloc[-1]:+.1f}k "
          f"(SE of m/m change {df.SE_mm_Uy.iloc[-1]}k); 25+ {df.U_25.diff().iloc[-1]:+.1f}k")
    print(f"Alberta rate {df.r_ab.iloc[-2]:.2f} -> {df.r_ab.iloc[-1]:.2f}")
    for a, b in [("1976-03", "2019-12"), ("2000-01", "2019-12"), ("2022-05", "2026-10")]:
        m = (df.index >= pd.Period(a, "M")) & (df.index <= pd.Period(b, "M")) & ~covid
        y = df[m].copy()
        y["d_next"] = y.d.shift(-1)
        y = y.dropna(subset=["dU_y", "d_next"])
        big = y[y.dU_y >= 16.1]
        print(f"{a}..{b}: corr(youth dU_t, national d_t+1) {y.dU_y.corr(y.d_next):+.2f}; "
              f"after youth dU >= +16.1k (n={len(big)}): mean next national change {big.d_next.mean():+.3f}, "
              f"share >= need {np.mean(big.d_next>=need):.2f}")

    print("\n=== G. Out-of-sample scoring of the event 'next published rate >= this one + 0.1' ===")
    # three forecasts made at month t with data up to t (current vintage, rolling 120-month window)
    sc = []
    for t in range(150, len(df) - 1):
        idx = df.index[t]
        if df.covid.iloc[t] or df.covid.iloc[t + 1] or (idx >= pd.Period("2020-01", "M") and idx <= pd.Period("2022-03", "M")):
            continue
        hist = df.iloc[max(1, t - 120):t + 1]
        hist = hist[~hist.covid]
        dd = hist.d.dropna().values
        rr = df.r.iloc[t]
        gap = (rnd1(rr) + 0.05) - rr
        outcome = float(rnd1(df.r.iloc[t + 1]) >= rnd1(rr) + 0.1 - 1e-9)
        # (i) rounded-only climatology: share of past months where the rounded rate rose >= 0.1
        Rr = rnd1(hist.r.values)
        p_clim = float(np.mean(Rr[1:] >= Rr[:-1] + 0.1 - 1e-9))
        # (ii) unrounded gap + past changes
        p_gap = float(np.mean(dd >= gap))
        # (iii) unrounded gap + AR(1)
        y = hist[["d", "d_prev"]].dropna()
        Xh = np.column_stack([np.ones(len(y)), y.d_prev.values])
        be, *_ = np.linalg.lstsq(Xh, y.d.values, rcond=None)
        re_ = y.d.values - Xh @ be
        p_ar = float(np.mean(be[0] + be[1] * df.d.iloc[t] + re_ >= gap))
        sc.append((str(idx), outcome, p_clim, p_gap, p_ar, gap))
    sc = pd.DataFrame(sc, columns=["month", "outcome", "p_clim", "p_gap", "p_ar", "gap"])
    for lab, sub in [("all OOS months", sc), ("2022-04 onward", sc[sc.month >= "2022-04"]),
                     ("gap >= 0.075", sc[sc.gap >= 0.075])]:
        b = {k: float(np.mean((sub[k] - sub.outcome) ** 2)) for k in ["p_clim", "p_gap", "p_ar"]}
        print(f"{lab}: n={len(sub)}, outcome rate {sub.outcome.mean():.2f}; Brier climatology {b['p_clim']:.4f}, "
              f"gap {b['p_gap']:.4f}, gap+AR1 {b['p_ar']:.4f}; mean forecasts {sub.p_clim.mean():.2f}/{sub.p_gap.mean():.2f}/{sub.p_ar.mean():.2f}")
    # what the three methods say now
    t = len(df) - 1
    hist = df.iloc[t - 120:t + 1]
    hist = hist[~hist.covid]
    Rr = rnd1(hist.r.values)
    p_clim = float(np.mean(Rr[1:] >= Rr[:-1] + 0.1 - 1e-9))
    p_gap = float(np.mean(hist.d.dropna().values >= need))
    y = hist[["d", "d_prev"]].dropna()
    Xh = np.column_stack([np.ones(len(y)), y.d_prev.values])
    be, *_ = np.linalg.lstsq(Xh, y.d.values, rcond=None)
    re_ = y.d.values - Xh @ be
    p_ar = float(np.mean(be[0] + be[1] * d_oct + re_ >= need))
    print(f"NOW (last 120 months exCOVID, {hist.index[0]}..{last}): climatology {p_clim:.2f}, gap {p_gap:.2f}, gap+AR1 {p_ar:.2f}")
    sc.to_csv(os.path.join(HERE, "oos_scores.csv"), index=False)


if __name__ == "__main__":
    main()
