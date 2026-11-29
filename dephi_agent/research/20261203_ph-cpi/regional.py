"""NCR vs AONCR: implied NCR share in national sub-indices; relation of AONCR to NCR m/m for electricity and fuels."""
import sys, os, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')
from load_cpi import cpi, load_meta, MONTHS
import numpy as np
idx, names = cpi()
meta = load_meta('0012M4ACP22')
d = json.load(open(sorted(glob.glob('sources/openstat_0012M4ACP22_cpi_ncr_aoncr_sel_read*.json'))[-1], encoding='utf-8-sig'))
cols = [c['code'] for c in d['columns']]
reg = {}
for row in d['data']:
    g, c, y, p = row['key']
    try: v = float(row['values'][0])
    except Exception: v = None
    reg[(g, meta['Commodity Description'][c].strip(), int(meta['Year'][y]), meta['Period'][p])] = v
items = sorted(set(k[1] for k in reg))
seq = [(y, m) for y in range(2018, 2027) for m in MONTHS]
for it in items:
    X = []; Y = []
    for (y, m) in seq:
        n, a, b = idx.get((it, y, m)), reg.get(('1', it, y, m)), reg.get(('2', it, y, m))
        if None in (n, a, b): continue
        X.append([a - b]); Y.append(n - b)
    X = np.array(X); Y = np.array(Y)
    s = float(np.linalg.lstsq(X, Y, rcond=None)[0][0])
    resid = Y - X[:, 0] * s
    print(f'{it[:60]:60s} implied NCR share s={s:.3f} (resid sd {resid.std():.3f})', '| Oct26 NCR', reg[('1', it, 2026, 'Oct')], 'AONCR', reg[('2', it, 2026, 'Oct')], 'PH', round(idx[(it, 2026, 'Oct')], 2))
# electricity m/m: NCR vs AONCR vs PH, last 14 months
def mm(get, it, y, m):
    i = seq.index((y, m)); py, pm = seq[i-1]
    a, b = get(it, y, m), get(it, py, pm)
    return (a / b - 1) * 100 if a and b else None
for it in ['04.5.1.0 - Electricity (ND)', '07.2.2.2 - Gasoline (ND)', '07.2.2.1 - Diesel (ND)', '04.5.2.2 - Liquefied hydrocarbons (ND)', '01.1.1.12 - Rice']:
    print(it)
    xs = []; ys = []
    for (y, m) in seq[13:]:
        a = mm(lambda i, yy, mm_: reg.get(('1', i, yy, mm_)), it, y, m)
        b = mm(lambda i, yy, mm_: reg.get(('2', i, yy, mm_)), it, y, m)
        n = mm(lambda i, yy, mm_: idx.get((i, yy, mm_)), it, y, m)
        if None in (a, b, n): continue
        xs.append(a); ys.append(b)
        if (y, m) >= (2025, 'A') and y >= 2025 and (y == 2026 or m in ('Oct', 'Nov', 'Dec')):
            print(f'   {y}{m}: NCR {a:+.2f}%  AONCR {b:+.2f}%  PH {n:+.2f}%')
    xs = np.array(xs); ys = np.array(ys)
    A = np.vstack([np.ones_like(xs), xs]).T
    coef = np.linalg.lstsq(A, ys, rcond=None)[0]
    r = np.corrcoef(xs, ys)[0, 1]
    print(f'   AONCR m/m = {coef[0]:+.3f} + {coef[1]:.3f} x NCR m/m ; corr {r:.2f}; n={len(xs)}; resid sd {np.std(ys - A @ coef):.2f}')
