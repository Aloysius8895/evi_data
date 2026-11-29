import json,re,sys,io,datetime as dt,csv
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
r=json.load(open(sys.argv[1],encoding='utf-8'))
ERA={'平成':1988,'令和':2018}
def jd(s):
    m=re.match(r'(平成|令和)(元|\d+)年(\d+)月(\d+)日',s.replace(' ','') if s else '')
    if not m: return None
    y=1 if m.group(2)=='元' else int(m.group(2))
    return dt.date(ERA[m.group(1)]+y,int(m.group(3)),int(m.group(4)))
# session start/end from koho list (sangiin)
SE={163:('2005-09-21','2005-11-01'),165:('2006-09-26','2006-12-19'),168:('2007-09-10','2008-01-15'),170:('2008-09-24','2008-12-25'),
173:('2009-10-26','2009-12-04'),176:('2010-10-01','2010-12-03'),179:('2011-10-20','2011-12-09'),185:('2013-10-15','2013-12-08'),
192:('2016-09-26','2016-12-17'),195:('2017-11-01','2017-12-09'),197:('2018-10-24','2018-12-10'),200:('2019-10-04','2019-12-09'),
203:('2020-10-26','2020-12-05'),207:('2021-12-06','2021-12-21'),210:('2022-10-03','2022-12-10'),212:('2023-10-20','2023-12-13'),
216:('2024-11-28','2024-12-24'),219:('2025-10-21','2025-12-17')}
out=[]
for x in r:
    s=x['session']; st,en=[dt.date.fromisoformat(v) for v in SE[s]]
    d=jd(x.get('s_date',''))
    ok=d is not None and st<=d<=en and x.get('s_result','') in ('可決','修正','修正議決')
    out.append(dict(session=s,end=en.isoformat(),id=x['id'],name=x['name'],senki=x.get('senki',''),h_date=str(jd(x.get('h_date',''))),s_date=str(d),s_result=x.get('s_result',''),s_mode=x.get('s_mode',''),days_before_end=(en-d).days if d else '',passed_in_session=ok))
w=csv.DictWriter(open(sys.argv[2],'w',newline='',encoding='utf-8'),fieldnames=list(out[0].keys()));w.writeheader();w.writerows(out)
P=[o for o in out if o['passed_in_session']]
print('results seen:',sorted(set(o['s_result'] for o in out)))
print('modes:',sorted(set(o['s_mode'] for o in out)))
def stats(L,lab):
    n=len(L); k=sum(1 for o in L if o['days_before_end']<=2)
    print(f'{lab}: n={n}, passed in final 3 days (end-2..end) = {k} ({k/n*100:.0f}%)' if n else lab+': none')
stats(P,'all passed 閣法')
stats([o for o in P if o['s_mode']=='多数'],'contested (多数)')
stats([o for o in P if o['s_mode']=='多数' and o['senki']=='衆先議'],'contested, 衆先議')
# per session: last contested Sangiin plenary date
print()
for s in SE:
    L=[o for o in P if o['session']==s and o['s_mode']=='多数']
    if not L: print(s,SE[s][1],'no contested'); continue
    last=max(L,key=lambda o:o['s_date'])
    k=sum(1 for o in L if o['days_before_end']<=2)
    print(s,'end',SE[s][1],dt.date.fromisoformat(SE[s][1]).strftime('%a'),'contested',len(L),'final3d',k,'| last contested',last['s_date'],'(-%sd)'%last['days_before_end'],last['name'][:40])
