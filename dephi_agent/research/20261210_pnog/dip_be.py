import json, sys, time, urllib.request, urllib.parse
sys.stdout.reconfigure(encoding='utf-8')
K = "R2BZaee.DjdCyihKZMf8AOjtScubP2EVydegzjmBIQ"
def get(path, params):
    q = urllib.parse.urlencode(params, doseq=True)
    req = urllib.request.Request(f"https://search.dip.bundestag.de/api/v1/{path}?{q}",
        headers={"Authorization": f"ApiKey {K}", "User-Agent": "Mozilla/5.0 (research)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)
wp = int(sys.argv[1]); out = sys.argv[2]
docs = []; cursor = None
while True:
    p = {"f.wahlperiode": wp, "f.drucksachetyp": "Beschlussempfehlung und Bericht"}
    if cursor: p["cursor"] = cursor
    d = get("drucksache", p)
    docs += d["documents"]
    print(len(docs), d["numFound"])
    if not d["documents"] or d.get("cursor") == cursor: break
    cursor = d["cursor"]; time.sleep(0.5)
    if len(docs) >= d["numFound"]: break
json.dump(docs, open(out, "w", encoding="utf-8"), ensure_ascii=False)
