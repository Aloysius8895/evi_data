"""Robustness of the lead-time shares to sample start and check time.
Usage: python -I robustness.py   (run from this directory; reads sources/ and release_dates.csv)
"""
import datetime as dt, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # our own scripts only (python -I drops it)
import lead_analysis as la

sys.stdout.reconfigure(encoding='utf-8')
rows = la.build_rows('sources/milestones_all_retrieved20261126.json',
                     'sources/website_history_release_go_commits_retrieved20261126.json',
                     'release_dates.csv')
deadline = la.ts('2026-12-08T23:59:00Z')
starts = ['2023-01-01', '2024-01-01', '2025-01-01', '2026-01-01']
checks = ['2026-11-30T23:00:00Z', '2026-12-01T15:00:00Z', '2026-12-01T23:00:00Z', '2026-12-02T23:00:00Z',
          '2026-12-03T23:00:00Z', '2026-12-04T15:00:00Z', '2026-12-04T23:00:00Z', '2026-12-05T12:00:00Z',
          '2026-12-07T12:00:00Z']
print('share of leads <= (2026-12-08T23:59Z - T); planned / all; n in brackets')
print(f'{"T":22}' + ''.join(f'{s[:4]}+ planned   all       ' for s in starts))
for c in checks:
    T = la.ts(c); w = (deadline - T).total_seconds() / 86400
    line = f'{c:22}'
    for s in starts:
        sub = [r for r in rows if r['entry_merged_utc'] >= s]
        pl = [r['lead_days_from_later_milestone'] for r in sub if r['out_of_band'] == 'no']
        al = [r['lead_days_from_later_milestone'] for r in sub]
        k1, n1 = la.share_within(pl, w); k2, n2 = la.share_within(al, w)
        line += f'{k1/n1:5.2f} [{n1:2}]  {k2/n2:5.2f} [{n2:2}]  '
    print(line + f' window {w:.2f} d')
