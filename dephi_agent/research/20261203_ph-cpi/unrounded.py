"""Rebuild the unrounded all-items index from leaf indices and 2018 weights; validate vs published."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')
from load_cpi import cpi, weights, MONTHS
idx, names = cpi(); w = weights()
def code(n): return n.split(' - ')[0]
SPECIAL = {'01.1.1.12', '01.1.1.16', '01.1.1.20', '02.900'}  # PSA special aggregates under cereals (not COICOP classes)
codes = {n: code(n) for n in names}
def is_leaf(n):
    c = codes[n]
    if c in SPECIAL: return False
    return not any((o != c and o.startswith(c + '.')) or False for o in codes.values())
leaves = [n for n in names if is_leaf(n) and codes[n] != '0']
wsum = sum(w[('0', n)] for n in leaves)
def rebuilt(y, m):
    s = 0.0; ws = 0.0
    for n in leaves:
        v = idx.get((n, y, m)); wt = w[('0', n)]
        if v is None: return None
        s += wt * v; ws += wt
    return s / ws
if __name__ == '__main__':
    print('n leaves', len(leaves), 'weight sum', round(wsum, 6))
    A = '0 - ALL ITEMS'
    n = ok = 0; worst = 0
    for y in range(2018, 2027):
        for m in MONTHS:
            p = idx.get((A, y, m))
            if p is None: continue
            r = rebuilt(y, m)
            n += 1
            if round(r + 1e-9, 1) == p: ok += 1
            else: print('  mismatch', y, m, 'rebuilt', round(r, 4), 'published', p)
            worst = max(worst, abs(r - p))
    print(f'rebuilt rounds to published in {ok}/{n} months; max |rebuilt - published| = {worst:.4f}')
    for (y, m) in [(2025, 'Oct'), (2025, 'Nov'), (2025, 'Dec'), (2026, 'Aug'), (2026, 'Sep'), (2026, 'Oct')]:
        print(y, m, 'rebuilt', round(rebuilt(y, m), 4), 'published', idx[(A, y, m)])
    # would y/y from unrounded differ from published?
