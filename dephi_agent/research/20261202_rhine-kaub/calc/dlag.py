import sys,warnings
warnings.filterwarnings('ignore')
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np
df=pd.read_pickle('df.pkl')
# smooth hydropeaking noise with 6h centred mean for inputs
sm=df.rolling(6,center=True,min_periods=3).mean()
def design(base,lags,extra):
    X={}
    for L in lags: X[f'{base}_{L}']=sm[base].shift(L)
    for c,L in extra: X[f'{c}_{L}']=sm[c].shift(L)
    X=pd.DataFrame(X); X['c']=1.0
    return X
def fit(X,y,train=None,nonneg=True):
    d=pd.concat([X,y.rename('y')],axis=1).dropna()
    tr=d if train is None else d.loc[train]
    from scipy.optimize import nnls,lsq_linear
    A=tr.drop(columns='y').values; b=tr['y'].values
    lb=np.zeros(A.shape[1]); lb[-1]=-np.inf
    r=lsq_linear(A,b,bounds=(lb,np.inf))
    coef=pd.Series(r.x,index=X.columns)
    pred=(d.drop(columns='y')*coef).sum(axis=1)
    return coef,pred,d['y']
y=df['kaubQ']
for name,base,lags,extra in [
  ('Maxau distributed lag + Main','maxauQ',[24,30,36,42,48,54,60,72],[('mainQ',12)]),
  ('Maxau single lag 38 + Main','maxauQ',[38],[('mainQ',12)]),
  ('Worms distributed lag + Main','wormsQ',[6,10,14,18,22,28],[('mainQ',12)]),
  ('Worms single lag 14 + Main','wormsQ',[14],[('mainQ',12)]),
  ]:
    X=design(base,lags,extra)
    coef,pred,obs=fit(X,y)
    e=obs-pred
    print('==',name); print(coef.round(3).to_dict()); print(' in-sample rmse',round(float(np.sqrt((e**2).mean())),1),'m3/s; sum of lag weights',round(float(coef.iloc[:len(lags)].sum()),3))
    # split tests: train on first part, test on recession (11-25 12:00 onward) and vice versa
    for trn,tst,lab in [(slice('2026-10-28','2026-11-24 23:00'),slice('2026-11-25','2026-11-28 01:00'),'train<=11-24, test 11-25..28 (recession)'),
                        (slice('2026-11-12','2026-11-28 01:00'),slice('2026-10-31','2026-11-11 23:00'),'train>=11-12, test 10-31..11-11 (low flow)'),
                        (slice('2026-10-28','2026-11-20 23:00'),slice('2026-11-21','2026-11-28 01:00'),'train<=11-20, test 11-21..28 (peak+recession)')]:
        c2,p2,o2=fit(X,y,train=trn)
        e2=(o2-p2).loc[tst]
        print('  ',lab,': test rmse',round(float(np.sqrt((e2**2).mean())),1),'bias',round(float(e2.mean()),1),'-> in cm at 5.5 m3/s per cm: rmse',round(float(np.sqrt((e2**2).mean()))/5.5,1),'bias',round(float(e2.mean())/5.5,1))
    # last 48h residuals
    print('  last 24h mean residual (obs-pred):',round(float(e.iloc[-24:].mean()),1))
