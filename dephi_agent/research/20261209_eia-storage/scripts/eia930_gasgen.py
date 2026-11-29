"""Daily Lower-48 natural-gas net generation (GWh) from an EIA-930 six-month BALANCE file.
python -I scripts/eia930_gasgen.py <EIA930_BALANCE_*.csv>  -> prints last 21 days and writes eia930_gasgen_daily.csv"""
import sys, os, csv, collections
sys.stdout.reconfigure(encoding='utf-8')
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fn = sys.argv[1]
f = open(fn, encoding='utf-8-sig', errors='replace', newline='')
r = csv.reader(f); hdr = next(r)
ix = {h: i for i, h in enumerate(hdr)}
col = 'Net Generation (MW) from Natural Gas (Adjusted)' if 'Net Generation (MW) from Natural Gas (Adjusted)' in ix else 'Net Generation (MW) from Natural Gas'
dcol, bcol = ix['Data Date'], ix['Balancing Authority']
gas = collections.defaultdict(float); nba = collections.defaultdict(set)
for row in r:
    v = row[ix[col]].replace(',', '').strip()
    if not v: continue
    try: x = float(v)
    except ValueError: continue
    gas[row[dcol]] += x; nba[row[dcol]].add(row[bcol])
import datetime as dt
def key(s):
    m, d, y = s.split('/'); return dt.date(int(y), int(m), int(d))
days = sorted(gas, key=key)
out = os.path.join(root, 'eia930_gasgen_daily.csv')
with open(out, 'w', newline='', encoding='utf-8') as g:
    w = csv.writer(g); w.writerow(['data_date', 'gas_gen_GWh', 'n_BA', 'column', 'source'])
    for d in days: w.writerow([key(d).isoformat(), round(gas[d] / 1000, 1), len(nba[d]), col, os.path.basename(fn)])
print('column used:', col)
for d in days[-21:]: print(key(d), round(gas[d] / 1000, 1), 'GWh', len(nba[d]), 'BAs')
