# -*- coding: utf-8 -*-
"""Build the extension-vote timing table.
Inputs : sources/ndl_speech_kaiki_encho_shu_honkaigi_p*.json  (NDL API, 衆議院 本会議 speeches containing 会期延長の件)
         sources/shugiin_kaiki.htm                             (衆議院 国会会期一覧)
Output : extension_votes.csv (one row per 衆院本会議 会期延長 vote, sessions 114-221)
         prints cross-checks against the 会期一覧 延長 column."""
import sys, json, glob, re, collections, datetime, csv, html
sys.stdout.reconfigure(encoding='utf-8')
KAN = {'〇':0,'一':1,'二':2,'三':3,'四':4,'五':5,'六':6,'七':7,'八':8,'九':9}
def kan2int(s):
    total = 0; cur = 0
    for ch in s.strip():
        if ch in KAN: cur = cur*10 + KAN[ch]
        elif ch == '十': total += (cur or 1)*10; cur = 0
        elif ch == '百': total += (cur or 1)*100; cur = 0
        elif ch == '零': cur = 0
        else: raise ValueError(s)
    return total + cur
WD = ['Mon','Tue','Wed','Thu','Fri','Sat','Sun']
raw = open('sources/shugiin_kaiki.htm','rb').read().decode('cp932','replace')
rows = re.findall(r'<tr[^>]*>(.*?)</tr>', raw, flags=re.S|re.I)
def clean(s):
    s = re.sub(r'<[^>]+>','',s); s = html.unescape(s); return re.sub(r'\s+',' ',s).strip()
era = {'令和':2018,'平成':1988,'昭和':1925}
def pd(s):
    m = re.search(r'(令和|平成|昭和)\s*(元|\d+)年\s*(\d+)月\s*(\d+)日', s)
    if not m: return None
    y = 1 if m.group(2)=='元' else int(m.group(2))
    return datetime.date(era[m.group(1)]+y, int(m.group(3)), int(m.group(4)))
TYPE = {'常会':'ordinary','臨時会':'extraordinary','特別会':'special'}
kaiki = {}
for r in rows[1:]:
    c = [clean(x) for x in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', r, flags=re.S|re.I)]
    if len(c) < 6: continue
    m = re.match(r'第(\d+)回\s*（(.+?)）', c[0])
    if not m: continue
    g = lambda s: int(re.search(r'(\d+)', s).group(1)) if re.search(r'\d', s) else None
    kaiki[int(m.group(1))] = dict(type=m.group(2), conv=pd(c[1]), end=pd(c[2]), diss='解散' in c[2], total=g(c[3]), orig=g(c[4]), ext=g(c[5]))
recs = []
for f in sorted(glob.glob('sources/ndl_speech_kaiki_encho_shu_honkaigi_p*.json')):
    recs += json.load(open(f, encoding='utf-8'))['speechRecord']
by = collections.defaultdict(list)
for s in recs: by[(s['session'], s['date'], s['issue'], s['issueID'])].append(s)
N = '〇一二三四五六七八九十百零'
MOTION = re.compile(r'会期を[^。]{0,40}?([%s]+)日間延長' % N)
def tparse(s):
    m = re.search(r'午(前|後)([%s]+)時(?:([%s]+)分)?開議' % (N, N), s)
    if not m: return None
    h = kan2int(m.group(2)); mi = kan2int(m.group(3)) if m.group(3) else 0
    if m.group(1) == '後' and h < 12: h += 12
    if m.group(1) == '前' and h == 12: h = 0
    return '%02d:%02d' % (h, mi)
FIRST, LAST = 114, 221
votes = collections.defaultdict(list)
for k in sorted(by):
    sess, date, issue, iid = k
    if not (FIRST <= sess <= LAST): continue
    sp = sorted(by[k], key=lambda x: x['speechOrder'])
    head = next((x['speech'] for x in sp if x['speechOrder'] == 0), '')
    if not re.search(r'本日の会議に付した案件[\s\S]*?会期延長の件', head): continue
    alltxt = '\n'.join(x['speech'] for x in sp if x['speechOrder'] > 0)
    m = MOTION.search(alltxt)
    days = kan2int(m.group(1)) if m else None
    sent = re.search(r'本国会の会期を[^。]*延長[^。]*。', alltxt)
    msp = next((x for x in sp if x['speechOrder'] > 0 and MOTION.search(x['speech'])), None)
    votes[sess].append(dict(date=datetime.date.fromisoformat(date), issue=issue, iid=iid, days=days,
                            kaigi=tparse(head), motion=sent.group(0) if sent else '',
                            url=msp['speechURL'] if msp else 'https://kokkai.ndl.go.jp/txt/%s/0' % iid))
out = []
print('--- cross-check with 会期一覧 (sessions %d-%d) ---' % (FIRST, LAST))
for n in sorted(kaiki):
    if not (FIRST <= n <= LAST): continue
    k = kaiki[n]; v = votes.get(n, [])
    ssum = sum(x['days'] or 0 for x in v)
    if (k['ext'] or 0) != ssum or (k['ext'] and not v):
        print('MISMATCH session', n, k['type'], 'kaiki ext', k['ext'], 'NDL votes', [(str(x['date']), x['days']) for x in v])
    prior_end = k['conv'] + datetime.timedelta(days=k['orig'] - 1)
    for i, x in enumerate(v, 1):
        new_end = prior_end + datetime.timedelta(days=x['days'])
        out.append(dict(session=n, type=TYPE[k['type']], convened=k['conv'], extension_no=i,
                        scheduled_end_before_vote=prior_end, scheduled_end_weekday=WD[prior_end.weekday()],
                        vote_date=x['date'], vote_weekday=WD[x['date'].weekday()], plenary_opened_jst=x['kaigi'],
                        days_before_scheduled_end=(prior_end - x['date']).days, days_extended=x['days'], new_end=new_end,
                        new_end_weekday=WD[new_end.weekday()],
                        motion_text=x['motion'], source=x['url'],
                        source_kaiki='https://www.shugiin.go.jp/internet/itdb_annai.nsf/html/statics/shiryo/kaiki.htm'))
        prior_end = new_end
    if v and prior_end != k['end'] and not k['diss']:
        print('END MISMATCH', n, prior_end, k['end'])
print('sessions with extension in kaiki list:', sum(1 for n in kaiki if FIRST <= n <= LAST and kaiki[n]['ext']),
      '| votes found:', len(out))
with open('extension_votes.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
for o in out:
    print(o['session'], o['type'][:5], 'ext#%d' % o['extension_no'], 'sched_end', o['scheduled_end_before_vote'], o['scheduled_end_weekday'],
          '| vote', o['vote_date'], o['vote_weekday'], o['plenary_opened_jst'], '| lead', o['days_before_scheduled_end'], '| +%dd ->' % o['days_extended'], o['new_end'], o['new_end_weekday'])
