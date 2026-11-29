import csv, statistics as st, math, sys
src, out = sys.argv[1], sys.argv[2]
rows = list(csv.DictReader(open(src, encoding='utf-8')))
ck = {
 'SRF 16.09.2020 (gfs.bern W2, 2-10 Sep 2020)':'https://www.srf.ch/news/kampfjetbeschaffung/umfrage-zu-den-abstimmungen-stabiles-ja-fuer-neue-kampfjets',
 'SRF 16.09.2020 Jagdgesetz (gfs.bern W2, 2-10 Sep 2020)':'https://www.srf.ch/news/jagdgesetz/umfrage-zu-den-abstimmungen-knapper-nein-trend-jagdgesetz-droht-abschuss-an-der-urne',
 'SRF 16.09.2020 Kinderabzuege (gfs.bern W2, 2-10 Sep 2020)':'https://www.srf.ch/news/kinderabzuege/umfrage-zu-den-abstimmungen-kehrtwende-bei-den-kinderabzuegen-neu-ist-eine-mehrheit-dagegen',
 'SRF 16.09.2020 Vaterschaftsurlaub (gfs.bern W2, 2-10 Sep 2020)':'https://www.srf.ch/news/vaterschaftsurlaub/umfrage-zu-den-abstimmungen-deutliches-ja-zum-vaterschaftsurlaub',
}
def ckurl(s):
    if s in ck: return ck[s]
    return 'https://cockpit.gfsbern.ch/de/cockpit/' + s.split('cockpit ')[1] + '/'
with open(out, 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['vote_date','proposal (optional referendum, popular majority only)','gfsbern_W2_yes_pct','gfsbern_W2_no_pct','W2_two_way_yes_pct = yes/(yes+no)*100','official_result_yes_pct','shift_pp = result - W2_two_way','W2_source_url','official_result_source'])
    for r in rows:
        d = r['date'].replace('-','')
        w.writerow([r['date'], r['name'], r['w2_yes'], r['w2_no'], r['w2_two_way_yes'], r['result_yes'], r['shift_two_way'], ckurl(r['src']),
                    f'BFS OGD https://ogd-static.voteinfo-app.ch/v1/ogd/sd-t-17-02-{d}-eidgAbstimmung.json (jaStimmenInProzent), as compiled in swissvotes.ch dataset col volkja-proz'])
    tw = [float(r['shift_two_way']) for r in rows]
    m, s = st.mean(tw), st.stdev(tw)
    cur = 100*49/95
    proj = cur + m
    p = 0.5*(1+math.erf(((proj-50)/s)/math.sqrt(2)))
    need = 50 - cur
    cnt = sum(t > need for t in tw)
    w.writerow([])
    w.writerow(['SUMMARY'])
    w.writerow(['n_cases', len(tw)])
    w.writerow(['mean_shift_pp', round(m,2)]); w.writerow(['median_shift_pp', round(st.median(tw),2)]); w.writerow(['sd_shift_pp', round(s,2)])
    w.writerow(['2026-11-29 War Materiel Act W2 (fieldwork 4-11 Nov 2026)', 'yes 49', 'no 46', 'two-way', round(cur,2)])
    w.writerow(['projected_yes_pct = two-way + mean_shift', round(proj,2), 'band +/-1sd', round(proj-s,2), round(proj+s,2)])
    w.writerow(['P(yes>50) normal approx', round(p,3)])
    w.writerow(['shift needed for yes>50 (pp)', round(need,2), 'historical cases with shift above that', f'{cnt}/{len(tw)}'])
print(round(m,2), round(s,2), round(cur,2), round(proj,2), round(p,3), cnt)
