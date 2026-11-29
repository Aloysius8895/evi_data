import csv, statistics as st, math, sys
sv = sys.argv[1]; out = sys.argv[2]
rows = {r['anr']: r for r in csv.DictReader(open(sv, encoding='utf-8-sig'), delimiter=';')}
# anr, vote date, short name, W2 yes, W2 no, W2 fieldwork/publication, source
data = [
 ('632','2020-09-27','Jagdgesetz',46,48,'SRF 16.09.2020 Jagdgesetz (gfs.bern W2, 2-10 Sep 2020)'),
 ('633','2020-09-27','Kinderabzuege (DBG)',43,52,'SRF 16.09.2020 Kinderabzuege (gfs.bern W2, 2-10 Sep 2020)'),
 ('634','2020-09-27','Vaterschaftsurlaub (EOG)',61,35,'SRF 16.09.2020 Vaterschaftsurlaub (gfs.bern W2, 2-10 Sep 2020)'),
 ('635','2020-09-27','Kampfjets (Bundesbeschluss Beschaffung neuer Kampfflugzeuge)',56,40,'SRF 16.09.2020 (gfs.bern W2, 2-10 Sep 2020)'),
 ('639','2021-03-07','E-ID-Gesetz (2021)',42,54,'gfs.bern cockpit srg_trend_032021-2'),
 ('640','2021-03-07','Freihandelsabkommen Indonesien',52,41,'gfs.bern cockpit srg_trend_032021-2'),
 ('643','2021-06-13','Covid-19-Gesetz',64,32,'gfs.bern cockpit srg_trend_032021-3-2'),
 ('644','2021-06-13','CO2-Gesetz',54,43,'gfs.bern cockpit srg_trend_032021-3-2'),
 ('645','2021-06-13','PMT Terrorismus-Gesetz',62,32,'gfs.bern cockpit srg_trend_032021-3-2'),
 ('647','2021-09-26','Ehe fuer alle',63,35,'gfs.bern cockpit srg_trend_26092021-2'),
 ('650','2021-11-28','Covid-19-Gesetz (Aenderung)',61,38,'gfs.bern cockpit srg_trend_28112021-2'),
 ('653','2022-02-13','Stempelabgaben',39,53,'gfs.bern cockpit srg_trend_13022022_w2'),
 ('654','2022-02-13','Medienpaket',46,49,'gfs.bern cockpit srg_trend_13022022_w2'),
 ('655','2022-05-15','Filmgesetz',56,41,'gfs.bern cockpit srg_trend_15052022-w2'),
 ('656','2022-05-15','Transplantationsgesetz',61,37,'gfs.bern cockpit srg_trend_15052022-w2'),
 ('657','2022-05-15','Frontex',69,25,'gfs.bern cockpit srg_trend_15052022-w2'),
 ('660','2022-09-25','AHV 21 (AHVG)',59,38,'gfs.bern cockpit srg_trend_25092022_w2'),
 ('661','2022-09-25','Verrechnungssteuergesetz',47,44,'gfs.bern cockpit srg_trend_25092022_w2'),
 ('663','2023-06-18','Klimagesetz',63,36,'gfs.bern cockpit srg_trend_18062023-w2'),
 ('664','2023-06-18','Covid-19-Gesetz (5. Revision)',67,31,'gfs.bern cockpit srg_trend_18062023-w2'),
 ('670','2024-06-09','Stromgesetz',73,24,'gfs.bern cockpit srg_trend_09062024_w2-2-d'),
 ('672','2024-09-22','BVG-Reform',42,51,'gfs.bern cockpit trend_w2_2292024'),
 ('673','2024-11-24','Autobahnausbau',47,51,'gfs.bern cockpit trend_w2_24112024'),
 ('674','2024-11-24','Mietrecht Untermiete',50,47,'gfs.bern cockpit trend_w2_24112024'),
 ('675','2024-11-24','Mietrecht Eigenbedarf',44,53,'gfs.bern cockpit trend_w2_24112024'),
 ('676','2024-11-24','EFAS',54,37,'gfs.bern cockpit trend_w2_24112024'),
 ('679','2025-09-28','E-ID-Gesetz (2025)',59,38,'gfs.bern cockpit trend_w2_28092025-2'),
 ('685','2026-03-08','Individualbesteuerung',52,44,'gfs.bern cockpit trend_w2_08032026-2-2'),
 ('687','2026-06-14','Zivildienstgesetz',48,46,'gfs.bern cockpit trend_w2_14062026-2'),
]
recs=[]
for anr,d,name,y,n,src in data:
    r=rows[anr]; res=float(r['volkja-proz']); assert r['rechtsform']=='2', (anr, r['rechtsform'])
    two=100*y/(y+n)
    recs.append(dict(anr=anr,date=d,name=name,w2_yes=y,w2_no=n,w2_undecided=100-y-n,w2_two_way_yes=round(two,2),
        result_yes=res,shift_raw=round(res-y,2),shift_two_way=round(res-two,2),
        w2_winner='Yes' if y>n else 'No',result_winner='Yes' if res>50 else 'No',src=src,
        result_src='swissvotes.ch dataset (BK/BFS official result), col volkja-proz'))
def summ(lab, xs):
    m=st.mean(xs); s=st.stdev(xs); return f"{lab}: n={len(xs)} mean={m:+.2f} median={st.median(xs):+.2f} sd={s:.2f} min={min(xs):+.2f} max={max(xs):+.2f}"
raw=[r['shift_raw'] for r in recs]; tw=[r['shift_two_way'] for r in recs]
print(summ('shift raw (result - W2 yes)',raw)); print(summ('shift two-way (result - W2 yes/(yes+no))',tw))
agree=sum(r['w2_winner']==r['result_winner'] for r in recs); print('W2 leader = result winner:',agree,'/',len(recs))
# current
y,n=49,46; two=100*y/(y+n); print(f'current W2 two-way yes = {two:.2f}')
m=st.mean(tw); s=st.stdev(tw); proj=two+m
z=(proj-50)/s; p=0.5*(1+math.erf(z/math.sqrt(2)))
print(f'projection two-way: {proj:.2f} +/- {s:.2f} (1sd); P(yes>50) normal = {p:.3f}')
need=50-two; cnt=sum(t>need for t in tw); print(f'empirical: shift needed > {need:+.2f}; cases with shift above that: {cnt}/{len(tw)}')
m2=st.mean(raw); s2=st.stdev(raw); proj2=y+m2; z2=(proj2-50)/s2; p2=0.5*(1+math.erf(z2/math.sqrt(2)))
print(f'projection raw: {proj2:.2f} +/- {s2:.2f}; P(yes>50) = {p2:.3f}; empirical raw shift > {50-y:+.0f}: {sum(t>50-y for t in raw)}/{len(raw)}')
# close cases: W2 yes within 45-55 two-way
close=[r for r in recs if 45<=r['w2_two_way_yes']<=56]
print('close cases (two-way 45-56):')
for r in close: print('  ',r['date'],r['name'],r['w2_yes'],r['w2_no'],r['w2_two_way_yes'],'->',r['result_yes'],f"{r['shift_two_way']:+.2f}")
ct=[r['shift_two_way'] for r in close]; print(summ('close two-way',ct))
with open(out,'w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=list(recs[0].keys())); w.writeheader(); w.writerows(recs)
for r in recs: print(r['date'],r['name'][:30].ljust(30),r['w2_yes'],r['w2_no'],r['w2_two_way_yes'],r['result_yes'],f"{r['shift_raw']:+.2f}",f"{r['shift_two_way']:+.2f}")
