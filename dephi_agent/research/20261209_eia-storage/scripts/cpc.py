"""Helpers: read CPC weighted degree-day files (observed daily_data and 7-day forecasts)."""
import glob, os, datetime as dt

def read_cpc(path, region='CONUS'):
    out = {}
    hdr = None
    for line in open(path, encoding='utf-8', errors='replace'):
        line = line.strip()
        if line.startswith('Region|'):
            hdr = line.split('|')[1:]
        elif hdr and line.split('|')[0] == region:
            vals = line.split('|')[1:]
            for d, v in zip(hdr, vals):
                if d == 'Total' or v in ('', '-', '-9999'):
                    continue
                out[dt.date(int(d[:4]), int(d[4:6]), int(d[6:8]))] = float(v)
            break
    return out

def load_obs(srcdir, kind='Population'):
    """kind: Population or UtilityGas. Uses the newest 2026 read file for the current year."""
    d = {}
    for p in sorted(glob.glob(os.path.join(srcdir, 'cpc_hdd', f'{kind}.Heating.20??.txt'))):
        d.update(read_cpc(p))
    cur = sorted(glob.glob(os.path.join(srcdir, 'cpc_hdd', f'{kind}.Heating.2026_read*.txt')))
    if cur:
        d.update(read_cpc(cur[-1]))
    return d
