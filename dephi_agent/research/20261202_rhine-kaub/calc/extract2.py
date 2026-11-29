"""Extract curves from an HVZ BW forecast GIF (pixel reading).
usage: extract2.py file.gif ymin ymax [out.csv]
ymin/ymax = axis values at the bottom/top frame line (read from the tick labels by eye)."""
import sys,warnings
warnings.filterwarnings('ignore')
sys.stdout.reconfigure(encoding='utf-8')
from PIL import Image
import numpy as np, pandas as pd
from datetime import datetime,timedelta
def extract(fn,ymin,ymax,t0='2026-11-25T00:00:00+01:00',days=14):
    a=np.array(Image.open(fn).convert('RGB')).astype(int); H,W,_=a.shape
    black=(a.sum(axis=2)==0)
    rows=[y for y in range(H) if black[y].sum()>400]
    cols=[x for x in range(W) if black[:,x].sum()>300]
    top,bot=rows[1],rows[2]; left,right=cols[1],cols[2]
    t0=datetime.fromisoformat(t0)
    val=lambda y: ymin+(bot-y)*(ymax-ymin)/(bot-top)
    tim=lambda x: t0+timedelta(hours=(x-left)*days*24/(right-left))
    is_=lambda c: (a[:,:,0]==c[0])&(a[:,:,1]==c[1])&(a[:,:,2]==c[2])
    blue=is_((0,0,200)); red=is_((200,0,0)); orange=is_((248,184,0)); fill=is_((248,248,232))
    inner=black[top+1:bot,left+1:right]
    # dotted grid rows/cols: many black pixels spread across the whole width/height
    grid_rows=set(top+1+y for y in range(inner.shape[0]) if inner[y].sum()>0.2*inner.shape[1])
    grid_cols=set(left+1+x for x in range(inner.shape[1]) if inner[:,x].sum()>0.2*inner.shape[0])
    # forecast region starts where the fill/orange starts
    xs_f=[x for x in range(left+1,right) if fill[top+1:bot,x].sum()>0]
    x_start=min(xs_f) if xs_f else right
    out=[]
    for x in range(left+1,right):
        r={'x':x,'t':tim(x)}
        yf=np.where(fill[top+1:bot,x])[0]+top+1
        if len(yf):
            # band limits = thin orange lines just outside the fill
            r['band_hi']=val(yf.min()-1); r['band_lo']=val(yf.max()+1)
            lo,hi=yf.min()-25,yf.max()+25
        else: lo,hi=top+1,bot
        yb=np.where(blue[top+1:bot,x])[0]+top+1
        if x<x_start+3 and len(yb):
            # drop legend sample: keep the largest contiguous cluster nearest the bottom
            r['obs']=val(yb.max()- (0 if len(yb)==1 else 1))
        yr=np.where(red[top+1:bot,x])[0]+top+1
        yr=yr[(yr>=lo)&(yr<=hi)] if len(yf) else yr[yr>130]
        if len(yr): r['fc']=val(yr.mean())
        yo=np.where(orange[top+1:bot,x])[0]+top+1
        yo=yo[(yo>=lo)&(yo<=hi)]
        if len(yo) and len(yf):
            runs=[];s=p=yo[0]
            for y in yo[1:]:
                if y!=p+1: runs.append((s,p)); s=y
                p=y
            runs.append((s,p))
            cand=[(s,e) for s,e in runs if e-s+1>=2 and s>yf.min()-1 and e<yf.max()+1]
            if cand:
                s,e=max(cand,key=lambda z:z[1]-z[0]); r['tend']=val((s+e)/2)
        if x>=x_start and x not in grid_cols:
            yk=np.where(black[top+1:bot,x])[0]+top+1
            yk=np.array([y for y in yk if y not in grid_rows and lo<=y<=hi])
            if len(yk) and yk.max()-yk.min()<=4: r['scen']=val(yk.mean())
        out.append(r)
    df=pd.DataFrame(out).set_index('t'); df.index=pd.DatetimeIndex(df.index)
    for c in ('obs','fc','tend','band_lo','band_hi','scen'):
        if c not in df: df[c]=np.nan
    return df[['x','obs','fc','tend','band_lo','band_hi','scen']],(left,right,top,bot)
if __name__=='__main__':
    fn=sys.argv[1]; ymin=float(sys.argv[2]); ymax=float(sys.argv[3])
    df,fr=extract(fn,ymin,ymax)
    print(fn,'frame',fr,'value per px',round((ymax-ymin)/(fr[3]-fr[2]),3),'hours per px',round(14*24/(fr[1]-fr[0]),3))
    g=df.drop(columns='x').resample('6h').mean()
    g['scen']=df['scen'].resample('6h').median()
    pd.set_option('display.width',200)
    print(g.loc['2026-11-27 12:00':'2026-12-05 00:00'].round(1).to_string())
    if len(sys.argv)>4: df.to_csv(sys.argv[4])
