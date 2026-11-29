"""Break-even readings at J-3 (and J-2) for the 29 Nov 2026 vote.
Usage: python -I breakeven_j3.py <zurich_csv> <basel_csv> <analysis_table.csv>
Prints, for Zurich-only, Basel-only and composite sqrt(ZH*BS): the reading at which the
median-ratio projection reaches 50.0%, and the reading at which the OLS line reaches 50.0%."""
import csv, sys, math, datetime as dt, statistics as st
sys.stdout.reconfigure(encoding='utf-8')
zh_csv, bs_csv, table = sys.argv[1:4]
nat = {r['vote']: float(r['nat_max']) for r in csv.DictReader(open(table, encoding='utf-8')) if r['nat_max'] not in ('', 'None')}
zh = {(r['Abstimmungs_Datum'], r['Aktualisierungs_Datum']): float(r['Stimmbeteiligung_Prozent']) for r in csv.DictReader(open(zh_csv, encoding='utf-8-sig'))}
bs = {(r['Datum Urnengang'], int(r['Tage bis Urnengang'])): float(r['Stimmbeteiligung (%)']) for r in csv.DictReader(open(bs_csv, encoding='utf-8-sig'), delimiter=';')}
for k in (3, 2):
    rows = []
    for v in sorted(nat):
        z = zh.get((v, (dt.date.fromisoformat(v) - dt.timedelta(days=k)).isoformat())); b = bs.get((v, k))
        if z and b:
            rows.append((v, z, b, math.sqrt(z * b), nat[v]))
    print(f'J-{k}: n={len(rows)} votes {[r[0] for r in rows]}')
    for label, i in [('Zurich', 1), ('Basel', 2), ('composite', 3)]:
        xs = [r[i] for r in rows]; ys = [r[4] for r in rows]
        mx, my = st.mean(xs), st.mean(ys); sxx = sum((x - mx) ** 2 for x in xs)
        b_ = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx; a = my - b_ * mx
        med = st.median([y / x for x, y in zip(xs, ys)])
        print(f'   {label}: median ratio {med:.4f} -> break-even reading {50/med:.2f}; OLS {a:.2f}+{b_:.3f}x -> break-even {(50-a)/b_:.2f}')
