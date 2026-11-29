"""Summary of public-track (merged-in-public) CVE backports, 2023+.
Usage (from research/20261207_go-1275/):
  python -I cve_backport_summary.py <cve_hist.csv from cve_backport_history.py> <history dir> <out.csv>
Adds master merge time (Gerrit), backport-issue labels/milestone history (GitHub), and
whether the backport missed a release on its branch that happened after the master merge.
"""
import csv, json, glob, os, sys, statistics as st, datetime as dt
hist, hdir, out = sys.argv[1:4]
Z = lambda s: dt.datetime.strptime(s[:19].replace(' ', 'T'), '%Y-%m-%dT%H:%M:%S').replace(tzinfo=dt.timezone.utc)
R = [r for r in csv.DictReader(open(hist, encoding='utf-8')) if r['track_inferred'] == 'PUBLIC']
master = {str(c['_number']): Z(c['submitted']) for c in json.load(open(glob.glob(os.path.join(hdir, 'gerrit_master_cls_*.json'))[0], encoding='utf-8'))}
labels = {str(x['number']): x for x in json.load(open(glob.glob(os.path.join(hdir, 'gh_issues_labels_*.json'))[0], encoding='utf-8'))}
tl = json.load(open(glob.glob(os.path.join(hdir, 'gh_backport_timelines_*.json'))[0], encoding='utf-8'))
# releases with out-of-band flag and times
rel = []  # (version, time, oob)
for r in csv.DictReader(open('lead_times.csv', encoding='utf-8')):
    for v in r['release'].split(' + '):
        rel.append((v, Z(r['entry_merged_utc']), r['out_of_band'] == 'yes', r['release_history_date']))
def branch_rel(branch):
    m = branch.replace('release-branch.', '')
    return sorted([x for x in rel if x[0].startswith(m + '.')], key=lambda x: x[1])
rows = []
for r in R:
    sub = Z(r['submitted_utc']); p2 = Z(r['first_cr_plus2_utc']) if r['first_cr_plus2_utc'] else None
    M = master.get(r['master_cl'])
    bi = [i for i in r['backport_issue'].split() if i in labels and 'backport' in labels[i]['title']]
    bi = bi[0] if bi else ''
    lab = labels[bi]['labels'] if bi else []
    ev = tl.get(bi, [])
    pushed = [e for e in ev if e['event'] == 'demilestoned']
    appr = [e['created_at'] for e in ev if e.get('label') == 'CherryPickApproved' and e['event'] == 'labeled']
    mi = [i for i in r['master_issue'].split() if i in labels]
    master_rb = any('release-blocker' in labels[i]['labels'] for i in mi)
    brs = branch_rel(r['branch'])
    start = M or Z(r['created_utc'])
    between = [x for x in brs if start < x[1] <= Z(r['release_time_utc'])][:-1] if r['release_time_utc'] else []
    rows.append(dict(r, master_merged_utc=M.strftime('%Y-%m-%dT%H:%M:%SZ') if M else '',
        master_merge_to_release_days=round((Z(r['release_time_utc']) - M).total_seconds() / 86400, 2) if M and r['release_time_utc'] else '',
        backport_issue_used=bi, backport_issue_release_blocker='yes' if 'release-blocker' in lab else 'no',
        master_issue_release_blocker='yes' if master_rb else 'no',
        cherrypick_approved_utc=appr[0] if appr else '',
        milestone_pushed=' ; '.join(f"{e['created_at']} off {e['milestone']}" for e in pushed),
        releases_missed=' '.join(f"{x[0]}({'oob' if x[2] else 'planned'})" for x in between)))
cols = ['backport_cl', 'branch', 'cves', 'track_inferred', 'created_utc', 'first_cr_plus2_utc', 'submitted_utc', 'plus2_to_submit_days',
        'released_in', 'release_time_utc', 'submit_to_release_days', 'master_cl', 'master_merged_utc', 'master_merge_to_release_days',
        'backport_issue_used', 'backport_issue_release_blocker', 'master_issue_release_blocker', 'cherrypick_approved_utc',
        'milestone_pushed', 'releases_missed', 'gerrit_url', 'subject']
with open(out, 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore'); w.writeheader(); [w.writerow(x) for x in rows]
d = lambda k: [float(x[k]) for x in rows if x[k] != '']
q = lambda a: (len(a), min(a), st.median(a), max(a))
print('public rows', len(rows), 'distinct CVEs', len({x['cves'] for x in rows}), 'releases', len({x['released_in'] for x in rows}))
a = d('plus2_to_submit_days'); print('(a) +2->merge n,min,med,max', q(a), '<=1d', sum(v <= 1 for v in a), '>1d', sorted(v for v in a if v > 1))
b = d('submit_to_release_days'); print('(b) merge->release n,min,med,max', q(b))
c = d('master_merge_to_release_days'); print('(c) master merge->release n,min,med,max', q(c))
# per release: last public backport merge -> release
per = {}
for x in rows:
    per.setdefault((x['released_in'], x['release_time_utc']), []).append(Z(x['submitted_utc']))
print('per release (last public backport merge -> entry), planned/oob:')
oob = {v: o for v, t, o, _ in rel}
lst = []
for (v, t), subs in sorted(per.items(), key=lambda k: k[0][1]):
    g = round((Z(t) - max(subs)).total_seconds() / 86400, 2); lst.append((v, g, oob.get(v)))
    print('  ', v, t, 'n', len(subs), 'last merge', max(subs).strftime('%m-%d %H:%M'), 'gap', g, 'OOB' if oob.get(v) else '')
pl = [g for v, g, o in lst if not o]; print('planned gap n,min,med,max', q(pl))
mis = [x for x in rows if x['releases_missed']]
print('missed >=1 release after master merge:', len(mis), 'of', len(rows))
for x in mis: print('  ', x['backport_cl'], x['branch'], x['cves'], 'master', x['master_merged_utc'][:16], 'missed', x['releases_missed'], 'in', x['released_in'], 'bp-RB', x['backport_issue_release_blocker'], 'm-RB', x['master_issue_release_blocker'], 'pushed', x['milestone_pushed'])
# --- conditioning on position in the cycle (known at merge time) ---
print('\n(d) merge->entry for backports merged >= K days after the previous release on the same branch (planned releases only):')
oobv = {v for v, t, o, _ in rel if o}
for x in rows:
    brs = branch_rel(x['branch']); s = Z(x['submitted_utc'])
    prev = [b for b in brs if b[1] <= s and not b[2]]
    x['days_since_prev_planned'] = round((s - prev[-1][1]).total_seconds() / 86400, 2) if prev else ''
for K in (10, 14, 17):
    v = sorted(float(x['submit_to_release_days']) for x in rows if x['days_since_prev_planned'] != '' and x['days_since_prev_planned'] >= K and x['released_in'] not in oobv)
    print('  K', K, 'n', len(v), 'min/med/max', (v[0], st.median(v), v[-1]) if v else None, 'values', v)
# --- missed next release vs gap from master merge (or backport-issue creation) to the next release on branch ---
print('\n(e) did the backport ship in the first release on its branch after the master merge? by gap')
seen = {}
for x in rows:
    M = Z(x['master_merged_utc']) if x['master_merged_utc'] else None
    ev = tl.get(x['backport_issue_used'], [])
    ms = [Z(e['created_at']) for e in ev if e['event'] == 'milestoned']
    start = min([t for t in [M] + ms[:1] if t]) if (M or ms) else Z(x['created_utc'])
    brs = branch_rel(x['branch'])
    nxt = next((b for b in brs if b[1] > start), None)
    if not nxt: continue
    gap = (nxt[1] - start).total_seconds() / 86400
    inn = nxt[0] == x['released_in']
    seen[(x['cves'], x['branch'], x['master_cl'] or x['backport_cl'])] = (round(gap, 2), inn, nxt[0], nxt[2], x['released_in'], x['backport_issue_release_blocker'], x['master_issue_release_blocker'])
for lo, hi in ((0, 2), (2, 6), (6, 9), (9, 14), (14, 99)):
    g = [v for v in seen.values() if lo <= v[0] < hi]
    print(f'  gap [{lo},{hi}) d: n {len(g)}, in next {sum(v[1] for v in g)}, missed {[ (v[2], v[4], v[0]) for v in g if not v[1]]}')
rb = [v for v in seen.values() if v[5] == 'yes' or v[6] == 'yes']
print('  release-blocker (backport or master issue):', len(rb), 'in next', sum(v[1] for v in rb), 'missed', [(v[2], v[4], v[0], 'bpRB' if v[5]=='yes' else 'mRB') for v in rb if not v[1]])
print('  gap >= 6 d all:', len([v for v in seen.values() if v[0] >= 6]), 'in next', sum(v[1] for v in seen.values() if v[0] >= 6))
# --- (f) if a public backport merges at T, share that went live by the deadline (K>=17 d into cycle, planned) ---
D = dt.datetime(2026, 12, 8, 23, 59, tzinfo=dt.timezone.utc)
sub = [x for x in rows if x['days_since_prev_planned'] != '' and x['days_since_prev_planned'] >= 17 and x['released_in'] not in oobv]
print('\n(f) merge at T -> share with merge->entry <= W (rows; distinct release dates)')
for T in ('2026-11-27T12:00:00', '2026-11-28T21:00:00', '2026-11-30T21:00:00', '2026-12-01T21:00:00', '2026-12-02T21:00:00', '2026-12-03T21:00:00'):
    W = (D - Z(T)).total_seconds() / 86400
    ok = [x for x in sub if float(x['submit_to_release_days']) <= W]
    rd = {x['release_time_utc'] for x in sub}; rdok = {x['release_time_utc'] for x in ok}
    print(f'  T {T} W {W:.2f}: rows {len(ok)}/{len(sub)}; release dates with >=1 row ok {len(rdok)}/{len(rd)}')
# write the one-line-per-row csv with a 'source' column
for x in rows: x['source'] = x['gerrit_url'] + (f" ; https://api.github.com/repos/golang/go/issues/{x['backport_issue_used']}/timeline" if x['backport_issue_used'] else '')
cols2 = cols[:-2] + ['days_since_prev_planned', 'source', 'subject']
with open(out, 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=cols2, extrasaction='ignore'); w.writeheader(); [w.writerow(x) for x in rows]
