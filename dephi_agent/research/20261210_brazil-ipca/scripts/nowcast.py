"""Nowcast Nov-2026 IPCA m/m from IPCA-15 (SIDRA 3065) + IPC-Fipe quadrissemanas (fipe.org.br).
Idea: IPC-Fipe Q2 window (16th-15th) ~ IPCA-15 window; Fipe Q4 (calendar month) ~ IPCA window.
So (Fipe Q_k - Fipe Q2) of the same month is a proxy for (IPCA - IPCA15).
Run: python -I scripts/nowcast.py [--q3 0.47] [--q4 X]
"""
import json,sys,glob,math,argparse,csv
sys.stdout.reconfigure(encoding='utf-8')
import numpy as np
S='sources/'
ap=argparse.ArgumentParser(); ap.add_argument('--q4',type=float); ap.add_argument('--q3',type=float); ap.add_argument('--start',default='200701'); ap.add_argument('--csv')
a=ap.parse_args()
def ser(pat):
    f=sorted(glob.glob(S+pat))[-1]
    return {r['D3C']:float(r['V']) for r in json.load(open(f,encoding='utf-8'))[1:] if r['V'] not in ('-','...','X')}
A=ser('sidra1737_ipca_headline_*.json'); B=ser('sidra3065_ipca15_headline_*.json')
fd=sorted(glob.glob(S+'fipe_quadri_*/'))[-1]
F={}
for f in glob.glob(fd+'*.json'):
    for r in json.load(open(f,encoding='utf-8')):
        F[(f"{r['Ano']}{r['Mes']:02d}",r['Quadrissemana'])]=float(r['Geral'])
def prev(m):
    y,mm=int(m[:4]),int(m[4:]); mm-=1
    if mm==0: y-=1; mm=12
    return f'{y}{mm:02d}'
T='202611'
if a.q3 is not None: F[(T,3)]=a.q3
if a.q4 is not None: F[(T,4)]=a.q4
def ncdf(z): return 0.5*(1+math.erf(z/math.sqrt(2)))
months=[m for m in sorted(B) if a.start<=m<T and m in A and prev(m) in A and prev(m) in B and all((m,k) in F for k in (2,3,4))]
y=np.array([A[m] for m in months])
def feats(m,k):
    base=[1,B[m],A[prev(m)],B[prev(m)]]
    if k: base.append(F[(m,k)]-F[(m,2)])
    return base
out=[]
for k,lab in ((0,'IPCA15+lags'),(3,'IPCA15+lags+(FipeQ3-Q2)'),(4,'IPCA15+lags+(FipeQ4-Q2)')):
    X=np.array([feats(m,k) for m in months])
    beta,*_=np.linalg.lstsq(X,y,rcond=None)
    r=y-X@beta; s=r.std(ddof=X.shape[1])
    # leave-one-out residuals
    H=X@np.linalg.pinv(X.T@X)@X.T; loo=r/(1-np.diag(H)); sl=loo.std(ddof=1)
    if (T,k) in F or k==0:
        x0=np.array(feats(T,k)); pred=float(x0@beta)
        p=1-ncdf((0.345-pred)/sl); pe=float(np.mean(pred+loo>=0.345))
        print(f'{lab:28s} n={len(months)} beta={np.round(beta,3)} sd={s:.3f} loo_sd={sl:.3f} pred={pred:.3f} P(>=0.35) normal={p:.2f} empirical={pe:.2f}')
        out.append((lab,pred,sl,p,pe))
    else:
        print(f'{lab:28s} n={len(months)} beta={np.round(beta,3)} sd={s:.3f} loo_sd={sl:.3f} (needs Fipe Q{k} for {T})')
print('Inputs for',T,': IPCA15',B[T],'IPCA prev',A[prev(T)],'IPCA15 prev',B[prev(T)],'Fipe Q1-Q4',[F.get((T,k)) for k in (1,2,3,4)])
# simple directional check: sign of (FipeQ3-Q2) vs sign of (IPCA-IPCA15)
d=np.array([F[(m,3)]-F[(m,2)] for m in months]); g=y-np.array([B[m] for m in months])
print('corr(FipeQ3-Q2, IPCA-IPCA15)=%.2f ; corr(FipeQ4-Q2, IPCA-IPCA15)=%.2f'%(np.corrcoef(d,g)[0,1],np.corrcoef([F[(m,4)]-F[(m,2)] for m in months],g)[0,1]))
if a.csv:
    with open(a.csv,'w',newline='',encoding='utf-8') as fh:
        w=csv.writer(fh); w.writerow(['month','ipca','ipca15','ipca_prev','ipca15_prev','fipe_q2','fipe_q3','fipe_q4','source'])
        for m in months+[T]:
            w.writerow([m,A.get(m,''),B[m],A[prev(m)],B[prev(m)],F.get((m,2),''),F.get((m,3),''),F.get((m,4),''),'IBGE SIDRA t1737 v63 / t3065 v355; Fipe IndicesConsulta-IPCPesquisa'])
