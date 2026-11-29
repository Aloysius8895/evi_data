"""Fetch PSA OpenSTAT PXWeb tables (public API) and save raw JSON under sources/.
Usage: python -I fetch_openstat.py
"""
import json, sys, time, urllib.request, datetime, os
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'sources')
BASE = 'https://openstat.psa.gov.ph/PXWeb/api/v1/en/DB/'
UA = 'Mozilla/5.0 (compatible; research)'

def post(path, query):
    body = json.dumps({'query': query, 'response': {'format': 'json'}}).encode()
    req = urllib.request.Request(BASE + path, data=body, headers={'User-Agent': UA, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=120) as r:
        raw = r.read()
    return raw

def get(path):
    req = urllib.request.Request(BASE + path, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()

def save(name, raw):
    ts = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%MZ')
    fn = os.path.join(SRC, f'{name}_read{ts}.json')
    with open(fn, 'wb') as f:
        f.write(raw)
    print('saved', fn, len(raw))
    return fn

if __name__ == '__main__':
    jobs = [
        ('openstat_0012M4ACP22_cpi_ph', '2M/PI/CPI/2018NEW/0012M4ACP22.px',
         [{'code': 'Geolocation', 'selection': {'filter': 'item', 'values': ['0']}}]),
        ('openstat_0012M4ACP25_weights_ph', '2M/PI/CPI/2018NEW/0012M4ACP25.px',
         [{'code': 'Geolocation', 'selection': {'filter': 'item', 'values': ['0', '1', '2']}}]),
        ('openstat_0012M4ACP23_yoy_ph', '2M/PI/CPI/2018NEW/0012M4ACP23.px',
         [{'code': 'Geolocation', 'selection': {'filter': 'item', 'values': ['0']}}]),
    ]
    for name, path, q in jobs:
        raw = post(path, q)
        save(name, raw)
        time.sleep(3)
