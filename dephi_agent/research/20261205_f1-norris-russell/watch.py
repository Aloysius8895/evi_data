"""One-shot check (run in a loop by the main session / Monitor). Prints READY lines when a session result
is posted on formula1.com, and any new FIA document title mentioning Car 1 / Car 63 / PU elements.
Usage: python -I watch.py [qatar|abu-dhabi]   (state kept in sources/watch_state_<event>.json)"""
import re,sys,json,os,urllib.request,html,datetime
sys.stdout.reconfigure(encoding="utf-8")
H=os.path.dirname(os.path.abspath(__file__))
ev=sys.argv[1] if len(sys.argv)>1 else 'qatar'
CFG={'qatar':('1301/qatar','Qatar%20Grand%20Prix'),'abu-dhabi':('1302/abu-dhabi','Abu%20Dhabi%20Grand%20Prix')}
rid,fiaev=CFG[ev]
UA={"User-Agent":"evidence-mining-agent/0.1"}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode('utf-8','replace')
def text(t):
    s=re.sub(r'<script.*?</script>',' ',t,flags=re.S); s=re.sub(r'<[^>]+>',' ',s); return re.sub(r'\s+',' ',s)
sf=os.path.join(H,'sources',f'watch_state_{ev}.json')
st=json.load(open(sf)) if os.path.exists(sf) else {'ready':[],'docs':[]}
now=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%SZ')
for sess in ['practice/1','practice/2','practice/3','qualifying','starting-grid','race-result']:
    if sess in st['ready']: continue
    try: s=text(get(f"https://www.formula1.com/en/results/2026/races/{rid}/{sess}"))
    except Exception as e: print(now,'ERR',sess,e); continue
    if 'No results available' in s: continue
    b=s[s.find('Pos. No.'):]; b=b[:b.find('OUR PARTNERS')]
    line=' | '.join(re.findall(r'(\S+ \d+ (?:Lando Norris|George Russell) [^|]{0,60}?)(?= \S+ \d+ [A-Z][a-z]| Note|$)',b))
    print(now,'READY',ev,sess,line); st['ready'].append(sess)
    open(os.path.join(H,'sources',f"{ev}_{sess.replace('/','_')}_{now[:16].replace(':','').replace(' ','T')}.html"),'w',encoding='utf-8').write(b)  # saved table text
try:
    t=get(f"https://www.fia.com/documents/championships/fia-formula-one-world-championship-14/season/season-2026-2072/event/{fiaev}")
    for h,x in re.findall(r'<a href="([^"]+\.pdf)"[^>]*>(.*?)</a>',t,flags=re.S):
        x=html.unescape(re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',x))).strip()
        if h in st['docs']: continue
        st['docs'].append(h)
        if re.search(r'Car 1 |Car 1$|Car 63|Car 01|PU|Power Unit|Classification|Starting Grid|Championship',x):
            print(now,'FIADOC',x,'| https://www.fia.com'+h)
except Exception as e: print(now,'ERR fia',e)
json.dump(st,open(sf,'w'))
