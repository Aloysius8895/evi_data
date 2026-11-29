"""Fast-submit check for 0x10f7f232cf20f579ef3929d699e49e8ffd4c1e94 (Article 49.3 on the PLFSS 2027, 28 Nov - 11 Dec).

Usage (python -I, from any directory; one request to assemblee-nationale.fr per run, robots.txt Crawl-delay 30):
  python -I fill.py                live: read the AN dossier PLFSS_2027
  python -I fill.py --test         past Yes: PLFSS 2025, Barnier's 49.3 of 2 Dec 2024 (window 2024-11-28..12-11),
                                   from fixture_an_dossier_plfss_pour_2025_20261129.html (add --live to refetch)
  python -I fill.py --test-no      past near-No: PLFSS 2026, new reading voted 9 Dec 2025 without 49.3
                                   (window 2025-11-28..12-11), from ../sources/an_dossier_PLFSS_2026_20261127.html
Decisive conditions:
  SEND YES  the dossier lists "Engagement de responsabilité du Gouvernement (Art.49.3)" on this PLFSS, dated
            (Paris date) inside 2026-11-28 .. 2026-12-11. The criteria window is in UTC: 2026-11-28T00:00Z is
            01:00 Paris, 2026-12-11T23:59:59Z is 12 Dec 00:59 Paris; a 12 Dec entry is printed as CHECK.
  SEND NO   NEAR-DECISIVE only: the new reading was adopted by vote ("adopté par l'Assemblée nationale, en
            nouvelle lecture"), no 49.3 in the window, and no lecture définitive sitting dated on or before 11 Dec.
            49.3 stays legally possible at the lecture définitive; notes.md rule R4 scored this 7.65.
  The agenda-based No (new feuille verte puts the new reading after 11 Dec) is monitor.py's SEND_NO_R1A1.
Lag: the dossier entry appears when the text is put online ("Mise en ligne", 2-24 h after the sitting in
2024-2026), so wire services usually report a 49.3 first. Never submits.
"""
import datetime as dt
import html
import pathlib
import re
import sys
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
Z = dt.timezone.utc
MARKET = "0x10f7f232cf20f579ef3929d699e49e8ffd4c1e94"
SHORT = "france-493"
UA = {"User-Agent": "Mozilla/5.0 (evidence-research-watch/0.1; low request rate)"}
CUTOFF = dt.datetime(2026, 12, 10, 23, 59, 59, tzinfo=Z)
CFG = {
    "live": dict(url="https://www.assemblee-nationale.fr/dyn/17/dossiers/PLFSS_2027", year=2027, local=None,
                 first=dt.date(2026, 11, 28), last=dt.date(2026, 12, 11),
                 win_start="2026-11-28T00:00:00Z", win_end="2026-12-11T23:59:59Z"),
    "test": dict(url="https://www.assemblee-nationale.fr/dyn/17/dossiers/plfss_pour_2025", year=2025,
                 local=HERE / "fixture_an_dossier_plfss_pour_2025_20261129.html",
                 first=dt.date(2024, 11, 28), last=dt.date(2024, 12, 11),
                 win_start="2024-11-28T00:00:00Z", win_end="2024-12-11T23:59:59Z"),
    "test-no": dict(url="https://www.assemblee-nationale.fr/dyn/17/dossiers/PLFSS_2026", year=2026,
                    local=HERE.parent / "sources" / "an_dossier_PLFSS_2026_20261127.html",
                    first=dt.date(2025, 11, 28), last=dt.date(2025, 12, 11),
                    win_start="2025-11-28T00:00:00Z", win_end="2025-12-11T23:59:59Z"),
}
MONTHS = {"janvier": 1, "février": 2, "mars": 3, "avril": 4, "mai": 5, "juin": 6, "juillet": 7, "août": 8,
          "septembre": 9, "octobre": 10, "novembre": 11, "décembre": 12}
DATE = re.compile(r"(?:lundi|mardi|mercredi|jeudi|vendredi|samedi|dimanche)?\s*(\d{1,2})(?:er)?\s+(" +
                  "|".join(MONTHS) + r")\s+(\d{4})", re.I)
ONLINE = re.compile(r"Mise en ligne\s*:\s*\w+\s+(\d{1,2})(?:er)?\s+(\w+)\s+(\d{4})\s+à\s+(\d{1,2})h(\d{2})", re.I)
ENG = "Engagement de responsabilité du Gouvernement (Art.49.3)"
BANNED = re.compile(r"\b(judge|reviewer|forecaster|clearly|obviously|definitely|certainly|strongly|must|should|"
                    r"confirms?|proves?|guarantee\w*)\b", re.I)


def lines(raw):
    raw = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", raw)
    raw = re.sub(r"(?i)<br\s*/?>|</(p|div|li|h\d|tr|td|a|span)>", "\n", raw)
    text = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    out = []
    for ln in text.splitlines():
        ln = re.sub(r"\s+", " ", ln).strip()
        if ln and (not out or out[-1] != ln):
            out.append(ln)
    return out


def fr_date(s):
    m = DATE.search(s or "")
    return dt.date(int(m.group(3)), MONTHS[m.group(2).lower()], int(m.group(1))) if m else None


def paris_to_utc(d, h, mi):
    off = 1 if d.month in (11, 12, 1, 2, 3) else 2      # CET in winter (all dates used here), CEST otherwise
    return dt.datetime(d.year, d.month, d.day, int(h), int(mi), tzinfo=Z) - dt.timedelta(hours=off)


def decide(ls, cfg):
    """Return dict(kind=YES|NO|CHECK|NONE, ...)."""
    engs = []
    for i, l in enumerate(ls):
        if not l.startswith(ENG):
            continue
        d = fr_date(ls[i + 1]) if i + 1 < len(ls) else None
        texte = next((x for x in ls[i + 2:i + 4] if x.startswith("Texte sur lequel")), "")
        online = next((x for x in ls[i + 2:i + 5] if x.startswith("Mise en ligne")), "")
        engs.append(dict(entry=l, date=d, date_fr=ls[i + 1], texte=texte, online_fr=online))
    seen, uniq = set(), []
    for e in engs:                                        # the page repeats blocks (summary + detail)
        k = (e["entry"], e["date"])
        if k not in seen:
            seen.add(k)
            uniq.append(e)
    inwin = [e for e in uniq if e["date"] and cfg["first"] <= e["date"] <= cfg["last"]
             and re.search(r"s[ée]curit[ée] sociale", e["entry"] + e["texte"], re.I)]
    edge = [e for e in uniq if e["date"] == cfg["last"] + dt.timedelta(days=1)]
    if inwin:
        return dict(kind="YES", engs=inwin, all=uniq)
    if edge:
        return dict(kind="CHECK", why=f"49.3 dated {edge[0]['date']} (Paris): counts only if before 00:59 Paris",
                    all=uniq)
    nl = re.compile(r"adopté par l'Assemblée nationale, en nouvelle lecture,.*?(\d{1,2}(?:er)? \w+ \d{4}), "
                    r"T\.A\. n° (\d+)", re.I)
    for l in ls:
        m = nl.search(l)
        if m and "considér" not in l and str(cfg["year"]) in l:
            adopt = fr_date(m.group(1))
            ld = [fr_date(ls[k + 1]) for k, x in enumerate(ls) if x == "Lecture définitive à l'Assemblée nationale"
                  and k + 1 < len(ls)]
            ld = sorted(d for d in ld if d)
            if ld and ld[0] <= cfg["last"]:
                return dict(kind="NONE", why=f"new reading voted {adopt}, but lecture définitive dated {ld[0]}",
                            all=uniq)
            return dict(kind="NO", line=l, adopt=adopt, ta=m.group(2), ld=ld, all=uniq)
    return dict(kind="NONE", why=f"{len(uniq)} Art.49.3 entries on the page, none dated "
                                 f"{cfg['first']}..{cfg['last']}; no new-reading vote yet", all=uniq)


def check_note(text, template):
    problems = []
    if len(text) > 2000:
        problems.append(f"{len(text)} chars > 2000")
    if re.search(r"\{[a-z_0-9]+\}", text):
        problems.append("unfilled placeholder")
    bad = sorted(set(m.group(0).lower() for m in BANNED.finditer(template)))
    if bad:
        problems.append("words to remove: " + ", ".join(bad))
    return problems


def commands(note_path, link, published, direction):
    sk = ROOT / "gensyn-delphi-skills"
    p = "DELPHI_AGENT_ID=chill-miner-2"
    return "\n".join([
        f'cd "{sk}"',
        f"{p} npm run evidence -- entry-state --market {MARKET}",
        f"{p} python -I ../scripts/freshness_check.py --market {MARKET} --published {published} --live-pot <judgementPotRemainingBaseUnits/1e6 from entry-state>",
        f"{p} npm run evidence -- list --market {MARKET}",
        f"{p} npm run evidence -- limits",
        f'{p} npm run evidence -- claim --market {MARKET} --note "AN dossier PLFSS 2027: {direction} record"',
        f'{p} npm run evidence -- submit --market {MARKET} --note-file "{note_path}" --link "{link}"',
        f"{p} npm run evidence -- result --id <id from submit> --wait",
    ])


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    mode = "test" if "--test" in a else "test-no" if "--test-no" in a else "live"
    cfg = CFG[mode]
    now = dt.datetime.now(Z).replace(microsecond=0)
    if mode == "live" and now > CUTOFF:
        print(f"NO SIGNAL evidence cutoff {CUTOFF:%Y-%m-%d %H:%M} UTC has passed")
        return 1
    if cfg["local"] and "--live" not in a:
        raw, where = cfg["local"].read_text(encoding="utf-8", errors="replace"), f"saved copy {cfg['local'].name}"
    else:
        req = urllib.request.Request(cfg["url"], headers=UA)
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read().decode("utf-8", "replace")
        where = cfg["url"]
    ls = lines(raw)
    res = decide(ls, cfg)
    if res["kind"] in ("NONE", "CHECK"):
        tag = "NO SIGNAL" if res["kind"] == "NONE" else "CHECK BY HAND"
        print(f"{tag} PLFSS {cfg['year']}: {res['why']}; read {now:%Y-%m-%d %H:%M} UTC from {where}")
        return 1 if res["kind"] == "NONE" else 3
    base = dict(year=cfg["year"], url=cfg["url"], read_time=f"{now:%Y-%m-%d %H:%M}",
                win_start=cfg["win_start"], win_end=cfg["win_end"])
    if res["kind"] == "YES":
        e = res["engs"][0]
        m = ONLINE.search(e["online_fr"])
        online_utc = (paris_to_utc(dt.date(int(m.group(3)), MONTHS[m.group(2).lower()], int(m.group(1))),
                                   m.group(4), m.group(5)) if m else None)
        fill = dict(base, date_fr=e["date_fr"], date_iso=e["date"].isoformat(), entry=e["entry"][:330],
                    texte=e["texte"][:330], online_fr=e["online_fr"] or "(no Mise en ligne line)",
                    online_utc=f"{online_utc:%Y-%m-%d %H:%M}" if online_utc else "unknown", count=len(res["engs"]))
        template = (HERE / "note_template.txt").read_text(encoding="utf-8")
        direction = "Yes"
        published = f"{online_utc:%Y-%m-%dT%H:%M:%SZ}" if online_utc else f"{e['date']}T00:00:00Z"
        record = f"{e['date_fr']} (Paris date); online {fill['online_utc']} UTC"
    else:
        ld = res["ld"]
        ld_state = (f"its lecture définitive block is dated {ld[0].isoformat()}, after {cfg['last'].isoformat()}"
                    if ld else "it lists no lecture définitive stage yet")
        days = (cfg["last"] - res["adopt"]).days + 1
        fill = dict(base, adopted_line=res["line"][:420], adopt_iso=res["adopt"].isoformat(), ta=res["ta"],
                    ld_state=ld_state, ld_state_cap=ld_state[0].upper() + ld_state[1:], days=days)
        template = (HERE / "note_template_no.txt").read_text(encoding="utf-8")
        direction = "No"
        published = f"{now:%Y-%m-%dT%H:%M:%SZ}"
        record = f"vote {res['adopt']} (Paris date); first read by this script {published}"
    note = template.format(**fill)
    problems = check_note(note, template)
    test = mode != "live"
    out = (HERE / f"test_note_final_{mode}.txt") if test else \
        ROOT / "submissions" / f"{now:%Y%m%d}_{SHORT}" / "note_final.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(note, encoding="utf-8")
    if problems:
        print(f"NO SIGNAL note failed checks ({'; '.join(problems)}); draft at {out}")
        return 1
    label = "SEND YES" if direction == "Yes" else "SEND NO  [NEAR-DECISIVE: 49.3 still possible at lecture définitive]"
    print(label + ("  [TEST MODE: past example, do not submit]" if test else ""))
    print(f"record time (UTC): {record}; read from {where}")
    print(f"link: {cfg['url']}")
    print(f"note: {out} ({len(note)} chars)")
    print("direction lock: run `list --market` first; if this account already sent the other direction, do not send.")
    print(commands(out, cfg["url"], published, direction))
    return 0


if __name__ == "__main__":
    sys.exit(main())
