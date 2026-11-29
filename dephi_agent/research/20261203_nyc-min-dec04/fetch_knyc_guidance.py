"""Pull KNYC (Central Park) guidance relevant to the Dec 4, 2026 CLI minimum.

Sources (public, no login):
  - IEM MOS archive API  https://mesonet.agron.iastate.edu/api/1/mos.json?station=KNYC&model=<M>[&runtime=YYYY-MM-DDTHH:00Z]
    models: NBE (NBM extended), NBS (NBM short), MEX (GFS MOS extended), GFS (MAV), LAV
  - NWS API gridpoint OKX/34,45 (hourly temperature grid)

Usage:
  python -I fetch_knyc_guidance.py                 # latest of every model + NWS grid
  python -I fetch_knyc_guidance.py NBE 2026-11-27T18:00Z 2026-11-28T00:00Z   # specific runs

Raw JSON is saved to sources/ with the UTC read time in the file name.
The CLI calendar day for Dec 4 is local standard time: 2026-12-04 05:00Z .. 2026-12-05 05:00Z.
"""
import json
import pathlib
import sys
import urllib.request
from datetime import datetime, timezone

sys.stdout.reconfigure(encoding="utf-8")
HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / "sources"
SRC.mkdir(exist_ok=True)
UA = {"User-Agent": "research-client (weather study)", "Accept": "application/json"}
DAY0, DAY1 = "2026-12-04T05:00", "2026-12-05T05:00"  # UTC window of the CLI day
THRESH = 46


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def stamp():
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%MZ")


def mos(model, runtime=None):
    url = f"https://mesonet.agron.iastate.edu/api/1/mos.json?station=KNYC&model={model}"
    if runtime:
        url += f"&runtime={runtime}"
    raw = get(url)
    rows = json.loads(raw).get("data", [])
    if not rows:
        print(f"{model} {runtime or 'latest'}: no rows")
        return
    rt = rows[0]["runtime_utc"][:16].replace(":", "").replace("-", "")
    fn = SRC / f"iem_mos_{model}_run{rt}Z_read{stamp()}.json"
    fn.write_bytes(raw)
    print(f"== {model} run {rows[0]['runtime_utc'][:16]}Z  saved {fn.name}")
    hourly = []
    for r in rows:
        ft = r["ftime_utc"][:16]
        mn = r.get("txn") if r.get("txn") is not None else r.get("n_x")
        if "2026-12-03T12" <= ft <= "2026-12-05T12":
            print(f"   {ft}Z tmp={r.get('tmp')} dpt={r.get('dpt')} n_x/txn={mn} xnd={r.get('xnd')} "
                  f"wdr={r.get('wdr')} p12={r.get('p12')}")
        if DAY0 <= ft <= DAY1 and r.get("tmp") is not None:
            hourly.append(r["tmp"])
        if ft.startswith("2026-12-04T12") and mn is not None:
            print(f"   >> night min ending 12Z Dec 4 (7pm-8am EST): {mn}F  sd={r.get('xnd')}  "
                  f"({'>=' if mn >= THRESH else '<'} {THRESH})")
    if hourly:
        print(f"   >> min of point temps inside CLI day window: {min(hourly)}F (n={len(hourly)})")


def nws_grid():
    raw = get("https://api.weather.gov/gridpoints/OKX/34,45")
    fn = SRC / f"gridpoint_OKX_34_45_{stamp()}.json"
    fn.write_bytes(raw)
    p = json.loads(raw)["properties"]
    vals = []
    for v in p["temperature"]["values"]:
        t, dur = v["validTime"].split("/")
        hrs = int(dur[2:-1]) if dur.startswith("PT") else 24
        t0 = datetime.fromisoformat(t)
        for h in range(hrs):
            ts = (t0.timestamp() + 3600 * h)
            iso = datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%dT%H:%M")
            if DAY0 <= iso < DAY1:
                vals.append((iso, round(v["value"] * 9 / 5 + 32)))
    print(f"== NWS OKX grid updateTime {p['updateTime']} saved {fn.name}")
    if vals:
        lo = min(vals, key=lambda x: x[1])
        print(f"   hours covered in CLI day: {len(vals)} (to {vals[-1][0]}Z); min {lo[1]}F at {lo[0]}Z")


def nomads_latest(prod="nbe", back=6):
    """Fetch the newest NOMADS NBM text cycle (KNYC block only) via fetch_nbm_text.py; print Dec 4/5 night mins
    and the backtest lookup from decision_table_nbe.csv."""
    import subprocess
    from datetime import timedelta
    now = datetime.now(timezone.utc)
    for h in range(back):
        t = now - timedelta(hours=h)
        r = subprocess.run([sys.executable, "-I", str(HERE / "fetch_nbm_text.py"), f"{t:%Y%m%d}", f"{t:%H}", prod],
                           capture_output=True, text=True, encoding="utf-8")
        if r.returncode == 0 and "GUIDANCE" in r.stdout:
            lines = r.stdout.splitlines()
            fn, block = lines[0], lines[1:]
            run = datetime(t.year, t.month, t.day, t.hour, tzinfo=timezone.utc)
            rows = {}
            for ln in block:
                sp = ln.replace("|", " ").split()
                if sp and sp[0] in ("FHR", "TXN", "TXNMN", "TXNP1", "TXNP2", "TXNP5", "TMP"):
                    rows[sp[0]] = sp[1:]
            fhr = [int(x) for x in rows["FHR"]]
            want = {}
            for name, vals in rows.items():
                if name == "FHR":
                    continue
                for hh, v in zip(fhr, vals):
                    vt = run + timedelta(hours=hh)
                    if vt.strftime("%Y-%m-%dT%H") in ("2026-12-04T12", "2026-12-05T00", "2026-12-05T12"):
                        want.setdefault(vt.strftime("%m-%dT%HZ"), {})[name] = int(v)
            print(f"== NOMADS {prod.upper()} {run:%Y-%m-%d %H}Z -> {fn}")
            for k, v in want.items():
                print("  ", k, v)
            n4 = want.get("12-04T12Z", {})
            t46 = n4.get("TXN")
            if t46 is not None:
                lead = (datetime(2026, 12, 4, 12, tzinfo=timezone.utc) - run).total_seconds() / 86400
                nxt = want.get("12-05T12Z", {}).get("TXN")
                cond = "next_night_ge_plus3" if nxt is not None and nxt - t46 >= 3 else "all"
                import csv
                for row in csv.DictReader((HERE / "decision_table_nbe.csv").open(encoding="utf-8")):
                    a, b = (int(x) for x in row["lead_days"].split("-"))
                    if a - 0.5 <= lead <= b + 0.5 and row["condition"] == cond:
                        key = f"P_yes_if_TXN_{min(50, max(43, t46))}"
                        print(f"   lookup lead {lead:.1f}d cond={cond} {row['sample']} n={row['n']}: P(min>=46) = {row[key]}")
            return
    print("no NOMADS cycle found for", prod)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args:
        for rt in args[1:] or [None]:
            mos(args[0], rt)
    else:
        for m in ["NBE", "NBS", "MEX", "GFS", "LAV"]:
            try:
                mos(m)
            except Exception as e:  # keep going on one failure
                print(m, "error", e)
        # nws_grid() disabled 2026-11-28: api.weather.gov/robots.txt is "User-agent: * / Disallow: /"
        for prod in ("nbe", "nbp"):
            try:
                nomads_latest(prod)
            except Exception as e:
                print("NOMADS", prod, "error", e)
