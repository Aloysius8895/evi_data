"""Watch the Assemblée nationale and Élysée records for the PLFSS 2027 / Article 49.3 market.

Run from dephi_agent/research/20261210_france-493/ with Anaconda Python (it has pypdf):
    C:/Users/User/anaconda3/python.exe -I monitor.py           # live
    C:/Users/User/anaconda3/python.exe -I monitor.py --local   # parse the 2026-11-26 copies

Last line is always  SIGNAL=<SEND_NO_R1A1|CANDIDATE_R2|WAIT|INFO|ERROR>.
Send rules and the manual checklist are in notes.md ("发送规则"). The script never submits.
Copies are written to sources/monitor/ only when a page's content hash changes.
"""
import datetime as dt
import hashlib
import html
import io
import json
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request

import pypdf

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / "sources"
MON = SRC / "monitor"
SUBM = HERE.parent.parent / "submissions" / "20261127_france-493"
UA = {"User-Agent": "Mozilla/5.0 (research monitor)"}
URL_FV = "https://www.assemblee-nationale.fr/dyn/static/seance/feuille-verte.pdf"
URL_TI = "https://www.assemblee-nationale.fr/dyn/seance-publique/textes-inscrits-ordre-du-jour"
URL_DOS = "https://www.assemblee-nationale.fr/dyn/17/dossiers/PLFSS_2027"
LOCAL = {
    URL_FV: SRC / "an_feuille_verte_20261127.pdf",
    URL_TI: SRC / "an_textes_inscrits_odj_20261127.html",
    URL_DOS: SRC / "an_dossier_PLFSS_2027_20261127.html",
}
BASE_HEADER = "mardi 24 novembre 2026"
BASE_CREATION = "D:20261125180719+01'00'"
WIN_FIRST, WIN_LAST = dt.date(2026, 12, 3), dt.date(2026, 12, 11)  # PLFSS sitting here -> no send (R1c)
SEND_FROM = dt.date(2026, 12, 14)                                   # first PLFSS sitting on/after -> R1a-1
MONTHS = {"janvier": 1, "février": 2, "mars": 3, "avril": 4, "mai": 5, "juin": 6, "juillet": 7,
          "août": 8, "septembre": 9, "octobre": 10, "novembre": 11, "décembre": 12}
MONTHS_ASCII = ["", "janvier", "fevrier", "mars", "avril", "mai", "juin", "juillet", "aout",
                "septembre", "octobre", "novembre", "decembre"]
DAYLBL = re.compile(r"\b(LUNDI|MARDI|MERCREDI|JEUDI|VENDREDI|SAMEDI|DIMANCHE)\s+(\d{1,2})(?:\s*er)?\b")
# Loose on purpose: layout extraction can splice other columns into an item (review 11-26).
SUSPECT = re.compile(r"PLFSS|\bsociale\b|Nlle\s*lect|nouvelle\s+lecture|financement\s+de\s+la\s+s", re.I)


# ---------- parsing (pure functions, tested by the scratchpad test) ----------

def page_dates(text):
    """Dates printed as day labels on one feuille-verte page."""
    up = text.upper()
    out = set()
    for _, d in DAYLBL.findall(text):
        d = int(d)
        if "JANVIER" in up and d <= 20:
            out.add(dt.date(2027, 1, d))
        elif "NOVEMBRE" in up and d >= 20:
            out.add(dt.date(2026, 11, d))
        else:
            out.add(dt.date(2026, 12, d))
    return sorted(out)


def parse_fv_pages(pages_plain, pages_layout, creation=""):
    first = (pages_plain[0] if pages_plain else "") + (pages_layout[0] if pages_layout else "")
    head = re.search(r"Conf[ée]rence\s+des\s+pr[ée]sidents\s+du\s+([^)]+)\)", first, re.I)
    pages = []
    for i, (p, l) in enumerate(zip(pages_plain, pages_layout)):
        hits = []
        for t in (p, l):
            flat = re.sub(r"\s+", " ", t)
            hits += [flat[max(0, m.start() - 60): m.end() + 60] for m in SUSPECT.finditer(flat)]
        pages.append({"n": i + 1, "dates": page_dates(p + "\n" + l), "hits": hits, "text": p})
    return {"header": re.sub(r"\s+", " ", head.group(1)).strip() if head else "?",
            "rectifiee": "RECTIFI" in first.upper(), "creation": creation, "pages": pages}


def parse_fv(pdf_bytes):
    r = pypdf.PdfReader(io.BytesIO(pdf_bytes))
    plain = [p.extract_text() or "" for p in r.pages]
    layout = [p.extract_text(extraction_mode="layout") or "" for p in r.pages]
    creation = str((r.metadata or {}).get("/CreationDate", ""))
    return parse_fv_pages(plain, layout, creation)


def html_lines(data):
    t = data.decode("utf-8", errors="replace") if isinstance(data, bytes) else data
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", t, flags=re.S | re.I)
    t = re.sub(r'<a[^>]*href="([^"]*dossiers/[^"]*)"[^>]*>', r"\n[LINK \1]\n", t, flags=re.I)
    t = re.sub(r"<(br|p|li|tr|div|h\d|span)[^>]*>", "\n", t, flags=re.I)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return [x for x in (re.sub(r"\s+", " ", y).strip() for y in t.splitlines()) if len(x) > 3]


def parse_ti(data):
    """First date under which textes-inscrits lists the PLFSS 2027 (dossier link or title)."""
    cur, first = None, None
    for x in html_lines(data):
        m = re.fullmatch(r"(?:lundi|mardi|mercredi|jeudi|vendredi|samedi|dimanche)\s+(\d{1,2})(?:er)?\s+(\w+)\s+(\d{4})", x, re.I)
        if m and m.group(2).lower() in MONTHS:
            cur = dt.date(int(m.group(3)), MONTHS[m.group(2).lower()], int(m.group(1)))
            continue
        if cur and ("PLFSS_2027" in x or re.search(r"s[ée]curit[ée]\s+sociale\s+pour\s+2027", x, re.I)):
            first = cur if first is None else min(first, cur)
    return first


def parse_dossier(data):
    lines = html_lines(data)
    r3 = [x for x in lines if "Art.49.3" in x or "49, alinéa 3" in x]
    nl = [x for x in lines if re.search(r"en nouvelle lecture.{0,80}T\.A\.", x)]
    return {"r3": r3, "nl_voted": nl}


def parse_cm(data):
    t = " ".join(html_lines(data))
    if re.search(r"responsabilit[ée] du Gouvernement", t, re.I) and re.search(r"s[ée]curit[ée] sociale", t, re.I) \
            and re.search(r"49", t):
        i = re.search(r"responsabilit[ée] du Gouvernement", t, re.I).start()
        return t[max(0, i - 200): i + 300]
    return None


def decide(fv, ti_first, dos, cm_hit):
    """Return (signal, reasons). Conservative: SEND only with positive evidence of a first
    PLFSS sitting on/after 14 Dec and no PLFSS-like text on a page that only covers 3-11 Dec."""
    why = []
    new_version = fv["header"] != BASE_HEADER or fv["creation"] != BASE_CREATION
    in_win, mixed, after = [], [], []
    for p in fv["pages"]:
        if not p["hits"]:
            continue
        ds = p["dates"]
        if not ds:
            in_win.append(p)          # undated page with PLFSS-like text: treat as blocking
        elif all(d < WIN_FIRST for d in ds):
            continue                  # e.g. "Évent., CMP" on 1 Dec, already moot
        elif all(WIN_FIRST <= d <= WIN_LAST for d in ds):
            in_win.append(p)
        elif all(d >= SEND_FROM for d in ds):
            after.append(p)
        else:
            mixed.append(p)
    for p in in_win + mixed + after:
        why.append(f"FV p{p['n']} dates={[d.isoformat() for d in p['dates']]} hit: {p['hits'][0][:150]}")
    if ti_first:
        why.append(f"TI first PLFSS date {ti_first.isoformat()}")
    signal = "WAIT"
    if new_version:
        why.append(f"FV new version: header='{fv['header']}' creation={fv['creation']} rectifiee={fv['rectifiee']}")
        signal = "INFO"
    ti_in_win = ti_first is not None and WIN_FIRST <= ti_first <= WIN_LAST
    if in_win or ti_in_win:
        why.append("R1c: PLFSS sitting on 3-11 Dec (or unclear page) -> do not send")
        signal = "INFO"
    elif new_version and (ti_first and ti_first >= SEND_FROM or after):
        why.append("R1a-1 candidate: first PLFSS sitting >= 14 Dec; pages to check by hand: "
                   + str([p["n"] for p in mixed + after]) + ("; TI agrees" if ti_first and ti_first >= SEND_FROM
                                                            else "; TI does not list it yet"))
        signal = "SEND_NO_R1A1"
    elif new_version and not mixed:
        why.append("R1a-2: PLFSS not on the agenda -> default no send")
    elif mixed:
        why.append("PLFSS-like text only on pages mixing 11 Dec and later dates -> read by hand")
        signal = "INFO"
    if dos["r3"]:
        why.append("R3 seen (not sent, main-session decision): " + dos["r3"][0][:160])
        signal = signal if signal == "SEND_NO_R1A1" else "INFO"
    if dos["nl_voted"]:
        why.append("R4 seen (not sent; check which chamber): " + dos["nl_voted"][0][:160])
        signal = signal if signal == "SEND_NO_R1A1" else "INFO"
    if cm_hit and signal != "SEND_NO_R1A1":
        why.append("CANDIDATE R2 (borderline 8.0, main session decides): " + cm_hit[:300])
        signal = "CANDIDATE_R2"
    return signal, why


# ---------- I/O ----------

def fetch(url, local, tries=3):
    if local:
        p = LOCAL.get(url)
        return p.read_bytes() if p else None
    for k in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            err = e
        except Exception as e:  # network
            err = e
        time.sleep(10 * (k + 1))
    raise RuntimeError(f"{url}: {err}")


def remember(state, key, data, ext, now):
    h = hashlib.sha256(data).hexdigest()
    old = state.get(key, {})
    if old.get("hash") != h:
        MON.mkdir(parents=True, exist_ok=True)
        f = MON / f"{key}_{now:%Y%m%dT%H%MZ}{ext}"
        f.write_bytes(data)
        state[key] = {"hash": h, "first_seen_utc": f"{now:%Y-%m-%d %H:%M}", "file": f.name}
    return state[key]


def cm_urls(now):
    paris = (now + dt.timedelta(hours=1)).date()
    for d in (paris - dt.timedelta(days=1), paris):
        yield (f"https://www.elysee.fr/emmanuel-macron/{d:%Y/%m/%d}/compte-rendu-du-conseil-des-ministres-du-"
               f"{d.day}-{MONTHS_ASCII[d.month]}-{d.year}")


def excerpt(fv_bytes, fv, now):
    keep = [0] + [p["n"] - 1 for p in fv["pages"]
                  if any(dt.date(2026, 12, 7) <= d <= SEND_FROM for d in p["dates"]) or (p["hits"] and p["n"] > 1)]
    w = pypdf.PdfWriter()
    r = pypdf.PdfReader(io.BytesIO(fv_bytes))
    for i in sorted(set(keep)):
        w.add_page(r.pages[i])
    SUBM.mkdir(parents=True, exist_ok=True)
    out = SUBM / f"feuille_verte_excerpt_{now:%Y%m%dT%H%MZ}.pdf"
    with open(out, "wb") as fh:
        w.write(fh)
    return out, sorted(set(i + 1 for i in keep))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    local = "--local" in sys.argv
    now = dt.datetime.now(dt.timezone.utc)
    print(f"run {now:%Y-%m-%d %H:%M} UTC local={local}")
    state_f = MON / "state.json"
    state = {} if local or not state_f.exists() else json.loads(state_f.read_text(encoding="utf-8"))
    try:
        fv_b, ti_b, dos_b = fetch(URL_FV, local), fetch(URL_TI, local), fetch(URL_DOS, local)
        if not (fv_b and ti_b and dos_b):
            raise RuntimeError("feuille verte, textes-inscrits or dossier returned 404")
        fv = parse_fv(fv_b)
    except Exception as e:  # noqa: BLE001
        print(f"ERROR {e}")
        print("SIGNAL=ERROR")
        return
    cm_hit = None
    if not local:
        for u in cm_urls(now):
            try:
                b = fetch(u, False, tries=1)
            except Exception as e:  # noqa: BLE001
                print(f"CM fetch failed (ignored): {e}")
                continue
            if b:
                remember(state, "cm_" + u.rsplit("-du-", 1)[1], b, ".html", now)
                cm_hit = cm_hit or parse_cm(b)
        st = remember(state, "feuille_verte", fv_b, ".pdf", now)
        remember(state, "textes_inscrits", ti_b, ".html", now)
        remember(state, "dossier", dos_b, ".html", now)
        MON.mkdir(parents=True, exist_ok=True)
        state_f.write_text(json.dumps(state, indent=1), encoding="utf-8")
        print(f"FV first seen {st['first_seen_utc']} UTC, file {st['file']}")
    print(f"FV header='{fv['header']}' rectifiee={fv['rectifiee']} CreationDate={fv['creation']}")
    signal, why = decide(fv, parse_ti(ti_b), parse_dossier(dos_b), cm_hit)
    for w in why:
        print(w)
    if signal == "SEND_NO_R1A1" and not local:
        out, pages = excerpt(fv_b, fv, now)
        print(f"excerpt written: {out} (pages {pages}); read pages with 7-11 Dec by hand")
    print(f"SIGNAL={signal}")


if __name__ == "__main__":
    main()
