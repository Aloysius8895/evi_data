# list Bundestag plenary session dates (Plenarprotokolle) for given WPs
import json, sys, time, urllib.request, urllib.parse
sys.stdout.reconfigure(encoding='utf-8')
K = "R2BZaee.DjdCyihKZMf8AOjtScubP2EVydegzjmBIQ"
def get(path, params):
    q = urllib.parse.urlencode(params, doseq=True)
    req = urllib.request.Request(f"https://search.dip.bundestag.de/api/v1/{path}?{q}",
        headers={"Authorization": f"ApiKey {K}", "User-Agent": "Mozilla/5.0 (research)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)
out = {}
for wp in sys.argv[2:]:
    cursor=None; docs=[]
    while True:
        p={"f.wahlperiode": wp, "f.zuordnung": "BT"}
        if cursor: p["cursor"]=cursor
        d=get("plenarprotokoll", p); docs+=d["documents"]
        if not d["documents"] or d.get("cursor")==cursor or len(docs)>=d["numFound"]: break
        cursor=d["cursor"]; time.sleep(0.5)
    out[wp]=sorted(set((x["dokumentnummer"], x["datum"]) for x in docs if x.get("herausgeber")=="BT"))
    print(wp, len(out[wp]), out[wp][:2], out[wp][-2:])
json.dump(out, open(sys.argv[1],"w",encoding="utf-8"), ensure_ascii=False)
