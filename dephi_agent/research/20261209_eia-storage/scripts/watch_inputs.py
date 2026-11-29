"""One-shot change check for the EIA storage market inputs (run it in a loop from the main session).

  python -I scripts/watch_inputs.py      -> prints CHANGE <name> <old> -> <new> / NOCHANGE / ERROR; exit 2 on error

Checks Last-Modified (HEAD) of: CPC 7-day forecast (latest), CPC observed 2026 daily HDD, EIA WNGSR CSV,
EIA-930 Jul-Dec balance file. State: sources/watch_state.json. Failure is loud: ERROR line + exit 2.
"""
import sys, os, json, datetime as dt, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
st_path = os.path.join(root, 'sources', 'watch_state.json')
UA = {'User-Agent': 'Mozilla/5.0 (research script)'}
T = {
    'cpc_fcst_latest': 'https://ftp.cpc.ncep.noaa.gov/htdocs/degree_days/weighted/daily_forecasts_7day/latest/Population.Heating.txt',
    'cpc_obs_2026': 'https://ftp.cpc.ncep.noaa.gov/htdocs/degree_days/weighted/daily_data/2026/Population.Heating.txt',
    'eia_wngsr_csv': 'https://ir.eia.gov/ngs/wngsr.csv',
    'eia930_jul_dec': 'https://www.eia.gov/electricity/gridmonitor/sixMonthFiles/EIA930_BALANCE_2026_Jul_Dec.csv',
}
st = json.load(open(st_path)) if os.path.exists(st_path) else {}
now = dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%MZ')
bad = 0; changed = 0
for k, u in T.items():
    try:
        if k == 'eia_wngsr_csv':   # ir.eia.gov redirects; GET the small CSV and read its Released line
            body = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read().decode('utf-8', 'replace')
            val = next((l.strip('"') for l in body.splitlines() if 'Released' in l), None)
        else:
            r = urllib.request.urlopen(urllib.request.Request(u, headers=UA, method='HEAD'), timeout=60)
            val = r.headers.get('Last-Modified')
        if not val: raise RuntimeError('no Last-Modified / Released line')
        if st.get(k) != val:
            print(f'{now} CHANGE {k}: {st.get(k)} -> {val}'); st[k] = val; changed += 1
    except Exception as e:
        print(f'{now} ERROR {k}: {e}'); bad += 1
json.dump(st, open(st_path, 'w'), indent=1)
if not changed and not bad: print(f'{now} NOCHANGE')
sys.exit(2 if bad else 0)
