# For each Gesundheitsausschuss Beschlussempfehlung (legislation), find: public hearing date(s),
# committee final deliberation date (from the report text), 2nd/3rd reading date (DIP),
# and the gap in Bundestag sitting weeks between the last hearing and the final vote.
import json, sys, re, time, glob, datetime as dt, urllib.request, urllib.parse, csv
from pypdf import PdfReader
sys.stdout.reconfigure(encoding='utf-8')
K = "R2BZaee.DjdCyihKZMf8AOjtScubP2EVydegzjmBIQ"
def get(path, params):
    q = urllib.parse.urlencode(params, doseq=True)
    req = urllib.request.Request(f"https://search.dip.bundestag.de/api/v1/{path}?{q}",
        headers={"Authorization": f"ApiKey {K}", "User-Agent": "Mozilla/5.0 (research)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)
MON = {m:i+1 for i,m in enumerate(["Januar","Februar","März","April","Mai","Juni","Juli","August","September","Oktober","November","Dezember"])}
DATE = r"(\d{1,2})\.\s*(Januar|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember)\s+(\d{4})"
def todate(m): return dt.date(int(m[2]), MON[m[1]], int(m[0]))
listfile, pdfdir, plenarfile, outcsv = sys.argv[1:5]
plen = json.load(open(plenarfile, encoding='utf-8'))
pdates = sorted({dt.date.fromisoformat(d) for wp in plen for _, d in plen[wp]})
weeks = sorted({(d.isocalendar()[0], d.isocalendar()[1]) for d in pdates})
def widx(d):
    k = (d.isocalendar()[0], d.isocalendar()[1])
    if k in weeks: return weeks.index(k)
    # not a sitting week: position between sitting weeks
    return sum(1 for w in weeks if w < k) - 0.5
rows = []
for dn, url, vids in json.load(open(listfile)):
    fn = f"{pdfdir}/{dn.replace('/','-')}.pdf"
    t = re.sub(r"\s+", " ", " ".join((p.extract_text() or "") for p in PdfReader(fn).pages))
    t = t.replace("- ", "")  # undo hyphenation roughly
    i = t.find("Beratungsverlauf")
    body = t[i:] if i >= 0 else t
    body = re.sub(r"(\d+)\. (Sitzung)", lambda m: m.group(1) + " " + m.group(2), body)
    hear = []
    for m in re.finditer(r"(?:öffentliche[n]? Anhörung[^.]{0,200}?(?:Sitzung )?am " + DATE + r"[^.]{0,60}?(?:statt|durchgeführt))|(?:Anhörung fand[^.]{0,80}?am " + DATE + ")|(?:am " + DATE + r"[^.]{0,120}?öffentliche[n]? Anhörung[^.]{0,80}?durchgeführt)", body):
        g = [x for x in m.groups() if x]
        hear.append(todate(g[:3]))
    fin = []
    for m in re.finditer(r"Sitzung am " + DATE + r"[^.]{0,250}?(?:abgeschlossen|abschließend beraten)", body):
        fin.append(todate(m.groups()[:3]))
    vote = None
    for vid in vids:
        d = get("vorgangsposition", {"f.vorgang": vid}); time.sleep(0.3)
        for x in d["documents"]:
            if x.get("zuordnung") == "BT" and x.get("vorgangsposition") in ("2. Beratung", "3. Beratung", "2. und 3. Beratung"):
                dd = dt.date.fromisoformat(x["datum"])
                if vote is None or dd < vote: vote = dd
    hear = sorted(set(hear)); fin = sorted(set(fin))
    lh = max([h for h in hear if vote is None or h <= vote], default=None)
    gap = (widx(vote) - widx(lh)) if (vote and lh) else None
    rows.append(dict(drs=dn, vorgang=";".join(vids), hearings=";".join(map(str, hear)), last_hearing=lh, committee_final=";".join(map(str, fin)), vote_2_3=vote, gap_sitting_weeks=gap, vote_dec=(vote.month == 12 if vote else None)))
    print(dn, "hear", [str(h) for h in hear], "fin", [str(f) for f in fin], "vote", vote, "gap", gap)
with open(outcsv, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
