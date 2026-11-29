# Aggregate Elexon FUELHH half-hourly generation (MW per half hour) into monthly MWh by fuel for Sep and Oct of each year.
import json, sys, time, urllib.request, datetime as dt, csv, collections
out = sys.argv[1]
years = range(2016, 2027)
tot = collections.defaultdict(float)  # (year, month, fuel) -> MWh
cnt = collections.defaultdict(set)
for y in years:
    d = dt.date(y, 9, 1); end = dt.date(y, 10, 31)
    while d <= end:
        e = min(d + dt.timedelta(days=6), end)
        url = f"https://data.elexon.co.uk/bmrs/api/v1/datasets/FUELHH?settlementDateFrom={d}&settlementDateTo={e}&format=json"
        for attempt in range(4):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-client"}), timeout=120) as r:
                    data = json.load(r)["data"]
                break
            except Exception as ex:
                print("retry", url, ex, file=sys.stderr); time.sleep(5)
        else:
            data = []
        seen = set()
        for row in data:
            sd = row["settlementDate"]; key = (sd, row["settlementPeriod"], row["fuelType"])
            if key in seen: continue
            seen.add(key)
            m = int(sd[5:7]); yy = int(sd[:4])
            tot[(yy, m, row["fuelType"])] += row["generation"] * 0.5
            cnt[(yy, m)].add((sd, row["settlementPeriod"]))
        print(y, d, e, len(data), file=sys.stderr)
        d = e + dt.timedelta(days=1)
        time.sleep(0.3)
with open(out, "w", newline="") as f:
    w = csv.writer(f); w.writerow(["year", "month", "fuel", "mwh", "n_halfhours_in_month"])
    for (yy, m, fu), v in sorted(tot.items()):
        w.writerow([yy, m, fu, round(v, 1), len(cnt[(yy, m)])])
