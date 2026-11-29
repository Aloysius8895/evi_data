"""Decision grid for the Nov-2026 IPCA >= 0.35% market.
Model: IPCA(m) ~ Focus median (last survey <= day 27 of m) + IPCA-15(m) + IPCA(m-1) + IPCA-15(m-1) + IPC-S month close (= IPC-Br, SGS 191) [+ Fipe Q4-Q2]
Fit 2016-01..2026-10, leave-one-out residuals -> P(IPCA >= 0.345).
Usage: python -I scripts/decision_grid.py [--focus 0.30] [--ipcs 0.38] [--fipe_q4 0.45]
 With no args prints grids over Focus and IPC-S values.
"""
import json,glob,sys,math,argparse
sys.stdout.reconfigure(encoding='utf-8')
import numpy as np
S='sources/'
ap=argparse.ArgumentParser(); ap.add_argument('--focus',type=float); ap.add_argument('--ipcs',type=float); ap.add_argument('--fipe_q4',type=float)
a=ap.parse_args()
def sidra(p): return {r['D3C']:float(r['V']) for r in json.load(open(sorted(glob.glob(S+p))[-1],encoding='utf-8'))[1:] if r['V'] not in ('-','...')}
def sgs(c): return {d['data'][6:]+d['data'][3:5]:float(d['valor']) for d in json.load(open(sorted(glob.glob(S+f'bcb_sgs{c}_*.json'))[-1]))}
A=sidra('sidra1737_ipca_headline_*.json'); B=sidra('sidra3065_ipca15_headline_*.json'); BR=sgs(191); M=sgs(7453)
fo={}
for r in json.load(open(sorted(glob.glob(S+'bcb_focus_monthly_ipca_hist_*.json'))[-1]))['value']:
    ref=r['DataReferencia']; fo.setdefault(ref[3:]+ref[:2],[]).append((r['Data'],r['Mediana']))
fd=sorted(glob.glob(S+'fipe_quadri_*/'))[-1]; F={}
for f in glob.glob(fd+'*.json'):
    for r in json.load(open(f,encoding='utf-8')): F[(f"{r['Ano']}{r['Mes']:02d}",r['Quadrissemana'])]=float(r['Geral'])
def prev(m):
    y,mm=int(m[:4]),int(m[4:])-1
    if mm==0:y-=1;mm=12
    return f'{y}{mm:02d}'
def f27(m):
    L=[x for x in fo.get(m,[]) if x[0]<=f'{m[:4]}-{m[4:]}-27']; return max(L)[1]
def ncdf(z): return 0.5*(1+math.erf(z/math.sqrt(2)))
T='202611'
base=lambda m,fv:[fv,B[m],A[prev(m)],B[prev(m)]]
models={'Focus27+IPCA15+lags':lambda m,fv,x,q:base(m,fv),
        'Focus27+IPCA15+lags+IPC-S':lambda m,fv,x,q:base(m,fv)+[x],
        'Focus27+IPCA15+lags+IPC-S+FipeQ4-Q2':lambda m,fv,x,q:base(m,fv)+[x,q]}
ms=[m for m in sorted(A) if '201601'<=m<T and prev(m) in B and m in B and m in BR and (m,4) in F]
fit={}
for name,fn in models.items():
    X=np.array([[1]+fn(m,f27(m),BR[m],F[(m,4)]-F[(m,2)]) for m in ms]); y=np.array([A[m] for m in ms])
    b,*_=np.linalg.lstsq(X,y,rcond=None); r=y-X@b; H=X@np.linalg.pinv(X.T@X)@X.T; loo=r/(1-np.diag(H))
    fit[name]=(fn,b,loo.std(ddof=1)); print(f'{name:38s} n={len(ms)} beta={np.round(b,3)} loo_sd={loo.std(ddof=1):.3f}')
def P(name,fv,x=None,q=None):
    fn,b,s=fit[name]; pred=float(np.dot(b,[1]+fn(T,fv,x,q))); return pred,1-ncdf((0.345-pred)/s)
print('Nov-2026 fixed inputs: IPCA-15',B[T],'IPCA Oct',A[prev(T)],'IPCA-15 Oct',B[prev(T)],'| Focus last published (<=11-19):',f27(T),'| Fipe Q2',F.get((T,2)))
if a.focus is not None:
    fv=a.focus
    print(f'\nFocus={fv}:',' pred=%.3f P=%.2f'%P('Focus27+IPCA15+lags',fv))
    if a.ipcs is not None:
        print(f'  +IPC-S={a.ipcs}:',' pred=%.3f P=%.2f'%P('Focus27+IPCA15+lags+IPC-S',fv,a.ipcs))
        if a.fipe_q4 is not None:
            q=a.fipe_q4-F[(T,2)]; print(f'  +Fipe Q4={a.fipe_q4}:',' pred=%.3f P=%.2f'%P('Focus27+IPCA15+lags+IPC-S+FipeQ4-Q2',fv,a.ipcs,q))
else:
    xs=[0.20,0.25,0.30,0.35,0.40,0.45,0.50,0.55,0.60]
    print('\nP(Yes) grid, rows Focus median (Nov-27 snapshot), cols IPC-S Nov close')
    print('focus | no-IPCS | '+' '.join(f'{x:.2f}' for x in xs))
    for fv in (0.24,0.27,0.30,0.33,0.36,0.38):
        p0=P('Focus27+IPCA15+lags',fv)[1]
        print(f'{fv:.2f}  |  {p0:.2f}   | '+' '.join(f'{P("Focus27+IPCA15+lags+IPC-S",fv,x)[1]:.2f}' for x in xs))

# Focus snapshot on day 4 of next month (published the following Monday, i.e. 2026-12-07 for Dec-4 data)
def fnext(m,day=4):
    y,mm=int(m[:4]),int(m[4:])+1
    if mm==13:y+=1;mm=1
    L=[x for x in fo.get(m,[]) if x[0]<=f'{y}-{mm:02d}-{day:02d}']; return max(L)[1]
X=np.array([[1,fnext(m)] for m in ms]); y=np.array([A[m] for m in ms]); b,*_=np.linalg.lstsq(X,y,rcond=None)
r=y-X@b; H=X@np.linalg.pinv(X.T@X)@X.T; s=(r/(1-np.diag(H))).std(ddof=1)
print(f'\nIPCA ~ Focus(day4 of m+1): beta={np.round(b,3)} loo_sd={s:.3f}; hit-rate of side vs 0.345 within |f-0.345|>=0.05: ',
      round(float(np.mean([(fnext(m)>=0.345)==(A[m]>=0.345) for m in ms if abs(fnext(m)-0.345)>=0.05])),2))
print('Focus Dec-4 median -> P(Yes): '+'  '.join(f'{f:.2f}:{1-ncdf((0.345-(b[0]+b[1]*f))/s):.2f}' for f in (0.25,0.28,0.30,0.32,0.34,0.36,0.38,0.40,0.42)))
