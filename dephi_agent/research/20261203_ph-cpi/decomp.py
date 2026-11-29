"""Monthly contribution decomposition of all-items m/m (pp) from leaf indices and 2018 weights."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')
from load_cpi import cpi, weights, MONTHS
import unrounded as u
idx, names = cpi(); w = weights()
code = u.codes
GROUPS = [
    ('gasoline', lambda c: c == '07.2.2.2'),
    ('diesel', lambda c: c == '07.2.2.1'),
    ('LPG', lambda c: c.startswith('04.5.2')),
    ('kerosene', lambda c: c.startswith('04.5.3')),
    ('electricity', lambda c: c.startswith('04.5.1')),
    ('pass.transport', lambda c: c.startswith('07.3')),
    ('rice+corn', lambda c: c == '01.1.1.1'),
    ('meat', lambda c: c.startswith('01.1.2')),
    ('fish', lambda c: c.startswith('01.1.3')),
    ('veg', lambda c: c.startswith('01.1.7')),
    ('fruit', lambda c: c.startswith('01.1.6')),
    ('other food+bev', lambda c: c.startswith('01.')),
    ('rent', lambda c: c.startswith('04.1')),
    ('restaurants', lambda c: c.startswith('11.')),
    ('rest', lambda c: True),
]
def group_of(c):
    for g, f in GROUPS:
        if f(c): return g
def seq():
    out = []
    for y in range(2018, 2027):
        for m in MONTHS: out.append((y, m))
    return out
S = seq()
def contrib(y, m):
    i = S.index((y, m)); py, pm = S[i-1]
    tot_prev = u.rebuilt(py, pm)
    res = {g: 0.0 for g, _ in GROUPS}
    for n in u.leaves:
        a, b = idx.get((n, y, m)), idx.get((n, py, pm))
        res[group_of(code[n])] += w[('0', n)] * (a - b) / 100.0 / tot_prev * 100.0
    return res
def effw(y, m):
    tot = u.rebuilt(y, m); res = {g: 0.0 for g, _ in GROUPS}
    for n in u.leaves:
        res[group_of(code[n])] += w[('0', n)] * idx[(n, y, m)] / 100.0 / tot * 100
    return res
if __name__ == '__main__':
    months = [(2025, 'Nov'), (2025, 'Dec')] + [(2026, m) for m in MONTHS[:10]]
    if len(sys.argv) > 1 and sys.argv[1] == 'nov':
        months = [(y, 'Nov') for y in range(2018, 2026)]
    if len(sys.argv) > 1 and sys.argv[1] == 'all':
        months = [(y, m) for y in range(2023, 2027) for m in MONTHS if idx.get(('0 - ALL ITEMS', y, m)) is not None]
    hdr = ['month'] + [g for g, _ in GROUPS] + ['total', 'ex-energy/fare']
    print(' | '.join(f'{h[:9]:>9s}' for h in hdr))
    for (y, m) in months:
        c = contrib(y, m)
        tot = sum(c.values())
        core = tot - sum(c[g] for g in ('gasoline', 'diesel', 'LPG', 'kerosene', 'electricity', 'pass.transport'))
        print(' | '.join([f'{str(y)+m:>9s}'] + [f'{c[g]:+9.3f}' for g, _ in GROUPS] + [f'{tot:+9.3f}', f'{core:+9.3f}']))
    e = effw(2026, 'Oct')
    print('effective weights Oct 2026 (% of basket value):')
    print(' | '.join(f'{g[:9]:>9s}' for g, _ in GROUPS))
    print(' | '.join(f'{e[g]:9.3f}' for g, _ in GROUPS))
