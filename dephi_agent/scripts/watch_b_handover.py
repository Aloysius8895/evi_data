"""Session B: watcher for the 5 markets handed over by session A on 2026-11-27 (IETF, ARC, Canada, France).

Prints SIGNAL lines and exits 0 when any check changes from its baseline, so the main session is notified.
State (baselines, last-run times) in tracking/watch_b_handover_state.json; first run only records baselines.
  IETF   every 10 min: formal DISCUSS positions on draft-ietf-mpls-mna-ioam; Gen-ART review request 25128
         (assigned to Sue Hares 2026-10-12, not done) changes state or gets a result.
  Canada every 60 min: Job Bank open-data package gets a new resource (November 2026 file).
  ARC    every 60 min: research/20261202_arc-prize/watch_private_lb.sh says WATCH_EVENT (Kaggle private board).
  France every 60 min: new lines on the PLFSS_2027 dossier page and the committee agenda page (new reading,
         "Discussion en séance publique" date -> R1c / R1a-1 cross-check, 49.3). The committee-vote fast path was
         dropped on 2026-11-27 (research/20261210_france-493/notes.md), so no 10-min window any more.
  Japan  every 30 min, every 10 min 00-10 UTC on weekdays: new 参院審議中継 pages (webtv detail.php?sid=N, sids run in
         order; last known 9352 = 11-27 本会議). A new page for the 消費税・支援金法案に関する特別委員会 is a signal
         (added 2026-11-27 from the session-B cold-source scan, research/20261208_japan-food-tax/notes.md).
  Fed    federalreserve.gov ne-speeches.json and ne-testimony.json, new entries (FOMC dissent market): every 30 min
         until the blackout 2026-11-28 05:00 UTC, every 10 min 12-01 13:00-19:00 UTC (Bowman testimony), else 3 h.
  Tech   (added 2026-11-27 from the session-B cold-source scan of the bun/Node/Wikipedia notes.md)
         bun    every 10 min: GitHub activity on refs/heads/release/bun-v1.4.6 (catches create+delete between polls).
         node   every 6 h: nodejs/nodejs.org PRs with "security" in the title (a December security-release
                announcement PR is a No risk for v26.14.0 by 12-11).
         wiki   every 6 h: size of Category:AI-generated_content_proposed_for_deletion; signal at >= 300 members.
Usage: python -I scripts/watch_b_handover.py
"""
import hashlib
import html
import json
import os
import re
import subprocess
import time
import urllib.request
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
STATE = os.path.join(ROOT, "tracking", "watch_b_handover_state.json")
UA = "Mozilla/5.0 (evidence-research-watch/0.1; low request rate)"
DT = "https://datatracker.ietf.org/api/v1"
DOC = "draft-ietf-mpls-mna-ioam"
JOBBANK = "https://open.canada.ca/data/api/3/action/package_show?id=ea639e28-c0fc-48bf-b5dd-b8899bd43072"
FR_PAGES = {
    "fr_dossier": "https://www.assemblee-nationale.fr/dyn/17/dossiers/PLFSS_2027",
    "fr_cion_agenda": "https://www.assemblee-nationale.fr/dyn/17/organes/commissions-permanentes/affaires-sociales/agenda",
}
FR_PAT = re.compile(r"s[ée]ance publique|nouvelle lecture|Nouvelle lecture|rejet|adopt|49\.3|49, alin|engag\w* la responsabilit", re.I)
ARC_SH = os.path.join(ROOT, "research", "20261202_arc-prize", "watch_private_lb.sh")
BASH = r"C:\Program Files\Git\bin\bash.exe"


def fetch(url, js=False):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json" if js else "*/*"})
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read().decode("utf-8", errors="replace")
    return json.loads(raw) if js else raw


def text_lines(raw):
    raw = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", raw)
    raw = re.sub(r"(?i)<br\s*/?>|</(p|div|li|h\d|tr|td|a|span)>", "\n", raw)
    text = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    return {re.sub(r"\s+", " ", ln).strip() for ln in text.splitlines()}


def ietf():
    b = fetch(f"{DT}/doc/ballotpositiondocevent/?format=json&limit=300&pos=discuss&doc__name={DOC}", js=True)
    disc = sorted(f"{o['balloter']} {o['time']}" for o in b["objects"])
    g = fetch(f"{DT}/review/reviewassignment/?format=json&review_request=25128", js=True)["objects"]
    gen = sorted(f"{o['state'].rstrip('/').split('/')[-1]} result={o.get('result')} done={o.get('completed_on')}" for o in g)
    r = fetch(f"{DT}/review/reviewrequest/25128/?format=json", js=True)
    gen.append("request_state=" + r["state"].rstrip("/").split("/")[-1])
    return {"ietf_discuss": disc, "ietf_genart": gen}


def jobbank():
    p = fetch(JOBBANK, js=True)["result"]
    return {"ca_jobbank": sorted(f"{x.get('name')} | {x.get('url')}" for x in p["resources"])}


def arc():
    out = subprocess.run([BASH, ARC_SH], capture_output=True, text=True, encoding="utf-8", errors="replace",
                         timeout=600).stdout.strip()
    if out.startswith("WATCH_EVENT"):
        return {"arc_event": [out[:1500]]}
    if out.startswith("WATCH_ERROR"):
        print(now_s(), "ARC", out[:200], flush=True)
    return {}


def france():
    res = {}
    for k, u in FR_PAGES.items():
        res[k] = sorted(ln for ln in text_lines(fetch(u)) if 8 <= len(ln) <= 400 and FR_PAT.search(ln))
        time.sleep(30)  # assemblee-nationale.fr robots.txt asks for 30 s between requests
    return res


JP_URL = "https://www.webtv.sangiin.go.jp/webtv/detail.php?sid={}"
JP_STATE = {"last": 9352}


def japan():
    found = []
    sid = JP_STATE["last"] + 1
    misses = 0
    while misses < 3:
        raw = fetch(JP_URL.format(sid))
        if len(raw) < 1000:
            misses += 1
        else:
            misses = 0
            JP_STATE["last"] = sid
            lines = [ln for ln in text_lines(raw) if ln]
            info = " / ".join(ln for ln in lines if re.match(r"(開会日|会議名|審議時間)", ln))
            if "消費税・支援金法案に関する特別委員会" in raw:
                found.append(f"sid={sid} {info}")
        sid += 1
        time.sleep(2)
    return {"jp_webtv_special": found}


def jp_every(t):
    return 600 if t.weekday() < 5 and t.hour < 10 else 1800


def fed():
    out = []
    for u in ("https://www.federalreserve.gov/json/ne-speeches.json",
              "https://www.federalreserve.gov/json/ne-testimony.json"):
        raw = fetch(u).lstrip("﻿").strip()
        for o in json.loads(raw)[:40]:
            out.append(f"{o.get('d')} | {o.get('s')} | {html.unescape(o.get('t') or '')} | {o.get('l')}")
    return {"fed_items": sorted(out)}


def fed_every(t):
    if t < datetime(2026, 11, 28, 5, tzinfo=timezone.utc):
        return 1800
    if datetime(2026, 12, 1, 13, tzinfo=timezone.utc) <= t < datetime(2026, 12, 1, 19, tzinfo=timezone.utc):
        return 600
    return 10800


GH = "C:/Users/User/tools/gh/bin/gh.exe"


def gh(path):
    out = subprocess.run([GH, "api", path], capture_output=True, text=True, encoding="utf-8", errors="replace",
                         timeout=60)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip()[:200])
    return json.loads(out.stdout)


def bun_activity():
    a = gh("repos/oven-sh/bun/activity?ref=refs/heads/release/bun-v1.4.6")
    return {"bun_rel_activity": sorted(f"{x.get('timestamp')} {x.get('activity_type')} {x.get('ref')}" for x in a)}


def node_sec():
    r = gh("search/issues?q=repo:nodejs/nodejs.org+is:pr+security+in:title&sort=created&order=desc&per_page=10")
    return {"node_sec_prs": sorted(f"#{x['number']} {x['created_at']} {x['title']}" for x in r["items"])}


def wiki_cat():
    u = ("https://en.wikipedia.org/w/api.php?action=query&list=categorymembers&cmlimit=500&format=json"
         "&cmtitle=Category:AI-generated_content_proposed_for_deletion")
    n = len(fetch(u, js=True)["query"]["categorymembers"])
    return {"wiki_llm_pd_300": ["members>=300"] if n >= 300 else []}


def now_s():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def fr_hot(t):
    a = datetime(2026, 11, 30, 15, tzinfo=timezone.utc)
    b = datetime(2026, 12, 3, 0, tzinfo=timezone.utc)
    return a <= t < b


# "arc" removed 2026-11-28 22:45 UTC (session B): Kaggle terms §4 item 3 forbid crawling or scraping "through manual
# or automated means"; the ARC private board is checked by a person in a browser (research/20261202_arc-prize/fast_submit).
# 2026-11-29 session B (CLAUDE.md step 6, decisive releases only): jobbank, fed, bun branch activity, nodesec and
# wiki category were side-fact checks and are off; bun/Node releases are caught by the auto-submit fast loop.
CHECKS = [("ietf", ietf, lambda t: 600),
          ("france", france, lambda t: 3600),
          ("japan", japan, jp_every)]


def main():
    st = json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {"base": {}, "last": {}}
    JP_STATE["last"] = st.get("jp_last_sid", JP_STATE["last"])
    while True:
        t = datetime.now(timezone.utc)
        sig = []
        for name, fn, every in CHECKS:
            if t.timestamp() - st["last"].get(name, 0) < every(t):
                continue
            try:
                cur = fn()
            except Exception as e:
                print(now_s(), "ERROR", name, str(e)[:200], flush=True)
                continue
            st["last"][name] = t.timestamp()
            for k, v in cur.items():
                if k == "jp_webtv_special" and v:
                    sig.append((k, v))
                    continue
                if k == "jp_webtv_special":  # empty: no new special-committee page
                    continue
                if k == "arc_event":
                    sig.append((k, v))
                    continue
                prev = st["base"].get(k)
                if prev is not None and set(v) - set(prev):
                    sig.append((k, sorted(set(v) - set(prev))))
                if prev is None or sig and sig[-1][0] == k:
                    st["base"][k] = v
        st["jp_last_sid"] = JP_STATE["last"]
        with open(STATE, "w", encoding="utf-8") as f:
            json.dump(st, f, ensure_ascii=False, indent=1)
        if sig:
            for k, new in sig:
                for ln in new[:10]:
                    print(now_s(), "SIGNAL", k, "|", ln[:400], flush=True)
            return
        time.sleep(60)


if __name__ == "__main__":
    main()
