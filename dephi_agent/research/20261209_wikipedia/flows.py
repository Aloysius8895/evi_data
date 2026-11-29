"""Daily in/out flows of English Wikipedia main-namespace pages from the MediaWiki API (last <=30 days).

  python -I flows.py 2026-10-29 2026-11-26     # writes sources/flows_daily.csv

Columns per UTC day:
  new_nonredirect : list=recentchanges rctype=new rcnamespace=0 rcshow=!redirect (page is not a redirect now)
  moved_in        : move log, source ns 118 (Draft) or 2 (User) -> target ns 0
  moved_out       : move log, source ns 0 -> target ns other than 0
  deleted         : delete log action delete, namespace 0 (includes deleted redirects; the log cannot tell)
  restored        : delete log action restore, namespace 0
"""
import csv
import gzip
import urllib.error
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "sources", "flows_daily.csv")
UA = "EvidenceResearchBot/0.1 (public-data research script; low request rate) python-urllib"
API = "https://en.wikipedia.org/w/api.php"


def api(params):
    params = dict(params, format="json", formatversion="2")
    cont = {}
    while True:
        url = API + "?" + urllib.parse.urlencode({**params, **cont})
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "gzip"})
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=90) as r:
                    raw = r.read()
                break
            except urllib.error.HTTPError as ex:
                if ex.code != 429 or attempt == 3:
                    raise
                time.sleep(30 * (attempt + 1))
        if raw[:2] == bytes([0x1F, 0x8B]):
            raw = gzip.decompress(raw)
        d = json.loads(raw)
        yield d
        if "continue" not in d:
            return
        cont = d["continue"]
        time.sleep(1.0)


def day(t):
    return t[:10]


def main(start, end):
    s, e = start + "T00:00:00Z", end + "T00:00:00Z"
    c = defaultdict(Counter)
    for d in api(dict(action="query", list="recentchanges", rctype="new", rcnamespace=0, rcshow="!redirect",
                      rcprop="timestamp", rclimit="max", rcstart=e, rcend=s, rcdir="older")):
        for x in d["query"]["recentchanges"]:
            c[day(x["timestamp"])]["new_nonredirect"] += 1
    for ns in (118, 2, 0):
        for d in api(dict(action="query", list="logevents", letype="move", lenamespace=ns, leprop="timestamp|details|title",
                          lelimit="max", lestart=e, leend=s, ledir="older")):
            for x in d["query"]["logevents"]:
                tns = x.get("params", {}).get("target_ns")
                if ns != 0 and tns == 0:
                    c[day(x["timestamp"])]["moved_in"] += 1
                elif ns == 0 and tns is not None and tns != 0:
                    c[day(x["timestamp"])]["moved_out"] += 1
    for act, key in (("delete/delete", "deleted"), ("delete/restore", "restored")):
        for d in api(dict(action="query", list="logevents", leaction=act, lenamespace=0, leprop="timestamp",
                          lelimit="max", lestart=e, leend=s, ledir="older")):
            for x in d["query"]["logevents"]:
                c[day(x["timestamp"])][key] += 1
    cols = ["new_nonredirect", "moved_in", "moved_out", "deleted", "restored"]
    with open(OUT, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date"] + cols)
        for k in sorted(c):
            w.writerow([k] + [c[k][x] for x in cols])
            print(k, *[c[k][x] for x in cols])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
