"""Backtest NBM probabilistic text (NBP) KNYC night-minimum percentiles vs Central Park CLI daily minimum.

Archive: NOAA Open Data Dissemination, https://noaa-nbm-grib2-pds.s3.amazonaws.com/blend.<YYYYMMDD>/13/text/blend_nbptx.t13z
Only the KNYC block is read, with HTTP Range requests (binary search over the alphabetical station headers),
so each run costs about 0.1 MB instead of 30 MB.

download: writes sources/nbp_knyc_archive.csv  (run, valid_utc, fhr, element, value, source_url)
analyze : joins with ACIS daily mint and writes backtest_nbp_rows.csv + prints calibration table.
Usage: python -I backtest_nbp.py download | analyze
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
from datetime import date, datetime, timedelta

sys.stdout.reconfigure(encoding="utf-8")
HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / "sources"
ARCH = SRC / "nbp_knyc_archive.csv"
UA = {"User-Agent": "research-client (weather study)"}
BASE = "https://noaa-nbm-grib2-pds.s3.amazonaws.com/"
ELEMS = ("TXNMN", "TXNSD", "TXNP1", "TXNP2", "TXNP5", "TXNP7", "TXNP9")
PARSE_ELEMS = ELEMS + ("TXN", "XND")
PROD = "nbp"


def rng(url, a, b):
    req = urllib.request.Request(url, headers={**UA, "Range": f"bytes={a}-{b}"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read().decode("ascii", "replace"), int(r.headers["Content-Range"].split("/")[1])
        except urllib.error.HTTPError:
            raise
        except Exception:
            time.sleep(4 * (attempt + 1))
    raise RuntimeError("range failed " + url)


def first_station(text):
    for line in text.splitlines()[1:]:  # skip a possibly cut first line
        if "GUIDANCE" in line and "NBM" in line:
            return line.split()[0]
    return None


RATIO = {}  # file size -> KNYC offset ratio seen before (station order is stable within a version)


def extract(txt):
    out, inside = [], False
    for ln in txt.splitlines():
        if ln.strip().startswith("KNYC ") and "GUIDANCE" in ln:
            inside = True
        elif inside and "GUIDANCE" in ln:
            break
        if inside:
            out.append(ln)
    return out


def knyc_block(url):
    head, size = rng(url, 0, 4000)
    for r in list(RATIO.values())[-3:]:
        g = int(r * size)
        txt, _ = rng(url, max(0, g - 60000), min(size - 1, g + 60000))
        out = extract(txt)
        if len(out) > 8:
            return out
    lo, hi = 0, size
    while hi - lo > 40000:
        mid = (lo + hi) // 2
        txt, _ = rng(url, mid, mid + 8000)
        st = first_station(txt)
        if st is None or st > "KNYC":
            hi = mid
        elif st == "KNYC":
            lo = max(0, mid - 6000)
            break
        else:
            lo = mid
    txt, _ = rng(url, lo, min(size - 1, lo + 60000))
    i = txt.find("KNYC    NBM")
    if i >= 0:
        RATIO[size] = (lo + i) / size
    return extract(txt)


def parse(block):
    hdr = block[0].split()
    run = datetime.strptime(hdr[-3] + " " + hdr[-2], "%m/%d/%Y %H%M")
    rows = {}
    for ln in block:
        s = ln.replace("|", " ").split()
        if s and s[0] in ("FHR",) + PARSE_ELEMS:
            rows[s[0]] = s[1:]
    fhr = [int(x) for x in rows["FHR"]]
    recs = []
    for el in PARSE_ELEMS:
        vals = rows.get(el, [])
        if el == "TXN" and len(vals) == len(fhr) + 2:
            vals = vals[:len(fhr)]  # NBE TXN row ends with two CLIMO values
        if len(vals) != len(fhr):
            continue
        for h, v in zip(fhr, vals):
            recs.append((run, run + timedelta(hours=h), h, el, int(v)))
    return recs


def season_days():
    for y in range(2020, 2026):
        d = date(y, 11, 5)
        while d <= date(y + 1, 1, 25):
            yield d
            d += timedelta(days=1)


def download(days=None):
    days = list(days or season_days())
    done = set()
    if ARCH.exists():
        with ARCH.open(encoding="utf-8") as f:
            done = {r["run"][:10] for r in csv.DictReader(f)}
    new = not ARCH.exists()
    with ARCH.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["run", "valid_utc", "fhr", "element", "value", "source_url"])
        from concurrent.futures import ThreadPoolExecutor
        todo = [d for d in days if d.isoformat() not in done]

        def job(d):
            url = f"{BASE}blend.{d:%Y%m%d}/13/text/blend_{PROD}tx.t13z"
            try:
                return d, url, parse(knyc_block(url))
            except Exception as e:
                return d, url, e

        with ThreadPoolExecutor(max_workers=6) as ex:
            for d, url, recs in ex.map(job, todo):
                if isinstance(recs, Exception):
                    print(d, "fail", recs, flush=True)
                    continue
                for run, valid, h, el, v in recs:
                    w.writerow([f"{run:%Y-%m-%dT%H:%M}", f"{valid:%Y-%m-%dT%H:%M}", h, el, v, url])
                f.flush()
                print(d, len(recs), flush=True)


def analyze(arch=None, outname="backtest_nbp_rows.csv"):
    arch = pathlib.Path(arch) if arch else ARCH
    acis = json.load(open(sorted(glob.glob(str(SRC / "acis_knyc_daily_*.json")))[-1], encoding="utf-8"))["data"]
    obs = {}
    for dt, mn, mx in acis:
        try:
            obs[dt] = int(mn)
        except ValueError:
            pass
    fc = defaultdict(dict)
    with arch.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["valid_utc"][11:13] != "12":
                continue  # night-min columns valid 12Z
            run = datetime.fromisoformat(r["run"])
            valid = datetime.fromisoformat(r["valid_utc"])
            fc[(run, valid.date())][r["element"]] = int(r["value"])
    out = HERE / outname
    by_lead = defaultdict(list)
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["run_utc", "target_date", "lead_days", *ELEMS, "obs_cli_min", "source_fcst", "source_obs"])
        for (run, td), v in sorted(fc.items()):
            o = obs.get(td.isoformat())
            if o is None or any(e not in v for e in ELEMS):
                continue
            L = (td - run.date()).days
            by_lead[L].append((v, o))
            w.writerow([f"{run:%Y-%m-%dT%H:%MZ}", td, L, *[v[e] for e in ELEMS], o,
                        f"{BASE}blend.{run:%Y%m%d}/13/text/blend_nbptx.t13z", "ACIS StnData sid=KNYC mint"])
    print("lead  n  bias(obs-mean)  obs<P10  obs<P25  obs<P50  obs>P75  obs>P90")
    for L in sorted(by_lead):
        xs = by_lead[L]
        n = len(xs)
        bias = sum(o - v["TXNMN"] for v, o in xs) / n
        fr = lambda c: sum(c(v, o) for v, o in xs) / n
        print(f"{L:>3} {n:>4} {bias:8.2f}      {fr(lambda v,o:o<v['TXNP1']):.3f}   {fr(lambda v,o:o<v['TXNP2']):.3f}"
              f"   {fr(lambda v,o:o<v['TXNP5']):.3f}   {fr(lambda v,o:o>v['TXNP7']):.3f}   {fr(lambda v,o:o>v['TXNP9']):.3f}")
    print("rows ->", out)
    return by_lead


if __name__ == "__main__":
    # extra: python -I backtest_nbp.py download <nbp|nbe> <YYYY-MM-DD> <YYYY-MM-DD>  -> sources/<prod>_knyc_archive_<start>_<end>.csv
    if sys.argv[1] == "download" and len(sys.argv) > 4:
        PROD = sys.argv[2]
        a, b = date.fromisoformat(sys.argv[3]), date.fromisoformat(sys.argv[4])
        ARCH = SRC / f"{PROD}_knyc_archive_{a:%Y%m%d}_{b:%Y%m%d}.csv"
        download([a + timedelta(days=i) for i in range((b - a).days + 1)])
    elif sys.argv[1] == "analyze" and len(sys.argv) > 3:
        analyze(sys.argv[2], sys.argv[3])  # analyze <archive.csv> <out_rows.csv>
    else:
        {"download": download, "analyze": analyze}[sys.argv[1]]()
