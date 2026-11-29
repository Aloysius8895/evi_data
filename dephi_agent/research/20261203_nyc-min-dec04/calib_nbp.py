"""Calibration of NBM NBP KNYC night-min percentiles against the Central Park CLI calendar-day minimum.

Input: backtest_nbp_rows.csv (from backtest_nbp.py analyze).
Question it answers: when the NBP 25th percentile (TXNP2) of the 7pm-8am minimum ending 12Z on day D
is T, how often is the CLI minimum for calendar day D >= T?  (Dec 4 case: TXNP2 = 46 = threshold.)
Usage: python -I calib_nbp.py [lead_min lead_max]
"""
import csv
import pathlib
import sys
from collections import defaultdict

sys.stdout.reconfigure(encoding="utf-8")
HERE = pathlib.Path(__file__).resolve().parent
lo, hi = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (6, 7)
rows_file = sys.argv[3] if len(sys.argv) > 3 else "backtest_nbp_rows.csv"
rows = list(csv.DictReader((HERE / rows_file).open(encoding="utf-8")))


def season(d):
    y, m = int(d[:4]), int(d[5:7])
    return f"{y}-{(y + 1) % 100:02d}" if m >= 7 else f"{y - 1}-{y % 100:02d}"


def table(sel, label):
    n = len(sel)
    if not n:
        print(label, "n=0")
        return
    g = lambda f: sum(f(r) for r in sel) / n
    ob = lambda r: int(r["obs_cli_min"])
    print(f"{label:<28} n={n:>4}  obs>=P10 {g(lambda r: ob(r) >= int(r['TXNP1'])):.3f}  "
          f"obs>=P25 {g(lambda r: ob(r) >= int(r['TXNP2'])):.3f}  obs>=P50 {g(lambda r: ob(r) >= int(r['TXNP5'])):.3f}  "
          f"obs>=P75 {g(lambda r: ob(r) >= int(r['TXNP7'])):.3f}  mean(obs-mean) {g(lambda r: ob(r) - int(r['TXNMN'])):+.2f}")


sel = [r for r in rows if lo <= int(r["lead_days"]) <= hi]
print(f"lead {lo}-{hi} days; nominal: obs>=P10 0.90, >=P25 0.75, >=P50 0.50, >=P75 0.25")
table(sel, "all")
by = defaultdict(list)
for r in sel:
    by[season(r["target_date"])].append(r)
for s in sorted(by):
    table(by[s], "season " + s)
table([r for r in sel if int(r["TXNMN"]) >= 42], "fcst mean >= 42F (mild)")
table([r for r in sel if 44 <= int(r["TXNMN"]) <= 52], "fcst mean 44-52F")
table([r for r in sel if r["target_date"][5:7] in ("11", "12")], "Nov-Dec targets")


# ---- condition on the next night staying warmer (no cold front before the end of day D) ----
import datetime as _dt
arch_file = sys.argv[4] if len(sys.argv) > 4 else "sources/nbp_knyc_archive.csv"
nxt = {}
for r in csv.DictReader((HERE / arch_file).open(encoding="utf-8")):
    if r["element"] == "TXNMN" and r["valid_utc"][11:13] == "12":
        nxt[(r["run"][:10], r["valid_utc"][:10])] = int(r["value"])


def next_night(r):
    d = _dt.date.fromisoformat(r["target_date"]) + _dt.timedelta(days=1)
    return nxt.get((r["run_utc"][:10], d.isoformat()))


for gap in (3, 5):
    sub = [r for r in sel if next_night(r) is not None and next_night(r) - int(r["TXNMN"]) >= gap]
    table(sub, f"next night >= this+{gap}")
    table([r for r in sub if int(r["TXNMN"]) >= 42], f"  ...and mean >= 42F")
