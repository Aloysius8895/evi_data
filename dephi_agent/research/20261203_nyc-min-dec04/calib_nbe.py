"""Calibration of the NBM deterministic night-min (NBE TXN valid 12Z day D) against the Central Park CLI minimum for day D.

Inputs: an archive CSV with either (runtime, ftime, txn) columns [IEM, sources/nbe_knyc_archive.csv]
        or (run, valid_utc, element, value) columns [AWS, sources/nbe_knyc_archive_<a>_<b>.csv].
Usage: python -I calib_nbe.py <archive.csv> [lead_min lead_max]
Prints P(obs >= TXN), P(obs >= TXN - 1), P(obs >= TXN + 2) for all cases, mild cases, and cases where the
same run's next-night TXN is >= this night + 3 (no cold air arriving before the end of day D).
"""
import csv
import glob
import json
import pathlib
import sys
from datetime import date, timedelta

sys.stdout.reconfigure(encoding="utf-8")
HERE = pathlib.Path(__file__).resolve().parent
archs = [HERE / a for a in sys.argv[1].split(",")]  # comma-separated list allowed
lo, hi = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (6, 7)
acis = json.load(open(sorted(glob.glob(str(HERE / "sources" / "acis_knyc_daily_*.json")))[-1], encoding="utf-8"))["data"]
obs = {d: int(mn) for d, mn, mx in acis if mn.lstrip("-").isdigit()}

fc = {}
for r in (row for a in archs for row in csv.DictReader(a.open(encoding="utf-8"))):
    if "txn" in r:
        run, valid, v = r["runtime"], r["ftime"], r["txn"]
    else:
        if r["element"] != "TXN":
            continue
        run, valid, v = r["run"], r["valid_utc"], r["value"]
    if valid[11:13] != "12" or v in ("", "None"):
        continue
    fc[(run[:10], valid[:10])] = int(float(v))

cases = []
for (rd, td), t in fc.items():
    L = (date.fromisoformat(td) - date.fromisoformat(rd)).days
    if not lo <= L <= hi or td not in obs:
        continue
    nx = fc.get((rd, (date.fromisoformat(td) + timedelta(days=1)).isoformat()))
    cases.append((t, obs[td], nx))


def show(sel, label):
    n = len(sel)
    if not n:
        print(label, "n=0")
        return
    f = lambda k: sum(o >= t + k for t, o, _ in sel) / n
    bias = sum(o - t for t, o, _ in sel) / n
    print(f"{label:<34} n={n:>4}  P(obs>=TXN-1) {f(-1):.3f}  P(obs>=TXN) {f(0):.3f}  P(obs>=TXN+1) {f(1):.3f}  "
          f"P(obs>=TXN+2) {f(2):.3f}  mean(obs-TXN) {bias:+.2f}")


print(f"{','.join(a.name for a in archs)}  lead {lo}-{hi} days")
show(cases, "all")
show([c for c in cases if c[0] >= 42], "TXN >= 42F")
g = [c for c in cases if c[2] is not None and c[2] - c[0] >= 3]
show(g, "next night >= this+3")
show([c for c in g if c[0] >= 42], "  ...and TXN >= 42F")
g5 = [c for c in cases if c[2] is not None and c[2] - c[0] >= 5]
show(g5, "next night >= this+5")
