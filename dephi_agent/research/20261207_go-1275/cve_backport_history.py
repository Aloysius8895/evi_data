"""Public-track vs private-track CVE backports on Go release branches, 2023+.
Usage (from research/20261207_go-1275/):
  python -I cve_backport_history.py sources/cve_20261127T0526Z/history out.csv
Inputs: Gerrit query dumps (branch:release-branch.go1.N message:CVE status:merged),
lead_times.csv (release-history entry commit times), release_dates.csv.
Release time of version V = website entry commit (lead_times.csv) if known, else release date 23:59Z.
A backport is 'in' the first release on its branch whose time is after the CL's submit time.
Track (inferred): PRIVATE if the CL was created and submitted within 6 h and on the same UTC
day as a release of that branch (security-mirror push on release day); else PUBLIC.
"""
import csv, glob, json, os, re, sys, datetime as dt
src, out = sys.argv[1], sys.argv[2]
P = lambda s: dt.datetime.strptime(s[:19], '%Y-%m-%d %H:%M:%S').replace(tzinfo=dt.timezone.utc)
Z = lambda s: dt.datetime.strptime(s, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=dt.timezone.utc)
rel = {}
for r in csv.DictReader(open('release_dates.csv', encoding='utf-8')):
    d = dt.datetime.fromisoformat(r['released']).replace(hour=23, minute=59, tzinfo=dt.timezone.utc)
    rel[r['version']] = (d, r['released'], 'date23:59')
for r in csv.DictReader(open('lead_times.csv', encoding='utf-8')):
    for v in r['release'].split(' + '):
        if v in rel:
            rel[v] = (Z(r['entry_merged_utc']), r['release_history_date'], 'entry_commit')
def branch_releases(minor):
    vs = [v for v in rel if re.fullmatch(rf'go1\.{minor}\.\d+', v) and not v.endswith('.0')]
    return sorted(vs, key=lambda v: rel[v][0])
def first_plus2(c):
    best = None
    for a in c.get('labels', {}).get('Code-Review', {}).get('all', []):
        pass
    # use messages: earliest "Code-Review+2"
    for m in c.get('messages', []):
        if re.search(r'Code-Review\+2', m['message']):
            t = P(m['date']); best = t if best is None or t < best else best
    return best
rows = []
for fn in sorted(glob.glob(os.path.join(src, 'gerrit_q_go1.*_cve_merged_*.json'))):
    t = open(fn, encoding='utf-8').read(); data = json.loads(t[t.index('\n') + 1:])
    for c in data:
        minor = int(re.search(r'go1\.(\d+)', c['branch']).group(1))
        msg = c['revisions'][c['current_revision']]['commit']['message']
        cves = sorted(set(re.findall(r'CVE-\d{4}-\d+', msg)))
        if not cves: continue
        created, sub = P(c['created']), P(c['submitted'])
        if sub < dt.datetime(2023, 1, 1, tzinfo=dt.timezone.utc): continue
        p2 = first_plus2(c)
        rv = re.findall(r'Reviewed-on: https://go-review\.googlesource\.com/c/go/\+/(\d+)', msg)
        rv = [x for x in rv if int(x) != c['_number']]
        fixes = re.findall(r'(?m)^Fixes (?:golang/go)?#(\d+)', msg)
        fors = re.findall(r'(?m)^(?:For|Updates) (?:golang/go)?#(\d+)', msg)
        brs = branch_releases(minor)
        dot0 = rel.get(f'go1.{minor}.0')
        if dot0 and sub < dot0[0]:
            continue  # merged during the RC period: ships in go1.N.0, not a minor release
        inc = next((v for v in brs if rel[v][0] > sub), None)
        prev = None
        for v in brs:
            if rel[v][0] <= sub: prev = v
        same_day_rel = any(rel[v][1] == sub.strftime('%Y-%m-%d') or rel[v][0].date() == sub.date() for v in brs)
        track = 'PRIVATE' if ((sub - created).total_seconds() < 6 * 3600 and same_day_rel) else 'PUBLIC'
        rows.append(dict(cl=c['_number'], branch=c['branch'], subject=c['subject'], cves=' '.join(cves),
            owner=c['owner'].get('_account_id'), created=created, plus2=p2, submitted=sub,
            master_cl=rv[0] if rv else '', included_in=inc or '', prev_release=prev or '',
            release_time=rel[inc][0] if inc else None, release_time_basis=rel[inc][2] if inc else '',
            fixes_issue=' '.join(fixes), for_issue=' '.join(fors), track_inferred=track, n_messages=len(c.get('messages', []))))
f = lambda x: x.strftime('%Y-%m-%dT%H:%M:%SZ') if x else ''
days = lambda a, b: round((b - a).total_seconds() / 86400, 2) if a and b else ''
rows.sort(key=lambda r: r['submitted'])
with open(out, 'w', newline='', encoding='utf-8') as fo:
    w = csv.writer(fo)
    w.writerow(['backport_cl', 'branch', 'cves', 'track_inferred', 'created_utc', 'first_cr_plus2_utc', 'submitted_utc',
                'plus2_to_submit_days', 'released_in', 'release_time_utc', 'release_time_basis', 'submit_to_release_days',
                'master_cl', 'backport_issue', 'master_issue', 'gerrit_url', 'subject'])
    for r in rows:
        w.writerow([r['cl'], r['branch'], r['cves'], r['track_inferred'], f(r['created']), f(r['plus2']), f(r['submitted']),
                    days(r['plus2'], r['submitted']), r['included_in'], f(r['release_time']), r['release_time_basis'],
                    days(r['submitted'], r['release_time']), r['master_cl'], r['fixes_issue'], r['for_issue'],
                    f"https://go-review.googlesource.com/changes/{r['cl']}/detail", r['subject']])
print(len(rows), 'rows;', sum(r['track_inferred'] == 'PUBLIC' for r in rows), 'public')
