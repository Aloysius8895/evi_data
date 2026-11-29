"""Fast-submit filler for market B (0x169f02be...): House of Councillors plenary passes the food consumption tax
cut bill (閣法第1号, 222nd session) on or before 2026-12-09 14:59 UTC (23:59 JST). No direction locked.

It fetches the decisive sangiin.go.jp pages itself, checks the resolution criteria, fills a template and prints
the commands. It never submits and never runs claim.

  python -I fill.py          live check
  python -I fill.py --test   replay with a past bill: 商法及び国際海上物品運送法改正案 (閣法第21号), plenary 2026-11-25

Decisive (SEND YES / SEND NO): plenary vote page (本会議投票結果), plenary proceedings (公報 議事経過), bill page
(議案情報 参議院本会議経過). Near-decisive (NEAR ...): special committee vote on the bill page, or the plenary agenda
(議事日程) listing the bill. Exit codes: 0 SEND, 10 NEAR, 11 LEAD only, 1 NO SIGNAL, 5 past evidence cutoff.
"""
import html
import re
import sys
import time
import unicodedata
import urllib.request
from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]  # dephi_agent/
MARKET = "0x169f02be2177934e0d9fbb29c52b1d6d1891026c"
SHORT = "japan-food-tax"
UA = "Mozilla/5.0 (evidence-research-fastsubmit/0.1; low request rate)"
JST = timezone(timedelta(hours=9))
SG = "https://www.sangiin.go.jp"
WIN_OPEN = datetime(2026, 11, 24, 9, 11, 19, tzinfo=timezone.utc)
WIN_CLOSE = datetime(2026, 12, 9, 14, 59, tzinfo=timezone.utc)
DEADLINE_JST = date(2026, 12, 9)
EVIDENCE_CUTOFF = datetime(2026, 12, 8, 14, 59, tzinfo=timezone.utc)
NOW = datetime.now(timezone.utc)

LIVE = dict(key="飲食料品に係る消費税率の臨時的な引下げ", meisai="m222080222001.htm", bill_no="Cabinet bill No. 1, 222nd session",
            bill_en="the bill temporarily cutting the consumption tax rate on food and beverages and paying a worker support benefit",
            scan_from=max(date(2026, 11, 25), (NOW.astimezone(JST) - timedelta(days=3)).date()))
TEST = dict(key="商法及び国際海上物品運送法の一部を改正する法律案", meisai="m222080222021.htm", bill_no="Cabinet bill No. 21, 222nd session",
            bill_en="the bill amending the Commercial Code and the International Carriage of Goods by Sea Act",
            scan_from=date(2026, 11, 25))
COMMITTEE_EN = {"消費税・支援金法案に関する特別委員会": "Special Committee on the Consumption Tax and Support Payment Bills",
                "法務委員会": "Committee on Judicial Affairs"}

JA_EN = {"押しボタン": "electronic push-button vote", "起立": "standing vote", "異議の有無": "no-objection vote",
         "記名": "open ballot", "全会一致": "unanimous", "多数": "majority", "可決": "approved", "否決": "rejected"}
KD = {"〇": 0, "零": 0, "一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}
NUM = r"[0-9〇零一二三四五六七八九十百]+"


def kn(s):
    s = unicodedata.normalize("NFKC", s)
    if s.isdigit():
        return int(s)
    if not any(ch in s for ch in "十百"):  # 二四二 style (digit by digit)
        return int("".join(str(KD[ch]) for ch in s))
    n = cur = 0
    for ch in s:
        if ch == "百":
            n += (cur or 1) * 100
            cur = 0
        elif ch == "十":
            n += (cur or 1) * 10
            cur = 0
        else:
            cur = cur * 10 + KD[ch]
    return n + cur


def iso(dt):
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def en(d):
    return f"{d.day} {d.strftime('%B')} {d.year}"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=40) as r:
        raw, lm = r.read(), r.headers.get("Last-Modified")
    time.sleep(1.2)
    s = raw.decode("utf-8", errors="replace")
    return s, lm, (parsedate_to_datetime(lm) if lm else None)


def text(s):
    s = re.sub(r"(?s)<!--.*?-->", " ", s)
    s = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", s)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def flat(t):
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", t))


def jq(t):
    """Quote text: drop the line-wrap spaces the House pages put between Japanese characters."""
    return re.sub(r"(?<=[^\x00-\x7f])\s+(?=[^\x00-\x7f])", "", t).strip()


def reiwa(s):
    m = re.search(rf"令和({NUM})年({NUM})月({NUM})日", s)
    return date(2018 + kn(m[1]), kn(m[2]), kn(m[3])) if m else None


class Hit:
    def __init__(self, level, direction, kind, link, fields, pub_dt, tpl, when=None):
        self.level, self.direction, self.kind, self.link = level, direction, kind, link
        self.fields, self.pub_dt, self.tpl, self.when = fields, pub_dt, tpl, when


def base_fields(c, link, lm):
    return dict(bill_en=c["bill_en"], bill_no=c["bill_no"], link=link, last_modified=lm or "not sent",
                read_utc=NOW.strftime("%Y-%m-%d %H:%M"))


def in_window(d):
    """Plenary date (JST) inside the window: after 2026-11-24 18:11 JST, on or before 2026-12-09 JST."""
    return date(2026, 11, 25) <= d <= DEADLINE_JST


def check_votes(c, log):
    url = f"{SG}/japanese/touhyoulist/222/vote_ind.htm"
    s, _, _ = fetch(url)
    rows = re.findall(r'<A HREF="(222-\d{4}-v\d+\.htm)">([^<]*)</A>', s, re.I)
    mine = [(h, t) for h, t in rows if c["key"] in flat(t) and "修正案" not in t and "決議" not in t]
    log.append(f"votes: {len(rows)} plenary votes listed, {len(mine)} on the bill")
    hits = []
    for href, title in mine:
        u = f"{SG}/japanese/touhyoulist/222/{href}"
        ps, lm, lm_dt = fetch(u)
        t = text(ps)
        m = re.search(r"投票総数 (\d+) 賛成票 (\d+) 反対票 (\d+)", t)
        dm = re.search(r"第222回国会 (\d{4})年 (\d+)月 (\d+)日 投票結果", t)
        if not (m and dm):
            hits.append(Hit("LEAD", "?", "vote_unparsed", u, {"line": title}, lm_dt, None))
            continue
        total, yes, no = map(int, m.groups())
        d = date(int(dm[1]), int(dm[2]), int(dm[3]))
        ok = yes > no
        f = base_fields(c, u, lm)
        f.update(vote_date_en=en(d), verb="approved" if ok else "rejected", tally=f"{yes} votes to {no} with {total} votes cast",
                 record_en=f"plenary vote result of {en(d)}", record_ja="本会議投票結果",
                 quote_ja=f"{jq(title.strip())} 投票総数 {total} 賛成票 {yes} 反対票 {no}",
                 quote_en=f"{title_en(title)}: votes cast {total}, in favour {yes}, against {no}",
                 timing_line="The page lists each member's vote by parliamentary group.",
                 result_en="approved" if ok else "not approved", direction="Yes" if ok else "No",
                 calc=f"{yes} in favour vs {no} against out of {total} cast; {'a majority' if ok else 'no majority'} of the votes cast "
                      f"(Constitution art. 56: majority of members present), so the bill was {'approved' if ok else 'not approved'}.")
        lvl = "SEND" if in_window(d) else "LEAD"
        hits.append(Hit(lvl, f["direction"], "vote", u, f, lm_dt, "note_template_vote.txt", d))
    return hits


def title_en(title):
    m = re.match(r"\s*日程第(\S+?)\s", title)
    return f"agenda item {kn(m[1])}, the bill (Cabinet bill, sent by the House of Representatives)" if m else "the bill"


def check_keika(c, log):
    base = f"{SG}/japanese/joho1/kousei/koho/222/"
    s, _, _ = fetch(base + "keika.htm")
    days = sorted(set(re.findall(r'value="keika/h(\d{8})\.htm"', s)))
    todo = [d for d in days if datetime.strptime(d, "%Y%m%d").date() >= c["scan_from"]]
    log.append(f"keika: {len(days)} plenary days listed, checked {len(todo)} from {c['scan_from']}")
    hits = []
    for ds in todo:
        u = f"{base}keika/h{ds}.htm"
        ps, lm, lm_dt = fetch(u)
        t = text(ps)
        f0 = flat(t)
        i = f0.find(c["key"])
        if i < 0:
            continue
        m = re.search(r"右の議案は、(.{0,200}?)(可決|否決)された", f0[i:])
        if not m:
            hits.append(Hit("LEAD", "?", "keika_unparsed", u, {"line": f0[i:i + 150]}, lm_dt, None))
            continue
        d = datetime.strptime(ds, "%Y%m%d").date()
        ok = m[2] == "可決"
        tm = re.search(rf"賛成({NUM})、反対({NUM})", m[1])
        yes, no = (kn(tm[1]), kn(tm[2])) if tm else (None, None)
        ti = t.find("右の議案は")
        q = jq(t[ti: t.find("された。", ti) + 4])
        op = re.search(rf"開会(午前|午後)({NUM})時(?:({NUM})分)?", f0)
        hh = (kn(op[2]) % 12 + (12 if op[1] == "午後" else 0)) if op else 0
        mm = kn(op[3]) if op and op[3] else 0
        f = base_fields(c, u, lm)
        f.update(vote_date_en=en(d), verb="approved" if ok else "rejected",
                 tally=(f"{yes} votes to {no}" if tm else "result recorded without a tally"),
                 record_en=f"House Gazette plenary proceedings of {en(d)}", record_ja="参議院公報 本会議 議事経過", quote_ja=q,
                 quote_en=(f"after the committee chair's report, the bill was put to a vote and {'approved' if ok else 'rejected'}"
                           + (f", {yes} in favour and {no} against" if tm else "")),
                 timing_line=f"The sitting opened {hh:02d}:{mm:02d} JST ({(hh - 9) % 24:02d}:{mm:02d} UTC) on {d.isoformat()}.",
                 result_en="approved" if ok else "not approved", direction="Yes" if ok else "No",
                 calc=(f"{yes} in favour vs {no} against; the record states the result ({m[2]})." if tm else f"The record states the result ({m[2]})."))
        hits.append(Hit("SEND" if in_window(d) else "LEAD", f["direction"], "keika", u, f, lm_dt, "note_template_vote.txt", d))
    return hits


def check_bill(c, log):
    u = f"{SG}/japanese/joho1/kousei/gian/222/meisai/{c['meisai']}"
    s, lm, lm_dt = fetch(u)
    t = text(s)
    a, b, e = t.find("参議院委員会等経過"), t.find("参議院本会議経過"), t.find("衆議院委員会等経過")
    com, ple = t[a:b], t[b:e]
    cd = re.search(r"議決日 (令和\d+年\d+月\d+日)", com)
    cr = re.search(r"議決 (\S*(?:可決|否決|修正|撤回|未了)\S*)", com)
    pd = re.search(r"議決日 (令和\d+年\d+月\d+日)", ple)
    pr = re.search(r"議決 (\S*(?:可決|否決|修正|撤回|未了)\S*)", ple)
    pm = re.search(r"採決態様 (\S+) 採決方法 (\S+)", ple)
    cname = re.search(r"付託委員会等 (\S+)", com)
    log.append(f"bill page: committee 議決日={cd[1] if cd else '-'} 議決={cr[1] if cr else '-'}; "
               f"plenary 議決日={pd[1] if pd else '-'} 議決={pr[1] if pr else '-'}; LM {lm}")
    hits = []
    if "撤回" in t:
        hits.append(Hit("LEAD", "No", "bill_withdrawn?", u, {"line": "撤回 appears on the bill page"}, lm_dt, None))
    if pd and pr:
        d = reiwa(pd[1])
        res = pr[1]
        ok = res == "可決"
        f = base_fields(c, u, lm)
        f.update(vote_date_en=en(d), verb="approved" if ok else ("rejected" if "否決" in res else f"decided ({res}) on"),
                 tally=f"by {JA_EN.get(pm[2], pm[2]) if pm else 'an unstated method'} ({JA_EN.get(pm[1], pm[1]) if pm else '-'})",
                 record_en="bill record (議案情報), House of Councillors plenary section", record_ja="議案情報 参議院本会議経過",
                 quote_ja=f"参議院本会議経過 議決日 {pd[1]} 議決 {res}" + (f" 採決態様 {pm[1]} 採決方法 {pm[2]}" if pm else ""),
                 quote_en=f"House of Councillors plenary: decided {d.isoformat()}, result {JA_EN.get(res, res)}",
                 timing_line="", result_en="approved" if ok else f"not approved ({res})", direction="Yes" if ok else "No",
                 calc="None needed; the result is stated on the record.")
        lvl = "SEND" if in_window(d) and (ok or "否決" in res) else "LEAD"  # 修正 etc.: read by hand
        hits.append(Hit(lvl, f["direction"], "bill_plenary", u, f, lm_dt, "note_template_vote.txt", d))
    elif cd and cr:
        d = reiwa(cd[1])
        ok = cr[1] == "可決" or "修正" in cr[1]
        cj = cname[1] if cname else "委員会"
        ce = COMMITTEE_EN.get(cj, cj)
        left = (DEADLINE_JST - d).days
        f = base_fields(c, u, lm)
        f.update(fact_line=f"The House of Councillors {ce} {'approved' if ok else 'rejected'} {c['bill_en']} ({c['bill_no']}) on {en(d)}.",
                 record_en="bill record (議案情報), committee section", record_ja="議案情報 参議院委員会等経過",
                 quote_ja=f"付託委員会等 {cj} 議決日 {cd[1]} 議決 {cr[1]}",
                 quote_en=f"committee {ce}, decided {d.isoformat()}, result {JA_EN.get(cr[1], cr[1])}",
                 step_line=(f"This is the committee step before the plenary vote; the plenary section of the same page was blank at reading time, "
                            f"and {left} days remained from the committee vote to the 9 December deadline."),
                 direction="Yes" if ok else "No (committee rejection; the plenary can still vote)",
                 calc=f"{d.isoformat()} to 2026-12-09 = {left} days.")
        if ok and d <= DEADLINE_JST:
            hits.append(Hit("NEAR", "Yes", "committee", u, f, lm_dt, "note_template_near.txt", d))
        else:
            hits.append(Hit("LEAD", "No?", "committee_rejected", u, {"line": f["quote_ja"]}, lm_dt, None))
    return hits


def check_agenda(c, log):
    u = f"{SG}/japanese/joho1/kousei/koho/222/nittei/ni0600000.htm"
    s, lm, lm_dt = fetch(u)
    t = text(s)
    blocks = re.split(r"(?=【第\d+号)", t)
    hits = []
    n = 0
    for blk in blocks:
        fb = flat(blk)
        i = fb.find(c["key"])
        if i < 0 or "議事日程" not in fb:
            continue
        n += 1
        hdr = re.match(r"【第(\d+)号[^】]*】", blk)
        nm = re.search(rf"議事日程第({NUM})号", fb)
        d = reiwa(fb[fb.find("議事日程"):])
        item = re.findall(rf"第({NUM})", fb[:i])
        if not d:
            continue
        ok = d <= DEADLINE_JST
        raw = blk[blk.find("○議事日程"):]
        q = jq(raw[: raw.find("（内閣提出") if "（内閣提出" in raw else 200])
        f = base_fields(c, u, lm)
        f.update(fact_line=(f"The House of Councillors plenary agenda (議事日程) No. {kn(nm[1]) if nm else '?'}, published in House Gazette "
                            f"No. {hdr[1] if hdr else '?'}, lists {c['bill_en']} ({c['bill_no']}) as item {kn(item[-1]) if item else '?'} "
                            f"for the plenary of {en(d)}."),
                 record_en=f"House Gazette No. {hdr[1] if hdr else '?'}, plenary agenda", record_ja="参議院公報 議事日程", quote_ja=q,
                 quote_en=f"plenary agenda for {d.isoformat()}, item {kn(item[-1]) if item else '?'}: the bill",
                 step_line=(f"The agenda schedules the plenary vote for {en(d)}, "
                            f"{(DEADLINE_JST - d).days} days before the deadline date." if ok else
                            f"The agenda schedules the plenary for {en(d)}, after the 9 December deadline."),
                 direction="Yes" if ok else "No",
                 calc=f"{d.isoformat()} vs deadline 2026-12-09: {'on or before' if ok else 'after'}.")
        hits.append(Hit("NEAR", f["direction"], "agenda", u, f, lm_dt, "note_template_near.txt", d))
    log.append(f"agenda: {len(blocks) - 1} gazette blocks, {n} list the bill; LM {lm}")
    return hits


def fill(h):
    tpl = (HERE / h.tpl).read_text(encoding="utf-8")
    out = tpl.format(**h.fields)
    return re.sub(r" +\n", "\n", out.replace("  ", " "))


def commands(note_path, link, pub, direction):
    p = "DELPHI_AGENT_ID=chill-miner-2"
    return [
        "cd \"c:/maven/Trading/Evidence Mining/dephi_agent/gensyn-delphi-skills\"",
        f"{p} npm run evidence -- entry-state --market {MARKET}",
        f"{p} python -I ../scripts/freshness_check.py --market {MARKET} --published {pub} --live-pot <judgementPotRemainingBaseUnits/1e6 from entry-state>",
        f"{p} npm run evidence -- list --market {MARKET}",
        f"{p} npm run evidence -- limits",
        f'{p} npm run evidence -- claim --market {MARKET} --note "food tax bill House of Councillors record ({direction})"',
        f"{p} npm run evidence -- submit --market {MARKET} --note-file \"{note_path}\" --link {link}",
        f"{p} npm run evidence -- result --id <id> --wait",
    ]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    test = "--test" in sys.argv
    c = TEST if test else LIVE
    log, hits, errs = [], [], []
    for name, fn in (("votes", check_votes), ("keika", check_keika), ("bill", check_bill), ("agenda", check_agenda)):
        try:
            hits += fn(c, log)
        except Exception as e:  # noqa: BLE001
            errs.append(f"{name}: {type(e).__name__} {str(e)[:120]}")
    print(f"[{NOW.strftime('%Y-%m-%d %H:%M:%S')} UTC] market B {MARKET} "
          f"{'TEST: 商法改正案 (閣法第21号), plenary 2026-11-25' if test else 'LIVE'}")
    for x in log:
        print("  state:", x)
    for e in errs:
        print("  ERROR:", e)
    for h in hits:
        if h.level == "LEAD":
            print(f"  LEAD (manual check, not auto-send) {h.kind} [{h.direction}]: {h.fields.get('line', h.fields.get('quote_ja', ''))} <{h.link}>")
    good = [h for h in hits if h.level in ("SEND", "NEAR")]
    dirs = {h.direction for h in good if h.level == "SEND"}
    if len(dirs) > 1:
        print("CONFLICT: decisive records disagree; do not send. " + "; ".join(f"{h.kind}={h.direction}" for h in good))
        return 3
    good.sort(key=lambda h: ({"SEND": 0, "NEAR": 1}[h.level], {"vote": 0, "keika": 1, "bill_plenary": 2, "committee": 3, "agenda": 4}[h.kind]))
    if not good:
        print("NO SIGNAL  " + " | ".join(log + errs))
        return 11 if any(h.level == "LEAD" for h in hits) else 1
    h = good[0]
    note = fill(h)
    if test:
        out = HERE / f"test_note_{h.kind}.txt"
        for g in good[1:]:
            (HERE / f"test_note_{g.kind}.txt").write_text(fill(g), encoding="utf-8")
    else:
        d = ROOT / "submissions" / f"{NOW.strftime('%Y%m%d')}_{SHORT}"
        d.mkdir(parents=True, exist_ok=True)
        out = d / "note_final.txt"
    out.write_text(note, encoding="utf-8")
    pub = iso(h.pub_dt) if h.pub_dt else iso(NOW)
    if h.level == "SEND":
        print(f"SEND {h.direction.upper()}")
    else:
        print(f"NEAR {h.direction.split()[0].upper()} ({h.kind}: not the plenary vote itself; read the note, then decide)")
    print(f"  record: {h.kind}; record date (JST) {h.when}; HTTP Last-Modified {h.fields['last_modified']}; read {iso(NOW)}; use --published {pub}")
    print(f"  link: {h.link}")
    print(f"  note: {out} ({len(note)} chars)")
    if len(note) > 2000:
        print("  WARNING: note over 2,000 characters")
    for g in good[1:]:
        print(f"  also hit: {g.level} {g.direction} {g.kind} <{g.link}>")
    if not test and NOW > EVIDENCE_CUTOFF:
        print("PAST EVIDENCE CUTOFF 2026-12-08 14:59 UTC: do not submit.")
        return 5
    print("  commands:")
    for cmd in commands(str(out).replace("\\", "/"), h.link, pub, h.direction.split()[0]):
        print("    " + cmd)
    return 0 if h.level == "SEND" else 10


if __name__ == "__main__":
    sys.exit(main())
