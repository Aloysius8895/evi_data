"""Daily main-namespace deletions on English Wikipedia from the public deletion log (MediaWiki API).

  python -I deletions.py 2026-10-01 2026-11-27
  -> sources/deletions_daily.csv   (date, all_deletions, expired_llmprod, top AI-noticeboard case that day)
  -> sources/deletions_llmprod_2026-10-18_23.csv  (every 'Expired LLMPROD' deletion 18-23 Oct: timestamp, admin, title, case)

Uses curl (urllib requests were rate limited by Wikimedia's edge); 4 s between requests.
"""
import collections
import csv
import json
import os
import re
import subprocess
import sys
import time
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "sources")
UA = "EvidenceResearchBot/0.1 (public-data research script; low request rate)"
API = "https://en.wikipedia.org/w/api.php"
CASE_RE = re.compile(r"AI[ _]noticeboard/([^\]|]+)")


def fetch(params):
    cont = {}
    while True:
        url = API + "?" + urllib.parse.urlencode({**params, **cont})
        raw = subprocess.run(["curl", "-s", "--compressed", "-A", UA, url], capture_output=True, check=True).stdout
        try:
            d = json.loads(raw)
        except ValueError:
            time.sleep(30)
            continue
        yield from d["query"]["logevents"]
        if "continue" not in d:
            return
        cont = d["continue"]
        time.sleep(4)


def main(start, end):
    p = dict(action="query", list="logevents", leaction="delete/delete", lenamespace=0, lelimit="max",
             lestart=end + "T00:00:00Z", leend=start + "T00:00:00Z", leprop="ids|timestamp|user|comment|title",
             format="json", formatversion="2")
    tot, llm, cases = collections.Counter(), collections.Counter(), collections.defaultdict(collections.Counter)
    detail = []
    for e in fetch(p):
        day = e["timestamp"][:10]
        c = e.get("comment", "")
        tot[day] += 1
        if "Expired [[WP:LLMPROD" in c or "Expired LLMPROD" in c:
            llm[day] += 1
            allc = [x.strip() for x in CASE_RE.findall(c)]
            case = next((x for x in allc if "Carigval" in x), allc[0] if allc else "")
            cases[day][case] += 1
            if "2026-10-18" <= day <= "2026-10-23":
                detail.append([e["timestamp"], e.get("user", ""), e.get("title", ""), " + ".join(allc),
                               e.get("logid", ""),
                               API + "?" + urllib.parse.urlencode(dict(action="query", list="logevents",
                                   letype="delete", letitle=e.get("title", ""), format="json"))])
    with open(os.path.join(SRC, "deletions_daily.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["date", "all_ns0_deletions", "expired_llmprod", "largest_llmprod_case", "case_count", "source"])
        for d in sorted(tot):
            top = cases[d].most_common(1)
            w.writerow([d, tot[d], llm[d], top[0][0] if top else "", top[0][1] if top else 0,
                        "MediaWiki API list=logevents leaction=delete/delete lenamespace=0"])
            print(d, tot[d], llm[d], top)
    if detail:
        with open(os.path.join(SRC, "deletions_llmprod_2026-10-18_23.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["timestamp", "admin", "title", "ai_noticeboard_cases_cited", "logid", "page_log_api_url"])
            w.writerows(sorted(detail))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
