"""Recompute the Zurich / Geneva early-vote projection for the 29 Nov 2026 Swiss federal vote.
Usage: python -I recalc.py <zurich_csv> <analysis_table.csv> [geneva_current_pct]
<zurich_csv>: fresh copy of https://data.stadt-zuerich.ch/dataset/politik_stimmbeteiligung-vor-urnengangen/download/stimmbeteiligung.csv
<analysis_table.csv>: sources/analysis_table.csv (national turnout per past vote, from BFS JSON).
Compares the latest 2026-11-29 Zurich reading with readings taken the same number of days before past votes."""
import csv, sys, datetime as dt, statistics as st
sys.stdout.reconfigure(encoding='utf-8')
zh_csv, table = sys.argv[1], sys.argv[2]
nat = {r['vote']: float(r['nat_max']) for r in csv.DictReader(open(table, encoding='utf-8')) if r['nat_max'] not in ('', 'None')}
zh = {}
for r in csv.DictReader(open(zh_csv, encoding='utf-8-sig')):
    zh[(r['Abstimmungs_Datum'], r['Aktualisierungs_Datum'])] = float(r['Stimmbeteiligung_Prozent'])
cur = sorted((d, v) for (a, d), v in zh.items() if a == '2026-11-29')[-1]
k = (dt.date(2026, 11, 29) - dt.date.fromisoformat(cur[0])).days
need = 50.0 / cur[1]
rat = []
for v, n in sorted(nat.items()):
    x = zh.get((v, (dt.date.fromisoformat(v) - dt.timedelta(days=k)).isoformat()))
    if x:
        rat.append((v, x, n, n / x))
print(f'latest Zurich reading {cur[1]}% on {cur[0]} (J-{k}); ratio needed for 50.0%: {need:.4f}')
for v, x, n, r in rat:
    print(f'  {v}: J-{k} {x}%  national {n:.2f}%  ratio {r:.4f}  proj {cur[1]*r:.2f}{"  >=50" if r >= need else ""}')
rs = [r for *_, r in rat]
print(f'n={len(rs)} hits={sum(r >= need for r in rs)} median proj {cur[1]*st.median(rs):.2f}')
