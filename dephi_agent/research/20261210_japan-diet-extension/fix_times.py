"""Rebuild extension_votes.csv timing columns from NDL meeting API records (sources/ndl_meeting/<issueID>.json,
fetched 2026-11-28 by the session-B reviewer from https://kokkai.ndl.go.jp/api/meeting?issueID=<id>&recordPacking=json).

plenary_opened_jst      = first 開議 time after "本日の会議に付した案件" (actual, not the scheduled time on the agenda)
vote_segment_opened_jst = last 開議/再開 time at or before the speech that moves the extension
source                  = NDL meeting API JSON link (static, readable without JavaScript)
Run: python -I fix_times.py <in.csv> <out.csv>
"""
import csv, glob, json, os, re, sys
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
NUM = {'〇': 0, '零': 0, '一': 1, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6, '七': 7, '八': 8, '九': 9}
def kn(s):
    if not s: return 0
    if '十' in s:
        a, b = s.split('十'); return (NUM[a] if a else 1) * 10 + (NUM[b] if b else 0)
    return NUM[s]
PAT = re.compile(r'(午前|午後)([〇零一二三四五六七八九十]+)時([〇一二三四五六七八九十]*)分?(開議|休憩|散会|再開|延会)')
info = {}
for f in glob.glob(os.path.join(HERE, "sources", "ndl_meeting", "*.json")):
    m = json.load(open(f, encoding="utf-8"))["meetingRecord"][0]
    ev, vote = [], None
    for s in m["speechRecord"]:
        t = s["speech"]
        if s["speechOrder"] == 0 and '本日の会議に付した案件' in t:
            t = t[t.find('本日の会議に付した案件'):]
        for mm in PAT.finditer(t):
            h, mi = kn(mm.group(2)), kn(mm.group(3))
            if mm.group(1) == '午後' and h < 12: h += 12
            ev.append((s["speechOrder"], f"{h:02d}:{mi:02d}", mm.group(4)))
        if vote is None and re.search(r'本国会の会期を[^。]*延長いたしたいと存じ', t): vote = s["speechOrder"]
    opened = next(e[1] for e in ev if e[2] == '開議')
    seg = [e[1] for e in ev if e[0] <= vote and e[2] in ('開議', '再開')][-1]
    info[m["issueID"]] = (opened, seg)
rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))
out = []
for r in rows:
    iid = re.search(r'/txt/([0-9A-Z]+)/', r["source"]).group(1)
    opened, seg = info[iid]
    if opened != r["plenary_opened_jst"] or seg != opened:
        print(r["session"], r["vote_date"], "csv", r["plenary_opened_jst"], "-> opened", opened, "segment", seg)
    r["plenary_opened_jst"] = opened
    r["vote_segment_opened_jst"] = seg
    r["source"] = f"https://kokkai.ndl.go.jp/api/meeting?issueID={iid}&recordPacking=json"
    out.append(r)
cols = [c for c in rows[0].keys() if c != "vote_segment_opened_jst"]
cols.insert(cols.index("plenary_opened_jst") + 1, "vote_segment_opened_jst")
with open(sys.argv[2], "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(out)
late = [(r["session"], r["vote_date"], r["vote_segment_opened_jst"]) for r in out
        if r["vote_segment_opened_jst"] >= "20:00" or r["vote_segment_opened_jst"] < "06:00"]
print("late segments", len(late), late)
