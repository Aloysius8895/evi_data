"""Sample NWS gridpoint QPF (api.weather.gov) at one point per Oklahoma county.
Usage: python -I scripts/nws_qpf.py <acis_multistn_json> <out_csv> <end_iso_utc>
Point per county = mean lat/lon of ACIS stations in that county.
"""
import json, sys, time, csv, collections, datetime, urllib.request, re
sys.stdout.reconfigure(encoding="utf-8")
src, out, end_iso = sys.argv[1], sys.argv[2], sys.argv[3]
END = datetime.datetime.fromisoformat(end_iso).replace(tzinfo=datetime.timezone.utc)
UA = {"User-Agent": "evidence-mining-agent/0.1 (research)", "Accept": "application/geo+json"}
def get(u):
    for k in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30) as r:
                return json.load(r)
        except Exception as e:
            err = e; time.sleep(2)
    raise err
st = json.load(open(src))["data"]
by = collections.defaultdict(list)
for s in st:
    m = s["meta"]
    if "county" in m and "ll" in m: by[m["county"]].append(m["ll"])
def dur_hours(d):
    m = re.fullmatch(r"P(?:(\d+)D)?(?:T(?:(\d+)H)?)?", d)
    return int(m.group(1) or 0) * 24 + int(m.group(2) or 0)
rows = []
for fips, lls in sorted(by.items()):
    lon = sum(x[0] for x in lls) / len(lls); lat = sum(x[1] for x in lls) / len(lls)
    try:
        p = get(f"https://api.weather.gov/points/{lat:.4f},{lon:.4f}")["properties"]
        g = get(p["forecastGridData"])["properties"]
        tot = 0.0; first = None; last = None
        for v in g["quantitativePrecipitation"]["values"]:
            t0, dur = v["validTime"].split("/")
            t0 = datetime.datetime.fromisoformat(t0); t1 = t0 + datetime.timedelta(hours=dur_hours(dur))
            if t0 >= END: continue
            frac = 1.0 if t1 <= END else (END - t0) / (t1 - t0)
            tot += (v["value"] or 0) * frac
            first = first or t0; last = min(t1, END)
        pops = [v["value"] for v in g["probabilityOfPrecipitation"]["values"] if datetime.datetime.fromisoformat(v["validTime"].split("/")[0]) < END]
        rows.append(dict(county_fips=fips, lat=round(lat, 4), lon=round(lon, 4), wfo=p["gridId"], grid=f'{p["gridX"]},{p["gridY"]}',
                         qpf_mm_to_end=round(tot, 2), qpf_in_to_end=round(tot / 25.4, 3), max_pop_pct=max(pops) if pops else None,
                         qpf_from=first.isoformat() if first else "", qpf_to=last.isoformat() if last else "", grid_update=g["updateTime"],
                         source=p["forecastGridData"]))
    except Exception as e:
        rows.append(dict(county_fips=fips, lat=round(lat, 4), lon=round(lon, 4), wfo="ERR", grid=str(e)[:80]))
    time.sleep(0.3)
keys = ["county_fips", "lat", "lon", "wfo", "grid", "qpf_mm_to_end", "qpf_in_to_end", "max_pop_pct", "qpf_from", "qpf_to", "grid_update", "source"]
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); [w.writerow(r) for r in rows]
ok = [r for r in rows if r["wfo"] != "ERR"]
q = [r["qpf_in_to_end"] for r in ok]
print("counties", len(rows), "ok", len(ok), "mean qpf in", round(sum(q) / len(q), 4), "max", max(q), "n>=0.01", sum(1 for x in q if x >= 0.01), "n>=0.10", sum(1 for x in q if x >= 0.10), "n>=0.25", sum(1 for x in q if x >= 0.25))
for r in sorted(ok, key=lambda r: -r["qpf_in_to_end"])[:12]: print(r["county_fips"], r["wfo"], r["qpf_in_to_end"], r["max_pop_pct"], r["grid_update"])
