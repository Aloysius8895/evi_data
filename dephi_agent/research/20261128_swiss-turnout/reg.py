import csv,sys,math,statistics as st
sys.stdout.reconfigure(encoding='utf-8')
rows=list(csv.DictReader(open(sys.argv[1],encoding='utf-8')))
def f(x): return float(x) if x not in ('',None,'None') else None
for key,cur in [('zh_city_J4',39.6),('ge_canton_J4',30.3)]:
    pts=[(f(r[key]),f(r['nat_max'])) for r in rows if f(r[key]) and f(r['nat_max'])]
    n=len(pts); xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    mx,my=st.mean(xs),st.mean(ys)
    b=sum((x-mx)*(y-my) for x,y in pts)/sum((x-mx)**2 for x in xs); a=my-b*mx
    res=[y-(a+b*x) for x,y in pts]; s=math.sqrt(sum(e*e for e in res)/(n-2))
    pred=a+b*cur; se=s*math.sqrt(1+1/n+(cur-mx)**2/sum((x-mx)**2 for x in xs))
    z=(50-pred)/se; p=0.5*math.erfc(z/math.sqrt(2))
    print(f'{key}: n={n} nat = {a:.2f} + {b:.3f}*x ; resid sd {s:.2f}; pred {pred:.2f} se {se:.2f}; P(>=50) normal approx {p:.3f}')
    # ratio model LOO
    rat=[y/x for x,y in pts]; m=st.mean(rat); sd=st.stdev(rat)
    print(f'   ratio mean {m:.4f} sd {sd:.4f}; proj {cur*m:.2f}; P(ratio>={50/cur:.4f}) normal approx {0.5*math.erfc(((50/cur)-m)/sd/math.sqrt(2)):.3f}')
# combined geomean
pts=[(math.sqrt(f(r['zh_city_J4'])*f(r['ge_canton_J4'])),f(r['nat_max']),r['vote']) for r in rows if f(r['zh_city_J4']) and f(r['ge_canton_J4']) and f(r['nat_max'])]
cur=math.sqrt(39.6*30.3); need=50/cur
print(f'\ncombined geomean current {cur:.2f}, need ratio {need:.4f}')
for x,y,v in pts: print(f'   {v} gm {x:.2f} nat {y:.2f} ratio {y/x:.4f} {"HIT" if y/x>=need else ""} proj {cur*y/x:.2f}')
rat=[y/x for x,y,v in pts]; print(f'   n={len(pts)} median proj {cur*st.median(rat):.2f}; hits {sum(r>=need for r in rat)}')
