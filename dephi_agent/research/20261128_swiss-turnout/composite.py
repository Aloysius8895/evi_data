"""Zurich x Basel-Stadt early postal turnout composite vs national turnout, 29 Nov 2026 vote.
Usage: python -I composite.py <zurich_csv> <basel_csv> <analysis_table.csv> [k ...]
  zurich_csv : https://data.stadt-zuerich.ch/dataset/politik_stimmbeteiligung-vor-urnengangen/download/stimmbeteiligung.csv
  basel_csv  : https://data.bs.ch/api/v2/catalog/datasets/100223/exports/csv?use_labels=true  (';' separated)
  analysis_table.csv : sources/analysis_table.csv (column nat_max / nat_min = BFS national turnout per federal vote day)
  k : days before the vote (default 4 5 6). Zurich reading dated vote-k days; Basel row with 'Tage bis Urnengang' == k.
Only vote days present in analysis_table (federal vote days with a BFS file) are used."""
import csv, sys, math, datetime as dt, statistics as st
sys.stdout.reconfigure(encoding='utf-8')
zh_csv, bs_csv, table = sys.argv[1:4]
ks = [int(x) for x in sys.argv[4:]] or [4, 5, 6]
CUR = '2026-11-29'
nat = {}
for r in csv.DictReader(open(table, encoding='utf-8')):
    if r['nat_max'] not in ('', 'None'):
        nat[r['vote']] = (float(r['nat_max']), float(r['nat_min']))
zh = {}
for r in csv.DictReader(open(zh_csv, encoding='utf-8-sig')):
    zh[(r['Abstimmungs_Datum'], r['Aktualisierungs_Datum'])] = float(r['Stimmbeteiligung_Prozent'])
bs = {}
for r in csv.DictReader(open(bs_csv, encoding='utf-8-sig'), delimiter=';'):
    bs[(r['Datum Urnengang'], int(r['Tage bis Urnengang']))] = (float(r['Stimmbeteiligung (%)']), r['Datum'])

def zh_at(v, k):
    return zh.get((v, (dt.date.fromisoformat(v) - dt.timedelta(days=k)).isoformat()))

def ols(pts, x0):
    n = len(pts); xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    mx, my = st.mean(xs), st.mean(ys); sxx = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in pts) / sxx; a = my - b * mx
    sse = sum((y - a - b * x) ** 2 for x, y in pts); sst = sum((y - my) ** 2 for y in ys)
    s = math.sqrt(sse / (n - 2)); r2 = 1 - sse / sst
    pred = a + b * x0; se = s * math.sqrt(1 + 1 / n + (x0 - mx) ** 2 / sxx)
    p50 = 0.5 * math.erfc((50 - pred) / se / math.sqrt(2))
    return a, b, s, r2, pred, se, p50

for k in ks:
    cz, cb = zh_at(CUR, k), bs.get((CUR, k))
    print(f'\n===== J-{k} =====  current Zurich {cz}  Basel {cb}')
    if cz is None or cb is None:
        print('  current reading missing'); continue
    cb = cb[0]; cg = math.sqrt(cz * cb)
    rows = []
    for v in sorted(nat):
        z, b = zh_at(v, k), bs.get((v, k))
        if z is None or b is None:
            continue
        rows.append((v, z, b[0], math.sqrt(z * b[0]), nat[v][0], nat[v][1]))
    for label, idx, cur in [('composite sqrt(ZH*BS)', 3, cg), ('Zurich only', 1, cz), ('Basel only', 2, cb)]:
        pts = [(r[idx], r[4]) for r in rows]
        a, b_, s, r2, pred, se, p50 = ols(pts, cur)
        need = 50.0 / cur; rat = [y / x for x, y in pts]
        hits = [r[0] for r in rows if r[4] / r[idx] >= need]
        print(f'  {label}: n={len(pts)} current {cur:.2f} | OLS nat={a:.2f}+{b_:.3f}x pred {pred:.2f} residSD {s:.2f} R2 {r2:.2f} P(>=50) {p50:.2f}'
              f' | ratio need {need:.4f} median {st.median(rat):.4f} -> {cur*st.median(rat):.2f}; hits {len(hits)}/{len(pts)} {hits}')
    if k == ks[0]:
        print('\n  vote | ZH | BS | composite | national max | national min | ratio | implied')
        for v, z, b, g, nmax, nmin in rows:
            print(f'  {v} | {z} | {b:.2f} | {g:.2f} | {nmax:.2f} | {nmin:.2f} | {nmax/g:.4f} | {cg*nmax/g:.2f}')
        lo = [r for r in rows]
        rat_min = [r[5] / r[3] for r in rows]
        print(f'  using lowest-object national: median implied {cg*st.median(rat_min):.2f}, hits {sum(x >= 50/cg for x in rat_min)}/{len(rows)}')
