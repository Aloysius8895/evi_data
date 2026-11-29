"""Second fact for the Turkey Nov-2026 CPI >= 30.00% market: Türk-İş Ankara food m/m on top of ITO Istanbul CPI.

Usage (python -I, any directory):
  python -I joint_model.py <turkis_food_monthly.csv> <monthly_pairs.csv>                       # fit, OOS, grids
  python -I joint_model.py <turkis_food_monthly.csv> <monthly_pairs.csv> --turkis 1.2           # Nov Türk-İş known
  python -I joint_model.py <turkis_food_monthly.csv> <monthly_pairs.csv> --turkis 1.2 --ito2023 1.5   # decision

Inputs:
  turkis_food_monthly.csv : parse_turkis.py output (Türk-İş "mutfak enflasyonu aylık", from turkis.org.tr posts)
  monthly_pairs.csv        : ../monthly_pairs.csv (TurkStat m/m from the CBRT page, ITO 2023=100 and 1995=100 m/m)

Break-even (../notes.md, section 1): TurkStat Nov-2026 m/m >= 1.045% prints 30.00%.
"""
import argparse
import csv
import statistics as st
import sys

BE = 1.045


def solve(X, y):
    """OLS with intercept via normal equations (small k). Returns coef list, residuals, sd."""
    n, k = len(y), len(X[0]) + 1
    Z = [[1.0] + list(r) for r in X]
    A = [[sum(Z[i][p] * Z[i][q] for i in range(n)) for q in range(k)] for p in range(k)]
    b = [sum(Z[i][p] * y[i] for i in range(n)) for p in range(k)]
    # Gauss-Jordan
    M = [A[p] + [b[p]] for p in range(k)]
    for c in range(k):
        piv = max(range(c, k), key=lambda r: abs(M[r][c]))
        M[c], M[piv] = M[piv], M[c]
        for r in range(k):
            if r != c:
                f = M[r][c] / M[c][c]
                M[r] = [M[r][j] - f * M[c][j] for j in range(k + 1)]
    coef = [M[p][k] / M[p][p] for p in range(k)]
    res = [y[i] - sum(coef[p] * Z[i][p] for p in range(k)) for i in range(n)]
    sd = (sum(r * r for r in res) / (n - k)) ** 0.5
    return coef, res, sd


def predict(coef, x):
    return coef[0] + sum(c * v for c, v in zip(coef[1:], x))


def p_emp(pred, res):
    """share of historical residuals r with pred + r >= BE"""
    return sum(1 for r in res if pred + r >= BE) / len(res)


def load(turkis_csv, pairs_csv):
    tk = {}
    for r in csv.DictReader(open(turkis_csv, encoding="utf-8")):
        if r["food_mom_pct"]:
            tk[(int(r["year"]), int(r["month"]))] = float(r["food_mom_pct"])
    pr = {(int(r["year"]), int(r["month"])): r for r in csv.DictReader(open(pairs_csv, encoding="utf-8"))}
    return tk, pr


def fit_models(tk, pr):
    out = {}
    k23 = sorted(k for k in tk if k in pr and pr[k]["ito2023_mom"] and k >= (2024, 1))
    y = [float(pr[k]["tuik_mom"]) for k in k23]
    out["ITO23_only_2024"] = (["ito"], solve([[float(pr[k]["ito2023_mom"])] for k in k23], y), k23)
    out["J1_ITO23+TK_2024"] = (["ito", "tk"], solve([[float(pr[k]["ito2023_mom"]), tk[k]] for k in k23], y), k23)
    out["TK_only_2024"] = (["tk"], solve([[tk[k]] for k in k23], y), k23)
    k26 = [k for k in k23 if k[0] == 2026]
    y26 = [float(pr[k]["tuik_mom"]) for k in k26]
    out["ITO23_only_2026"] = (["ito"], solve([[float(pr[k]["ito2023_mom"])] for k in k26], y26), k26)
    out["J2_ITO23+TK_2026"] = (["ito", "tk"], solve([[float(pr[k]["ito2023_mom"]), tk[k]] for k in k26], y26), k26)
    k95 = sorted(k for k in tk if k in pr and pr[k]["ito1995_mom"])
    y95 = [float(pr[k]["tuik_mom"]) for k in k95]
    out["ITO95_only_all"] = (["ito95"], solve([[float(pr[k]["ito1995_mom"])] for k in k95], y95), k95)
    out["J3_ITO95+TK_all"] = (["ito95", "tk"], solve([[float(pr[k]["ito1995_mom"]), tk[k]] for k in k95], y95), k95)
    return out


def oos(tk, pr, start=(2025, 1)):
    """rolling one-step-ahead: fit on 2024-01..previous month, predict month; ITO-only vs ITO+TK."""
    keys = sorted(k for k in tk if k in pr and pr[k]["ito2023_mom"] and k >= (2024, 1))
    e1, e2, rows = [], [], []
    for i, k in enumerate(keys):
        if k < start:
            continue
        tr = keys[:i]
        y = [float(pr[j]["tuik_mom"]) for j in tr]
        c1, _, _ = solve([[float(pr[j]["ito2023_mom"])] for j in tr], y)
        c2, _, _ = solve([[float(pr[j]["ito2023_mom"]), tk[j]] for j in tr], y)
        act = float(pr[k]["tuik_mom"])
        p1 = predict(c1, [float(pr[k]["ito2023_mom"])])
        p2 = predict(c2, [float(pr[k]["ito2023_mom"]), tk[k]])
        e1.append(act - p1)
        e2.append(act - p2)
        rows.append((k, act, p1, p2))
    rm = lambda e: (sum(x * x for x in e) / len(e)) ** 0.5
    return rows, rm(e1), rm(e2), st.mean(e1), st.mean(e2)


def decide(models, ito, tkv):
    """Rule for the SECOND note (Türk-İş). Uses empirical P(yes) of J1 (2024-01..2026-10) and J2 (2026 only).
    ITO note direction comes from ../cpi_model.decide(): ITO2023 <= 0.8 -> NO, >= 1.9 -> YES (in practice).
      A. ITO note sent (ITO2023 <= 0.8 NO / >= 1.9 YES):
         send Türk-İş note in the SAME direction only if J1 and J2 agree (NO: both P <= 0.30; YES: both P >= 0.70)
         AND Türk-İş pushes the same way (J1 prediction minus ITO-only 2024 prediction: <= -0.10 for NO, >= +0.10 for YES).
      B. ITO note not sent (0.8 < ITO2023 < 1.9): DO NOT SEND. The Türk-İş term does not beat ITO alone
         out of sample (oos(): RMSE 0.455 vs 0.444, 2025-01..2026-10), and Nov 2025 had Türk-İş 4.98% with
         TurkStat 0.87%, so it is never used to set the market's direction on its own.
      otherwise: DO NOT SEND."""
    def P(name):
        vars_, (coef, res, sd), _ = models[name]
        x = [ito if v == "ito" else tkv for v in vars_]
        pr_ = predict(coef, x)
        return pr_, p_emp(pr_, res)
    j1, pj1 = P("J1_ITO23+TK_2024")
    j2, pj2 = P("J2_ITO23+TK_2026")
    i1, pi1 = P("ITO23_only_2024")
    shift = j1 - i1
    info = dict(j1=j1, pj1=pj1, j2=j2, pj2=pj2, ito_only=i1, p_ito_only=pi1, shift=shift)
    if ito <= 0.8:
        ok = pj1 <= 0.30 and pj2 <= 0.30 and shift <= -0.10
        return ("NO (2nd note)" if ok else "DO NOT SEND"), info
    if ito >= 1.9:
        ok = pj1 >= 0.70 and pj2 >= 0.70 and shift >= 0.10
        return ("YES (2nd note)" if ok else "DO NOT SEND"), info
    return "DO NOT SEND", info


def write_csv(path, tk, pr, tk_nov, ito_nov):
    """Attachment: 2026-11 inputs first, then the 33 model months (newest first)."""
    if tk_nov is None or ito_nov is None:
        sys.exit("--write-csv needs --turkis and --ito2023")
    cols = ["period", "turkstat_cpi_mom_pct", "ito_istanbul_cpi_2023base_mom_pct", "turkis_ankara_food_mom_pct",
            "used_in_model", "source"]
    src = ("TurkStat m/m: CBRT 'Consumer Prices' page (TURKSTAT CPI, % change from previous month); "
           "ITO: ististatistik.ito.org.tr 2023=100 Istanbul TUFE 'Aylik Degisim Oranlari'; "
           "Turk-Is: turkis.org.tr 'Aclik ve Yoksulluk Siniri' post of that month ('mutfak enflasyonu aylik')")
    rows = [["2026-11", "", f"{ito_nov:.2f}", f"{tk_nov:.2f}", "input (not in fit)", src]]
    keys = sorted((k for k in tk if k in pr and pr[k]["ito2023_mom"] and k >= (2024, 1)), reverse=True)
    for k in keys:
        rows.append([f"{k[0]}-{k[1]:02d}", pr[k]["tuik_mom"], pr[k]["ito2023_mom"], f"{tk[k]:.2f}",
                     "J1" + (", J2" if k[0] == 2026 else ""), src])
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        w.writerows(rows)
    print(f"wrote {path} ({len(rows)} rows)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("turkis")
    ap.add_argument("pairs")
    ap.add_argument("--turkis-nov", "--turkis", dest="tkv", type=float)
    ap.add_argument("--ito2023", type=float)
    ap.add_argument("--write-csv", help="write the attachment CSV (needs --turkis and --ito2023)")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    tk, pr = load(a.turkis, a.pairs)
    models = fit_models(tk, pr)
    if a.write_csv:
        write_csv(a.write_csv, tk, pr, a.tkv, a.ito2023)
    print(f"Break-even TurkStat Nov m/m: {BE}%")
    for name, (vars_, (coef, res, sd), ks) in models.items():
        terms = " + ".join(f"{c:.3f}*{v}" for c, v in zip(coef[1:], vars_))
        print(f"{name:20s} n={len(ks):3d} ({ks[0][0]}-{ks[0][1]:02d}..{ks[-1][0]}-{ks[-1][1]:02d})  "
              f"TUIK = {coef[0]:.3f} + {terms}   resid SD {sd:.3f}")
    tk24 = [tk[k] for k in models["J1_ITO23+TK_2024"][2]]
    print(f"Türk-İş food m/m 2024-01..2026-10: mean {st.mean(tk24):.2f}, median {st.median(tk24):.2f}, "
          f"min {min(tk24):.2f}, max {max(tk24):.2f}")
    rows, r1, r2, m1, m2 = oos(tk, pr)
    print(f"OOS rolling 2025-01..2026-10 (n={len(rows)}): RMSE ITO-only {r1:.3f}, ITO+TK {r2:.3f}; "
          f"mean error ITO-only {m1:+.3f}, ITO+TK {m2:+.3f}")
    for k, act, p1, p2 in rows:
        print(f"   {k[0]}-{k[1]:02d} actual {act:5.2f}  ITO-only {p1:5.2f}  ITO+TK {p2:5.2f}  TK {tk[k]:5.2f}")
    # November residuals
    c, res, sd = models["J1_ITO23+TK_2024"][1]
    for k, r in zip(models["J1_ITO23+TK_2024"][2], res):
        if k[1] == 11:
            print(f"J1 November residual {k[0]}: {r:+.2f}")
    print("\nGrid: J1 empirical P(yes) / J2 empirical P(yes) / decision")
    tks = [-1.0, 0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0]
    print("ITO\\TK " + " ".join(f"{t:>16.1f}" for t in tks))
    for ito in [0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 1.9, 2.0, 2.2, 2.4]:
        cells = []
        for t in tks:
            d, info = decide(models, ito, t)
            tag = {"DO NOT SEND": "-"}.get(d, d.split()[0] + ("*" if "only" in d else ""))
            cells.append(f"{info['pj1']:.2f}/{info['pj2']:.2f} {tag:>4s}")
        print(f"{ito:5.1f} " + " ".join(f"{c:>16s}" for c in cells))
    print("(NO/YES = send 2nd note in that direction, after the ITO note; - = do not send)")
    if a.tkv is not None:
        print(f"\nTürk-İş Nov 2026 food m/m = {a.tkv}")
        for name in ("TK_only_2024",):
            vars_, (coef, res, sd), _ = models[name]
            p = predict(coef, [a.tkv])
            print(f"  {name}: predicted TurkStat m/m {p:.2f}, empirical P(yes) {p_emp(p, res):.2f}")
        itos = [a.ito2023] if a.ito2023 is not None else [0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0]
        for ito in itos:
            d, info = decide(models, ito, a.tkv)
            print(f"  ITO2023 {ito:.2f}: J1 {info['j1']:.2f} (P {info['pj1']:.2f}), J2 {info['j2']:.2f} (P {info['pj2']:.2f}), "
                  f"ITO-only {info['ito_only']:.2f} (P {info['p_ito_only']:.2f}), shift {info['shift']:+.2f} -> {d}")


if __name__ == "__main__":
    main()
