"""Lead time from "next milestones created by gopherbot" to "release-history entry merged".

Mechanism (read 2026-11-26 in golang/build master):
  internal/relui/workflows.go, addSingleReleaseWorkflow: step "Pick milestones"
  = MilestoneTasks.FetchMilestones(nextVersion) (internal/task/milestones.go),
  which calls FetchMilestone(..., create=true) for the version AFTER the one
  being released. So milestone Go1.N.(x+1) appears (creator gopherbot) when the
  release workflow for Go1.N.x is started, before build/sign/test and before the
  "Wait for Release Coordinator Approval" step on the planned day.
Outcome record:
  go.dev/doc/devel/release is generated from golang/website
  internal/history/release.go; commit "internal/history: document Go 1.N.x ..."
  is when the entry goes live (committer date = Gerrit submit time).

Usage (CLI):
  python -I lead_analysis.py <milestones_all.json> <website_history_commits.json>
         <release_dates.csv> <out.csv> [--deadline 2026-12-08T23:59:00Z]
         [--created 2026-12-01T20:00:00Z] [--main-since 2024-01-01]

Inputs are the raw API dumps in sources/ (gh api ... --paginate output; the
concatenated JSON arrays "][" are merged).
"""
import argparse, csv, json, re, statistics, sys
import datetime as dt
import zoneinfo

PAIR_WINDOW_S = 600          # next milestones of a two-branch workflow created within 10 min
OUT_OF_BAND_GAP_D = 14       # entry < 14 days after the previous planned entry = out-of-band
MAIN_SINCE = '2024-01-01'    # main sample: relui era, every next milestone created by gopherbot
PACIFIC = zoneinfo.ZoneInfo('America/Los_Angeles')


def ts(s):
    return dt.datetime.fromisoformat(s.replace('Z', '+00:00'))


def iso(t):
    return t.astimezone(dt.timezone.utc).isoformat().replace('+00:00', 'Z')


def load(p):
    return json.loads(open(p, encoding='utf-8').read().replace('][', ','))


def build_rows(milestones_path, commits_path, release_dates_path, since='2023-01-01'):
    ms = {m['title']: m for m in load(milestones_path)}
    commits = load(commits_path)
    rel_date = {}
    with open(release_dates_path, encoding='utf-8') as f:
        for r in csv.DictReader(f):
            rel_date[r['version'][2:]] = r['released']
    events = []
    for c in commits:
        subj = c['commit']['message'].splitlines()[0]
        if not (subj.startswith('internal/history: document Go') or 'updates for' in subj):
            continue
        if 'future' in subj:
            continue  # 2023 draft entries committed before the release
        vers = [v for v in re.findall(r'(1\.\d+\.\d+)', subj) if int(v.split('.')[2]) >= 1]
        if not vers:
            continue
        t = ts(c['commit']['committer']['date'])
        if t.date() < dt.date.fromisoformat(since):
            continue
        events.append((t, vers, c['sha']))
    events.sort()
    rows, prev_planned_t = [], None
    for t, vers, sha in events:
        vers = sorted(vers, key=lambda v: [int(x) for x in v.split('.')], reverse=True)
        nxt = []
        for v in vers:
            a, b, c_ = v.split('.')
            m = ms.get(f'Go{a}.{b}.{int(c_) + 1}')
            if m:
                nxt.append(m)
        if not nxt:
            continue
        created = [ts(m['created_at']) for m in nxt]
        latest = max(created)
        # gap to the previous PLANNED release; out-of-band releases do not reset the clock
        gap = (t - prev_planned_t).total_seconds() / 86400 if prev_planned_t else None
        oob = gap is not None and gap < OUT_OF_BAND_GAP_D
        if not oob:
            prev_planned_t = t
        rdate = rel_date.get(vers[0], '')
        local = latest.astimezone(PACIFIC)
        rows.append({
            '_lead': (t - latest).total_seconds() / 86400,  # unrounded, used for all comparisons
            '_created': latest,
            'release': ' + '.join('go' + v for v in vers),
            'release_history_date': rdate,
            'entry_merged_utc': iso(t),
            'entry_merged_after_release_date_utc': 'yes' if rdate and t.date().isoformat() > rdate else 'no',
            'website_commit_url': f'https://github.com/golang/website/commit/{sha}',
            'next_milestones': ' + '.join(m['title'] for m in nxt),
            'next_milestone_api_urls': ' '.join(f'https://api.github.com/repos/golang/go/milestones/{m["number"]}' for m in nxt),
            'next_milestones_created_utc': ' + '.join(m['created_at'] for m in nxt),
            'creators': '/'.join(sorted({m['creator']['login'] for m in nxt})),
            'paired_within_10min': 'yes' if len(nxt) > 1 and (latest - min(created)).total_seconds() <= PAIR_WINDOW_S else 'no',
            'lead_days_from_later_milestone': round((t - latest).total_seconds() / 86400, 2),
            'days_since_previous_planned_entry': round(gap, 1) if gap is not None else '',
            'out_of_band': 'yes' if oob else 'no',
            'creation_us_pacific': local.strftime('%Y-%m-%d %H:%M %Z'),
            'creation_weekday_us_pacific': local.strftime('%a'),
            'release_weekday': dt.date.fromisoformat(rdate).strftime('%a') if rdate else '',
        })
    for r in rows:
        r['in_main_sample'] = 'yes' if r['entry_merged_utc'] >= MAIN_SINCE else 'no'
    return rows


def samples(rows):
    main = [r for r in rows if r['in_main_sample'] == 'yes']
    planned = [r['_lead'] for r in main if r['out_of_band'] == 'no']
    allv = [r['_lead'] for r in main]
    return planned, allv


def share_within(sample, window_days):
    k = sum(1 for x in sample if x <= window_days)
    return k, len(sample)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    ap.add_argument('milestones'); ap.add_argument('commits'); ap.add_argument('release_dates'); ap.add_argument('out')
    ap.add_argument('--deadline', default='2026-12-08T23:59:00Z')
    ap.add_argument('--created', default=None)
    a = ap.parse_args()
    rows = build_rows(a.milestones, a.commits, a.release_dates)
    cols = [k for k in rows[0] if not k.startswith('_')]
    with open(a.out, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore')
        w.writeheader(); w.writerows(rows)
    print(f'{"release":28} {"entry merged":21} {"later next ms created":21} lead_d   gap oob pair main')
    for r in rows:
        print(f'{r["release"]:28} {r["entry_merged_utc"]:21} {r["next_milestones_created_utc"].split(" + ")[-1]:21} '
              f'{r["lead_days_from_later_milestone"]:6.2f} {str(r["days_since_previous_planned_entry"]):>5} '
              f'{r["out_of_band"]:3} {r["paired_within_10min"]:4} {r["in_main_sample"]}')
    planned, allv = samples(rows)
    main_rows = [r for r in rows if r['in_main_sample'] == 'yes']
    print(f'\nmain sample (entries since {MAIN_SINCE}): {len(allv)} releases, {len(planned)} planned, {len(allv) - len(planned)} out-of-band')
    print(f'  creators in main sample: {sorted({r["creators"] for r in main_rows})}; paired within 10 min: '
          f'{sum(r["paired_within_10min"] == "yes" for r in main_rows)}/{len(main_rows)}')
    print(f'  planned lead days: min {min(planned):.2f} median {statistics.median(planned):.2f} max {max(planned):.2f}')
    print(f'  all lead days:     min {min(allv):.2f} median {statistics.median(allv):.2f} max {max(allv):.2f}')
    late = [r for r in main_rows if r['entry_merged_after_release_date_utc'] == 'yes']
    print(f'  entries merged after 23:59 UTC of their listed release date: {len(late)}/{len(main_rows)} '
          f'({", ".join(r["release"] + " " + r["entry_merged_utc"] for r in late)})')
    print(f'  entries live before the next milestone existed: {sum(r["_lead"] < 0 for r in rows)}')
    pl_rows = [r for r in main_rows if r['out_of_band'] == 'no']
    for label, days in (('Mon/Tue', ('Mon', 'Tue')), ('Wed', ('Wed',)), ('Thu', ('Thu',)), ('Fri', ('Fri',)), ('Sat/Sun', ('Sat', 'Sun'))):
        sub = sorted(r['_lead'] for r in pl_rows if r['creation_weekday_us_pacific'] in days)
        print(f'  planned starts on US-Pacific {label}: n={len(sub)} leads {[round(x, 2) for x in sub]}')
    tue = [r for r in pl_rows if r['release_weekday'] == 'Tue']
    print(f'  planned Tuesday releases: n={len(tue)}, min lead {min(r["_lead"] for r in tue):.2f}, '
          f'started on US-Pacific weekdays {sorted({r["creation_weekday_us_pacific"] for r in tue})}')
    print(f'  2023 planned leads < 2: {[(r["release"], r["lead_days_from_later_milestone"]) for r in rows if r["in_main_sample"] == "no" and r["out_of_band"] == "no" and r["_lead"] < 2]}')
    deadline = ts(a.deadline)
    grid = [dt.datetime(2026, 11, d, 21, tzinfo=dt.timezone.utc) for d in (27, 28, 29, 30)] + \
           [dt.datetime(2026, 12, d, 21, tzinfo=dt.timezone.utc) for d in range(1, 8)]
    print(f'\nDeadline {a.deadline}. If both next milestones are created at T: share of main-sample leads <= (deadline - T).')
    print('Same number read the other way: if they still do not exist at S, it is an upper bound on P(entry by deadline).')
    for T in grid:
        w = (deadline - T).total_seconds() / 86400
        k1, n1 = share_within(planned, w); k2, n2 = share_within(allv, w)
        print(f'  {T:%a %Y-%m-%d %H:%MZ}  window {w:5.2f} d  planned {k1}/{n1} = {k1/n1:.2f}  all {k2}/{n2} = {k2/n2:.2f}')
    if a.created:
        T = ts(a.created); w = (deadline - T).total_seconds() / 86400
        k1, n1 = share_within(planned, w); k2, n2 = share_within(allv, w)
        print(f'\nOBSERVED creation {a.created}: window {w:.2f} d; planned {k1}/{n1}; all {k2}/{n2}')


if __name__ == '__main__':
    main()
