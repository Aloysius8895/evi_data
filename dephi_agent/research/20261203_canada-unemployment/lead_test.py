"""Does EI claims data released before the evidence cutoff help predict the LFS rate change?

EI claims (table 14-10-0005-01, initial and renewal claims, SA, received; vector v1992295)
for September 2026 were released 2026-11-18. For the November LFS that is a 2-month lag.
Test: corr(claims signal at t-2, LFS unrounded rate change at t), also lag 1 for reference.

Usage: python -I lead_test.py
"""
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "sources")


def series(path, coord_prefix=None):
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


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    A = series(os.path.join(SRC, "wds_14100287_canada_series_retrieved20261126.json"))
    E = series(os.path.join(SRC, "wds_14100005_ei_claims_sa_retrieved20261126.json"))
    df = pd.DataFrame({"U": A["1.6.1.1.1.1"], "LF": A["1.2.1.1.1.1"]})
    df["d"] = (100 * df.U / df.LF).diff()
    c = list(E.values())[0]
    df["claims"] = c
    df["c_dlog"] = np.log(df.claims).diff()
    df["c_dev3"] = np.log(df.claims) - np.log(df.claims.rolling(3).mean().shift(1))
    covid = (df.index >= pd.Period("2020-01", "M")) & (df.index <= pd.Period("2022-03", "M"))
    for a, b in [("2000-01", "2019-12"), ("2010-01", "2019-12"), ("2022-06", "2026-10")]:
        m = (df.index >= pd.Period(a, "M")) & (df.index <= pd.Period(b, "M")) & ~covid
        for sig in ["c_dlog", "c_dev3"]:
            for lag in [1, 2]:
                x = df[sig].shift(lag)[m]
                y = df.d[m]
                ok = x.notna() & y.notna()
                print(f"{a}..{b} {sig} lag {lag}: corr {np.corrcoef(x[ok], y[ok])[0,1]:+.2f} (n={ok.sum()})")
    print("latest claims:", df.claims.dropna().tail(4).to_dict())
    print("Sep-2026 signals: dlog %.3f, dev3 %.3f" % (df.c_dlog.dropna().iloc[-1], df.c_dev3.dropna().iloc[-1]))


if __name__ == "__main__":
    main()
