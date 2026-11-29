"""Download archived CPC 7-day population-weighted HDD forecasts for past target weeks (for forecast-error estimates).
Saves to sources/cpc_fcst/archive/YYYYMMDD_Population.Heating.txt. Polite: 0.3 s between requests, skips existing files."""
import sys, os, time, datetime as dt, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = os.path.join(root, 'sources', 'cpc_fcst', 'archive'); os.makedirs(out, exist_ok=True)
B = 'https://ftp.cpc.ncep.noaa.gov/htdocs/degree_days/weighted/daily_forecasts_7day'
need = set()
for y in range(2014, 2026):
    # Fridays (EIA week end) between Nov 20 and Dec 18
    d = dt.date(y, 11, 20)
    while d.weekday() != 4: d += dt.timedelta(1)
    while d <= dt.date(y, 12, 18):
        start = d - dt.timedelta(7)  # window Fri..Thu
        for lag in range(0, 6):
            need.add(start + dt.timedelta(lag))
        d += dt.timedelta(7)
ok = miss = 0
for day in sorted(need):
    fn = os.path.join(out, day.strftime('%Y%m%d') + '_Population.Heating.txt')
    if os.path.exists(fn) and os.path.getsize(fn) > 100: ok += 1; continue
    url = f'{B}/{day:%Y}/{day:%m}/{day:%d}/Population.Heating.txt'
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (research script)'})
        data = urllib.request.urlopen(req, timeout=30).read()
        open(fn, 'wb').write(data); ok += 1
    except Exception as e:
        print('MISS', day, e); miss += 1
    time.sleep(0.3)
print('ok', ok, 'miss', miss)
