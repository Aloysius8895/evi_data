"""Backtest: NBM NBE KNYC night-min (TXN at 12Z of day D) vs Central Park CLI daily minimum (ACIS).

Step 1 (download, cached): for every run day r in the window, pull the IEM MOS archive
  https://mesonet.agron.iastate.edu/api/1/mos.json?station=KNYC&model=NBE&runtime=<r>T13:00Z  (fallback 12Z)
  and keep rows: runtime, ftime, txn, xnd, tmp. Written to sources/nbe_knyc_archive.csv
Step 2: join with ACIS daily mint (sources/acis_knyc_daily_*.json), compute error = obs_min - TXN
  by lead day L (target 12Z D = run day + L), and P(obs >= 46 | TXN == 46) etc.

Usage: python -I backtest_nbe.py download   |   python -I backtest_nbe.py analyze
"""
import csv
import glob
import json
import pathlib
import sys
import time
import urllib.error
import urllib.request
from collections import defaultdict
from datetime import date, timedelta

sys.stdout.reconfigure(encoding="utf-8")
HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / "sources"
ARCH = SRC / "nbe_knyc_archive.csv"
UA = {"User-Agent": "research-client (weather study)"}


def season_days():
    for y in range(2020, 2026):
        d = date(y, 11, 5)
        while d <= date(y + 1, 1, 25):
            yield d
            d += timedelta(days=1)


def fetch(day):
    for hh in ("13", "12"):
        url = (f"https://mesonet.agron.iastate.edu/api/1/mos.json?station=KNYC&model=NBE"
               f"&runtime={day.isoformat()}T{hh}:00Z")
        for attempt in range(4):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                    rows = json.loads(r.read()).get("data", [])
                if rows:
                    return rows
                break
            except urllib.error.HTTPError:
                break
            except Exception:  # connection reset / timeout: back off and retry
                time.sleep(5 * (attempt + 1))
    return []


def download():
    done = set()
    if ARCH.exists():
        with ARCH.open(encoding="utf-8") as f:
            done = {row["runtime"][:10] for row in csv.DictReader(f)}
    new = not ARCH.exists()
    with ARCH.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["runtime", "ftime", "txn", "xnd", "tmp", "source"])
        for d in season_days():
            if d.isoformat() in done:
                continue
            rows = fetch(d)
            for r in rows:
                w.writerow([r["runtime_utc"][:16], r["ftime_utc"][:16], r.get("txn"), r.get("xnd"), r.get("tmp"),
                            "IEM mos.json NBE KNYC"])
            f.flush()
            print(d, len(rows))
            time.sleep(0.3)


def analyze():
    acis = json.load(open(sorted(glob.glob(str(SRC / "acis_knyc_daily_*.json")))[-1], encoding="utf-8"))["data"]
    obs = {}
    for dt, mn, mx in acis:
        try:
            obs[dt] = int(mn)
        except ValueError:
            pass
    fc = defaultdict(dict)  # (runday, target) -> fields
    with ARCH.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rt, ft = r["runtime"], r["ftime"]
            run_day = date.fromisoformat(rt[:10])
            ftd = date.fromisoformat(ft[:10])
            if ft[11:13] == "12" and r["txn"] not in ("", "None"):
                L = (ftd - run_day).days
                fc[(run_day, ftd)].update(L=L, txn=int(float(r["txn"])),
                                         xnd=int(float(r["xnd"])) if r["xnd"] not in ("", "None") else None,
                                         run=rt)
    out = SRC.parent / "backtest_nbe_rows.csv"
    stats = defaultdict(list)
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["run_utc", "target_date", "lead_days", "nbe_txn_12z", "nbe_xnd", "obs_cli_min", "error_obs_minus_fcst",
                    "source_fcst", "source_obs"])
        for (rd, td), v in sorted(fc.items()):
            o = obs.get(td.isoformat())
            if o is None or "txn" not in v:
                continue
            e = o - v["txn"]
            stats[v["L"]].append((v["txn"], v["xnd"], o, e))
            w.writerow([v["run"], td, v["L"], v["txn"], v["xnd"], o, e,
                        "IEM MOS archive NBE KNYC", "ACIS StnData KNYC mint"])
    print("lead  n   bias  mae  sd   P(e>=0)  | fcst 45-47: n  P(obs>=46)  | fcst==46: n P(obs>=46)")
    for L in sorted(stats):
        xs = stats[L]
        n = len(xs)
        es = [x[3] for x in xs]
        mean = sum(es) / n
        sd = (sum((e - mean) ** 2 for e in es) / (n - 1)) ** 0.5
        mae = sum(abs(e) for e in es) / n
        band = [x for x in xs if 45 <= x[0] <= 47]
        eq = [x for x in xs if x[0] == 46]
        pb = sum(x[2] >= 46 for x in band) / len(band) if band else float("nan")
        pe = sum(x[2] >= 46 for x in eq) / len(eq) if eq else float("nan")
        print(f"{L:>3} {n:>4} {mean:6.2f} {mae:4.2f} {sd:4.2f} {sum(e >= 0 for e in es) / n:7.3f}  | "
              f"{len(band):>4} {pb:7.3f}     | {len(eq):>4} {pe:7.3f}")
    print("rows written to", out)


if __name__ == "__main__":
    {"download": download, "analyze": analyze}[sys.argv[1]]()
