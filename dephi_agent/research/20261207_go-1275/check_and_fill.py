"""Go 1.27.5 market: read the live state, apply the send rule, and write the note.

Loop use (prints one decision line; the loop stops on a line starting with SEND or
containing "check by hand"):
  python -I "c:/maven/Trading/Evidence Mining/dephi_agent/research/20261207_go-1275/check_and_fill.py"
Second run after a SEND ... CANDIDATE line, with the pot from entry-state:
  python -I ".../check_and_fill.py" --pot <judgementPotRemainingBaseUnits or USDC> [--yes-price 0.xx]

Reads (GitHub through the logged-in gh CLI; anonymous urllib only as a fallback, with a warning):
  1. GitHub API  repos/golang/go/milestones?state=all&per_page=100 (all pages)
  2. https://go.dev/doc/devel/release
  3. https://groups.google.com/g/golang-announce   (whole page searched for "1.27.5")
Raw copies go to sources/live_<UTC stamp>/.

Rules (method pre-review, review_preround.md, 2026-11-26):
  YES  both Go1.27.6 and Go1.26.13 exist, gopherbot, created within 10 min; later creation
       T <= 2026-11-30T23:59Z; now - T <= 3 h; nothing about 1.27.5 on golang-announce;
       judgment pot not below the last tracking/pots.csv snapshot at or before T
       (fallback 19.595942) and no lower snapshot after T.
  NO   (BORDERLINE 7.7, main session decides) neither milestone in the state=all list at a
       check at or after 2026-12-05T01:00Z; same announce/release checks; pot not below the
       last snapshot at or before 2026-12-04T17:00Z; --yes-price, if given, >= 0.35.
  Anything about 1.27.5 on golang-announce or go.dev, or Go1.27.5 milestone closed: DO NOT SEND
  either direction. Milestones created after 2026-11-30T23:59Z: no rule sends (WAIT).
Note and CSV are written only on SEND YES / SEND NO with --pot, to
  submissions/20261127_go-1275/note_final.txt and go_minor_release_milestone_leads_2024_2026.csv

Offline test:
  --offline --ms-all F --release-html F --announce-html F --now 2026-11-28T13:00:00Z
  [--pots-csv F] [--pot 19.595942] --out-dir <scratch dir>
"""
import argparse, csv, datetime as dt, html, json, os, re, shutil, subprocess, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)  # our own lead_analysis.py (python -I drops the script dir)
import lead_analysis as la

MARKET = '0xf640443d15af94932e1a7294c15312f0ad9e1136'
DEADLINE = la.ts('2026-12-08T23:59:00Z')          # resolution time
CUTOFF = la.ts('2026-12-07T23:59:00Z')            # evidence cutoff
SEND_MARGIN = dt.timedelta(minutes=30)            # time for entry-state / list / limits / claim
YES_T_MAX = la.ts('2026-11-30T23:59:00Z')         # review item 1: window >= 8.00 days
YES_MAX_AGE = dt.timedelta(hours=3)               # review item 4
NO_EARLIEST = la.ts('2026-12-05T01:00:00Z')       # review item 3
NO_POT_REF = la.ts('2026-12-04T17:00:00Z')        # pot reference for the NO case
NO_MIN_YES_PRICE = 0.35
POT_FALLBACK = 19.595942                          # last snapshot before this research (pots.csv 16:32Z)
SAMPLES = ['2024-01-01', '2025-01-01', '2026-01-01']
YES_MAIN_MIN, YES_ALL_MIN = 0.85, 0.80            # sanity: 2024+ planned share and min of 6 shares
NOTE_MAX = 1500                                   # review item 8
GH_CANDIDATES = [r'C:\Users\User\tools\gh\bin\gh.exe', 'gh']
API_ALL = 'https://api.github.com/repos/golang/go/milestones?state=all&per_page=100'
REL_URL = 'https://go.dev/doc/devel/release'
ANN_URL = 'https://groups.google.com/g/golang-announce'
XBUILD = '41b438ee44b14b78312cbb7b2e33fbfd5ae7b93c'
U606 = f'https://github.com/golang/build/blob/{XBUILD}/internal/relui/workflows.go#L606'
U93 = f'https://github.com/golang/build/blob/{XBUILD}/internal/task/milestones.go#L93'
SRC606 = os.path.join(HERE, 'sources', 'xbuild', 'workflows_41b438ee44b1_retrieved20261126.go.txt')
SRC93 = os.path.join(HERE, 'sources', 'xbuild', 'milestones_41b438ee44b1_retrieved20261126.go.txt')
WEBSITE_EG = 'b3dafd58, 2026-11-10 17:05Z'        # "internal/history: document Go 1.27.4 and Go 1.26.11"


class Stop(Exception):
    pass


LAST = {'msg': '', 'snap': None}


def say(msg):
    print(msg)
    LAST['msg'] = msg
    raise Stop


def prune_snapshot():
    """Routine WAIT: keep only the first raw snapshot of each UTC day (each one is about 2 MB)."""
    d = LAST['snap']
    if not d or not LAST['msg'].startswith('WAIT: next milestones not created yet'):
        return
    day = os.path.basename(d)[5:13]
    same_day = [x for x in os.listdir(os.path.dirname(d)) if x.startswith('live_' + day) and x != os.path.basename(d)]
    if same_day:
        shutil.rmtree(d, ignore_errors=True)


# ---------- fetching ----------
def gh_path():
    for c in GH_CANDIDATES:
        p = shutil.which(c) or (c if os.path.isfile(c) else None)
        if p:
            return p
    return None


def fetch_github_all(path_out):
    gh = gh_path()
    if gh:
        r = subprocess.run([gh, 'api', API_ALL.replace('https://api.github.com/', ''), '--paginate'],
                           capture_output=True, timeout=120)
        if r.returncode == 0:
            open(path_out, 'wb').write(r.stdout)
            return la.load(path_out), 'gh'
        print(f'WARNING: gh api failed ({r.stderr.decode(errors="replace").strip()[:120]}); falling back to anonymous API')
    else:
        print('WARNING: gh not found; falling back to anonymous GitHub API (60 calls/hour shared by this machine)')
    items, url = [], API_ALL
    while url:
        req = urllib.request.Request(url, headers={'User-Agent': 'evidence-research-script/1.0',
                                                   'Accept': 'application/vnd.github+json'})
        with urllib.request.urlopen(req, timeout=60) as resp:
            items += json.loads(resp.read().decode('utf-8'))
            m = re.search(r'<([^>]+)>;\s*rel="next"', resp.headers.get('Link', '') or '')
            url = m.group(1) if m else None
    json.dump(items, open(path_out, 'w', encoding='utf-8'))
    return items, 'anonymous'


def fetch_web(url, path_out):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=60) as r:
        if r.status != 200 or r.geturl() != url:
            raise RuntimeError(f'{url}: status {r.status}, final url {r.geturl()}')
        data = r.read()
    open(path_out, 'wb').write(data)
    return data.decode('utf-8', errors='replace')


# ---------- helpers ----------
def text_of(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s)))


def announce_subjects(s):
    t = html.unescape(re.sub(r'<[^>]+>', '\n', s))
    lines = [l.strip() for l in re.sub(r'\n\s*\n+', '\n', t).split('\n')]
    return [lines[i + 1] for i, l in enumerate(lines) if l == 'unread,' and i + 1 < len(lines)]


def pot_series(path):
    out = []
    if path and os.path.isfile(path):
        for r in csv.DictReader(open(path, encoding='utf-8')):
            if r.get('market', '').lower() == MARKET:
                out.append((la.ts(r['polled_at']), float(r['pot_usdc'])))
    return sorted(out)


def pot_check(series, ref, pot_arg):
    """Returns (baseline, problem or None)."""
    before = [v for t, v in series if t <= ref]
    base = before[-1] if before else POT_FALLBACK
    drops = [(t, v) for t, v in series if t > ref and v < base - 1e-6]
    if drops:
        return base, f'pots.csv shows the pot fell to {drops[0][1]:.6f} at {la.iso(drops[0][0])}, after {la.iso(ref)} (baseline {base:.6f})'
    if pot_arg is not None:
        pot = pot_arg / 1e6 if pot_arg > 1000 else pot_arg
        if pot < base - 1e-6:
            return base, f'entry-state pot {pot:.6f} is below baseline {base:.6f}'
    return base, None


def shares(rows, window, elapsed=0.0):
    out = {}
    for s in SAMPLES:
        sub = [r for r in rows if r['entry_merged_utc'] >= s]
        pl = [r['_lead'] for r in sub if r['out_of_band'] == 'no' and r['_lead'] > elapsed]
        al = [r['_lead'] for r in sub if r['_lead'] > elapsed]
        out[(s, 'planned')] = la.share_within(pl, window)
        out[(s, 'all')] = la.share_within(al, window)
    return out


def line_of(path, n, must):
    ln = open(path, encoding='utf-8').read().split('\n')[n - 1].strip()
    if must not in ln:
        say(f'DO NOT SEND: source line {n} of {os.path.basename(path)} changed; check by hand')
    return ln


def fmt(t):
    return t.strftime('%Y-%m-%d %H:%M')


def write_outputs(out_dir, note, first_row, rows, W):
    os.makedirs(out_dir, exist_ok=True)
    note_path = os.path.join(out_dir, 'note_final.txt')
    csv_path = os.path.join(out_dir, 'go_minor_release_milestone_leads_2024_2026.csv')
    open(note_path, 'w', encoding='utf-8', newline='\n').write(note + '\n')
    cols = ['record_type', 'read_utc', 'window_days_to_deadline', 'release', 'release_history_date',
            'release_weekday', 'entry_merged_utc', 'entry_merged_after_release_date_utc', 'next_milestones',
            'next_milestones_created_utc', 'creation_us_pacific', 'creation_weekday_us_pacific', 'creators',
            'lead_days_from_later_milestone', 'lead_le_window', 'days_since_previous_planned_entry',
            'out_of_band', 'website_commit_url', 'next_milestone_api_urls']
    main_rows = sorted([r for r in rows if r['in_main_sample'] == 'yes'], key=lambda r: r['entry_merged_utc'], reverse=True)
    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore')
        w.writeheader()
        w.writerow(first_row)
        for r in main_rows:
            w.writerow(dict(r, record_type='history', lead_le_window='yes' if r['_lead'] <= W else 'no'))
    return note_path, csv_path, len(main_rows)


# ---------- main ----------
def run(a):
    now = la.ts(a.now) if a.now else dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    print(f'check time {la.iso(now)}')
    if a.offline:
        ms_all = la.load(a.ms_all)
        rel = open(a.release_html, encoding='utf-8', errors='replace').read()
        ann = open(a.announce_html, encoding='utf-8', errors='replace').read()
        how = 'offline'
    else:
        d = os.path.join(HERE, 'sources', f'live_{now:%Y%m%dT%H%M%SZ}')
        LAST['snap'] = d
        os.makedirs(d, exist_ok=True)
        try:
            ms_all, how = fetch_github_all(os.path.join(d, 'milestones_all.json'))
            rel = fetch_web(REL_URL, os.path.join(d, 'release_history.html'))
            ann = fetch_web(ANN_URL, os.path.join(d, 'golang_announce_list.html'))
        except Exception as e:  # transient network trouble: keep polling
            say(f'WAIT: fetch failed ({type(e).__name__}: {str(e)[:120]}); retry next poll')
        print(f'raw copies saved in {d} (GitHub via {how})')

    # parse self-checks
    rt = text_of(rel)
    subj = announce_subjects(ann)
    by_title = {x['title']: x for x in ms_all}
    problems = []
    if 'go1.27.4 (released 2026-11-10)' not in rt:
        problems.append('release page: go1.27.4 line not found')
    if len(subj) < 10 or not any('Go 1.27.4 and Go 1.26.11 are released' in s for s in subj):
        problems.append(f'golang-announce: {len(subj)} subjects parsed')
    if 'Go1.27.5' not in by_title or len(ms_all) < 400:
        problems.append(f'milestones: {len(ms_all)} items, Go1.27.5 {"found" if "Go1.27.5" in by_title else "missing"}')
    if problems:
        say('DO NOT SEND: parse self-check failed (' + '; '.join(problems) + '); check by hand')

    m = re.search(r'go1\.27\.5\b[^.]{0,40}', rt)
    ann_lines = {l.strip() for l in html.unescape(re.sub(r'<[^>]+>', '\n', ann)).split('\n')}
    hits = sorted({mm.group(0) for l in ann_lines for mm in re.finditer(r'.{0,50}1\.27\.5\b.{0,50}', l)})[:3]
    m457 = by_title['Go1.27.5']
    n6, n13 = by_title.get('Go1.27.6'), by_title.get('Go1.26.13')
    print(f'release page go1.27.5: {m.group(0) if m else "none"}')
    print(f'golang-announce "1.27.5": {hits or "none"}')
    print(f'Go1.27.5 #{m457["number"]}: {m457["state"]} (open {m457["open_issues"]}, closed {m457["closed_issues"]})')
    for name, x in (('Go1.27.6', n6), ('Go1.26.13', n13)):
        print(f'{name}: ' + (f'#{x["number"]} {x["state"]} created {x["created_at"]} by {x["creator"]["login"]}' if x else 'absent (state=all)'))

    if now > CUTOFF - SEND_MARGIN:
        say('DO NOT SEND: past the evidence cutoff margin (2026-12-07 23:29 UTC); stop polling, check by hand')
    if m or m457['state'] == 'closed':
        say('DO NOT SEND: Go 1.27.5 is listed or its milestone is closed; stop polling, check by hand')
    if hits:
        say('DO NOT SEND (either direction): golang-announce mentions 1.27.5; stop polling, check by hand')

    rows = la.build_rows(os.path.join(HERE, 'sources', 'milestones_all_retrieved20261126.json'),
                         os.path.join(HERE, 'sources', 'website_history_release_go_commits_retrieved20261126.json'),
                         os.path.join(HERE, 'release_dates.csv'))
    main_rows = [r for r in rows if r['in_main_sample'] == 'yes']
    planned_rows = [r for r in main_rows if r['out_of_band'] == 'no']
    pl = sorted(r['_lead'] for r in planned_rows)
    pmed = (pl[len(pl) // 2] + pl[(len(pl) - 1) // 2]) / 2
    late = [r for r in main_rows if r['entry_merged_after_release_date_utc'] == 'yes']
    q606 = line_of(SRC606, 606, '"Pick milestones", milestone.FetchMilestones')
    q93 = line_of(SRC93, 93, 'uppercaseVersion(nextV), true)')
    series = pot_series(a.pots_csv)
    R = fmt(now)

    if n6 or n13:
        if not (n6 and n13):
            say('DO NOT SEND: only one of Go1.27.6 / Go1.26.13 exists; check by hand')
        c6, c13 = la.ts(n6['created_at']), la.ts(n13['created_at'])
        if not (n6['creator']['login'] == n13['creator']['login'] == 'gopherbot'
                and abs((c6 - c13).total_seconds()) <= la.PAIR_WINDOW_S):
            say('DO NOT SEND: next milestones are not a gopherbot pair created within 10 min; check by hand')
        T = max(c6, c13)
        if T > YES_T_MAX:
            say(f'WAIT: next milestones created {la.iso(T)}, after the YES limit 2026-11-30T23:59Z; '
                f'no rule sends on this market any more; stop polling, check by hand')
        age = now - T
        if age > YES_MAX_AGE:
            say(f'DO NOT SEND: milestones created {age.total_seconds() / 3600:.1f} h ago (> 3 h), signal is stale; check by hand')
        base, prob = pot_check(series, T, a.pot)
        if prob:
            say(f'DO NOT SEND: {prob}; check by hand')
        W = (DEADLINE - T).total_seconds() / 86400
        E = max(0.0, age.total_seconds() / 86400)
        sh = shares(rows, W, E)
        vals = [k / n for k, n in sh.values()]
        kp, np_ = sh[('2024-01-01', 'planned')]; ka, na = sh[('2024-01-01', 'all')]
        print(f'  window {W:.2f} d; shares {min(vals):.2f}-{max(vals):.2f}; 2024+ planned {kp}/{np_}, all {ka}/{na}')
        if kp / np_ < YES_MAIN_MIN or min(vals) < YES_ALL_MIN:
            say('DO NOT SEND: shares below the YES sanity thresholds; check by hand')
        wd = T.astimezone(la.PACIFIC).strftime('%a')
        group = ('Mon', 'Tue') if wd in ('Mon', 'Tue') else (wd,)
        label = {('Mon', 'Tue'): 'Monday or Tuesday', ('Fri',): 'Friday', ('Sat',): 'Saturday',
                 ('Sun',): 'Sunday', ('Wed',): 'Wednesday', ('Thu',): 'Thursday'}[group]
        g = [r['_lead'] for r in planned_rows if r['creation_weekday_us_pacific'] in group]
        if g:
            kg = sum(x <= W for x in g)
            wd_txt = (f' All {len(g)} planned starts on a US-Pacific {label} went live within {max(g):.2f} d.'
                      if kg == len(g) else
                      f' Of {len(g)} planned starts on a US-Pacific {label}, {kg} went live within {W:.2f} d.')
        else:
            wd_txt = f' No planned start since 2024 fell on a US-Pacific {label}.'
        link = f'https://api.github.com/repos/golang/go/milestones/{n6["number"]}'
        note = (
            f'Fact: The Go 1.27.5 release workflow started at {fmt(T)} UTC: gopherbot created milestones Go1.27.6 '
            f'(#{n6["number"]}) and Go1.26.13 (#{n13["number"]}) (read {R} UTC). Since 2024, {kp} of {np_} planned Go '
            f'minor releases went live on go.dev/doc/devel/release within {W:.2f} days of that step, the time left to '
            f'2026-12-08 23:59 UTC.\n\n'
            f'Source: {link}. golang/build workflows.go L606: `{q606}` ({U606}); milestones.go L93: `{q93}` ({U93}). '
            f'The history entry is added by a release-day CL to golang/website (e.g. {WEBSITE_EG}), and go.dev '
            f'redeploys on each submitted CL.\n\n'
            f'Relevance and direction: Yes needs a dated Go 1.27.5 entry on that page by 2026-12-08 23:59 UTC. '
            f'Points to Yes.\n\n'
            f'Working: lead = entry commit minus later milestone creation; planned since 2024 {pl[0]:.2f}-{pl[-1]:.2f} d '
            f'(median {pmed:.2f}); <= {W:.2f} d: planned {kp}/{np_}, all {ka}/{na}.{wd_txt} Against: {len(late)}/'
            f'{len(main_rows)} entries landed after 23:59 UTC of their listed date; Go 1.26.6 slipped 08-11 to 08-13. '
            f'Rows: attached CSV.')
        first = {'record_type': 'this_read', 'read_utc': la.iso(now), 'window_days_to_deadline': f'{W:.2f}',
                 'release': 'go1.27.5 + go1.26.12 (not listed at read)', 'next_milestones': 'Go1.27.6 + Go1.26.13',
                 'next_milestones_created_utc': f'{n6["created_at"]} + {n13["created_at"]}',
                 'creation_us_pacific': T.astimezone(la.PACIFIC).strftime('%Y-%m-%d %H:%M %Z'),
                 'creation_weekday_us_pacific': wd, 'creators': 'gopherbot',
                 'next_milestone_api_urls': f'{link} https://api.github.com/repos/golang/go/milestones/{n13["number"]}'}
        decision, tag = 'YES', 'SEND YES'
    else:
        if now < NO_EARLIEST:
            say('WAIT: next milestones not created yet; YES still possible until 2026-11-30T23:59Z, NO check from 2026-12-05T01:00Z')
        base, prob = pot_check(series, NO_POT_REF, a.pot)
        if prob:
            say(f'DO NOT SEND: {prob}; check by hand')
        if a.yes_price is not None and a.yes_price < NO_MIN_YES_PRICE:
            say(f'DO NOT SEND: Yes price {a.yes_price:.2f} < {NO_MIN_YES_PRICE}; check by hand')
        W = (DEADLINE - now).total_seconds() / 86400
        sh = shares(rows, W)
        kp, np_ = sh[('2024-01-01', 'planned')]; ka, na = sh[('2024-01-01', 'all')]
        tue = [r for r in main_rows if r['release_weekday'] == 'Tue']
        tue_min = min(r['_lead'] for r in tue)
        by_fri = all(dt.date.fromisoformat(r['creation_us_pacific'][:10]) <= dt.date.fromisoformat(r['release_history_date']) - dt.timedelta(days=4) for r in tue)
        short = sorted(planned_rows, key=lambda r: r['_lead'])[:3]
        short_txt = ', '.join(f'{r["release"].split(" + ")[0]} {r["_lead"]:.2f}' for r in short)
        oob = sorted([r for r in main_rows if r['out_of_band'] == 'yes'], key=lambda r: r['_lead'])
        oob_txt = ', '.join(f'{r["release"].split(" + ")[0]} {r["_lead"]:.2f}' for r in oob)
        y23 = [r for r in rows if r['in_main_sample'] == 'no' and r['out_of_band'] == 'no' and r['_lead'] < 2]
        y23_txt = (f'in 2023 {len(y23)} planned releases went live ' + ' and '.join(f'{r["_lead"]:.2f}' for r in y23)
                   + ' d after creation (' + ', '.join(r['release'].split(' + ')[0] for r in y23) + ')')
        local = now.astimezone(la.PACIFIC)
        link = API_ALL
        note = (
            f'Fact: At {R} UTC ({local:%a %H:%M} US-Pacific) the GitHub API has no Go1.27.6 or Go1.26.13 milestone, so '
            f'the step that creates them when the Go 1.27.5 release workflow starts has not run; golang-announce and '
            f'go.dev/doc/devel/release show no Go 1.27.5. Each of the {len(tue)} Tuesday releases since 2024 had its '
            f'milestones created >= {tue_min:.2f} days earlier{" (by the preceding Friday)" if by_fri else ""}; '
            f'2026-12-08, a Tuesday, is {W:.2f} days away.\n\n'
            f'Source: {link}. golang/build workflows.go L606: `{q606}` ({U606}); milestones.go L93: `{q93}` ({U93}).\n\n'
            f'Relevance and direction: Yes needs a dated Go 1.27.5 entry on go.dev/doc/devel/release by 2026-12-08 '
            f'23:59 UTC. Points to No.\n\n'
            f'Working: lead = website entry commit minus later milestone creation; since 2024, <= {W:.2f} d: planned '
            f'{kp}/{np_}, all {ka}/{na}. Shortest planned (d): {short_txt}; out-of-band: {oob_txt}. Against: '
            f'{y23_txt}. Rows: attached CSV.')
        first = {'record_type': 'this_read', 'read_utc': la.iso(now), 'window_days_to_deadline': f'{W:.2f}',
                 'release': 'go1.27.5 + go1.26.12 (not listed at read)',
                 'next_milestones': 'Go1.27.6 + Go1.26.13: absent from state=all list',
                 'next_milestone_api_urls': API_ALL}
        decision, tag = 'NO', 'SEND NO (BORDERLINE 7.7 — main session decides)'
        if a.yes_price is None:
            print('  reminder: NO also needs the current Yes price >= 0.35 (pass --yes-price)')

    if len(note) > NOTE_MAX:
        say(f'DO NOT SEND: note is {len(note)} chars (> {NOTE_MAX}); check by hand')
    if '{' in note or '}' in note:
        say('DO NOT SEND: unfilled placeholder in note; check by hand')
    if a.pot is None:
        say(f'{tag} CANDIDATE: pot unchecked; run entry-state, then rerun with --pot <judgementPotRemainingBaseUnits> '
            f'(baseline {base:.6f}) to write note_final.txt')
    note_path, csv_path, n = write_outputs(a.out_dir, note, first, rows, W)
    print(f'{tag}: note {len(note)} chars -> {note_path}')
    print(f'attachment -> {csv_path} (1 this_read row + {n} history rows, newest first)')
    print(f'link -> {link}')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    ap.add_argument('--offline', action='store_true')
    ap.add_argument('--ms-all'); ap.add_argument('--release-html'); ap.add_argument('--announce-html')
    ap.add_argument('--now')
    ap.add_argument('--pot', type=float, help='entry-state judgementPotRemainingBaseUnits (or USDC)')
    ap.add_argument('--yes-price', type=float, help='current Yes price, NO case only')
    ap.add_argument('--pots-csv', default=os.path.join(HERE, '..', '..', 'tracking', 'pots.csv'))
    ap.add_argument('--out-dir', default=os.path.join(HERE, '..', '..', 'submissions', '20261127_go-1275'))
    a = ap.parse_args()
    try:
        run(a)
    except Stop:
        pass
    prune_snapshot()


if __name__ == '__main__':
    main()
