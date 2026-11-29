"""Robustness variants of backtest_q2nov.py (same data, same weights).

Usage: python -I robustness.py <sniim_raw_dir>
Variants: Q2 window to day 26 vs 30; jitomate from Tomate Bola instead of Saladette;
CDMX Central de Abasto only; drop jitomate; drop the largest positive 2026 contributor.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import backtest_q2nov as bt  # noqa: E402


def composite(d, yy, weights, q2_last, market=None):
    tot = 0.0
    for gen, (prod, inc, var, _src) in weights.items():
        series = d[yy][prod]
        if market:
            series = {k: v for k, v in series.items() if market in k[0]}
        c, _n = bt.jevons(series, q2_last)
        if c is not None:
            tot += inc / var * c
    return tot


def fit(xs, ys):
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    a = my - b * mx
    se = math.sqrt(sum((y - a - b * x) ** 2 for x, y in zip(xs, ys)) / (len(xs) - 2))
    r = b * math.sqrt(sxx) / math.sqrt(sum((y - my) ** 2 for y in ys))
    return a, b, r, se


def main():
    d = bt.load(sys.argv[1])
    W = bt.WEIGHTS
    bola = dict(W); bola["Jitomate"] = ("Tomate Bola",) + W["Jitomate"][1:]
    nojit = {k: v for k, v in W.items() if k != "Jitomate"}
    variants = [("base, Q2 window Nov 16-30", W, 30, None),
                ("Q2 window Nov 16-26 only", W, 26, None),
                ("jitomate = Tomate Bola", bola, 30, None),
                ("CDMX Central de Abasto only", W, 30, "Iztapalapa"),
                ("without jitomate", nojit, 30, None)]
    years = sorted(bt.HEADLINE_Q2NOV)
    print("variant,years," + ",".join(str(y) for y in years) + ",2026_composite,a,b,r,resid_se,fit_2026,"
          "years_headline_below_-0.07_with_composite_above_2026_value")
    for name, wts, last, mkt in variants:
        xs = [composite(d, y, wts, last, mkt) for y in years]
        ys = [bt.HEADLINE_Q2NOV[y] for y in years]
        x26 = composite(d, 2026, wts, min(last, 26), mkt)
        a, b, r, se = fit(xs, ys)
        bad = [y for y, x, h in zip(years, xs, ys) if x >= x26 and h < -0.07]
        print(f"{name},{years[0]}-{years[-1]}," + ",".join(f"{x:.3f}" for x in xs) +
              f",{x26:.3f},{a:.3f},{b:.3f},{r:.2f},{se:.3f},{a + b * x26:.3f},{' '.join(map(str, bad)) or 'none'}")


if __name__ == "__main__":
    main()
