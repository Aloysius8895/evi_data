"""First -> second preliminary revisions of Japan's Jul-Sep real GDP, from ESRI's own release files.

Usage:  python -I revisions.py <sources_dir> [<out_csv>]
Inputs: <sources_dir>/history/qe<yy>3[_2]_gaku-jk_retrieved*.csv (fetch_history.py) and
        <sources_dir>/qe263_gaku-jk2631_retrieved20261126.csv (2026 first preliminary).
Each file is ESRI's "Real, Seasonally Adjusted Series" level table (billions of chained yen; 2003-2004
files are fixed-base 1995 prices). For each year the script takes Apr-Jun and Jul-Sep of that year
from the first and from the second preliminary release and computes, from levels:
  gdp_saar   = ((Q3/Q2)^4 - 1) * 100            (ESRI's own formula, footnote of nritu-jk)
  capex_qoq  = (capex Q3 / capex Q2 - 1) * 100
  inv_contr  = (private inventories Q3 - Q2) / GDP Q2 * 100   (approximate q/q contribution, pp)
  pubinv_qoq, resid_qoq, cons_qoq likewise.
Then revision = second - first. Benchmark-revision years are flagged.
"""
import csv
import glob
import os
import re
import statistics as st
import sys

BENCH = {2005: "1995->2000", 2011: "2000->2005", 2016: "2005->2011", 2020: "2011->2015", 2025: "2015->2020"}
COL = {"gdp": 1, "cons": 2, "resid": 5, "capex": 6, "inv": 7, "gov": 8, "pubinv": 9, "pubinvent": 10,
       "exp": 12, "imp": 13}


def num(s):
    s = s.strip().replace(",", "").replace('"', "")
    if s in ("", "***"):
        return None
    return float(s)


def read_levels(path):
    """Return {(year, q): [floats by column]} from an ESRI gaku-jk csv."""
    rows = list(csv.reader(open(path, "rb").read().decode("cp932", errors="replace").splitlines()))
    out, year = {}, None
    for r in rows:
        if not r:
            continue
        lab = r[0].replace(" ", "").replace("　", "")
        m = re.match(r"^(\d{4})/(\d{1,2})-(\d{1,2})\.?$", lab)
        m2 = re.match(r"^(\d{1,2})-(\d{1,2})\.?$", lab)
        if m:
            year, a = int(m.group(1)), int(m.group(2))
        elif m2 and year is not None:
            a = int(m2.group(1))
        else:
            continue
        q = {1: 1, 4: 2, 7: 3, 10: 4}.get(a)
        if q is None:
            continue
        vals = [num(x) if i > 0 else None for i, x in enumerate(r)]
        if vals[1] is None:
            continue
        out[(year, q)] = vals
    return out


def measures(lv, y):
    q2, q3 = lv[(y, 2)], lv[(y, 3)]
    g = lambda k, d: d[COL[k]]
    res = {"gdp_saar": ((g("gdp", q3) / g("gdp", q2)) ** 4 - 1) * 100,
           "gdp_qoq": (g("gdp", q3) / g("gdp", q2) - 1) * 100}
    for k in ("capex", "resid", "pubinv", "cons"):
        res[k + "_qoq"] = (g(k, q3) / g(k, q2) - 1) * 100
    res["inv_contr"] = (g("inv", q3) - g("inv", q2)) / g("gdp", q2) * 100
    if g("pubinvent", q3) is not None and g("pubinvent", q2) is not None:
        res["pubinvent_contr"] = (g("pubinvent", q3) - g("pubinvent", q2)) / g("gdp", q2) * 100
    return res


def main():
    src = sys.argv[1]
    out_csv = sys.argv[2] if len(sys.argv) > 2 else None
    rows = []
    for y in range(2003, 2026):
        yy = f"{y - 2000:02d}"
        f1 = glob.glob(os.path.join(src, "history", f"qe{yy}3_gaku-jk_retrieved*.csv"))
        f2 = glob.glob(os.path.join(src, "history", f"qe{yy}3_2_gaku-jk_retrieved*.csv"))
        if not f1 or not f2:
            continue
        m1, m2 = measures(read_levels(f1[0]), y), measures(read_levels(f2[0]), y)
        row = {"year": y, "benchmark_change_in_2nd": BENCH.get(y, "")}
        for k in m1:
            row[k + "_1st"] = m1[k]
            row[k + "_2nd"] = m2.get(k)
            row[k + "_rev"] = None if m2.get(k) is None else m2[k] - m1[k]
        rows.append(row)
    cur = measures(read_levels(os.path.join(src, "qe263_gaku-jk2631_retrieved20261126.csv")), 2026)

    sys.stdout.reconfigure(encoding="utf-8")
    print("2026 first preliminary (released 2026-11-16), from levels:")
    for k, v in cur.items():
        print(f"  {k:16s} {v:+.3f}")
    print()
    hdr = f"{'year':>4} {'bench':>10} {'SAAR1':>6} {'SAAR2':>6} {'rev':>6} | {'capex1':>6} {'capex2':>6} {'crev':>6} | {'inv1':>5} {'inv2':>5} {'irev':>5}"
    print(hdr)
    for r in rows:
        print(f"{r['year']:>4} {r['benchmark_change_in_2nd']:>10} {r['gdp_saar_1st']:6.2f} {r['gdp_saar_2nd']:6.2f} "
              f"{r['gdp_saar_rev']:+6.2f} | {r['capex_qoq_1st']:6.2f} {r['capex_qoq_2nd']:6.2f} {r['capex_qoq_rev']:+6.2f} | "
              f"{r['inv_contr_1st']:5.2f} {r['inv_contr_2nd']:5.2f} {r['inv_contr_rev']:+5.2f}")

    def summ(sel, label):
        revs = [r["gdp_saar_rev"] for r in sel]
        n = len(revs)
        up = sum(1 for v in revs if v > 0)
        need = 0.0 - cur["gdp_saar"]           # revision needed for an unrounded value >= 0.00
        need_r = -0.05 - cur["gdp_saar"]       # revision needed for a value that rounds to -0.0 or higher
        ok = sum(1 for v in revs if v >= need)
        ok_r = sum(1 for v in revs if v >= need_r)
        print(f"{label}: n={n}, up {up}/{n}, mean {st.mean(revs):+.2f}, median {st.median(revs):+.2f}, "
              f"mean |rev| {st.mean(abs(v) for v in revs):.2f}, sd {st.pstdev(revs):.2f}; "
              f"rev >= {need:+.3f} (unrounded >= 0): {ok}/{n}; rev >= {need_r:+.3f} (prints >= -0.0): {ok_r}/{n}")

    print()
    summ(rows, "All Jul-Sep 2003-2025")
    summ([r for r in rows if not r["benchmark_change_in_2nd"]], "Excluding benchmark years")
    summ([r for r in rows if r["year"] >= 2010], "2010-2025")
    summ([r for r in rows if r["year"] >= 2010 and not r["benchmark_change_in_2nd"]], "2010-2025 excl. benchmark")
    summ([r for r in rows if r["year"] >= 2016], "2016-2025")

    # does the sign of the capex revision explain the sign of the GDP revision?
    agree = sum(1 for r in rows if (r["capex_qoq_rev"] > 0) == (r["gdp_saar_rev"] > 0))
    print(f"\nSign of capex q/q revision == sign of GDP SAAR revision: {agree}/{len(rows)}")
    agree_i = sum(1 for r in rows if (r["inv_contr_rev"] > 0) == (r["gdp_saar_rev"] > 0))
    print(f"Sign of inventory-contribution revision == sign of GDP SAAR revision: {agree_i}/{len(rows)}")

    if out_csv:
        keys = list(rows[0].keys())
        with open(out_csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=keys)
            w.writeheader()
            for r in rows:
                w.writerow({k: (f"{v:.3f}" if isinstance(v, float) else v) for k, v in r.items()})
        print("wrote", out_csv)


if __name__ == "__main__":
    main()
