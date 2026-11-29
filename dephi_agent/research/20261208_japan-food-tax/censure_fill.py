"""Fill the 11-27 censure-vote template from the House of Councillors vote record.

Usage (run from anywhere; writes into this folder):
  python -I censure_fill.py                 # finds the censure row in vote_ind.htm automatically
  python -I censure_fill.py 222-1127-v001   # or give the per-vote page id explicitly

Outputs:
  sources/vote_<id>.htm                     raw copy of the per-vote page
  censure_by_kaiha.csv                      one row per 会派 (yes/no/not voting) + named rows for 保守 and 無所属
  stdout                                    summary + pre-registered decision (NO_NOTE / NO_SUBMISSION)
"""
import csv, io, os, re, sys, urllib.request, html, datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = "https://www.sangiin.go.jp/japanese/touhyoulist/222/"
UA = {"User-Agent": "Mozilla/5.0 (research client)"}
RULING = ("自由民主党・無所属の会", "日本維新の会")          # Shugiin 賛成会派 for 閣法1 (keika/1DE342E)
SWING = ("日本保守党", "各派に属しない議員")                 # no recorded Shugiin position on 閣法1
MAJORITY = 123                                               # 246 seated, President does not vote -> 245, majority 123


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read().decode("utf-8", "replace")


def lines(t):
    t = re.sub(r"(?is)<script.*?</script>|<style.*?</style>", "", t)
    t = html.unescape(re.sub(r"<[^>]+>", "\n", t))
    return [re.sub(r"[ \t　]+", " ", x).strip() for x in t.split("\n") if x.strip()]


def find_vote_id():
    idx = get(BASE + "vote_ind.htm")
    for href, title in re.findall(r'HREF="(222-\d{4}-v\d{3})\.htm">([^<]+)</A>', idx, flags=re.I):
        if "問責" in title or ("関" in title and "決議" in title):
            return href, title
    return None, None


def main():
    vid = sys.argv[1] if len(sys.argv) > 1 else None
    title = ""
    if not vid:
        vid, title = find_vote_id()
        if not vid:
            print("NOT_POSTED: no censure row in vote_ind.htm yet (read %s UTC)" % datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M"))
            return
    url = BASE + vid + ".htm"
    raw = get(url)
    os.makedirs(os.path.join(HERE, "sources"), exist_ok=True)
    open(os.path.join(HERE, "sources", "vote_%s.htm" % vid), "w", encoding="utf-8").write(raw)
    L = lines(raw)
    tot = {}
    for i, x in enumerate(L):
        if x.startswith("投票総数"):
            tot["cast"] = int(re.sub(r"\D", "", x))
        m = re.match(r"賛成票 (\d+) 反対票 (\d+)", x)
        if m and "yes" not in tot:
            tot["yes"], tot["no"] = int(m.group(1)), int(m.group(2))
        if x.startswith("案件名") and i + 1 < len(L):
            title = title or L[i + 1]
    blocks, cur = [], None
    # page structure (checked on 222-1111-v002, 2026-11-26):
    #   <h4 class="party">会派名( N名)</h4>
    #   <li class="giin"><span class="pros">賛成</span><span class="cons"></span><span class="names">氏名</span></li>
    #   <li class="giin"><span class="pros"></span><span class="cons">反対</span><span class="names">氏名</span></li>
    #   <li class="giin"><span class="novote">...投票...なし...</span><span class="names">氏名</span></li>
    for m in re.finditer(r'<h4 class="party">([^<]+?)\(\s*(\d+)名\)</h4>|<li class="giin">(.*?)</li>', raw, flags=re.S):
        if m.group(1):
            cur = {"kaiha": m.group(1).strip(), "seats": int(m.group(2)), "yes": 0, "no": 0, "none": 0, "members": []}
            blocks.append(cur)
            continue
        if cur is None:
            continue
        li = m.group(3)
        name = re.sub(r"[\s　]+", " ", html.unescape(re.sub(r"<[^>]+>", "", (re.search(r'class="names">(.*?)</span>', li, flags=re.S) or [None, ""])[1]))).strip()
        if 'class="pros">賛成' in li:
            k = "yes"
        elif 'class="cons">反対' in li:
            k = "no"
        else:
            k = "none"
        cur[k] += 1
        cur["members"].append((k, name))
    rows = []
    for b in blocks:
        rows.append({"kaiha": b["kaiha"], "seats": b["seats"], "censure_yes": b["yes"], "censure_no": b["no"], "not_voting": b["none"], "member": "", "source": url})
        if b["kaiha"] in SWING:
            for k, n in b["members"]:
                rows.append({"kaiha": b["kaiha"], "seats": "", "censure_yes": int(k == "yes"), "censure_no": int(k == "no"), "not_voting": int(k == "none"), "member": n, "source": url})
    with open(os.path.join(HERE, "censure_by_kaiha.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    sy = sum(b["yes"] for b in blocks); sn = sum(b["no"] for b in blocks)
    print("TITLE:", title)
    print("URL:", url)
    print("TOTAL page: cast=%s yes=%s no=%s | parsed sum yes=%d no=%d %s" % (tot.get("cast"), tot.get("yes"), tot.get("no"), sy, sn, "(OK)" if (sy, sn) == (tot.get("yes"), tot.get("no")) else "(MISMATCH - check by hand)"))
    for b in blocks:
        print("  %-24s seats %3d  censure yes %3d  no %3d  not voting %2d" % (b["kaiha"], b["seats"], b["yes"], b["no"], b["none"]))
        if b["kaiha"] in SWING:
            for k, n in b["members"]:
                print("      %-5s %s" % (k, n))
    # Implied count for the tax bill (pre-registered mapping, see notes.md):
    #   bill YES  = ruling 会派 members who voted (either way) + swing members who voted AGAINST censure
    #   bill NO   = all other 会派 members who voted (their Shugiin 会派 voted against 閣法1) + swing members who voted FOR censure
    ruling_present = sum(b["yes"] + b["no"] for b in blocks if b["kaiha"] in RULING)
    swing_gov = sum(b["no"] for b in blocks if b["kaiha"] in SWING)
    swing_opp = sum(b["yes"] for b in blocks if b["kaiha"] in SWING)
    other_present = sum(b["yes"] + b["no"] for b in blocks if b["kaiha"] not in RULING and b["kaiha"] not in SWING)
    by, bn = ruling_present + swing_gov, other_present + swing_opp
    print("IMPLIED bill vote on this attendance: yes %d vs no %d (majority of a full house = %d)" % (by, bn, MAJORITY))
    adopted = tot.get("yes", sy) > tot.get("no", sn)
    if adopted:
        print("DECISION: NO_NOTE  (censure adopted %d-%d). Fill note_C_censure_template.txt branch A." % (tot.get("yes", sy), tot.get("no", sn)))
    else:
        print("DECISION: NO_SUBMISSION  (censure rejected %d-%d). Record numbers in notes.md; do not file a Yes note (one direction per market; timing evidence points No)." % (tot.get("yes", sy), tot.get("no", sn)))


if __name__ == "__main__":
    main()
