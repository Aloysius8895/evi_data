import csv,sys,statistics as st
sv=sys.argv[1]
L=[('584','Gripen',43),('595','Radio & TV Gesetz',41),('599','Zweite Gotthardröhre',54),('603','FPMG',55),('604','Asylgesetz',55),
('607','NDG',58),('611','USR III',45),('612','Energiegesetz',53),('615','Rentenreform',48),('619','Geldspielgesetz',55),
('625','Versicherungsdetektive',67),('627','AHV-Steuer-Vorlage',61),('628','Änderung Waffengesetz',57),('630','Diskriminierungsverbot',69),
('632','Jagdgesetz',49),('633','Kinderdrittbetr.',51),('634','Vaterschaftsurlaub',70),('635','Kampfjets',65),('639','E-ID-Gesetz',42),
('640','Handelsvertrag Indonesien',52),('643','Covid-19-Gesetz',69),('644','CO2-Gesetz',53),('645','PMT',63),('647','Ehe für alle',67),
('650','Covid-19-Gesetz',68),('653','Abschaffung Stempelsteuern',35),('654','Medienförderung',42),('655','Filmgesetz',52),
('656','Transplantationsgesetz',61),('657','Schengen Weiterentwicklung',64),('660','AHV-Bundesgesetz',55),('661','Verrechnungssteuer',40),
('663','Klimaschutzgesetz',56),('664','Verlängerung Covid-Gesetz',62),('670','Stromgesetz',64),('673','Autobahnausbau',49),
('674','Mietrecht Untermiete',46),('675','Mietrecht Eigenbedarf',41),('676','Efas',46),('679','E-ID-Gesetz',55),
('685','Individualbesteuerung (Bericht 08032026)',53),('687','Zivildienstgesetz (Bericht 14062026)',48)]
R={r['anr']:r for r in csv.DictReader(open(sv,encoding='utf-8-sig'),delimiter=';')}
D=[]
for a,n,l in L:
    r=R[a]; assert r['rechtsform']=='2',a
    y=float(r['volkja-proz']); D.append((a,r['datum'],n,l,y,round(y-l,2)))
for d in D: print(*d,sep=',')
def s(sel,nm,thr=1.0):
    e=[d[5] for d in sel]
    print(f'# {nm}: n={len(e)} mean {st.mean(e):+.2f} median {st.median(e):+.2f} sd {st.stdev(e):.2f}  e>+{thr}: {sum(x>thr for x in e)}  -> 49+mean={49+st.mean(e):.2f}; lw-winner==result-winner {sum((d[3]>50)==(d[4]>50) for d in sel)}/{len(sel)} (ties at 50 none)')
yr=lambda d:int(d[1][-4:])
s(D,'all 2014-2026'); s([d for d in D if d[0]>='632'],'2020-09..2026-06 (gfs window)'); s([d for d in D if yr(d)>=2022],'2022+'); s([d for d in D if yr(d)>=2024],'2024+')
s([d for d in D if 44<=d[3]<=54],'LW Ja 44..54 (close)')
s([d for d in D if 44<=d[3]<=54 and yr(d)>=2022],'close & 2022+')
