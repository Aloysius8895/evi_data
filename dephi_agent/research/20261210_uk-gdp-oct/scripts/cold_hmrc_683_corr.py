import openpyxl,sys,statistics as st,re
txt,xl=sys.argv[1:3]
M={m:i+1 for i,m in enumerate(['January','February','March','April','May','June','July','August','September','October','November','December'])}
h={}
for line in open(txt,encoding='latin-1'):
    p=line.strip().split('|')
    if len(p)>=7:
        m=re.match(r'(\w+) (\d{4})',p[0])
        if m and m.group(1) in M:
            try: h[(int(m.group(2)),M[m.group(1)])]=float(p[6])
            except: pass
wb=openpyxl.load_workbook(xl,read_only=True,data_only=True)
ws=wb['SA 4DP Index']; MM={k[:3]:v for k,v in M.items()}
o={};tot={}
for r in ws.iter_rows(min_row=6,values_only=True):
    if r[0] and isinstance(r[0],str) and len(r[0].split())==2 and r[0].split()[0] in MM:
        k=(int(r[0].split()[1]),MM[r[0].split()[0]])
        if isinstance(r[118],(int,float)): o[k]=r[118]
def mom(s,k):
    y,m=k; pk=(y,m-1) if m>1 else (y-1,12)
    return 100*(s[k]/s[pk]-1) if k in s and pk in s else None
def corr(x,y):
    mx,my=st.mean(x),st.mean(y); return sum((a-mx)*(b-my) for a,b in zip(x,y))/(sum((a-mx)**2 for a in x)*sum((b-my)**2 for b in y))**.5
for lag in (0,1):
    ks=[k for k in sorted(o) if k>=(2010,1) and not (2020<=k[0]<=2021) and mom(o,k) is not None]
    pairs=[]
    for k in ks:
        y,m=k; kk=k if lag==0 else ((y,m-1) if m>1 else (y-1,12))
        x=mom(h,kk)
        if x is not None: pairs.append((x,mom(o,k)))
    x=[a for a,b in pairs]; y=[b for a,b in pairs]
    c=corr(x,y); b=c*st.pstdev(y)/st.pstdev(x)
    print('lag',lag,'n',len(pairs),'corr %.2f slope %.3f sdx %.1f sdy %.1f'%(c,b,st.pstdev(x),st.pstdev(y)))
print('HMRC SA recent',[(k,h[k],round(mom(h,k),1)) for k in sorted(h)[-5:]])
print('68.3 recent',[(k,round(mom(o,k),1)) for k in sorted(o)[-6:]])
