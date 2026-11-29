"""Rolling one-step OOS on the long sample: TurkStat m/m ~ ITO1995 m/m (+ Türk-İş food m/m).
Usage: python -I oos_long.py <turkis_food_monthly.csv> <monthly_pairs.csv>"""
import sys, statistics as st
sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
from joint_model import load, solve, predict
tk, pr = load(sys.argv[1], sys.argv[2])
keys = sorted(k for k in tk if k in pr and pr[k]["ito1995_mom"])
for start in [(2019, 1), (2022, 1), (2024, 1), (2025, 1)]:
    e1, e2 = [], []
    for i, k in enumerate(keys):
        if k < start: continue
        tr = keys[:i]
        y = [float(pr[j]["tuik_mom"]) for j in tr]
        c1, _, _ = solve([[float(pr[j]["ito1995_mom"])] for j in tr], y)
        c2, _, _ = solve([[float(pr[j]["ito1995_mom"]), tk[j]] for j in tr], y)
        a = float(pr[k]["tuik_mom"])
        e1.append(a - predict(c1, [float(pr[k]["ito1995_mom"])]))
        e2.append(a - predict(c2, [float(pr[k]["ito1995_mom"]), tk[k]]))
    rm = lambda e: (sum(x*x for x in e)/len(e))**0.5
    print(f"OOS from {start}: n={len(e1)} RMSE ITO95-only {rm(e1):.3f}  ITO95+TK {rm(e2):.3f}")
