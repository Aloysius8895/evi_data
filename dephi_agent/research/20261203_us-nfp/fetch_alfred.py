"""Download ALFRED (St. Louis Fed) vintages of a monthly series, one CSV per month, for first-print history.

For each reference month M it asks for the vintage as of day <day> of month M+1 (ALFRED returns the latest
vintage on or before that date). ADP publishes month M in the first week of M+1, so day 15 gives ADP's
first print of M.

Usage: python -I fetch_alfred.py ADPMNUSNERSA 2010-06 2026-10 [--day 15] [--out sources/alfred_ADPMNUSNERSA]
Saved files are named <id>_vintage<YYYY-MM-DD>_retrieved<YYYYMMDD>.csv. Polite: 1.5 s between requests.
"""
import datetime as dt
import os
import sys
import time
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    a = sys.argv[1:]
    sid, start, end = a[0], a[1], a[2]
    day = int(a[a.index("--day") + 1]) if "--day" in a else 15
    out = a[a.index("--out") + 1] if "--out" in a else os.path.join(HERE, "sources", "alfred_" + sid)
    os.makedirs(out, exist_ok=True)
    today = dt.date.today().strftime("%Y%m%d")
    y, m = map(int, start.split("-"))
    ye, me = map(int, end.split("-"))
    while (y, m) <= (ye, me):
        ny, nm = (y + 1, 1) if m == 12 else (y, m + 1)
        vd = dt.date(ny, nm, day)
        if vd > dt.date.today():
            break
        fn = os.path.join(out, f"{sid}_vintage{vd.isoformat()}_retrieved{today}.csv")
        if not any(f.startswith(f"{sid}_vintage{vd.isoformat()}_") for f in os.listdir(out)):
            url = f"https://alfred.stlouisfed.org/graph/alfredgraph.csv?id={sid}&vintage_date={vd.isoformat()}"
            for attempt in range(3):
                try:
                    r = subprocess.run(["curl", "-s", "-f", "--max-time", "60", url], capture_output=True)
                    if r.returncode == 22:
                        print("no vintage (HTTP 4xx)", vd, file=sys.stderr)
                        data = None
                        break
                    if r.returncode != 0 or not r.stdout.startswith(b"observation_date"):
                        raise RuntimeError(f"curl rc={r.returncode} head={r.stdout[:60]!r}")
                    data = r.stdout
                    break
                except Exception as e:  # noqa: BLE001
                    print("retry", vd, e, file=sys.stderr)
                    time.sleep(5)
            else:
                print("FAILED", vd, file=sys.stderr)
                data = None
            if data:
                open(fn, "wb").write(data)
                print(vd, len(data))
            time.sleep(1.5)
        y, m = ny, nm


if __name__ == "__main__":
    main()
