"""Fast-submit filler for market A (0xfee878bd...): House of Representatives extends the 222nd Diet session.

Direction on this market is locked Yes (first note 876b7f76, 2026-11-28). This script never prints SEND NO.
It fetches the decisive shugiin.go.jp pages itself, checks the resolution criteria, fills a template and
prints the commands. It never submits and never runs claim.

  python -I fill.py            live check (prints SEND YES / NEAR YES / NO SIGNAL)
  python -I fill.py --test     replay the 216th session's 2024-12-20 extension (writes fast_submit/test_note_*.txt)

Exit codes: 0 SEND, 10 NEAR (committee step, read before sending), 1 NO SIGNAL, 2 fetch error only,
4 record points to No (not sent: direction locked), 5 past evidence cutoff.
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
MARKET = "0xfee878bd1cbb4ce4c56466242200ed29cbc2c5a9"
SHORT = "japan-diet-extension"
UA = "Mozilla/5.0 (evidence-research-fastsubmit/0.1; low request rate)"
JST = timezone(timedelta(hours=9))
SH = "https://www.shugiin.go.jp"
EVIDENCE_CUTOFF = datetime(2026, 12, 10, 14, 59, tzinfo=timezone.utc)

LIVE = dict(
    sess=222, sess_en="222nd", kind="臨時会", convened=date(2026, 10, 5), convened_ja="令和8年10月5日",
    orig_days=69, sched_end=date(2026, 12, 12),
    win_open=datetime(2026, 11, 27, 16, 54, 14, tzinfo=timezone.utc),
    win_close=datetime(2026, 12, 11, 14, 59, tzinfo=timezone.utc),
    scan_from=date(2026, 11, 28), kouhou_menu="kaiji_m.htm", baseline="the session list (kaiki.htm) showed no extension "
    "for the 222nd session when read at 2026-11-28 00:26 UTC, after the window opened",
)
TEST = dict(
    sess=216, sess_en="216th", kind="臨時会", convened=date(2024, 11, 28), convened_ja="令和6年11月28日",
    orig_days=24, sched_end=date(2024, 12, 21),
    win_open=datetime(2024, 11, 28, 0, 0, tzinfo=timezone.utc),
    win_close=datetime(2024, 12, 20, 14, 59, tzinfo=timezone.utc),
    scan_from=date(2024, 12, 19), kouhou_menu="k216_m.htm", baseline="(test) window opened at convocation",
)

KD = {"〇": 0, "零": 0, "一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}
NUM = r"[0-9〇零一二三四五六七八九十百]+"
NOW = datetime.now(timezone.utc)


def kn(s):
    s = unicodedata.normalize("NFKC", s)
    if s.isdigit():
        return int(s)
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
    for enc in ("utf-8", "cp932"):
        try:
            s = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    else:
        s = raw.decode("cp932", errors="replace")
    lm_dt = parsedate_to_datetime(lm) if lm else None
    return s, lm, lm_dt


def text(s, keep_comments=False):
    if not keep_comments:
        s = re.sub(r"(?s)<!--.*?-->", " ", s)
    s = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", s)
    t = html.unescape(re.sub(r"<[^>]+>", " ", s))
    return re.sub(r"\s+", " ", t).strip()


def jq(t):
    """Quote text: drop the line-wrap spaces the House pages put between Japanese characters."""
    return re.sub("(?<=[^ -~])" + chr(92) + "s+(?=[^ -~])", "", t).strip()


def flat(t):
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", t))


def end_from(start_m, start_d, end_m, end_d, year):
    start = date(year, start_m, start_d)
    end = date(year + (1 if end_m < start_m else 0), end_m, end_d)
    return start, end


class Hit:
    def __init__(self, level, kind, link, fields, pub_dt, note_tpl):
        self.level, self.kind, self.link, self.fields, self.pub_dt, self.tpl = level, kind, link, fields, pub_dt, note_tpl


def common_fields(c, link, lm, read):
    return dict(sess=c["sess_en"], sched_close_en=en(c["sched_end"]), sched_close_iso=c["sched_end"].isoformat(),
                win_open=iso(c["win_open"])[:16].replace("T", " "), win_close=iso(c["win_close"])[:16].replace("T", " "),
                convened_iso=c["convened"].isoformat(), orig_days=c["orig_days"], link=link,
                last_modified=lm or "not sent", read_utc=read.strftime("%Y-%m-%d %H:%M"))


RX_VOTE = re.compile(rf"本国会の会期を(?P<m1>{NUM})月(?P<d1>{NUM})日から(?:(?P<m2>{NUM})月)?(?P<d2>{NUM})日まで(?P<n>{NUM})日間延長するの件(?P<who>\([^)]*\))?(?P<res>右件は、(?:可決|否決)した)")
RX_COMM = re.compile(rf"会期は、(?P<m1>{NUM})月(?P<d1>{NUM})日から(?:(?P<m2>{NUM})月)?(?P<d2>{NUM})日まで(?P<n>{NUM})日間延長すべきものと答申することに、協議決定した")


def check_keika(c, log):
    """本会議開会情報 -> 議事経過 pages of each sitting on/after scan_from. Returns hits."""
    hits = []
    url = f"{SH}/internet/itdb_honkaigi.nsf/html/honkai/kaikai.htm"
    s, lm, _ = fetch(url)
    a = s.find(f'<a name="{c["sess"]}"></a>')
    b = s.find("<a name=", a + 10)
    block = s[a:b if b > 0 else None]
    rows = re.findall(r"(令和\s*\d+年\s*\d+月\s*\d+日).*?href=\"(nittei\d{8}\.htm)\".*?href=\"(keika\d{8}\.htm)\"", block, re.S)
    dates = []
    for _, nit, kei in rows:
        d = datetime.strptime(kei[5:13], "%Y%m%d").date()
        if d >= c["scan_from"]:
            dates.append((d, nit, kei))
    log.append(f"kaikai: {len(rows)} sittings listed for session {c['sess']}, {len(dates)} on/after {c['scan_from']}")
    for d, nit, kei in sorted(dates):
        ku = f"{SH}/internet/itdb_honkaigi.nsf/html/honkai/{kei}"
        ks, klm, klm_dt = fetch(ku)
        kt = text(ks)
        f = flat(kt)
        m = RX_VOTE.search(f)
        if not m:
            nu = f"{SH}/internet/itdb_honkaigi.nsf/html/honkai/{nit}"
            ns, nlm, nlm_dt = fetch(nu)
            nf = flat(text(ns))
            if "延長" in nf and "会期" in nf:
                hits.append(Hit("LEAD", "nittei", nu, {"line": nf[nf.find("会期") - 40: nf.find("会期") + 80]}, nlm_dt, None))
            continue
        op = re.search(r"開会時刻午後(\d+)時(\d+)分|開会時刻午前(\d+)時(\d+)分", f)
        cl = re.search(r"散会時刻(午[前後])(\d+)時(\d+)分", f)
        if op:
            hh, mm = (int(op.group(1)) + 12, int(op.group(2))) if op.group(1) else (int(op.group(3)), int(op.group(4)))
            if hh == 24:
                hh = 12
            open_dt = datetime(d.year, d.month, d.day, hh, mm, tzinfo=JST)
        else:
            open_dt = datetime(d.year, d.month, d.day, 0, 0, tzinfo=JST)
        start, end = end_from(kn(m["m1"]), kn(m["d1"]), kn(m["m2"]) if m["m2"] else kn(m["m1"]), kn(m["d2"]), d.year)
        days = kn(m["n"])
        passed = "可決" in m["res"]
        q = kt[kt.find("本国会の会期"):]
        q = q[: q.find("した。") + 3] if "した。" in q else q[:120]
        flds = dict(days=days, new_end_en=en(end), start_en=en(start), record_en=f"plenary proceedings for {en(d)}",
                    record_ja=f"本会議 議事経過 {d.isoformat()}",
                    quote_ja=jq(q), quote_en=f"the motion to extend this Diet session by {days} days, from {start.strftime('%B')} {start.day} to "
                    f"{end.strftime('%B')} {end.day} (moved by the Speaker), was {'passed' if passed else 'rejected'}",
                    timing_line=f"The sitting opened {open_dt.strftime('%H:%M')} JST ({iso(open_dt)[11:16]} UTC, {d.isoformat()})"
                    + (f" and adjourned {(int(cl.group(2)) % 12 + (12 if cl.group(1) == '午後' else 0)):02d}:{int(cl.group(3)):02d} JST." if cl else "."),
                    window_line=f"The vote recorded here took place in the sitting of {en(d)} that opened at {iso(open_dt)[:16].replace('T', ' ')} UTC, inside that window.",
                    _vote_dt=open_dt, _end=end, _passed=passed)
        flds.update(common_fields(c, ku, klm, NOW))
        hits.append(Hit("SEND" if passed else "NO", "keika", ku, flds, klm_dt or NOW, "note_template_vote.txt"))
    return hits


def check_index(c, log, test):
    url = f"{SH}/internet/index.nsf/html/index.htm"
    s, lm, lm_dt = fetch(url)
    t = text(s, keep_comments=test)
    f = flat(t)
    rx = re.compile(rf"第{c['sess']}回国会\({c['kind']}\)は、{c['convened_ja']}に召集されました。会期は(\d+)月(\d+)日から(\d+)日間延長され、(\d+)月(\d+)日までの(\d+)日間となりました。")
    m = rx.search(f)
    cur = re.search(rf"第{c['sess']}回国会\({c['kind']}\)は、[^。]*召集されました。会期:?[^第]{{0,40}}", f)
    log.append("index: " + (cur.group(0)[:90] if cur else "no session line found"))
    if not m:
        return []
    y = c["convened"].year
    start, end = end_from(int(m[1]), int(m[2]), int(m[4]), int(m[5]), y)
    days = int(m[3])
    q = f"会期は{m[1]}月{m[2]}日から{m[3]}日間延長され、{m[4]}月{m[5]}日までの{m[6]}日間となりました。"
    flds = dict(days=days, new_end_en=en(end), start_en=en(start), record_en="home page session line",
                record_ja="衆議院トップページ", quote_ja=q,
                quote_en=f"the session was extended by {days} days from {start.strftime('%B')} {start.day}, making a {m[6]}-day session ending {end.strftime('%B')} {end.day}",
                timing_line="The page does not give the vote time." + (" (Test: line read from the page's HTML comment template.)" if test else ""),
                window_line=f"The page showed this line when read at {NOW.strftime('%Y-%m-%d %H:%M')} UTC, before the window end, and {c['baseline']}.",
                _vote_dt=None, _end=end, _passed=True)
    flds.update(common_fields(c, url, lm, NOW))
    return [Hit("SEND", "index", url, flds, lm_dt or NOW, "note_template_vote.txt")]


def check_kaiki(c, log):
    url = f"{SH}/internet/itdb_annai.nsf/html/statics/shiryo/kaiki.htm"
    s, lm, lm_dt = fetch(url)
    m = re.search(rf"<td>第{c['sess']}回（[^<]*）</td>\s*<td>([^<]*)</td>\s*<td>([^<]*)</td>\s*<td[^>]*>([^<]*)</td>\s*<td[^>]*>([^<]*)</td>\s*<td[^>]*>([^<]*)</td>", s)
    if not m:
        log.append("kaiki: row not found")
        return []
    ext = m[5].strip()
    log.append(f"kaiki: {c['sess']} row end='{m[2].strip()}' total='{m[3]}' original='{m[4]}' extension='{ext}'")
    if not ext or not re.match(r"\d+日", unicodedata.normalize("NFKC", ext)):
        return []
    days = int(re.match(r"\d+", unicodedata.normalize("NFKC", ext))[0])
    start = c["sched_end"] + timedelta(days=1)
    end = c["sched_end"] + timedelta(days=days)
    q = f"第{c['sess']}回（{c['kind']}） {m[1]} {m[2].strip() or '(終了日空欄)'} {m[3]} {m[4]} 延長{ext}"
    flds = dict(days=days, new_end_en=en(end), start_en=en(start), record_en="session list (国会会期一覧), extension column",
                record_ja="国会会期一覧", quote_ja=q,
                quote_en=f"session {c['sess']}, convened {c['convened'].isoformat()}, closing date {m[2].strip() or 'blank'}, total {m[3].replace('日', ' days')}, original {m[4].replace('日', ' days')}, extension {days} days",
                timing_line="The page does not give the vote time.",
                window_line=f"The page showed the extension when read at {NOW.strftime('%Y-%m-%d %H:%M')} UTC, before the window end, and {c['baseline']}.",
                _vote_dt=None, _end=end, _passed=True)
    flds.update(common_fields(c, url, lm, NOW))
    return [Hit("SEND", "kaiki", url, flds, lm_dt or NOW, "note_template_vote.txt")]


def check_kouhou(c, log):
    base = f"{SH}/internet/itdb_kouhou.nsf/html/kouhou/"
    s, _, _ = fetch(base + c["kouhou_menu"])
    lists = sorted(set(re.findall(rf"it{c['sess']}(\d{{4}})_l\.htm", s)))
    hits = []
    todo = [mmdd for mmdd in lists if date(c["convened"].year if int(mmdd[:2]) >= c["convened"].month else c["convened"].year + 1,
                                           int(mmdd[:2]), int(mmdd[2:])) >= c["scan_from"]]
    log.append(f"kouhou: {len(lists)} issues listed, {len(todo)} on/after {c['scan_from']}")
    for mmdd in todo:
        ls, _, _ = fetch(base + f"it{c['sess']}{mmdd}_l.htm")
        subs = re.findall(r'HREF="([0-9A-F]+_\d+\.htm)">([^<]*)<', ls, re.I)
        for href, label in subs:
            if not any(k in label for k in ("常任委員長会議", "議院運営委員会", "議事経過")):
                continue
            u = base + href
            ps, plm, plm_dt = fetch(u)
            pt = text(ps)
            f = flat(pt)
            issue = re.search(r"衆議院公報第(\d+)号", f)
            dm = re.search(r"(令和\d+年\d+月\d+日)", f)
            m = RX_COMM.search(f)
            if m and dm:
                y, mo, dd = map(int, re.findall(r"\d+", dm[1]))
                d = date(2018 + y, mo, dd)
                start, end = end_from(kn(m["m1"]), kn(m["d1"]), kn(m["m2"]) if m["m2"] else kn(m["m1"]), kn(m["d2"]), d.year)
                days = kn(m["n"])
                body = re.findall(r"△([^△(（]*?)[（(]第[^）)]*回[）)]", f[: m.start()])
                body_ja = body[-1] if body else label
                body_en = {"常任委員長会議": "meeting of standing committee chairs", "議院運営委員会": "Committee on Rules and Administration"}.get(body_ja, body_ja)
                q = pt[pt.find("会期は、"):]
                q = q[: q.find("協議決定した。") + 7]
                flds = dict(body_en=body_en, date_en=en(d), days=days, start_en=en(start), new_end_en=en(end),
                            record_en=f"Gazette No.{issue[1] if issue else '?'}, committee proceedings, {body_ja}",
                            record_ja=f"衆議院公報 委員会経過 {body_ja}", quote_ja=jq(q),
                            step_line=("this record is that consultation step" if body_ja == "常任委員長会議" else
                                       "this record is the committee's agreement on that report"),
                            quote_en=f"agreed to report that the session should be extended by {days} days, from {start.strftime('%B')} {start.day} to {end.strftime('%B')} {end.day}",
                            plenary_status="No plenary extension vote appeared on the House plenary proceedings (議事経過) pages at reading time.", _vote_dt=None, _end=end, _passed=True)
                flds.update(common_fields(c, u, plm, NOW))
                hits.append(Hit("NEAR", "kouhou_" + body_ja, u, flds, plm_dt or NOW, "note_template_agenda.txt"))
            if RX_VOTE.search(f):
                hits.append(Hit("LEAD", "kouhou_keika", u, {"line": "Gazette plenary record has an extension item (keika page should also have it)"}, plm_dt, None))
    return hits


def check_leads(c, log):
    hits = []
    pages = {"shugiintv": "https://www.shugiintv.go.jp/jp/index.php",
             "kantei_press": "https://www.kantei.go.jp/jp/tyoukanpress/index.html",
             "jimin_news": "https://www.jimin.jp/news/"}
    for k, u in pages.items():
        try:
            s, lm, lm_dt = fetch(u)
        except Exception as e:  # noqa: BLE001
            log.append(f"{k}: ERROR {str(e)[:80]}")
            continue
        t = text(s)
        if k == "shugiintv":
            m = re.search(r"期間は(\d{4})年(\d+)月(\d+)日から(\d{4})年?(\d+)月(\d+)日まで", t)
            log.append("shugiintv: " + (m.group(0) if m else "period line not found"))
            if m and date(int(m[4]), int(m[5]), int(m[6])) > c["sched_end"]:
                hits.append(Hit("LEAD", k, u, {"line": m.group(0)}, lm_dt, None))
        else:
            ls = [x for x in re.split(r"(?<=。)|\s{2,}", t) if re.search(r"会期(の)?延長|会期を延長|延長幅", x)]
            log.append(f"{k}: {len(ls)} lines mention 会期延長")
            for x in ls[:3]:
                hits.append(Hit("LEAD", k, u, {"line": x[:160]}, lm_dt, None))
    return hits


def fill(h):
    tpl = (HERE / h.tpl).read_text(encoding="utf-8")
    return tpl.format(**{k: v for k, v in h.fields.items() if not k.startswith("_")})


def commands(note_path, link, pub):
    p = "DELPHI_AGENT_ID=chill-miner-2"
    return [
        "cd \"c:/maven/Trading/Evidence Mining/dephi_agent/gensyn-delphi-skills\"",
        f"{p} npm run evidence -- entry-state --market {MARKET}",
        f"{p} python -I ../scripts/freshness_check.py --market {MARKET} --published {pub} --live-pot <judgementPotRemainingBaseUnits/1e6 from entry-state>",
        f"{p} npm run evidence -- list --market {MARKET}",
        f"{p} npm run evidence -- limits",
        f'{p} npm run evidence -- claim --market {MARKET} --note "222nd session extension record"',
        f"{p} npm run evidence -- submit --market {MARKET} --note-file \"{note_path}\" --link {link}",
        f"{p} npm run evidence -- result --id <id> --wait",
    ]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    test = "--test" in sys.argv
    c = TEST if test else LIVE
    log, hits, errs = [], [], []
    for name, fn in (("keika", lambda: check_keika(c, log)), ("index", lambda: check_index(c, log, test)),
                     ("kaiki", lambda: check_kaiki(c, log)), ("kouhou", lambda: check_kouhou(c, log)),
                     ("leads", lambda: [] if test else check_leads(c, log))):
        try:
            hits += fn()
        except Exception as e:  # noqa: BLE001
            errs.append(f"{name}: {type(e).__name__} {str(e)[:120]}")
    print(f"[{NOW.strftime('%Y-%m-%d %H:%M:%S')} UTC] market A {MARKET} {'TEST: 216th session 2024-12-20' if test else 'LIVE'}")
    for x in log:
        print("  state:", x)
    for e in errs:
        print("  ERROR:", e)
    # criteria filter
    good = []
    for h in hits:
        if h.level in ("SEND", "NEAR", "NO"):
            end = h.fields["_end"]
            vdt = h.fields["_vote_dt"]
            ok_end = end > c["sched_end"]
            ok_win = vdt is None or (c["win_open"] < vdt <= c["win_close"])
            if not (ok_end and ok_win):
                print(f"  REJECTED {h.kind}: end {end} > {c['sched_end']}? {ok_end}; vote in window? {ok_win}")
                continue
            if h.level == "SEND" and not h.fields["_passed"]:
                h.level = "NO"
            good.append(h)
    for h in hits:
        if h.level == "LEAD":
            print(f"  LEAD (manual check, not auto-send) {h.kind}: {h.fields.get('line', '')} <{h.link}>")
    if any(h.level == "NO" for h in good):
        print("RECORD POINTS TO NO (extension rejected). Direction on this market is locked Yes: NOT SENDING. Tell the user.")
        return 4
    order = {"SEND": 0, "NEAR": 1}
    prio = {"keika": 0, "index": 1, "kaiki": 2}
    good.sort(key=lambda h: (order[h.level], prio.get(h.kind, 3)))
    if not good:
        sline = " | ".join(log)
        print(f"NO SIGNAL  {sline}")
        return 2 if errs and not log else 1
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
    # --published for freshness_check: the earliest time the record can exist. shugiin re-stamps
    # Last-Modified on every batch, so for a plenary record use the sitting's opening time (conservative).
    vdt = h.fields.get("_vote_dt")
    pub = iso(vdt) if vdt else (iso(h.pub_dt) if h.pub_dt else iso(NOW))
    word = "SEND YES" if h.level == "SEND" else "NEAR YES (committee step, not the vote: read the note, then send)"
    print(word)
    print(f"  record: {h.kind}; HTTP Last-Modified {h.fields['last_modified']}; read {iso(NOW)}"
          + (f"; vote sitting opened {iso(vdt)}" if vdt else "") + f"; use --published {pub}")
    print(f"  link: {h.link}")
    print(f"  note: {out} ({len(note)} chars)")
    if len(note) > 2000:
        print("  WARNING: note over 2,000 characters")
    if not test and NOW > EVIDENCE_CUTOFF:
        print("PAST EVIDENCE CUTOFF 2026-12-10 14:59 UTC: do not submit.")
        return 5
    for g in good[1:]:
        print(f"  also hit: {g.level} {g.kind} <{g.link}>")
    print("  commands:")
    for cmd in commands(str(out).replace("\\", "/"), h.link, pub):
        print("    " + cmd)
    return 0 if h.level == "SEND" else 10


if __name__ == "__main__":
    sys.exit(main())
