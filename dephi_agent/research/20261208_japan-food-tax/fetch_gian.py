import re, sys, time, os, html, json, urllib.request, io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
OUT=sys.argv[1]
SESS=[int(x) for x in sys.argv[2].split(',')]
UA={'User-Agent':'Mozilla/5.0 (research client)'}
def get(url,fn):
    p=os.path.join(OUT,fn)
    if os.path.exists(p): return open(p,'rb').read().decode('utf-8','replace')
    for i in range(3):
        try:
            r=urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=30); b=r.read()
            open(p,'wb').write(b); time.sleep(0.4); return b.decode('utf-8','replace')
        except Exception as e:
            err=e; time.sleep(2)
    print('ERR',url,err); return ''
def text(t):
    t=re.sub(r'(?is)<script.*?</script>|<style.*?</style>','',t)
    t=html.unescape(re.sub(r'<[^>]+>','\n',t)); return [x.strip() for x in t.split('\n') if x.strip()]
rows=[]
for s in SESS:
    lst=get(f'https://www.sangiin.go.jp/japanese/joho1/kousei/gian/{s}/gian.htm',f'gian{s}.htm')
    links=sorted(set(re.findall(r'meisai/(m\d{3}(?:080|03)\d{6})\.htm',lst)))
    for m in links:
        t=get(f'https://www.sangiin.go.jp/japanese/joho1/kousei/gian/{s}/meisai/{m}.htm',f'{s}_{m}.htm')
        L=text(t)
        def after(label,start=0):
            for i in range(start,len(L)):
                if L[i]==label: return i
            return -1
        d={'session':s,'id':m}
        try: d['name']=L[after('件名')+1]
        except: d['name']=''
        i=after('参議院本会議経過')
        if i>=0:
            j=after('議決日',i); d['s_date']=L[j+1] if j>=0 and L[j+1]!='議決' else ''
            k=after('議決',i); d['s_result']=L[k+1] if k>=0 and L[k+1] not in ('採決態様',) else ''
            k=after('採決態様',i); d['s_mode']=L[k+1] if k>=0 and L[k+1] not in ('採決方法',) else ''
        i=after('衆議院本会議経過')
        if i>=0:
            j=after('議決日',i); d['h_date']=L[j+1] if j>=0 and L[j+1]!='議決' else ''
        j=after('先議区分'); d['senki']=L[j+1] if j>=0 else ''
        rows.append(d)
    print(s,len(links))
json.dump(rows,open(os.path.join(OUT,'rows.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=0)
