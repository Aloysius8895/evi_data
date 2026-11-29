# PNOG (BT-Drs. 21/8869) watcher, version 2 (after method pre-review 2026-11-26, review_preround.md).
# Reads the primary records that show whether the 2nd/3rd reading falls in the 7-11 Dec 2026 sitting week
# and writes a note draft (plus the attachment copy) when a trigger fires for the first time.
#
# MUST be run with the anaconda python (has pypdf; dephi_agent/.venv does not) from THIS directory:
#   cd "c:/maven/Trading/Evidence Mining/dephi_agent/research/20261210_pnog"
#   python -I pnog_watch.py                      # full check
#   python -I pnog_watch.py --fast               # plenary JSON only (for the 10-min loop)
# Last stdout line: SIGNAL=<YES_Y3|YES_Y1|YES_Y5|NO_W51|CONFLICT|INFO|WAIT|ERROR>
# Downloads go to sources/watch/<UTC>/ (untrusted data, never executed). State: sources/watch/state.json.
import argparse, csv, datetime as dt, hashlib, html, io, json, os, re, shutil, sys, time, traceback
import urllib.request, urllib.error

UA = {"User-Agent": "Mozilla/5.0 (research)"}
DIPKEY = "R2BZaee.DjdCyihKZMf8AOjtScubP2EVydegzjmBIQ"  # public DIP key from dip.bundestag.de (valid to end May 2027)
PNOG = re.compile(r"Pflegeneuordnungsgesetz|Neuordnung der Pflegeversicherung|21/8869")
BT = "https://www.bundestag.de"
PLENAR_JSON = BT + "/apps/plenar/plenar/conferenceWeekJSON?year=2026&week={w}"
PDFS = {"to_komplett": BT + "/resource/blob/473452/Tagesordnung-komplett.pdf",
        "ablauf": BT + "/resource/blob/189966/f89198473d091065604f71eab8693570/ablaufplan-data.pdf",
        "ablauf_kw": BT + "/resource/blob/473454/710fba26441bf302f6034eaa163a6c15/Ablaufplan-kommende-Woche-data.pdf"}
LEAD = "Gesundheit"  # only the lead committee can trigger YES/NO; the others give INFO
COMMITTEES = {
    "Gesundheit": "/ajax/filterlist/de/ausschuesse/gesundheit/tagesordnungen/1078702-1078702",
    "Arbeit_Soziales": "/ajax/filterlist/de/ausschuesse/a11_arbeit_soziales/tagesordnungen/1065836-1065836",
    "Recht": "/ajax/filterlist/de/ausschuesse/recht-verbraucherschutz/tagesordnungen/1075028-1075028",
    "Haushalt": "/ajax/filterlist/de/ausschuesse/a08_haushalt/tagesordnungen/1068886-1068886",
    "Wohnen": "/ajax/filterlist/de/ausschuesse/a24_wohnen/Tagesordnungen/1076648-1076648"}
RSS_TO = BT + "/static/appdata/includes/rss/tagesordnungen.rss"
RSS_HIB = BT + "/static/appdata/includes/rss/hib.rss"
BR_TO = "https://www.bundesrat.de/SharedDocs/TO/1071/tagesordnung-1071.html"
DIP_VP = "https://search.dip.bundestag.de/api/v1/vorgangsposition?f.vorgang=340168"
MONTHS = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]
MON = {m: i + 1 for i, m in enumerate(MONTHS)}
MRE = "(" + "|".join(MONTHS) + ")"
WDAY = r"(Montag|Dienstag|Mittwoch|Donnerstag|Freitag|Samstag|Sonntag)"
WEEK50 = {dt.date(2026, 12, d) for d in range(7, 12)}
WEEK51 = {dt.date(2026, 12, d) for d in range(14, 19)}
STOP_AT = dt.datetime(2026, 12, 10, 5, 30, tzinfo=dt.timezone.utc)
# German status phrases on committee agendas -> English
ABSCHLUSS = [("Fortsetzung und Abschluss der Beratung", "continuation and conclusion of the deliberation"),
             ("Fortsetzung der Beratung und Abschluss", "continuation of the deliberation and conclusion"),
             ("Einführung und Abschluss der Beratung", "introduction and conclusion of the deliberation"),
             ("Beratung und Abschluss", "deliberation and conclusion"),
             ("Abschluss der Beratung", "conclusion of the deliberation"),
             ("abschließende Beratung", "final deliberation")]
WITHDRAWN = re.compile(r"abgesetzt|Absetzung|entfällt|von der Tagesordnung")
VOTES = re.compile(r"(?:Voten angefordert für den|Frist für die Abgabe der Voten):?\s*(\d{1,2}\.\d{1,2}\.20\d\d)")
SPLIT = re.compile(r"(?=Einziger Tagesordnungspunkt|Tagesordnungspunkt \d+|(?:(?<=\s)|^)[a-z]\) )")
HIB_OK = re.compile(r"(billigt|gebilligt|beschlossen|beschließt|angenommen|stimmt[^.]{0,60}zu|zugestimmt|abschließend beraten)")


class FetchError(Exception):
    pass


def fetch(url, headers=None, binary=False, ok404=False):
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            data = r.read()
            return r.status, (data if binary else data.decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        if e.code == 404 and ok404:
            return 404, (b"" if binary else "")
        raise FetchError(f"HTTP {e.code} {url}")
    except Exception as e:  # timeout, URLError, connection reset ...
        raise FetchError(f"{type(e).__name__}: {e} {url}")


def pdf_text(data):
    from pypdf import PdfReader
    try:
        rd = PdfReader(io.BytesIO(data))
        t = re.sub(r"\s+", " ", " ".join((p.extract_text() or "") for p in rd.pages))
        cd = (rd.metadata or {}).get("/CreationDate") if rd.metadata else None
        return t, (str(cd) if cd else None)
    except Exception:
        return "", None


def strip(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def ddmmyyyy(s):
    d, m, y = map(int, s.split("."))
    return dt.date(y, m, d)


# ---------- committee agenda analysis (pure function, tested with synthetic text) ----------
def analyze_committee_text(t):
    """Return session no., meeting date (from 'Sitzung ... am <Wochentag>, dem d. Monat yyyy' only),
    publication date ('Berlin, den ...'), hearing flag and one entry per agenda item that mentions the PNOG."""
    res = {"session": None, "meeting_date": None, "meeting_phrase": None, "berlin_den": None, "hearing": False, "items": []}
    m = re.search(r"(\d+)\.\s*(?:\(Sonder-\)\s*)?Sitzung des Ausschusses für [^,]{0,80}?(?:–[^–]{0,60}–\s*)?(?:findet statt\s*)?am\s+"
                  + WDAY + r",?\s+de[mn]\s+(\d{1,2})\.\s*" + MRE + r"\s+(20\d\d)", t)
    if m:
        res["session"] = m.group(1)
        res["meeting_date"] = dt.date(int(m.group(5)), MON[m.group(4)], int(m.group(3)))
        res["meeting_phrase"] = m.group(0)
    b = re.search(r"Berlin, den\s+(\d{1,2})\.\s*" + MRE + r"\s+(20\d\d)", t)
    if b:
        res["berlin_den"] = dt.date(int(b.group(3)), MON[b.group(2)], int(b.group(1)))
    head = t[:1200]
    res["hearing"] = bool(re.search(r"[Öö]ffentliche Anhörung", head))
    for seg in SPLIT.split(t):
        if not PNOG.search(seg):
            continue
        st = next(((de, en) for de, en in ABSCHLUSS if de in seg), None)
        fort = "Fortsetzung der Beratung" in seg and st is None
        res["items"].append({
            "status_de": st[0] if st else ("Fortsetzung der Beratung" if fort else None),
            "status_en": st[1] if st else ("continuation of the deliberation" if fort else None),
            "abschluss": st is not None, "fortsetzung_only": fort,
            "votes_due": [str(ddmmyyyy(v)) for v in VOTES.findall(seg)],
            "federfuehrend_afg": "Federführend: Ausschuss für Gesundheit" in seg,
            "withdrawn": bool(WITHDRAWN.search(seg)),
            "has_21_8869": "21/8869" in seg,
            "excerpt": seg[:900]})
    # withdrawal wording anywhere close to a PNOG mention (Änderungsmitteilung text sits outside the item)
    for mm in PNOG.finditer(t):
        if WITHDRAWN.search(t[max(0, mm.start() - 300): mm.end() + 300]):
            res["withdrawn_near"] = True
    return res


def classify_committee(c):
    """Grade one committee agenda (output of analyze_committee_text + committee name)."""
    out = []
    md = c["meeting_date"]
    for it in c["items"]:
        vd = {dt.date.fromisoformat(v) for v in it["votes_due"]}
        if it["withdrawn"] or c.get("withdrawn_near"):
            out.append(("CONFLICT", "withdrawn_wording")); continue
        if c["committee"] != LEAD:
            out.append(("INFO", "co-committee_" + (it["status_de"] or "listed"))); continue
        if vd & WEEK51 or (it["abschluss"] and md in WEEK51):
            out.append(("NO_W51", "lead_committee_conclusion_or_votes_14-18Dec")); continue
        if it["abschluss"] and md in WEEK50 and (not vd or vd & WEEK50):
            out.append(("YES_Y3", "lead_committee_conclusion_7-11Dec")); continue
        out.append(("INFO", f"lead_committee_listed_{it['status_de']}_{md}"))
    return out


# ---------- data collection ----------
def rss_items(url):
    _, body = fetch(url)
    items = []
    for it in re.findall(r"<item>(.*?)</item>", body, re.S):
        g = lambda tag: strip((re.search(rf"<{tag}>(.*?)</{tag}>", it, re.S) or [None, ""])[1])
        items.append({"title": g("title"), "link": g("link"), "pubDate": g("pubDate"), "description": g("description")})
    return items


def check_plenary(week, dl):
    _, body = fetch(PLENAR_JSON.format(w=week), {"Accept": "application/json"})
    open(os.path.join(dl, f"conferenceWeekJSON_w{week}.json"), "w", encoding="utf-8").write(body)
    d = json.loads(body)
    res = {"published": bool(d.get("conferences")), "sessions": [], "pnog_rows": [], "raw_file": os.path.join(dl, f"conferenceWeekJSON_w{week}.json"),
           "sha": hashlib.sha1(body.encode()).hexdigest()}
    for c in d.get("conferences", []):
        date = (c.get("conferenceDate") or {}).get("date")
        res["sessions"].append((c.get("conferenceNumber"), date))
        for r in c.get("rows", []):
            t = strip((r.get("topic") or {}).get("title")) + " | " + strip((r.get("topic") or {}).get("detail"))
            if PNOG.search(t):
                status = strip((r.get("status") or {}).get("title"))
                res["pnog_rows"].append({"key": f"{c.get('conferenceNumber')}|{r.get('top')}", "session": c.get("conferenceNumber"), "date": date,
                                         "time": r.get("time"), "top": r.get("top"), "text": t[:1500], "status": status,
                                         "second_third": "Zweite und dritte Beratung" in t,
                                         "withdrawn": bool(WITHDRAWN.search(t + " " + status))})
    return res


def check_pdf(name, url, dl):
    st, data = fetch(url, binary=True, ok404=True)
    res = {"http": st, "url": url, "hits": [], "dates": []}
    if st != 200 or not data.startswith(b"%PDF"):
        return res
    fn = os.path.join(dl, name + ".pdf"); open(fn, "wb").write(data); res["file"] = fn
    t, _ = pdf_text(data)
    res["dates"] = sorted({str(dt.date(int(y), MON[mo], int(d))) for _, d, mo, y in
                           re.findall(WDAY + r",?\s+(\d{1,2})\.\s*" + MRE + r"\s+(20\d\d)", t[:6000])})
    for m in PNOG.finditer(t):
        w = t[max(0, m.start() - 600): m.end() + 600]
        res["hits"].append({"second_third": "Zweite und dritte Beratung" in w, "withdrawn": bool(WITHDRAWN.search(w)), "excerpt": w})
    return res


def check_committees(dl, rss_pub):
    out = []
    for name, ep in COMMITTEES.items():
        _, body = fetch(BT + ep + "?limit=20&noFilterSet=true&offset=0")
        for row in re.findall(r"<tr.*?</tr>", body, re.S):
            title = strip(row)
            m = re.search(r'href="([^"]+\.pdf)"', row)
            if not m or "Dezember 2026" not in title:
                continue
            url = m.group(1) if m.group(1).startswith("http") else BT + m.group(1)
            _, data = fetch(url, binary=True)
            if not data.startswith(b"%PDF"):
                continue
            fn = os.path.join(dl, f"{name}_" + url.rsplit("/", 2)[-2] + "_" + url.rsplit("/", 1)[-1])
            open(fn, "wb").write(data)
            t, cdate = pdf_text(data)
            a = analyze_committee_text(t)
            a.update({"committee": name, "title": title[:300], "url": url, "file": fn, "pdf_creation": cdate,
                      "rss_pubDate": rss_pub.get(url)})
            out.append(a)
        time.sleep(1)
    return out


def check_dip():
    _, body = fetch(DIP_VP, {"Authorization": "ApiKey " + DIPKEY})
    return sorted((x["datum"], x["zuordnung"], x["vorgangsposition"], (x.get("fundstelle") or {}).get("dokumentnummer"),
                   (x.get("fundstelle") or {}).get("pdf_url")) for x in json.loads(body)["documents"])


def check_br(dl):
    st, body = fetch(BR_TO, ok404=True)
    res = {"http": st, "pnog": []}
    if st == 200:
        open(os.path.join(dl, "bundesrat_to_1071.html"), "w", encoding="utf-8").write(body)
        t = strip(re.sub(r"<script.*?</script>|<style.*?</style>", "", body, flags=re.S))
        res["pnog"] = [t[max(0, m.start() - 200): m.start() + 300] for m in PNOG.finditer(t)]
    return res


# ---------- decision ----------
def decide(r, state):
    trig = []  # (grade, key, detail)
    seen_rows = set(state.get("pnog_rows_seen", []))
    for wk, p in (("w50", r["plenary_w50"]), ("w51", r.get("plenary_w51") or {"pnog_rows": [], "published": False})):
        for x in p["pnog_rows"]:
            if x["withdrawn"]:
                trig.append(("CONFLICT", f"plenary_{wk}_withdrawn_{x['key']}", x))
            elif x["second_third"] and wk == "w50":
                trig.append(("YES_Y1", f"plenary_w50_{x['key']}", x))
            elif x["second_third"] and wk == "w51" and not any(y["second_third"] for y in r["plenary_w50"]["pnog_rows"]):
                trig.append(("NO_W51", f"plenary_w51_{x['key']}", x))
    now_keys = {x["key"] for x in r["plenary_w50"]["pnog_rows"]}
    for k in seen_rows - now_keys:
        trig.append(("CONFLICT", f"plenary_w50_row_disappeared_{k}", {"key": k}))
    for k, p in (r.get("pdfs") or {}).items():
        dates = {dt.date.fromisoformat(d) for d in p.get("dates", [])}
        for h in p.get("hits", []):
            if h["withdrawn"]:
                trig.append(("CONFLICT", f"pdf_{k}_withdrawn", h))
            elif h["second_third"] and dates and dates <= WEEK50:
                trig.append(("YES_Y1", f"pdf_{k}_w50", h))
            elif h["second_third"] and dates and dates <= WEEK51:
                trig.append(("NO_W51", f"pdf_{k}_w51", h))
    for c in r.get("committees", []):
        for grade, why in classify_committee(c):
            trig.append((grade, f"committee_{c['committee']}_{c['url'].rsplit('/', 2)[-2]}_{why}", c))
    for p in r.get("dip", []):
        if p[1] == "BT" and p[2] == "Beschlussempfehlung und Bericht" and p[0] <= "2026-12-11":
            trig.append(("YES_Y5", f"dip_be_{p[3]}", {"dip": p}))
    for it in r.get("hib", []):
        if PNOG.search(it["title"] + " " + it["description"]) or "Pflegereform" in it["title"]:
            grade = "YES_Y5" if HIB_OK.search(it["title"] + " " + it["description"]) and "Ausschuss" in (it["title"] + it["description"]) else "INFO"
            trig.append((grade, f"hib_{it['link']}", it))
    # weak absence signal (old N3) is only logged
    afg_w50 = [c for c in r.get("committees", []) if c["committee"] == LEAD and c["meeting_date"] in WEEK50 and not c["hearing"]]
    if r["plenary_w50"]["published"] and not r["plenary_w50"]["pnog_rows"] and afg_w50 and not any(c["items"] for c in afg_w50):
        trig.append(("INFO", "N3_absent_log_only", {}))
    grades = {g for g, _, _ in trig}
    yes = sorted(g for g in grades if g.startswith("YES"))
    if "CONFLICT" in grades or (yes and "NO_W51" in grades):
        sig = "CONFLICT"
    elif yes:
        sig = [g for g in ("YES_Y3", "YES_Y1", "YES_Y5") if g in grades][0]
    elif "NO_W51" in grades:
        sig = "NO_W51"
    elif grades:
        sig = "INFO"
    else:
        sig = "WAIT"
    return sig, trig


# ---------- note drafts ----------
BASE = ("Of the 27 Health-Committee bills put to a plenary vote in WP20-21, all were voted 1-2 days after the committee's "
        "concluding session (20 next day, 7 two days; committee reports and DIP). Exceptions to a listed conclusion: the KHAG was "
        "listed for \"Fortsetzung und Abschluss der Beratung\" on 25.02.2026, taken off at the meeting and voted on 06.03.2026; "
        "the transplantation bill concluded on 11.11.2026 has no plenary vote yet.")
WINDOW = "after 2026-11-24T09:54:30Z and at or before 2026-12-11T22:00Z"


def fmt(d):
    return d.strftime("%d %B %Y").lstrip("0") if d else "n/a"


def write_note(sig, trig, sub, now, state):
    os.makedirs(sub, exist_ok=True)
    read = now.strftime("%Y-%m-%d %H:%M UTC"); stamp = now.strftime("%Y%m%dT%H%MZ")
    g, key, x = next(t for t in trig if t[0] == sig)
    lines, link, att = [], None, None
    if sig in ("YES_Y3", "NO_W51") and key.startswith("committee_"):
        c = x; it = next((i for i in c["items"] if i["abschluss"] or i["votes_due"]), c["items"][0])
        link = c["url"]
        att = os.path.join(sub, f"AfG_{c['url'].rsplit('/', 2)[-2]}_{c['url'].rsplit('/', 1)[-1][:-4]}_retr{stamp}.pdf")
        shutil.copyfile(c["file"], att)
        pub = f"\"Berlin, den {c['berlin_den'].day}. {MONTHS[c['berlin_den'].month - 1]} {c['berlin_den'].year}\"" if c["berlin_den"] else "no date line"
        rss = f"; RSS pubDate {c['rss_pubDate']}" if c.get("rss_pubDate") else ""
        first = state.get("first_seen", {}).get(c["url"], read)
        votes = ""
        if it["votes_due"]:
            v = dt.date.fromisoformat(it["votes_due"][0])
            votes = f" and \"Voten angefordert für den: {v.strftime('%d.%m.%Y')}\" (co-committee opinions requested for {fmt(v)})"
        lines.append(f"Fact: The Bundestag Health Committee's agenda for session No. {c['session']} (dated {pub}{rss}; first seen {first}) "
                     f"sets the meeting for \"{c['meeting_phrase'].split(' am ', 1)[-1]}\" ({fmt(c['meeting_date'])}) and lists the government bill "
                     f"BT-Drs. 21/8869 (Pflegeneuordnungsgesetz) with \"{it['status_de']}\" ({it['status_en']}){votes}. Read {read}.")
        lines.append(f"Source: Deutscher Bundestag, Ausschuss für Gesundheit, Tagesordnung {c['session']}. Sitzung, {link} (original PDF attached).")
        if sig == "YES_Y3":
            lines.append(f"Relevance: Yes requires a 3rd-reading adoption {WINDOW}. The Bundestag's remaining 2026 sitting weeks are 7-11 and "
                         "14-18 December (bundestag.de sitting calendar). A concluding committee session in the 7-11 December week puts the "
                         "2nd/3rd reading inside the window, which points to Yes.")
        else:
            lines.append(f"Relevance: Yes requires a 3rd-reading adoption {WINDOW}. A committee conclusion or opinion deadline in the "
                         "14-18 December sitting week puts the 2nd/3rd reading after the window, which points to No.")
        lines.append("Working: " + BASE)
    elif sig in ("YES_Y1", "NO_W51") and key.startswith("plenary_"):
        wk = 50 if "_w50_" in key else 51
        link = PLENAR_JSON.format(w=wk)
        att = os.path.join(sub, f"bt_conferenceWeekJSON_w{wk}_retr{stamp}.txt")
        shutil.copyfile(state["_last_json"][str(wk)], att)
        first = state.get("pnog_row_first_seen", {}).get(x["key"], read)
        lines.append(f"Fact: The Bundestag's plenary agenda data for sitting week {wk} of 2026 (first seen with this item {first}) lists for the "
                     f"{x['session']}. Sitzung on {x['date']}, {x['time']} Uhr, TOP {x['top']}: \"{x['text'][:500]}\" (second and third reading "
                     f"of the government bill on the reorganisation of long-term care insurance, PNOG). Read {read}.")
        lines.append(f"Source: Deutscher Bundestag, agenda data behind bundestag.de/tagesordnung, {link} (copy of the response attached as TXT).")
        lines.append(f"Relevance: Yes requires a 3rd-reading adoption {WINDOW}; " +
                     ("this schedules the 2nd and 3rd reading inside the window, which points to Yes." if sig == "YES_Y1"
                      else "this schedules the 2nd and 3rd reading in 14-18 December, after the window, which points to No."))
    elif sig == "YES_Y1":  # PDF agenda
        k = key[4:].rsplit("_", 1)[0]; link = PDFS[k]
        att = os.path.join(sub, f"bt_{k}_retr{stamp}.pdf"); shutil.copyfile(state["_last_pdf"][k], att)
        lines.append(f"Fact: The Bundestag plenary agenda PDF for 7-11 December 2026 contains: \"{x['excerpt'][300:900]}\" "
                     f"(second and third reading of the PNOG). Read {read}.")
        lines.append(f"Source: Deutscher Bundestag, {link} (original PDF attached).")
        lines.append(f"Relevance: Yes requires a 3rd-reading adoption {WINDOW}; this schedules it inside the window, which points to Yes.")
    elif sig == "YES_Y5":
        if "dip" in x:
            p = x["dip"]; link = p[4]
            lines.append(f"Fact: DIP lists the Health Committee's Beschlussempfehlung und Bericht on the PNOG, BT-Drs. {p[3]}, dated {p[0]}. Read {read}.")
            lines.append(f"Source: Deutscher Bundestag, DIP Vorgang 340168, {link}")
        else:
            link = x["link"]
            lines.append(f"Fact: Bundestag press service hib ({x['pubDate']}): \"{x['title']}\" - \"{x['description'][:400]}\". Read {read}.")
            lines.append(f"Source: Deutscher Bundestag, heute im bundestag, {link}")
        lines.append(f"Relevance: Yes requires a 3rd-reading adoption {WINDOW}; the committee's recommendation is the step before the 2nd/3rd reading, which points to Yes.")
        lines.append("Working: " + BASE)
    text = "\n\n".join(lines) + "\n"
    fn = os.path.join(sub, f"note_{sig.lower()}_{stamp}.txt")
    open(fn, "w", encoding="utf-8").write(text)
    meta = {"signal": sig, "trigger": key, "link": link, "attachment": os.path.abspath(att) if att else None,
            "note": os.path.abspath(fn), "note_chars": len(text), "has_brace": "{" in text}
    open(fn[:-4] + ".json", "w", encoding="utf-8").write(json.dumps(meta, ensure_ascii=False, indent=1))
    return fn


# ---------- main ----------
def run(a):
    now = dt.datetime.now(dt.timezone.utc)
    if now >= STOP_AT and not a.ignore_stop:
        print("past 2026-12-10 05:30 UTC: stop"); return "WAIT"
    dl = os.path.join(a.dl, now.strftime("%Y%m%dT%H%M%SZ")); os.makedirs(dl, exist_ok=True)
    state = json.load(open(a.state, encoding="utf-8")) if os.path.exists(a.state) else {}
    state.setdefault("first_seen", {}); state.setdefault("pnog_row_first_seen", {}); state.setdefault("emitted", [])
    r = {"read_utc": now.isoformat(), "plenary_w50": check_plenary(50, dl)}
    state["_last_json"] = {"50": r["plenary_w50"]["raw_file"]}
    if not a.fast:
        r["plenary_w51"] = check_plenary(51, dl); state["_last_json"]["51"] = r["plenary_w51"]["raw_file"]
        r["pdfs"] = {k: check_pdf(k, u, dl) for k, u in PDFS.items()}
        state["_last_pdf"] = {k: p.get("file") for k, p in r["pdfs"].items()}
        rss = rss_items(RSS_TO)
        rss_pub = {i["link"]: i["pubDate"] for i in rss}
        r["committees"] = check_committees(dl, rss_pub)
        r["hib"] = [i for i in rss_items(RSS_HIB) if PNOG.search(i["title"] + " " + i["description"]) or "Pflegereform" in i["title"]]
        r["dip"] = check_dip()
        r["bundesrat_1071"] = check_br(dl)
        for u in [c["url"] for c in r["committees"]] + [i["link"] for i in rss if "Dezember 2026" in i["title"]] + [i["link"] for i in r["hib"]]:
            state["first_seen"].setdefault(u, now.strftime("%Y-%m-%d %H:%M UTC"))
    for x in r["plenary_w50"]["pnog_rows"]:
        state["pnog_row_first_seen"].setdefault(x["key"], now.strftime("%Y-%m-%d %H:%M UTC"))
    if r["plenary_w50"]["published"]:
        state.setdefault("w50_first_published", now.strftime("%Y-%m-%d %H:%M UTC"))
    sig, trig = decide(r, state)
    # dedupe: a trigger already turned into a note is downgraded to INFO
    fresh = [t for t in trig if t[1] not in state["emitted"]]
    if sig not in ("WAIT", "INFO", "CONFLICT") and not any(t[0] == sig for t in fresh):
        sig = "INFO"
    state["pnog_rows_seen"] = sorted(set(state.get("pnog_rows_seen", [])) | {x["key"] for x in r["plenary_w50"]["pnog_rows"]})
    note = None
    if sig in ("YES_Y3", "YES_Y1", "YES_Y5", "NO_W51"):
        note = write_note(sig, fresh, a.sub, now, state)
        state["emitted"].append(next(t[1] for t in fresh if t[0] == sig))
    r["signal"], r["triggers"] = sig, [(g, k) for g, k, _ in trig]
    open(os.path.join(dl, "result.json"), "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False, indent=1, default=str))
    state.update({"last": now.isoformat(), "last_signal": sig})
    json.dump(state, open(a.state, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("plenary w50 published:", r["plenary_w50"]["published"], "PNOG rows:", [(x["key"], x["second_third"]) for x in r["plenary_w50"]["pnog_rows"]])
    for c in r.get("committees", []):
        print(f"committee {c['committee']} s{c['session']} meeting {c['meeting_date']} berlin_den {c['berlin_den']} hearing={c['hearing']} "
              f"items={[(i['status_de'], i['votes_due'], i['withdrawn']) for i in c['items']]} {c['url']}")
    print("triggers:", [(g, k) for g, k, _ in trig])
    if note:
        print("note draft:", note)
    return sig


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dl", default="sources/watch")
    ap.add_argument("--sub", default="../../submissions/20261127_pnog")
    ap.add_argument("--state", default="sources/watch/state.json")
    ap.add_argument("--fast", action="store_true", help="plenary JSON only")
    ap.add_argument("--ignore-stop", action="store_true")
    a = ap.parse_args()
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        if not os.path.exists("pnog_watch.py"):
            raise RuntimeError("run from research/20261210_pnog")
        sig = run(a)
    except Exception as e:
        print("ERROR:", type(e).__name__, e); traceback.print_exc(file=sys.stdout)
        sig = "ERROR"
    print("SIGNAL=" + sig)
    return sig


if __name__ == "__main__":
    main()
