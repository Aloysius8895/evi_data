import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')
from load_cpi import cpi, weights, MONTHS
idx, names = cpi(); w = weights()
def code(n): return n.split(' - ')[0]
# leaf detection: a name is a leaf if no other name's code starts with its code + '.' (handle special aggregates)
codes = [code(n) for n in names]
print('n names', len(names))
sel = sys.argv[1:] or ['04.5', '07.2', '07.3', '01.1.1.1', '04.4']
for n in names:
    c = code(n)
    if any(c.startswith(s) for s in sel):
        print(f"{n[:75]:75s} w={w.get(('0',n))} Aug={idx.get((n,2026,'Aug'))} Sep={idx.get((n,2026,'Sep'))} Oct={idx.get((n,2026,'Oct'))} | Oct25={idx.get((n,2025,'Oct'))} Nov25={idx.get((n,2025,'Nov'))} Dec25={idx.get((n,2025,'Dec'))}")
