"""Download the newest public inputs for the EIA storage model, stamped with UTC read time.

  python -I scripts/refresh_inputs.py

Fetches (all public, robots.txt allows):
  - EIA dnav weekly Lower-48 working gas history -> sources/dnav_nw2_r48_<ts>.htm, re-parsed into data_weekly_l48.csv
  - EIA WNGSR CSV (ir.eia.gov/ngs/wngsr.csv)      -> sources/wngsr_<ts>.csv
  - CPC observed daily HDD 2026 (Population, UtilityGas) -> sources/cpc_hdd/<kind>.Heating.2026_read<ts>.txt
  - CPC 7-day HDD forecast latest (Population, UtilityGas) -> sources/cpc_fcst/latest_<kind>.Heating_read<ts>.txt
Prints Last-Modified headers and the forecast issue line, so a new issue is easy to spot.
Exits 2 with ERROR on any failed download (never silent).
"""
import sys, os, json, datetime as dt, urllib.request, subprocess
sys.stdout.reconfigure(encoding='utf-8')
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here); src = os.path.join(root, 'sources')
ts = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%MZ')
UA = {'User-Agent': 'Mozilla/5.0 (research script)'}
CPC = 'https://ftp.cpc.ncep.noaa.gov/htdocs/degree_days/weighted'
jobs = [
    ('https://www.eia.gov/dnav/ng/hist/nw2_epg0_swo_r48_bcfw.htm', os.path.join(src, f'dnav_nw2_r48_{ts}.htm')),
    ('https://ir.eia.gov/ngs/wngsr.csv', os.path.join(src, f'wngsr_{ts}.csv')),
]
for kind in ('Population', 'UtilityGas'):
    jobs.append((f'{CPC}/daily_data/2026/{kind}.Heating.txt', os.path.join(src, 'cpc_hdd', f'{kind}.Heating.2026_read{ts}.txt')))
    jobs.append((f'{CPC}/daily_forecasts_7day/latest/{kind}.Heating.txt', os.path.join(src, 'cpc_fcst', f'latest_{kind}.Heating_read{ts}.txt')))
bad = 0
for url, fn in jobs:
    try:
        r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60)
        data = r.read()
        if len(data) < 200:
            raise RuntimeError(f'short body {len(data)} bytes')
        os.makedirs(os.path.dirname(fn), exist_ok=True)
        open(fn, 'wb').write(data)
        first = data.decode('utf-8', 'replace').lstrip('﻿').splitlines()[0][:110]
        with open(os.path.join(src, 'read_log.jsonl'), 'a', encoding='utf-8') as lg:
            lg.write(json.dumps({'url': url, 'file': os.path.relpath(fn, root), 'read_utc': ts, 'last_modified': r.headers.get('Last-Modified'), 'first_line': first}) + chr(10))
        print(f'OK {url}\n   Last-Modified: {r.headers.get("Last-Modified")}  -> {os.path.basename(fn)}\n   {first}')
    except Exception as e:
        print(f'ERROR {url}: {e}'); bad += 1
dn = os.path.join(src, f'dnav_nw2_r48_{ts}.htm')
if os.path.exists(dn):
    subprocess.run([sys.executable, '-I', os.path.join(here, 'parse_dnav.py'), dn, os.path.join(root, 'data_weekly_l48.csv')], check=False)
sys.exit(2 if bad else 0)
