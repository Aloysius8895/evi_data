"""Build the Zurich x Basel early-postal-turnout note for the 29 Nov 2026 Swiss federal vote.

Usage (from any directory):
  python -I build_j3.py               # offset 3 (J-3, 2026-11-26): the real run
  python -I build_j3.py --offset 4    # test on J-4 data (rule not applied, note always written)
  python -I build_j3.py --force-note  # write the note even if the J-3 rule says do not submit

What it does:
  1. Downloads fresh, for offsets k, k+1, k+2: the Zurich datastore SQL query (rows dated k days before
     each vote) and the Basel-Stadt filtered export (rows with Tage bis Urnengang = k); plus the full
     Zurich CSV (Last-Modified header, cross-check, suspect-row check) and the Basel metadata.
     Raw files go to sources/round3/<UTC stamp>_J<k>/.
  2. Stops with exit code 2 if either city has no 2026-11-29 reading at offset k yet.
  3. National turnout per federal vote day comes from sources/analysis_table.csv (column nat_max,
     built from the BFS files sd-t-17-02-<date>-eidgAbstimmung.json). Only those dates are used.
  4. Computes the composite index sqrt(Zurich x Basel), OLS fit, prediction, P(national >= 50) with a
     normal approximation, median-ratio projection, hit counts; the same for k+1 and k+2; single cities.
  5. Decision rule (only for k = 3): composite <= 42 SUBMIT; 42 < composite < 43.5 DO NOT SUBMIT;
     composite >= 43.5 DROP the No draft.
  6. Writes summary_J<k>.txt (raw folder) and, when the decision is SUBMIT or k != 3 or --force-note,
     ../../submissions/20261126_swiss-turnout/note_j<k>.txt.
"""
import argparse, csv, datetime as dt, io, json, math, os, statistics as st, sys, urllib.request

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
SUB = os.path.normpath(os.path.join(HERE, '..', '..', 'submissions', '20261126_swiss-turnout'))
VOTE = '2026-11-29'
UA = {'User-Agent': 'Mozilla/5.0 (research)'}
ZH_RES = '2583b3ba-62b5-4f96-a24c-b0ba8d73cc16'
ZH_CSV = 'https://data.stadt-zuerich.ch/dataset/politik_stimmbeteiligung-vor-urnengangen/download/stimmbeteiligung.csv'
BS_META = 'https://data.bs.ch/api/v2/catalog/datasets/100223'
GFS_NOV = 'https://www.gfsbern.ch/en/news/2-srg-trendumfrage-zur-eidg-abstimmung-vom-29-november-2026/'
GFS_SEP = 'https://www.gfsbern.ch/en/news/2nd-srg-trend-survey-on-the-federal-vote-of-27-september-2026/'


def zh_sql_url(k):
    return ('https://data.stadt-zuerich.ch/api/3/action/datastore_search_sql?sql=SELECT%20%22Abstimmungs_Datum%22'
            '%2C%22Aktualisierungs_Datum%22%2C%22Stimmbeteiligung_Prozent%22%20FROM%20%22' + ZH_RES +
            '%22%20WHERE%20%22Aktualisierungs_Datum%22%3A%3Adate%20%3D%20%22Abstimmungs_Datum%22%3A%3Adate%20-%20'
            + str(k) + '%20ORDER%20BY%20%22Abstimmungs_Datum%22')


def bs_url(k):
    return ('https://data.bs.ch/api/v2/catalog/datasets/100223/exports/csv?use_labels=true&where=tage_bis_urnengang%3D'
            + str(k) + '&order_by=datum_urnengang')


def fetch(url, path):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        body = r.read(); hdr = dict(r.headers); final = r.geturl()
    open(path, 'wb').write(body)
    return body, hdr, final


def ols(pts, x0):
    n = len(pts); xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    mx, my = st.mean(xs), st.mean(ys); sxx = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in pts) / sxx; a = my - b * mx
    sse = sum((y - a - b * x) ** 2 for x, y in pts); sst = sum((y - my) ** 2 for y in ys)
    s = math.sqrt(sse / (n - 2)); pred = a + b * x0
    se = s * math.sqrt(1 + 1 / n + (x0 - mx) ** 2 / sxx)
    return dict(a=a, b=b, s=s, r2=1 - sse / sst, pred=pred, p50=0.5 * math.erfc((50 - pred) / se / math.sqrt(2)))


def ratio_stats(pts, x0):
    need = 50.0 / x0; rat = [y / x for x, y in pts]
    return dict(need=need, med=st.median(rat), proj=x0 * st.median(rat), hits=sum(r >= need for r in rat), n=len(pts))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--offset', type=int, default=3)
    ap.add_argument('--force-note', action='store_true')
    ap.add_argument('--table', default=os.path.join(HERE, 'sources', 'analysis_table.csv'))
    ap.add_argument('--simulate', nargs=2, type=float, metavar=('ZH', 'BS'),
                    help='TEST ONLY: inject hypothetical 2026-11-29 readings at the offset if missing; note goes to the raw folder')
    args = ap.parse_args(); k = args.offset
    stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%MZ')
    raw = os.path.join(HERE, 'sources', 'round3', f'{stamp}_J{k}'); os.makedirs(raw, exist_ok=True)
    read_date = stamp[:4] + '-' + stamp[4:6] + '-' + stamp[6:8]

    nat = {}
    for r in csv.DictReader(open(args.table, encoding='utf-8')):
        if r['nat_max'] not in ('', 'None') and r['vote'] != VOTE:
            nat[r['vote']] = float(r['nat_max'])

    # downloads
    body, hdr, _ = fetch(ZH_CSV, os.path.join(raw, 'zh_full.csv'))
    zh_lastmod = hdr.get('Last-Modified', '?')
    zh_full = {}
    for r in csv.DictReader(io.StringIO(body.decode('utf-8-sig'))):
        zh_full.setdefault(r['Abstimmungs_Datum'], []).append((r['Aktualisierungs_Datum'], float(r['Stimmbeteiligung_Prozent'])))
    bmeta = json.loads(fetch(BS_META, os.path.join(raw, 'bs_meta.json'))[0])
    bs_processed = bmeta.get('dataset', bmeta)['metas']['default'].get('data_processed', '?')
    try:
        bs_processed = dt.datetime.fromisoformat(bs_processed).astimezone(dt.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
    except ValueError:
        pass
    ZH, BS = {}, {}
    for m in (k, k + 1, k + 2):
        b, _, final = fetch(zh_sql_url(m), os.path.join(raw, f'zh_sql_J{m}.json'))
        ZH[m] = {x['Abstimmungs_Datum']: (float(x['Stimmbeteiligung_Prozent']), x['Aktualisierungs_Datum'])
                 for x in json.loads(b)['result']['records']}
        b, _, _ = fetch(bs_url(m), os.path.join(raw, f'bs_J{m}.csv'))
        BS[m] = {x['Datum Urnengang']: (float(x['Stimmbeteiligung (%)']), x['Datum'], x)
                 for x in csv.DictReader(io.StringIO(b.decode('utf-8-sig')), delimiter=';')}
        for v, (val, d) in ZH[m].items():   # cross-check SQL against full CSV
            assert (d, val) in zh_full.get(v, []), f'SQL/CSV mismatch {v} {d}'

    out = []
    def say(s=''):
        out.append(s); print(s)

    simulated = False
    if args.simulate and (VOTE not in ZH[k] or VOTE not in BS[k]):
        d = (dt.date.fromisoformat(VOTE) - dt.timedelta(days=k)).isoformat()
        ZH[k][VOTE] = (args.simulate[0], d)
        BS[k][VOTE] = (args.simulate[1], d, {'Tag': 'SIMULATED', 'Datum': d, 'Eingang pro Tag': '?', 'Eingang kumuliert': '?',
                       'Stimmbeteiligung (%)': str(args.simulate[1]), 'Datum Urnengang': VOTE, 'Tage bis Urnengang': str(k)})
        simulated = True
        say(f'*** SIMULATED J-{k} readings: Zurich {args.simulate[0]}, Basel {args.simulate[1]} ***')
    if VOTE not in ZH[k] or VOTE not in BS[k]:
        say(f'NOT YET: J-{k} reading for {VOTE} missing (Zurich {VOTE in ZH[k]}, Basel {VOTE in BS[k]}). '
            f'Zurich Last-Modified {zh_lastmod}; Basel data_processed {bs_processed}.')
        open(os.path.join(raw, f'summary_J{k}.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
        sys.exit(2)

    def suspect(v, d, val):  # a reading not below a later (closer-to-vote) reading
        return any(d2 > d and v2 <= val for d2, v2 in zh_full.get(v, []))

    res = {}
    for m in (k, k + 1, k + 2):
        if VOTE not in ZH[m] or VOTE not in BS[m]:
            continue
        cz, cb = ZH[m][VOTE][0], BS[m][VOTE][0]; cg = math.sqrt(cz * cb)
        rows = [(v, ZH[m][v][0], BS[m][v][0], math.sqrt(ZH[m][v][0] * BS[m][v][0]), nat[v])
                for v in sorted(nat) if v in ZH[m] and v in BS[m]]
        sus = [f'{v} (row dated {ZH[m][v][1]}, {ZH[m][v][0]}%)' for v in sorted(nat)
               if v in ZH[m] and suspect(v, ZH[m][v][1], ZH[m][v][0])]
        r = dict(cz=cz, cb=cb, cg=cg, rows=rows, sus=sus,
                 zdate=ZH[m][VOTE][1], bdate=BS[m][VOTE][1], braw=BS[m][VOTE][2])
        for key, i, cur in (('comp', 3, cg), ('zh', 1, cz), ('bs', 2, cb)):
            pts = [(x[i], x[4]) for x in rows]
            r[key] = ols(pts, cur); r[key].update(ratio_stats(pts, cur))
            r[key]['hitlist'] = [x[0] for x in rows if x[4] / x[i] >= r[key]['need']]
        res[m] = r

    R = res[k]; c = R['comp']
    sep = [x for x in R['rows'] if x[0] == '2026-09-27'][0]
    if k == 3:
        decision = 'SUBMIT' if R['cg'] <= 42 else ('DO NOT SUBMIT' if R['cg'] < 43.5 else 'DROP the No draft')
    else:
        decision = f'TEST ONLY (rule defined for J-3); break-even index {50 / c["med"]:.2f} (median ratio), {(50 - c["a"]) / c["b"]:.2f} (OLS)'

    say(f'J-{k}  read {stamp}  Zurich Last-Modified {zh_lastmod}  Basel data_processed {bs_processed}')
    say(f'current: Zurich {R["cz"]} ({R["zdate"]}), Basel {R["cb"]:.2f} ({R["bdate"]}), composite {R["cg"]:.2f}; '
        f'27 Sep 2026 same offset: composite {sep[3]:.2f}, national {sep[4]:.2f}')
    say(f'composite n={len(R["rows"])}: OLS national = {c["a"]:.2f} + {c["b"]:.3f} x index, R2 {c["r2"]:.2f}, residual SD {c["s"]:.2f}, '
        f'pred {c["pred"]:.2f}, P(>=50) {c["p50"]:.2f}; median ratio {c["med"]:.4f} -> {c["proj"]:.2f}; need {c["need"]:.4f}; '
        f'hits {c["hits"]}/{c["n"]} {c["hitlist"]}')
    for m in (k + 1, k + 2):
        if m in res:
            q = res[m]['comp']
            say(f'  J-{m}: index {res[m]["cg"]:.2f}, median {q["proj"]:.2f}, OLS {q["pred"]:.2f}, P {q["p50"]:.2f}, hits {q["hits"]}/{q["n"]}'
                + (f'; Zurich rows not below a later reading: {res[m]["sus"]}' if res[m]['sus'] else ''))
    for m in (k, k + 1):
        if m in res:
            say(f'  single J-{m}: Zurich {res[m]["zh"]["proj"]:.2f} ({res[m]["zh"]["hits"]}/{res[m]["zh"]["n"]}, R2 {res[m]["zh"]["r2"]:.2f}); '
                f'Basel {res[m]["bs"]["proj"]:.2f} ({res[m]["bs"]["hits"]}/{res[m]["bs"]["n"]}, R2 {res[m]["bs"]["r2"]:.2f})')
    say(f'DECISION: {decision}')
    open(os.path.join(raw, f'summary_J{k}.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')

    if not (decision == 'SUBMIT' or k != 3 or args.force_note):
        print('note not written'); return
    note = make_note(k, R, res, sep, zh_lastmod, bs_processed, read_date)
    path = os.path.join(raw if simulated else SUB, f'note_j{k}{"_SIMULATED" if simulated else ""}.txt')
    open(path, 'w', encoding='utf-8').write(note)
    print(f'note written: {path} ({len(note)} chars)')
    print('links[]:', zh_sql_url(k)); print('links[]:', bs_url(k))


def make_note(k, R, res, sep, zh_lastmod, bs_processed, read_date):
    c = R['comp']; vd = dt.date.fromisoformat(VOTE)
    prev = [m for m in (k + 1, k + 2) if m in res]
    prev_txt_z = ', '.join(f'{res[m]["cz"]}% on {res[m]["zdate"]}' for m in prev)
    prev_txt_b = ', '.join(f'{res[m]["cb"]:.2f}% on {res[m]["bdate"]}' for m in prev)
    sep_d = (dt.date(2026, 9, 27) - dt.timedelta(days=k)).isoformat()
    dirn = 'No' if c['pred'] < 50 else 'Yes'
    braw = R['braw']
    brow = ';'.join([braw['Tag'], braw['Datum'], braw['Eingang pro Tag'], braw['Eingang kumuliert'],
                     braw['Stimmbeteiligung (%)'], braw['Datum Urnengang'], braw['Tage bis Urnengang']])
    L = []
    L.append(f'1) Fact: Postal-vote participation for the 29 November 2026 federal vote, {k} days before the vote '
             f'({R["zdate"]}): City of Zurich {R["cz"]}% (earlier: {prev_txt_z}); City of Basel {R["cb"]:.2f}% '
             f'(earlier: {prev_txt_b}). {k} days before the 27 September 2026 federal vote ({sep_d}) the readings were '
             f'Zurich {sep[1]}% and Basel {sep[2]:.2f}%; national turnout at that vote was {sep[4]:.2f}%.')
    L.append('')
    L.append('2) Source:')
    L.append(f'- Stadt Zürich, Stadtkanzlei, open dataset "Stimmbeteiligung in Prozent vor Urnengängen" (file Last-Modified '
             f'{zh_lastmod}), read {read_date}. Linked: datastore SQL query returning every row dated {k} days before a vote. '
             f'The result also lists vote days without a federal vote (municipal or cantonal ballots); the table below uses only the '
             f'federal vote days. Full history: {ZH_CSV} . Dataset text: "Vor Urnengängen informiert die Stadtkanzlei regelmässig '
             f'über den Stand der Stimmbeteiligung per brieflicher Abgabe." Row: "{VOTE},{R["cz"]},{R["zdate"]}".')
    L.append(f'- Kanton Basel-Stadt, Staatskanzlei, open dataset 100223 "Briefliche Stimmbeteiligung" ("zeigt die briefliche '
             f'Stimmbeteiligung der Urnengänge für die Stadt Basel"), data processed {bs_processed}, read {read_date}. Linked: export '
             f'filtered to "Tage bis Urnengang" = {k}. Row: "{brow}".')
    L.append(f'- National turnout of past votes: Federal Statistical Office (BFS), opendata.swiss dataset "Echtzeitdaten am '
             f'Abstimmungstag zu eidgenössischen Abstimmungsvorlagen", {len(R["rows"])} separate files, one per vote day, '
             f'https://ogd-static.voteinfo-app.ch/v1/ogd/sd-t-17-02-<YYYYMMDD>-eidgAbstimmung.json (e.g. ...-20260927-...), '
             f'field schweiz.vorlagen[].resultat.stimmbeteiligungInProzent, read 2026-11-26.')
    L.append('')
    L.append(f'3) Relevance: The market resolves on the Federal Chancellery\'s turnout figure for the 29 Nov 2026 vote published at '
             f'or before 2026-11-29T14:00Z: Yes if 50.0% or higher, No if below. The composite of the two cities\' readings {k} days '
             f'before the vote is {R["cg"]:.2f}, against {sep[3]:.2f} at the same point before the 27 Sep 2026 vote '
             f'({sep[4]:.2f}% national). Its fitted relation with national turnout over {len(R["rows"])} federal vote days gives '
             f'{c["pred"]:.1f}%. gfs.bern\'s second SRG survey for this vote (published 18.11.2026, {GFS_NOV}) reported '
             f'"Intended turnout at 52%"; its second survey for the 27 Sep 2026 vote (published 16.09.2026, {GFS_SEP}) reported '
             f'"Turnout intention at 49 percent", and national turnout was {sep[4]:.2f}%. This points toward {dirn}.')
    L.append('')
    L.append('4) Working:')
    L.append(f'Inputs: Zurich reading dated exactly {k} days before each federal vote day; Basel row with "Tage bis Urnengang" = {k}; '
             f'national turnout = highest per-object figure of the day in the BFS file. Federal vote days with both readings, '
             f'{R["rows"][0][0]} to {R["rows"][-1][0]} ({len(R["rows"])} days).')
    L.append(f'Index = sqrt(Zurich x Basel). Current index = sqrt({R["cz"]} x {R["cb"]:.2f}) = {R["cg"]:.2f}.')
    L.append('')
    L.append(f'vote day | Zurich J-{k} | Basel J-{k} | index | national | national/index')
    for v, z, b, g, n in R['rows']:
        L.append(f'{v} | {z} | {b:.2f} | {g:.2f} | {n:.2f} | {n / g:.4f}')
    L.append(f'{VOTE} | {R["cz"]} | {R["cb"]:.2f} | {R["cg"]:.2f} | ? | needs >= {c["need"]:.4f}')
    L.append('')
    L.append(f'Least squares over the {len(R["rows"])} days: national = {c["a"]:.2f} + {c["b"]:.3f} x index; R-squared {c["r2"]:.2f}; '
             f'residual standard deviation {c["s"]:.2f} points. At {R["cg"]:.2f} the fit gives {c["pred"]:.2f}%; prediction standard '
             f'error with a normal approximation gives P(national >= 50.0%) = {c["p50"]:.2f}.')
    L.append(f'Ratio method: 50.0 / {R["cg"]:.2f} = {c["need"]:.4f} is needed; median ratio {c["med"]:.4f} gives {c["proj"]:.2f}%; '
             f'ratio >= {c["need"]:.4f} on {c["hits"]} of {c["n"]} days ({", ".join(c["hitlist"]) or "none"}).')
    near = []
    for m in prev:
        q = res[m]['comp']; s = res[m]['sus']
        near.append(f'{m} days before ({res[m]["zdate"]}; index {res[m]["cg"]:.2f}): median ratio {q["proj"]:.2f}%, least squares '
                    f'{q["pred"]:.2f}%, {q["hits"]} of {q["n"]} days at or above the needed ratio'
                    + (f' (this set includes the Zurich reading for {"; ".join(s)}, which is not below a reading dated later for the same '
                       f'vote and may be misdated)' if s else ''))
    if near:
        L.append('Nearby days, same method: ' + '; '.join(near) + '.')
    sc = [f'{m} days before: Zurich {res[m]["zh"]["proj"]:.2f}% ({res[m]["zh"]["hits"]}/{res[m]["zh"]["n"]}), '
          f'Basel {res[m]["bs"]["proj"]:.2f}% ({res[m]["bs"]["hits"]}/{res[m]["bs"]["n"]})' for m in [k] + prev[:1]]
    L.append('Single-city median-ratio projections (days at or above the needed ratio): ' + '; '.join(sc) + '.')
    return '\n'.join(L) + '\n'


if __name__ == '__main__':
    main()
