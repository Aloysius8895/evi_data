"""1) Check that PSA's published y/y (table 0012M4ACP23) equals the y/y computed from the
   published 1-decimal indices (table 0012M4ACP22).  2) Compute the November 2026 threshold."""
import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')
from load_cpi import cpi, load_table, MONTHS
idx, names = cpi()
meta, cols, res = load_table('openstat_0012M4ACP23_yoy_ph', '0012M4ACP23')
com = meta['Commodity Description']; yr = meta['Year']; per = meta['Period']
yoy = {}
for key, v in res.items():
    rec = dict(zip(cols, key))
    yoy[(com[rec['Commodity Description']].strip(), int(yr[rec['Year']]), per[rec['Period']])] = v
A = '0 - ALL ITEMS'
n = ok = 0; bad = []
for y in range(2019, 2027):
    for m in MONTHS:
        a, b, p = idx.get((A, y, m)), idx.get((A, y-1, m)), yoy.get((A, y, m))
        if a is None or b is None or p is None: continue
        calc = round((a / b - 1) * 100 + 1e-9, 1)
        n += 1
        if abs(calc - p) < 0.051: ok += 1
        else: bad.append((y, m, a, b, calc, p))
print(f'all-items y/y from rounded indices reproduces published y/y in {ok}/{n} months; mismatches: {bad}')
print('published y/y 2026:', [yoy.get((A, 2026, m)) for m in MONTHS])
print('published y/y 2025:', [yoy.get((A, 2025, m)) for m in MONTHS])
base = idx[(A, 2025, 'Nov')]; octv = idx[(A, 2026, 'Oct')]
print('Nov 2025 index', base, 'Oct 2026 index', octv, 'Oct 2025', idx[(A,2025,'Oct')])
for I in (138.5, 138.6, 138.7, 138.8, 138.9, 139.0, 139.1):
    print(f'  Nov 2026 index {I}: y/y = {(I/base-1)*100:.4f}% -> {round((I/base-1)*100,1)} ; m/m vs 138.6 = {(I/octv-1)*100:+.3f}%')
print('threshold unrounded Nov index >= 138.85: m/m needed vs Oct unrounded in [138.55,138.65):',
      f'{(138.85/138.65-1)*100:+.3f}% .. {(138.85/138.55-1)*100:+.3f}%')
# m/m history of November (rounded indices)
print('November m/m (from 1-dec indices):')
for y in range(2018, 2026):
    a, b = idx[(A, y, 'Nov')], idx[(A, y, 'Oct')]
    print(' ', y, b, a, f'{(a/b-1)*100:+.2f}%', 'diff', round(a-b,1))
print('m/m all months 2026:')
prev = idx[(A, 2025, 'Dec')]
for m in MONTHS:
    a = idx.get((A, 2026, m))
    if a is None: break
    print(' ', m, a, f'{(a/prev-1)*100:+.2f}%'); prev = a
