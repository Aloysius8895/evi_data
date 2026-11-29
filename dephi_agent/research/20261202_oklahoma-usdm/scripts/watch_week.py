"""Re-read the precipitation records for the USDM week behind the map valid 2026-12-01
(12:00 UTC Nov 24 to 12:00 UTC Dec 1) and print the numbers the note uses.

Usage: python -I scripts/watch_week.py [out_dir]
Reads only data.rcc-acis.org (ACIS web services). Writes the raw JSON to out_dir when given.

Alarm lines start with "ALERT". The dry-week premise of the note holds while:
  - PRISM state-mean week-to-date (days 2026-11-25..2026-12-01) <= 0.05 in, and
  - no ACIS station has >= 0.25 in on any day.
"""
import json, sys, datetime, urllib.request, urllib.parse

sys.stdout.reconfigure(encoding="utf-8")
out_dir = sys.argv[1] if len(sys.argv) > 1 else None
UA = {"User-Agent": "evidence-mining-agent/0.1"}
DAYS = ["2026-11-%02d" % d for d in range(25, 31)] + ["2026-12-01"]


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return json.load(r)


now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
print("read", now)
stn_url = "https://data.rcc-acis.org/MultiStnData?state=OK&sdate=2026-11-25&edate=2026-12-01&elems=pcpn&meta=name,county"
stn = get(stn_url)
print("stations", len(stn["data"]), "|", stn_url)
tot_rep = tot_meas = 0
for i, dt in enumerate(DAYS):
    rep = meas = 0
    mx = 0.0
    mxname = ""
    for s in stn["data"]:
        v = s["data"][i][0] if isinstance(s["data"][i], list) else s["data"][i]
        if v in ("M", "S") or v.endswith("A"):
            continue
        rep += 1
        if v == "T":
            continue
        f = float(v)
        if f >= 0.01:
            meas += 1
        if f > mx:
            mx, mxname = f, s["meta"].get("name", "")
    tot_rep += rep
    tot_meas += meas
    print(f"{dt}: reporting={rep} measurable(>=0.01in)={meas} max={mx:.2f} {mxname}")
    if mx >= 0.25:
        print(f"ALERT station >= 0.25 in on {dt}: {mx:.2f} at {mxname}")
print(f"station-days reporting={tot_rep} measurable={tot_meas}")

for grid, name in (("21", "PRISM (day ends 12:00 UTC)"), ("1", "NRCC interpolated")):
    params = {"state": "OK", "sdate": "2026-11-18", "edate": "2026-12-01", "grid": grid,
              "elems": [{"name": "pcpn", "interval": "dly", "duration": "dly", "area_reduce": "state_mean"},
                        {"name": "pcpn", "interval": "dly", "duration": "dly", "area_reduce": "state_max"}]}
    url = "https://data.rcc-acis.org/GridData?params=" + urllib.parse.quote(json.dumps(params, separators=(",", ":")))
    g = get(url)
    if out_dir:
        json.dump(g, open(f"{out_dir}/acis_grid{grid}_ok_state_20261118_20261201_{now[:10]}T{now[11:13]}{now[14:16]}Z.json", "w"))
    week = 0.0
    have = 0
    print(f"grid {grid} {name} | {url}")
    for row in g["data"]:
        m = row[1].get("OK")
        x = row[2].get("OK")
        tag = "week" if row[0] in DAYS else "prev"
        print(f"  {row[0]} [{tag}] mean={'-' if m is None else format(m, '.4f')} max_cell={'-' if x is None else format(x, '.3f')}")
        if row[0] in DAYS and m is not None:
            week += m
            have += 1
    print(f"  week-to-date state mean = {week:.4f} in over {have} of 7 days")
    if week > 0.05:
        print(f"ALERT grid {grid} week-to-date state mean {week:.4f} in > 0.05 in")
if out_dir:
    json.dump(stn, open(f"{out_dir}/acis_ok_multistn_pcpn_20261125_20261201_{now[:10]}T{now[11:13]}{now[14:16]}Z.json", "w"))
