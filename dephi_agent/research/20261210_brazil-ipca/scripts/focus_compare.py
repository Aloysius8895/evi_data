"""Compare nowcast models with BCB Focus median (monthly IPCA) as benchmark, 2016-2026.
Focus snapshots: last survey date <= day 27 of month m (after IPCA-15, ~same info as now) and <= day 5 of m+1 (after IPC-S close, before IPCA).
Run: python -I scripts/focus_compare.py
"""
import json,glob,sys,math
sys.stdout.reconfigure(encoding='utf-8')
import numpy as np
S='sources/'
def sidra(p): return {r['D3C']:float(r['V']) for r in json.load(open(sorted(glob.glob(S+p))[-1],encoding='utf-8'))[1:] if r['V'] not in ('-','...')}
def sgs(c): return {d['data'][6:]+d['data'][3:5]:float(d['valor']) for d in json.load(open(sorted(glob.glob(S+f'bcb_sgs{c}_*.json'))[-1]))}
A=sidra('sidra1737_ipca_headline_*.json'); B=sidra('sidra3065_ipca15_headline_*.json'); M=sgs(7453); BR=sgs(191)
fo={}
for r in json.load(open(sorted(glob.glob(S+'bcb_focus_monthly_ipca_hist_*.json'))[-1]))['value']:
    ref=r['DataReferencia']; m=ref[3:]+ref[:2]
    fo.setdefault(m,[]).append((r['Data'],r['Mediana']))
def prev(m):
    y,mm=int(m[:4]),int(m[4:])-1
    if mm==0:y-=1;mm=12
    return f'{y}{mm:02d}'
def nxt(m):
    y,mm=int(m[:4]),int(m[4:])+1
    if mm==13:y+=1;mm=1
    return f'{y}{mm:02d}'
def snap(m,cut):
    L=[x for x in fo.get(m,[]) if x[0]<=cut]
    return max(L)[1] if L else None
def fit(fn,ms):
    X=np.array([[1]+fn(m) for m in ms]);y=np.array([A[m] for m in ms])
    b,*_=np.linalg.lstsq(X,y,rcond=None); r=y-X@b
    H=X@np.linalg.pinv(X.T@X)@X.T; return b, r/(1-np.diag(H))
F1=lambda m:[B[m],A[prev(m)],B[prev(m)],M[m]]
F2=lambda m:[B[m],A[prev(m)],B[prev(m)],BR[m]]
ms=[m for m in sorted(A) if '200701'<=m<'202611' and m in B and prev(m) in B and m in M and m in BR]
_,l1=fit(F1,ms); _,l2=fit(F2,ms)
L1=dict(zip(ms,l1)); L2=dict(zip(ms,l2))
rows=[]
for m in ms:
    if m<'201601': continue
    n=nxt(m)
    f27=snap(m,f'{m[:4]}-{m[4:]}-27'); f05=snap(m,f'{n[:4]}-{n[4:]}-05')
    if f27 is None or f05 is None: continue
    rows.append((m,A[m],f27,f05,A[m]-L1[m],A[m]-L2[m]))
R=np.array([[r[1],r[2],r[3],r[4],r[5]] for r in rows])
act=R[:,0]
for j,lab in ((1,'Focus median day27 (info ~ now)'),(2,'Focus median day5 next month'),(3,'model IPCA15+lags+IPC-M (LOO)'),(4,'model IPCA15+lags+IPC-S close (LOO)')):
    e=act-R[:,j]
    side=np.mean((R[:,j]>=0.345)==(act>=0.345))
    print(f'{lab:40s} n={len(e)} MAE={np.mean(np.abs(e)):.3f} RMSE={np.sqrt(np.mean(e**2)):.3f} bias={e.mean():+.3f}')
# combine: does model add info over focus day27?
X=np.column_stack([np.ones(len(R)),R[:,1],R[:,3]]); b,*_=np.linalg.lstsq(X,act,rcond=None); r=act-X@b
print('act ~ focus27 + modelIPCM: beta',b.round(3),'sd',r.std(ddof=3).round(3))
X=np.column_stack([np.ones(len(R)),R[:,1]]); b0,*_=np.linalg.lstsq(X,act,rcond=None); print('act ~ focus27: beta',b0.round(3),'sd',(act-X@b0).std(ddof=2).round(3))
print('Nov-2026: focus last (<=11-27):',snap('202611','2026-11-27'))

# Rolling out-of-sample (expanding window from 2007) for 2021-01..2026-10
def roll(fn,start='202101'):
    out={}
    for m in [x for x in ms if x>=start]:
        tr=[x for x in ms if x<m]
        X=np.array([[1]+fn(x) for x in tr]);y=np.array([A[x] for x in tr])
        b,*_=np.linalg.lstsq(X,y,rcond=None); out[m]=float(np.dot(b,[1]+fn(m)))
    return out
F0=lambda m:[B[m],A[prev(m)],B[prev(m)]]
R0,R1,R2=roll(F0),roll(F1),roll(F2)
print('\nRolling OOS 2021-01..2026-10:')
for lab,R in (('IPCA15+lags',R0),('+IPC-M',R1),('+IPC-S close',R2)):
    e=np.array([A[m]-R[m] for m in R]); print(f'  {lab:14s} n={len(e)} MAE={np.mean(np.abs(e)):.3f} RMSE={np.sqrt(np.mean(e**2)):.3f}')
fm=[m for m in R0 if snap(m,f'{m[:4]}-{m[4:]}-27') is not None]
for lab,cut in (('Focus day27',lambda m:f'{m[:4]}-{m[4:]}-27'),('Focus day5 next',lambda m:f'{nxt(m)[:4]}-{nxt(m)[4:]}-05')):
    e=np.array([A[m]-snap(m,cut(m)) for m in fm]); print(f'  {lab:14s} n={len(e)} MAE={np.mean(np.abs(e)):.3f} RMSE={np.sqrt(np.mean(e**2)):.3f}')
print('  last 12 months: month actual IPCA15 | pred lags, +IPCM, +IPCS | Focus d27, d5')
for m in sorted(R0)[-12:]:
    print('  ',m,A[m],B[m],'|',round(R0[m],2),round(R1[m],2),round(R2[m],2),'|',snap(m,f'{m[:4]}-{m[4:]}-27'),snap(m,f'{nxt(m)[:4]}-{nxt(m)[4:]}-05'))
