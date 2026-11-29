"""Nowcast Nov-2026 IPCA m/m. Compares feature sets (OLS, leave-one-out residuals).
Sources (all in sources/):
  IBGE SIDRA t1737 v63 (IPCA m/m), t3065 v355 (IPCA-15 m/m)
  BCB SGS 7453 (IPC-M, FGV, window 21st->20th), SGS 191 (IPC-Br/IPC-DI, FGV calendar month = IPC-S month close)
  Fipe IndicesConsulta-IPCPesquisa (IPC-Fipe quadrissemanas; Q4 = calendar month)
Usage: python -I scripts/nowcast2.py [--ipcs X] [--fipe_q4 X] [--fipe_q3 X] [--start 200701] [--csv out.csv]
"""
import json,sys,glob,math,argparse,csv
sys.stdout.reconfigure(encoding='utf-8')
import numpy as np
S='sources/'
ap=argparse.ArgumentParser()
ap.add_argument('--ipcs',type=float,help='FGV IPC-S November 2026 month close (= IPC-Br) when published')
ap.add_argument('--fipe_q4',type=float); ap.add_argument('--fipe_q3',type=float)
ap.add_argument('--start',default='200701'); ap.add_argument('--csv'); ap.add_argument('--thr',type=float,default=0.345)
a=ap.parse_args()
def sidra(pat):
    f=sorted(glob.glob(S+pat))[-1]
    return {r['D3C']:float(r['V']) for r in json.load(open(f,encoding='utf-8'))[1:] if r['V'] not in ('-','...','X')}
def sgs(code):
    f=sorted(glob.glob(S+f'bcb_sgs{code}_*.json'))[-1]
    return {d['data'][6:]+d['data'][3:5]:float(d['valor']) for d in json.load(open(f))}
A=sidra('sidra1737_ipca_headline_*.json'); B=sidra('sidra3065_ipca15_headline_*.json')
M=sgs(7453); BR=sgs(191)
fd=sorted(glob.glob(S+'fipe_quadri_*/'))[-1]; F={}
for f in glob.glob(fd+'*.json'):
    for r in json.load(open(f,encoding='utf-8')): F[(f"{r['Ano']}{r['Mes']:02d}",r['Quadrissemana'])]=float(r['Geral'])
T='202611'
if a.ipcs is not None: BR[T]=a.ipcs
if a.fipe_q4 is not None: F[(T,4)]=a.fipe_q4
if a.fipe_q3 is not None: F[(T,3)]=a.fipe_q3
def prev(m):
    y,mm=int(m[:4]),int(m[4:])-1
    if mm==0: y-=1; mm=12
    return f'{y}{mm:02d}'
def ncdf(z): return 0.5*(1+math.erf(z/math.sqrt(2)))
FEATS={
 'lags':      lambda m:[B[m],A[prev(m)],B[prev(m)]],
 'lags+IPCM': lambda m:[B[m],A[prev(m)],B[prev(m)],M[m]],
 'lags+IPCM+FipeQ3-Q2': lambda m:[B[m],A[prev(m)],B[prev(m)],M[m],F[(m,3)]-F[(m,2)]],
 'lags+IPCBr(IPC-S close)': lambda m:[B[m],A[prev(m)],B[prev(m)],BR[m]],
 'lags+IPCM+IPCBr': lambda m:[B[m],A[prev(m)],B[prev(m)],M[m],BR[m]],
 'lags+IPCM+FipeQ4-Q2': lambda m:[B[m],A[prev(m)],B[prev(m)],M[m],F[(m,4)]-F[(m,2)]],
 'lags+IPCM+IPCBr+FipeQ4-Q2': lambda m:[B[m],A[prev(m)],B[prev(m)],M[m],BR[m],F[(m,4)]-F[(m,2)]],
}
res={}
for name,fn in FEATS.items():
    ms=[]
    for m in sorted(A):
        if not (a.start<=m<T): continue
        try: fn(m); ms.append(m)
        except KeyError: pass
    X=np.array([[1]+fn(m) for m in ms]); y=np.array([A[m] for m in ms])
    beta,*_=np.linalg.lstsq(X,y,rcond=None); r=y-X@beta
    H=X@np.linalg.pinv(X.T@X)@X.T; loo=r/(1-np.diag(H)); sl=loo.std(ddof=1)
    mae=np.mean(np.abs(loo))
    # out-of-sample hit rate on threshold side, for months with actual near threshold
    try: x0=np.array([1]+fn(T)); pred=float(x0@beta)
    except KeyError: pred=None
    line=f'{name:28s} n={len(ms)} beta={np.round(beta,3)} loo_sd={sl:.3f} loo_mae={mae:.3f}'
    if pred is not None:
        p=1-ncdf((a.thr-pred)/sl); pe=float(np.mean(pred+loo>=a.thr))
        line+=f' pred={pred:.3f} P(>=0.35): normal={p:.2f} emp={pe:.2f}'
        res[name]=(pred,sl,p,pe)
    else: line+=' (Nov-2026 input not yet published)'
    print(line)
print('Nov-2026 inputs: IPCA-15',B[T],'| IPCA Oct',A[prev(T)],'| IPCA-15 Oct',B[prev(T)],'| IPC-M Nov',M.get(T),'| IPC-Br Nov',BR.get(T),'| Fipe Q1..Q4',[F.get((T,k)) for k in (1,2,3,4)])
if a.csv:
    with open(a.csv,'w',newline='',encoding='utf-8') as fh:
        w=csv.writer(fh); w.writerow(['month','ipca_mm','ipca15_mm','ipc_m_fgv','ipc_br_fgv','fipe_q2','fipe_q3','fipe_q4'])
        for m in sorted(B):
            if m>=a.start: w.writerow([m,A.get(m,''),B[m],M.get(m,''),BR.get(m,''),F.get((m,2),''),F.get((m,3),''),F.get((m,4),'')])
