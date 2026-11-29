"""Backtest: November 2026 IPCA m/m nowcast from IPCA-15.
Inputs: SIDRA tables 1737 (IPCA, v63) and 3065 (IPCA-15, v355) saved in sources/.
Run: python -I scripts/backtest.py
"""
import json,sys,glob,math
sys.stdout.reconfigure(encoding='utf-8')
import numpy as np
S='sources/'
def ser(pat):
    f=sorted(glob.glob(S+pat))[-1]
    return {r['D3C']:float(r['V']) for r in json.load(open(f,encoding='utf-8'))[1:] if r['V'] not in ('-','...','X')}
A=ser('sidra1737_ipca_headline_*.json'); B=ser('sidra3065_ipca15_headline_*.json')
def prev(m):
    y,mm=int(m[:4]),int(m[4:]); mm-=1
    if mm==0: y-=1; mm=12
    return f'{y}{mm:02d}'
def norm_cdf(z): return 0.5*(1+math.erf(z/math.sqrt(2)))
target='202611'
for start in ('200701','201201','201701'):
    ms=[m for m in sorted(B) if m>=start and m in A and prev(m) in A and prev(m) in B and m<target]
    y=np.array([A[m] for m in ms])
    X1=np.column_stack([np.ones(len(ms)),[B[m] for m in ms]])
    X2=np.column_stack([np.ones(len(ms)),[B[m] for m in ms],[A[prev(m)] for m in ms],[B[prev(m)] for m in ms]])
    for name,X,x0 in (('IPCA15 only',X1,[1,B[target]]),('IPCA15+lagIPCA+lagIPCA15',X2,[1,B[target],A[prev(target)],B[prev(target)]])):
        beta,res,rk,sv=np.linalg.lstsq(X,y,rcond=None)
        r=y-X@beta; s=r.std(ddof=X.shape[1])
        pred=float(np.dot(beta,x0))
        # leave-one-out style: P(>=0.345) using normal residual
        p=1-norm_cdf((0.345-pred)/s)
        emp=np.mean(pred+r>=0.345)
        print(f'{start} n={len(ms)} {name}: beta={np.round(beta,3)} resid_sd={s:.3f} pred={pred:.3f} P_norm={p:.3f} P_emp={emp:.3f}')
    d=y-np.array([B[m] for m in ms])
    print(f'   simple diff IPCA-IPCA15: mean={d.mean():+.3f} sd={d.std(ddof=1):.3f} share(diff>=+0.125)={np.mean(d>=0.125):.3f}')
    nov=[m for m in ms if m.endswith('11')]
    print('   Novembers:',' '.join(f'{m[:4]}:{B[m]:.2f}->{A[m]:.2f}' for m in nov))
