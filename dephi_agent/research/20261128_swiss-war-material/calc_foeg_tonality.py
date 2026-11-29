import csv,sys,statistics as st
fig1=sys.argv[1]; sv=sys.argv[2]; gfs=sys.argv[3]
# label -> anr mapping for authority proposals in fög Fig.1
M={'Velowege':'620','Sozialversicherungsrecht':'625','Steuerreform':'627','Waffenrichtlinie':'628',
'Antirassismus-Strafnorm':'630','Jagdgesetz':'632','Kinderabzüge':'633','Vaterschaftsurlaub':'634',
'Kampfflugzeuge':'635','E-ID-Gesetz (2021)':'639','Freihandel Indonesien':'640','Covid-19-Gesetz (Juni 21)':'643',
'CO2-Gesetz':'644','Terrorismusgesetz':'645','Ehe für alle':'647','Covid-19-Gesetz (Nov 21)':'650',
'Stempelabgaben':'653','Medienpaket':'654','Filmgesetz':'655','Transplantationsgesetz':'656','Finanzierung Frontex':'657',
'AHV-Reform':'660','Verrechnungssteuergesetz':'661','OECD Mindestbesteuerung':'662','Klimagesetz':'663',
'Covid-19-Gesetz (Juni 23)':'664','Stromgesetz':'670','BVG-Reform':'672','Ausbau Autobahnen':'673',
'Mietrecht Untermiete':'674','Mietrecht Eigenbedarf':'675','Efas Gesundheitsreform':'676',
'Abschaffung Eigenmietwert':'678','E-ID-Gesetz (2025)':'679','Bargeld-Initiative (Gegenvorschlag)':'682.2',
'Individualbesteuerung':'685','Zivildienstgesetz':'687'}
rows={}
for r in csv.DictReader(open(sv,encoding='utf-8-sig'),delimiter=';'): rows[r['anr']]=r
g={r['anr']:r for r in csv.DictReader(open(gfs,encoding='utf-8'))}
fig=[l.rstrip('\n').split('\t') for l in open(fig1,encoding='utf-8')]
data=[]
for k,lab,t,c in fig:
    if lab in M:
        a=M[lab]; r=rows[a]
        data.append(dict(anr=a,label=lab,ton=int(t),cnt=int(c),rf=r['rechtsform'],date=r['datum'],yes=float(r['volkja-proz']),
            svton=r['mediaton-tot'],gfs2=float(g[a]['w2_two_way_yes']) if a in g else None))
data.sort(key=lambda d:d['anr'])
print('anr,date,label,rechtsform,fog_fig1_tonality,fog_fig1_articles,swissvotes_mediaton_tot,result_yes,passed,gfs_w2_two_way_yes,result_minus_gfs')
for d in data:
    sh=round(d['yes']-d['gfs2'],2) if d['gfs2'] is not None else ''
    print(d['anr'],d['date'],d['label'],d['rf'],d['ton'],d['cnt'],d['svton'],d['yes'],int(d['yes']>50),d['gfs2'] if d['gfs2'] is not None else '',sh,sep=',')
def summ(sel,name):
    n=len(sel); p=sum(d['yes']>50 for d in sel)
    print(f'# {name}: n={n} passed={p} mean_yes={st.mean([d["yes"] for d in sel]):.2f}' if n else f'# {name}: n=0')
opt=[d for d in data if d['rf']=='2']
allb=data
for S,nm in ((opt,'optional'),(allb,'all authority')):
    summ(S,nm+' all'); summ([d for d in S if d['ton']<=0],nm+' ton<=0'); summ([d for d in S if d['ton']>0],nm+' ton>0')
    summ([d for d in S if -3<=d['ton']<=3],nm+' -3..+3'); summ([d for d in S if -5<=d['ton']<=5],nm+' -5..+5')
# regression yes on ton (optional)
def ols(x,y):
    mx,my=st.mean(x),st.mean(y); b=sum((a-mx)*(c-my) for a,c in zip(x,y))/sum((a-mx)**2 for a in x); a0=my-b*mx
    res=[c-(a0+b*a) for a,c in zip(x,y)]; sd=(sum(e*e for e in res)/(len(x)-2))**.5
    r=st.correlation(x,y); return a0,b,sd,r
a0,b,sd,r=ols([d['ton'] for d in opt],[d['yes'] for d in opt]); print(f'# OLS optional yes = {a0:.2f} + {b:.3f}*ton ; sd {sd:.2f}; r {r:.3f}; at -1 -> {a0-b:.2f}')
G=[d for d in opt if d['gfs2'] is not None]
a0,b,sd,r=ols([d['ton'] for d in G],[d['yes']-d['gfs2'] for d in G]); print(f'# gfs subset n={len(G)}: shift = {a0:.2f} + {b:.3f}*ton ; sd {sd:.2f}; r {r:.3f}; at -1 -> {a0-b:.2f}')
for nm,S in (('ton<=0',[d for d in G if d['ton']<=0]),('ton>0',[d for d in G if d['ton']>0]),('-5..5',[d for d in G if -5<=d['ton']<=5])):
    sh=[d['yes']-d['gfs2'] for d in S]; print(f'# gfs subset {nm}: n={len(S)} mean shift {st.mean(sh):.2f} sd {st.stdev(sh):.2f} min {min(sh):.2f} max {max(sh):.2f}; shift>-1.58: {sum(s>-1.58 for s in sh)}')
# multivariate: yes ~ gfs2 + ton
import itertools
X=[(1,d['gfs2'],d['ton']) for d in G]; Y=[d['yes'] for d in G]
# normal equations 3x3
A=[[sum(x[i]*x[j] for x in X) for j in range(3)] for i in range(3)]; B=[sum(x[i]*y for x,y in zip(X,Y)) for i in range(3)]
import copy
def solve(A,B):
    n=len(B); A=[row[:]+[B[i]] for i,row in enumerate(A)]
    for i in range(n):
        p=max(range(i,n),key=lambda k:abs(A[k][i])); A[i],A[p]=A[p],A[i]
        for k in range(n):
            if k!=i:
                f=A[k][i]/A[i][i]; A[k]=[a-f*c for a,c in zip(A[k],A[i])]
    return [A[i][n]/A[i][i] for i in range(n)]
c=solve(A,B); res=[y-sum(ci*xi for ci,xi in zip(c,x)) for x,y in zip(X,Y)]; sd=(sum(e*e for e in res)/(len(Y)-3))**.5
print(f'# yes = {c[0]:.2f} + {c[1]:.3f}*gfs2 + {c[2]:.3f}*ton ; sd {sd:.2f}; at gfs2=51.58, ton=-1 -> {c[0]+c[1]*51.58-c[2]:.2f}')
