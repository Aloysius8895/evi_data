"""Count league-phase yellow/red cards (MD1-5) per player for the MD6 teams of interest, from UEFA match events API."""
import json, os, sys, time, urllib.request, glob
from collections import defaultdict
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, "sources")
TEAMS = sys.argv[1].split(",") if len(sys.argv) > 1 else ["Leipzig", "Porto", "Man Utd", "Liverpool"]
mp = sorted(glob.glob(os.path.join(SRC, "uefa_matches_api_*.json")))[-1]
ms = json.load(open(mp, encoding="utf-8"))
out = os.path.join(SRC, "events_20261128"); os.makedirs(out, exist_ok=True)
cards = defaultdict(lambda: {"Y": 0, "R": 0, "YR": 0, "mds": []})
for x in ms:
    h, a = x["homeTeam"]["internationalName"], x["awayTeam"]["internationalName"]
    if x["status"] != "FINISHED" or not (h in TEAMS or a in TEAMS):
        continue
    p = os.path.join(out, f"events_{x['id']}.json")
    if not os.path.exists(p):
        req = urllib.request.Request(f"https://match.uefa.com/v5/matches/{x['id']}/events?filter=LINEUP&offset=0&limit=200",
                                     headers={"User-Agent": "Mozilla/5.0"})
        open(p, "wb").write(urllib.request.urlopen(req, timeout=60).read()); time.sleep(1.5)
    ev = json.load(open(p, encoding="utf-8"))
    tid = {x["homeTeam"]["id"]: h, x["awayTeam"]["id"]: a}
    for e in ev:
        t = e.get("type")
        if t in ("YELLOW_CARD", "RED_CARD", "YELLOW_RED_CARD"):
            per = e["primaryActor"]["person"]; team = tid.get(e["primaryActor"].get("teamId") or e.get("teamId") or per.get("clubId"), per.get("clubId"))
            k = (team, per.get("internationalName") or per.get("name") or str(per.get("translations",{}).get("name",{}).get("EN")) or per.get("id"))
            cards[k][{"YELLOW_CARD": "Y", "RED_CARD": "R", "YELLOW_RED_CARD": "YR"}[t]] += 1
            cards[k]["mds"].append(f"{x['matchday']['name']}:{t[0]}{e.get('time',{}).get('minute','')}")
for (team, name), c in sorted(cards.items(), key=lambda kv: (str(kv[0][0]), str(kv[0][1]))):
    if team in TEAMS:
        flag = " <-- 3rd yellow/red: check suspension" if (c["Y"] in (3, 5, 7) or c["R"] or c["YR"]) else (" (2 yellows: one more = ban)" if c["Y"] == 2 else "")
        print(f"{team:10s} {name:28s} Y{c['Y']} R{c['R']} YR{c['YR']} {' '.join(c['mds'])}{flag}")
