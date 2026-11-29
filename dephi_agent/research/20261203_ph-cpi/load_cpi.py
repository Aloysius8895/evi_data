"""Load the OpenSTAT CPI JSON into dicts. idx[(code_text, year, month)] -> float"""
import json, glob, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
MONTHS = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']

def _latest(prefix):
    fs = sorted(glob.glob(os.path.join(HERE, 'sources', prefix + '_read*.json')))
    return fs[-1]

def load_meta(table):
    m = json.load(open(os.path.join(HERE, 'sources', f'openstat_{table}_meta.json'), encoding='utf-8'))
    out = {}
    for v in m['variables']:
        out[v['code']] = dict(zip(v['values'], v['valueTexts']))
    return out

def load_table(prefix, table):
    meta = load_meta(table)
    d = json.load(open(_latest(prefix), encoding='utf-8-sig'))
    cols = [c['code'] for c in d['columns']]
    res = {}
    for row in d['data']:
        key = row['key']
        rec = dict(zip(cols, key))
        val = row['values'][0]
        try:
            val = float(val)
        except Exception:
            val = None
        res[tuple(key)] = val
    return meta, cols, res

def cpi():
    meta, cols, res = load_table('openstat_0012M4ACP22_cpi_ph', '0012M4ACP22')
    com = meta['Commodity Description']; yr = meta['Year']; per = meta['Period']
    out = {}
    for (g, c, y, p), v in res.items():
        out[(com[c].strip(), int(yr[y]), per[p])] = v
    return out, [com[k].strip() for k in com]

def weights():
    meta, cols, res = load_table('openstat_0012M4ACP25_weights_ph', '0012M4ACP25')
    com = meta['Commodity Description']
    out = {}
    for key, v in res.items():
        rec = dict(zip(cols, key))
        out[(rec['Geolocation'], com[rec['Commodity Description']].strip())] = v
    return out

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    idx, names = cpi()
    w = weights()
    print('ALL ITEMS index:')
    for y in (2024, 2025, 2026):
        print(y, [idx[('0 - ALL ITEMS', y, m)] for m in MONTHS])
    print('weights PH top-level:')
    for n in names:
        code = n.split(' - ')[0]
        if len(code) <= 2 or code in ('01.1','01.1.1.12','07.2.2','04.5','04.5.1','04.5.2','07.3','04.1','11.1'):
            print(' ', n, w.get(('0', n)), '| Oct26', idx.get((n,2026,'Oct')), 'Sep26', idx.get((n,2026,'Sep')), 'Oct25', idx.get((n,2025,'Oct')), 'Nov25', idx.get((n,2025,'Nov')))
