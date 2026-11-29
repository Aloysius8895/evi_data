"""Recompute Norris-vs-Russell state after the Qatar GP (or any added race).
Usage: python -I after_session.py <norris_qatar_pos|NC> <russell_qatar_pos|NC>
Reads sources/season/season_rows.json (21 GPs to Las Vegas). Positions -> standard 2026 points (no fastest-lap point).
Prints: new points, countback, for each Russell Abu Dhabi finish the worst Norris finish that still gives Yes,
and P(Yes) under three resampling pools of the 21 2026 GP results. Writes sources/after_qatar_<n>_<r>.csv"""
import json,sys,os,itertools,csv
sys.stdout.reconfigure(encoding="utf-8")
H=os.path.dirname(os.path.abspath(__file__))
PTS={1:25,2:18,3:15,4:12,5:10,6:8,7:6,8:4,9:2,10:1}
def pp(x): return int(x) if str(x).isdigit() else 99
rows=json.load(open(os.path.join(H,'sources','season','season_rows.json')))
order=['australia','china','japan','miami','canada','monaco','barcelona-catalunya','austria','great-britain','belgium','hungary','netherlands','italy','spain','azerbaijan','bahrain','singapore','united-states','mexico','brazil','las-vegas']
race={}
for r in rows:
    if r['kind']!='race-result': continue
    pos=r['pos']
    if r['gp']=='belgium' and r['driver']=='George Russell': pos='NC'
    race.setdefault(r['gp'],{})[r['driver']]=(pp(pos),PTS.get(pp(pos),0))
N=[race[g]['Lando Norris'] for g in order]; R=[race[g]['George Russell'] for g in order]
TOTAL_N,TOTAL_R=264,264   # formula1.com standings read 2026-11-28 01:30 UTC
qn,qr=pp(sys.argv[1]),pp(sys.argv[2])
N2=N+[(qn,PTS.get(qn,0))]; R2=R+[(qr,PTS.get(qr,0))]
tn=TOTAL_N+PTS.get(qn,0); tr=TOTAL_R+PTS.get(qr,0)
def cb(l): return tuple(sum(1 for p,_ in l if p==k) for k in range(1,23))
cn,cr=cb(N2),cb(R2)
print(f"After Qatar: Norris {tn}, Russell {tr}, gap N-R {tn-tr}; countback P1..P5 Norris {cn[:5]} Russell {cr[:5]}")
def yes(pn,pr):
    a=tn+PTS.get(pn,0); b=tr+PTS.get(pr,0)
    if a!=b: return a>b
    x=list(cn); y=list(cr)
    if pn<=22: x[pn-1]+=1
    if pr<=22: y[pr-1]+=1
    return tuple(x)>tuple(y)
print("Russell AD finish -> worst Norris AD finish that gives Yes (None = impossible):")
need={}
for pr in list(range(1,23))+[99]:
    ok=[pn for pn in list(range(1,23))+[99] if pn!=pr and yes(pn,pr)]
    need[pr]=max(ok) if ok else None
    print('  R', 'NC' if pr==99 else pr, '-> N', ('NC' if need[pr]==99 else need[pr]))
pairs=list(zip(N2,R2))
pools={'joint_all22':pairs,'joint_last8':pairs[-8:],'independent_all22':[(a,b) for a in N2 for b in R2]}
res={}
for k,p in pools.items():
    v=[yes(a[0],b[0]) for a,b in p if a[0]!=b[0] or a[0]==99]
    res[k]=sum(v)/len(v); print(f"P(Yes) pool {k}: {res[k]:.3f} (n={len(v)})")
out=os.path.join(H,'sources',f"after_qatar_{sys.argv[1]}_{sys.argv[2]}.csv")
with open(out,'w',newline='') as f:
    w=csv.writer(f); w.writerow(['item','value','source'])
    w.writerow(['norris_points_after_qatar',tn,'formula1.com standings 264 + Qatar race points'])
    w.writerow(['russell_points_after_qatar',tr,'formula1.com standings 264 + Qatar race points'])
    w.writerow(['norris_countback_P1_P5',' '.join(map(str,cn[:5])),'formula1.com 2026 race results'])
    w.writerow(['russell_countback_P1_P5',' '.join(map(str,cr[:5])),'formula1.com 2026 race results'])
    for pr,v in need.items(): w.writerow([f'russell_AD_{"NC" if pr==99 else pr}_norris_needs_at_worst',('NC' if v==99 else v),'computed, FIA Section A A2.1.4.c + A2.2'])
    for k,v in res.items(): w.writerow([f'p_yes_{k}',round(v,3),'computed resample of formula1.com 2026 GP results'])
print('wrote',out)
