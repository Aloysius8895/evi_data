"""Parse go.dev/doc/devel/release HTML into release_dates.csv.
Usage: python -I parse_release_history.py <release_history.html> <out.csv>
"""
import csv, re, sys, datetime as dt
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
text = re.sub(r'<[^>]+>', ' ', s)
text = re.sub(r'\s+', ' ', text)
rows = {}
for m in re.finditer(r'\b(go1\.\d+(?:\.\d+)?(?:rc\d+)?) \(released (\d{4}-\d{2}-\d{2})\)', text):
    v, d = m.group(1), m.group(2)
    rows.setdefault(v, d)
def key(v):
    p = [int(x) for x in v[2:].split('.')]
    return p + [0] * (3 - len(p))
with open(out, 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['version', 'major', 'minor', 'released', 'weekday'])
    for v in sorted(rows, key=key):
        k = key(v)
        d = dt.date.fromisoformat(rows[v])
        w.writerow([v, f'1.{k[1]}', k[2], rows[v], d.strftime('%a')])
print(len(rows), 'releases')
