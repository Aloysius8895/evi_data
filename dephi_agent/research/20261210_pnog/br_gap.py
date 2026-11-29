# For each AfG law: BT final vote date vs Bundesrat 2nd passage date (DIP vorgangsposition)
import json, sys, time, csv, datetime as dt, urllib.request, urllib.parse
sys.stdout.reconfigure(encoding='utf-8')
K = "R2BZaee.DjdCyihKZMf8AOjtScubP2EVydegzjmBIQ"
def get(path, params):
    q = urllib.parse.urlencode(params, doseq=True)
    req = urllib.request.Request(f"https://search.dip.bundestag.de/api/v1/{path}?{q}",
        headers={"Authorization": f"ApiKey {K}", "User-Agent": "Mozilla/5.0 (research)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)
rows=[]
for dn, url, vids in json.load(open(sys.argv[1])):
    for vid in vids:
        d=get("vorgangsposition", {"f.vorgang": vid}); time.sleep(0.3)
        pos=[(x["datum"], x["zuordnung"], x["vorgangsposition"]) for x in d["documents"]]
        bt=[p for p in pos if p[1]=="BT" and p[2] in ("2. Beratung","3. Beratung","2. und 3. Beratung")]
        br=[p for p in pos if p[1]=="BR" and p[2].startswith("2. Durchgang")]
        v=get("vorgang", {"f.id": vid})["documents"]; time.sleep(0.3)
        titel=v[0]["titel"] if v else ""; stand=v[0].get("beratungsstand","") if v else ""
        btd=min((p[0] for p in bt), default=None); brd=min((p[0] for p in br), default=None)
        gap=(dt.date.fromisoformat(brd)-dt.date.fromisoformat(btd)).days if btd and brd else None
        rows.append(dict(be=dn, vorgang=vid, titel=titel[:120], bt_vote=btd, br_2nd=brd, days=gap, beratungsstand=stand))
        print(dn, vid, btd, brd, gap, titel[:70])
with open(sys.argv[2],"w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
