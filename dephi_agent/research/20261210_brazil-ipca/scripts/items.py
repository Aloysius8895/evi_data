import json,sys,glob
sys.stdout.reconfigure(encoding='utf-8')
def load(pat, vvar, wvar):
    f=sorted(glob.glob(pat))[-1]
    d=json.load(open(f,encoding='utf-8'))[1:]
    t={}
    for r in d:
        t.setdefault(r['D4N'],{}).setdefault(r['D3C'],{})[r['D2C']]=r['V']
    return t
def num(x):
    try: return float(x)
    except: return None
if __name__=='__main__':
    which=sys.argv[1]; m=sys.argv[2]; prevm=sys.argv[3]
    if which=='15': t=load('sidra7062_ipca15_allitems_last14_*.json','355','357'); v,w='355','357'
    else: t=load('sidra7060_ipca_allitems_last14_*.json','63','66'); v,w='63','66'
    rows=[]
    for name,ms in t.items():
        # contribution = var * weight(prev month weight) /100 ; IBGE weight given for the month is the weight used
        a=ms.get(m,{}); var=num(a.get(v)); wt=num(a.get(w))
        if var is None or wt is None: continue
        rows.append((var*wt/100,name,var,wt))
    rows.sort()
    sub=[r for r in rows if r[1][:1].isdigit() and len(r[1].split('.')[0])>=7]
    print('subitems',len(sub))
    for r in sub[:15]+[None]+sub[-20:]:
        if r is None: print('...'); continue
        print(f'{r[0]:+.4f} {r[2]:+7.2f} {r[3]:7.4f} {r[1]}')
