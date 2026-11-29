"""Build the single CSV attachment for the Oklahoma USDM note from files in sources/.
Usage: python -I scripts/build_attachment.py <sources_dir> <out_csv>
"""
import csv, json, sys

sys.stdout.reconfigure(encoding="utf-8")
src, out = sys.argv[1], sys.argv[2]


def num(s):
    return float(str(s).replace(",", ""))


USDM = "https://usdmdataservices.unl.edu/api/StateStatistics/GetDroughtSeverityStatisticsByAreaPercent?aoi=40&startdate=1/1/2000&enddate=12/5/2026&statisticsType=1"
USDM_A = "https://usdmdataservices.unl.edu/api/StateStatistics/GetDroughtSeverityStatisticsByArea?aoi=40&startdate=10/1/2026&enddate=12/5/2026&statisticsType=1"
PRISM = ('https://data.rcc-acis.org/GridData?params={"state":"OK","sdate":"1999-12-01","edate":"2026-11-27","grid":"21",'
         '"elems":[{"name":"pcpn","interval":"dly","duration":"dly","area_reduce":"state_mean"}]} '
         "(ACIS grid 21 = PRISM daily; a PRISM day ends 12:00 UTC on its date; read 2026-11-28 00:32 UTC)")
STN = "https://data.rcc-acis.org/MultiStnData?state=OK&sdate=2026-11-25&edate=2026-11-28&elems=pcpn&meta=name,county (read 2026-11-28 00:37 UTC)"
NWS = "https://api.weather.gov/gridpoints/{wfo}/{x},{y} quantitativePrecipitation summed to 2026-12-01T12:00Z, one point per county (read 2026-11-28 00:34 UTC)"
NRCC = "https://data.rcc-acis.org/GridData grid 1, area_reduce state_mean (read 2026-11-28 00:32 UTC)"
R = []


def add(section, period, item, value, unit, source, **kw):
    R.append(dict(section=section, period=period, item=item, value=value, unit=unit, source=source, **kw))


# 1 threshold
a = {r["MapDate"]: r for r in csv.DictReader(open(f"{src}/usdm_ok_state_area_sqmi_cumulative.csv", encoding="utf-8-sig"))}["20261124"]
p = sorted(csv.DictReader(open(f"{src}/usdm_ok_state_pctarea_cumulative.csv", encoding="utf-8-sig")), key=lambda r: r["MapDate"])
assert p[-1]["MapDate"] == "20261124" and p[-2]["MapDate"] == "20261117"
total = num(a["None"]) + num(a["D0"])
d2 = num(a["D2"])
add("1_threshold", "map 2026-11-24", "Oklahoma D2+ percent of area (D2 cumulative column)", p[-1]["D2"], "%", USDM)
add("1_threshold", "map 2026-11-17", "Oklahoma D2+ percent of area (D2 cumulative column)", p[-2]["D2"], "%", USDM)
add("1_threshold", "map 2026-11-24", "Oklahoma D2+ area", f"{d2:.2f}", "sq mi", USDM_A)
add("1_threshold", "map 2026-11-24", "Oklahoma total area = None + D0 cumulative", f"{total:.2f}", "sq mi", USDM_A)
add("1_threshold", "computed", "61.5% of total area = 0.615 x total", f"{0.615 * total:.2f}", "sq mi", "computed")
add("1_threshold", "computed", "D2+ area above the 61.5% line = D2+ area - 0.615 x total", f"{d2 - 0.615 * total:.2f}", "sq mi", "computed")
add("1_threshold", "computed", "margin in points = 61.63 - 61.50", f"{float(p[-1]['D2']) - 61.5:.2f}", "pct points", "computed")

# 2 current week observations
st = json.load(open(f"{src}/acis_ok_multistn_pcpn_20261125_20261128_get.json"))["data"]
for i, dt in enumerate(["2026-11-25", "2026-11-26", "2026-11-27"]):
    rep = meas = 0
    for s in st:
        v = s["data"][i][0] if isinstance(s["data"][i], list) else s["data"][i]
        if v in ("M", "S") or v.endswith("A"):
            continue
        rep += 1
        if v != "T" and float(v) >= 0.01:
            meas += 1
    add("2_current_week_observed", dt, "ACIS Oklahoma stations reporting daily precipitation", rep, "stations", STN)
    add("2_current_week_observed", dt, "of which with measurable precipitation (>= 0.01 in)", meas, "stations", STN)
pr = json.load(open(f"{src}/acis_prism_ok_state_daily_pcpn_19991201_20261127.json"))["data"]
for r in pr[-10:]:
    has = "OK" in r[1]
    add("2_current_week_observed", r[0], "PRISM Oklahoma state-mean precipitation, day ending 12:00 UTC",
        f'{r[1]["OK"]:.4f}' if has else "", "in" if has else "not yet published", PRISM)
nr = json.load(open(f"{src}/acis_nrcc_ok_state_daily_pcpn_20261101_20261128.json"))["data"]
for r in nr[-5:]:
    if "OK" in r[1]:
        add("2_current_week_observed", r[0], "NRCC interpolated grid (ACIS grid 1) Oklahoma state-mean daily precipitation", f'{r[1]["OK"]:.4f}', "in", NRCC)

# 3 forecast
q = list(csv.DictReader(open(f"{src}/nws_gridpoint_qpf_by_county_to_20261201T12Z.csv", encoding="utf-8")))
qv = [float(x["qpf_in_to_end"]) for x in q]
pops = sorted(float(x["max_pop_pct"]) for x in q)
F = "to 2026-12-01T12:00Z"
add("3_forecast_to_cutoff", F, "county sample points (one per county that has an ACIS station)", len(q), "points", NWS)
add("3_forecast_to_cutoff", F, "points with forecast precipitation >= 0.01 in", sum(1 for v in qv if v >= 0.01), "points", NWS)
add("3_forecast_to_cutoff", F, "maximum forecast precipitation at any sample point", f"{max(qv):.2f}", "in", NWS)
add("3_forecast_to_cutoff", F, "highest probability of precipitation at any sample point", f"{pops[-1]:.0f}", "%", NWS)
add("3_forecast_to_cutoff", F, "median of the points' highest probability of precipitation", f"{pops[len(pops) // 2]:.0f}", "%", NWS)

for x in q:
    add("3_forecast_to_cutoff", F, f"forecast precipitation, county FIPS {x['county_fips']} ({x['lat']},{x['lon']}); highest PoP {float(x['max_pop_pct']):.0f}%",
        x["qpf_in_to_end"], "in", f"{x['source']} (grid updated {x['grid_update']})")

# 4 backtest
W = list(csv.DictReader(open(f"{src}/ok_d2plus_weekly_change_vs_prism_precip.csv", encoding="utf-8")))
for x in W:
    for k in ("prev_d2plus", "d2plus", "change", "prism_week_mean_in", "prism_max_cell_day_in"):
        x[k] = float(x[k])
BT = "computed from the section 6 rows"


def bucket(label, sel):
    n = len(sel)
    f = sum(1 for x in sel if x["change"] < -0.13)
    s = sum(1 for x in sel if -0.13 <= x["change"] < 0)
    z = sum(1 for x in sel if x["change"] == 0)
    u = sum(1 for x in sel if x["change"] > 0)
    add("4_backtest_summary", label, "weeks", n, "weeks", BT)
    add("4_backtest_summary", label, "D2+ fell by more than 0.13 points", f, "weeks", BT)
    add("4_backtest_summary", label, "share that fell by more than 0.13 points", f"{100 * f / n:.1f}", "%", BT)
    add("4_backtest_summary", label, "D2+ fell by 0.13 points or less", s, "weeks", BT)
    add("4_backtest_summary", label, "D2+ unchanged", z, "weeks", BT)
    add("4_backtest_summary", label, "D2+ rose", u, "weeks", BT)
    print(f"{label}: n={n} fell>0.13={f} ({100 * f / n:.1f}%) fell<=0.13={s} zero={z} rose={u}")


add("4_backtest_summary", "all", "week pairs, maps 2000-01-11 to 2026-11-24", len(W), "weeks", BT)
base = [x for x in W if x["prev_d2plus"] >= 20]
bucket("prior D2+ >= 20%, any precipitation", base)
bucket("prior D2+ >= 20%, PRISM week mean <= 0.05 in", [x for x in base if x["prism_week_mean_in"] <= 0.05])
bucket("prior D2+ >= 20%, PRISM week mean <= 0.10 in", [x for x in base if x["prism_week_mean_in"] <= 0.10])
bucket("prior D2+ >= 20%, PRISM week mean 0.10-0.25 in", [x for x in base if 0.10 < x["prism_week_mean_in"] <= 0.25])
bucket("prior D2+ >= 20%, PRISM week mean 0.25-0.50 in", [x for x in base if 0.25 < x["prism_week_mean_in"] <= 0.5])
bucket("prior D2+ >= 20%, PRISM week mean 0.50-1.00 in", [x for x in base if 0.5 < x["prism_week_mean_in"] <= 1.0])
bucket("prior D2+ >= 20%, PRISM week mean > 1.00 in", [x for x in base if x["prism_week_mean_in"] > 1.0])
bucket("prior D2+ >= 40%, PRISM week mean <= 0.05 in", [x for x in W if x["prev_d2plus"] >= 40 and x["prism_week_mean_in"] <= 0.05])
bucket("prior D2+ >= 20%, PRISM week mean <= 0.05 in, prior week mean <= 0.50 in",
       [x for i, x in enumerate(W) if i and x["prev_d2plus"] >= 20 and x["prism_week_mean_in"] <= 0.05 and W[i - 1]["prism_week_mean_in"] <= 0.5])

# 5 exceptions
SRC6 = ("USDM StateStatistics API (aoi=40, statisticsType=1) D2 column; ACIS GridData grid 21 (PRISM) state_mean and state_max, "
        "7 daily values ending on the map date")
for i, x in enumerate(W):
    if x["prev_d2plus"] >= 20 and x["prism_week_mean_in"] <= 0.05 and x["change"] < -0.13:
        add("5_dry_week_falls", x["map_date"], "D2+ change in a dry week (PRISM week mean <= 0.05 in)", x["change"], "pct points", SRC6,
            prev_d2plus=x["prev_d2plus"], d2plus=x["d2plus"], prism_week_mean_in=x["prism_week_mean_in"],
            prism_max_cell_day_in=x["prism_max_cell_day_in"], prior_week_prism_mean_in=W[i - 1]["prism_week_mean_in"])

# 6 all rows, newest first
for i in range(len(W) - 1, -1, -1):
    x = W[i]
    add("6_weekly_rows", x["map_date"], "D2+ change from previous map", x["change"], "pct points", SRC6 if i >= len(W) - 2 else "as above",
        prev_d2plus=x["prev_d2plus"], d2plus=x["d2plus"], prism_week_mean_in=x["prism_week_mean_in"],
        prism_max_cell_day_in=x["prism_max_cell_day_in"], prior_week_prism_mean_in=W[i - 1]["prism_week_mean_in"] if i else "")

keys = ["section", "period", "item", "value", "unit", "prev_d2plus", "d2plus", "prism_week_mean_in", "prism_max_cell_day_in",
        "prior_week_prism_mean_in", "source"]
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=keys)
    w.writeheader()
    for r in R:
        w.writerow(r)
print("rows", len(R))
for r in R[:34]:
    print(r["section"], "|", r["period"], "|", r["item"], "|", r["value"], r["unit"])
