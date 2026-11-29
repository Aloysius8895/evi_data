import sys,warnings; warnings.filterwarnings('ignore'); sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd, numpy as np
px=pd.read_csv('worms_w_px.csv'); px['t']=pd.to_datetime(px['t'],utc=True,format='mixed'); px=px.set_index('t').sort_index()
def at(col,ts):
    s=px[col].dropna(); ts=pd.Timestamp(ts)
    return float(np.interp(ts.as_unit('ns').value, s.index.as_unit('ns').asi8, s.values))
# Worms rating from Pegelonline W/Q pairs (30 d)
wr=[(-20,392),(-10,423),(0,453),(10,484),(20,515),(30,546),(40,578),(50,609),(60,642),(70,677),(80,713),(90,752),(95,773),(100,795),(105,818),(110,841),(115,865),(120,890),(125,915),(130,941),(140,994),(150,1050)]
wq=lambda w: float(np.interp(w,[a for a,b in wr],[b for a,b in wr]))
# Kaub rating (Pegelonline W/Q pairs)
kr=[(90,837),(95,862),(100,888),(105,914),(110,940),(115,967),(120,995),(125,1020),(130,1050),(135,1080),(140,1110),(145,1140),(150,1170),(155,1200),(160,1230)]
kw=lambda q: float(np.interp(q,[b for a,b in kr],[a for a,b in kr]))
target=pd.Timestamp('2026-12-03T12:00Z'); lag=pd.Timedelta(hours=14)
rows=[]
for col in ['tend','band_lo','band_hi','scen']:
    w=at(col,target-lag); q=wq(w)
    for main,res in [(100,20),(120,20),(85,0),(140,40)]:
        kq=q+main+res; rows.append(dict(worms_series=col,worms_time_utc=str(target-lag),worms_W_cm=round(w,1),worms_Q=round(q),main_Q=main,resid=res,kaub_Q=round(kq),kaub_W_cm=round(kw(kq),1)))
df=pd.DataFrame(rows); print(df.to_string(index=False))
df.to_csv(sys.argv[1],index=False)
