import openpyxl,sys,csv,statistics as st
xl,mg,fe=sys.argv[1:4]
M={m:i+1 for i,m in enumerate(['January','February','March','April','May','June','July','August','September','October','November','December'])}
wb=openpyxl.load_workbook(xl,read_only=True,data_only=True)
def series(sheet,col_name):
    rows=list(wb[sheet].iter_rows(values_only=True))
    hdr=rows[4]; print(sheet,hdr[:4])
    c=[i for i,h in enumerate(hdr) if h and col_name.lower() in str(h).lower()][0]
    out={}
    for r in rows[5:]:
        if r[0] and r[1] and str(r[1]).replace(' [p]','') in M and isinstance(r[c],(int,float)): out[(int(r[0]),M[str(r[1]).replace(' [p]','')])]=r[c]
    return out
br=series('9a','Seasonally adjusted')
bl=series('11a','Seasonally adjusted')
print('bricks last', sorted(br)[-3:], [br[k] for k in sorted(br)[-3:]])
print('blocks last', sorted(bl)[-3:], [bl[k] for k in sorted(bl)[-3:]])
# ONS construction index
rows=list(csv.reader(open(mg,encoding='utf8')))
hdr=rows[0]; ci=hdr.index('Construction (Index 1dp) :CVM SA'); gi=hdr.index([h for h in hdr if h.startswith('Monthly GDP (Index')][0]) if any(h.startswith('Monthly GDP (Index') for h in hdr) else 1
con={}; 
MM={m[:3].upper():i for m,i in M.items()}
for r in rows:
    p=r[0].split()
    if len(p)==2 and p[1] in MM and p[0].isdigit():
        try: con[(int(p[0]),MM[p[1]])]=float(r[ci])
        except: pass
fem={}
for r in csv.DictReader(open(fe,encoding='utf8')):
    y,m=r['period'].split(); fem[(int(y),MM[m.upper()])]=float(r['first_estimate_mom']) if r['first_estimate_mom'] else None
def mom(s,k):
    y,m=k; pk=(y,m-1) if m>1 else (y-1,12)
    return 100*(s[k]/s[pk]-1) if k in s and pk in s else None
def corr(x,y):
    mx,my=st.mean(x),st.mean(y); sx=sum((a-mx)**2 for a in x)**.5; sy=sum((b-my)**2 for b in y)**.5
    return sum((a-mx)*(b-my) for a,b in zip(x,y))/sx/sy
def ok(k): return not (2020<=k[0]<=2021 or (k[0]==2022 and k[1]<=3))
for name,s in (('bricks',br),('blocks',bl)):
  for tname,t in (('ONS construction latest m/m',con),):
    ks=[k for k in sorted(s) if ok(k) and mom(s,k) is not None and mom(t,k) is not None]
    x=[mom(s,k) for k in ks]; y=[mom(t,k) for k in ks]
    b=corr(x,y)*st.pstdev(y)/st.pstdev(x)
    print(name,tname,'n',len(ks),'corr %.2f slope %.3f'%(corr(x,y),b), 'sd x %.1f sd y %.2f'%(st.pstdev(x),st.pstdev(y)))
  ks=[k for k in sorted(s) if ok(k) and k>=(2018,5) and mom(s,k) is not None and fem.get(k) is not None]
  x=[mom(s,k) for k in ks]; y=[fem[k] for k in ks]
  print(name,'vs GDP first est n',len(ks),'corr %.2f'%corr(x,y))
  print(name,'recent m/m',[(k,round(mom(s,k),1)) for k in sorted(s)[-6:]])
print('construction recent', [(k,round(mom(con,k),1)) for k in sorted(con)[-6:]])
print('--- subsamples blocks vs construction')
for lo,hi in (((2018,1),(2019,12)),((2022,4),(2026,9)),((2024,1),(2026,9))):
    ks=[k for k in sorted(bl) if lo<=k<=hi and mom(bl,k) is not None and mom(con,k) is not None]
    x=[mom(bl,k) for k in ks]; y=[mom(con,k) for k in ks]
    print(lo,hi,'n',len(ks),'corr %.2f slope %.3f'%(corr(x,y),corr(x,y)*st.pstdev(y)/st.pstdev(x)))
# combined bricks+blocks
ks=[k for k in sorted(bl) if ok(k) and mom(bl,k) is not None and mom(br,k) is not None and mom(con,k) is not None]
x=[(mom(bl,k)+mom(br,k))/2 for k in ks]; y=[mom(con,k) for k in ks]
print('avg bricks+blocks corr %.2f'%corr(x,y))
# lagged: does Sep construction strong + blocks Oct?
