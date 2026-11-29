"""Session B: keyword watcher for pages that have no API (Aeschi groups, Valencia, SMMT).

For each target: fetch the page, strip tags, keep the text lines that match the target's keywords,
and compare that set with the last run (state in tracking/watch_b_pages_state.json).
New matching lines -> print SIGNAL lines and exit 0, so the main session is notified.
First run for a target only records a baseline.

Usage:
  python -I scripts/watch_b_pages.py            # loop: every 30 min, every 10 min in hot windows
  python -I scripts/watch_b_pages.py --once     # one pass, print per-target line counts
"""
import html
import json
import os
import re
import sys
import time
import urllib.request
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, "..", "tracking", "watch_b_pages_state.json")
UA = "Mozilla/5.0 (evidence-research-watch/0.1; low request rate)"

SWISS = r"Bundesrat|Conseil f[ée]d[ée]ral|Aeschi|Graber|Parmelin|Anh[öo]rung|Hearing|audition|Ersatzwahl"
VLC = (r"[ée]lite|baja|withdraw|retir|liebre|pacer|pacemak|ritmo|\bpace\b|r[ée]cord|record|rueda de prensa|"
       r"press conference|presentaci[óo]n|Bekele|Legese|Mutiso|Toroitich|Ngetich|Wolde|Melak|Kipruto")

# 2026-11-29 session B (CLAUDE.md step 6, decisive releases only): side-fact targets (Valencia field and
# weather, SMMT, ARC team repos and sitemaps) commented out; kept: Swiss group decisions, arcprize.org results.
TARGETS = [
    ("parlament_election", "https://www.parlament.ch/de/ratsbetrieb/wahlen/ersatzwahl-br-parmelin",
     r"Fraktion|vorgeschlagen|Kandidat|zur[üu]ckgezogen|Aeschi|Graber|Klopfenstein"),
    ("fdp", "https://www.fdp.ch/aktuell/medienmitteilungen", SWISS),
    ("glp", "https://glp.swiss/", SWISS),
    ("sp", "https://www.sp-ps.ch/", SWISS),
    ("sp_campaign", "https://www.sp-ps.ch/kampagne/krawall-ticket-stoppen/", SWISS),
    ("mitte", "https://die-mitte.ch/aktuelles/", SWISS),
    ("gruene", "https://gruene.ch/medienmitteilungen", SWISS),
    # ("vlc_feed_es", "https://www.valenciaciudaddelrunning.com/feed/", VLC),
    # ("vlc_feed_en", "https://www.valenciaciudaddelrunning.com/en/feed/", VLC),
    # ("vlc_entry_list", "https://www.valenciaciudaddelrunning.com/en/listado-atletas-entry-list-del-maraton-valencia-2026/",
    # r"article:modified_time|Bekele|Legese|Mutiso|Toroitich|Ngetich|Wolde|Melak"),
    # ("smmt_feed", "https://www.smmt.co.uk/feed/", r"manufactur|production|output"),
    # added 2026-11-27 from the session-B cold-source scan (ARC notes.md, Valencia notes.md)
    ("arc_sitemap", "https://arcprize.org/sitemap.xml", r"https?://|20\d\d-\d\d-\d\d"),
    ("arc_leaderboard", "https://arcprize.org/leaderboard", r"ARC Prize 2026|ARC-AGI-3"),
    # ("tufa_sitemap", "https://tufalabs.ai/sitemap.xml", r"https?://|20\d\d-\d\d-\d\d"),
    # ("fields_sitemap", "https://fieldsmodel.org/sitemap.xml", r"https?://|20\d\d-\d\d-\d\d"),
    # ("gh_ycchen", "https://github.com/ycchen-tw/ARC-Forge-2026/commits.atom", r"20\d\d-\d\d-\d\dT"),
    # ("gh_fields", "https://github.com/fieldsmodelorg/ARC-Forge/commits.atom", r"20\d\d-\d\d-\d\dT"),
    # ("gh_tufa", "https://github.com/Tufalabs/arc-prize-2026/commits.atom", r"20\d\d-\d\d-\d\dT"),
    # Valencia sitemaps: new URLs only (lastmod of existing pages changes many times a day in race week, 2026-11-27)
    # ("vlc_post_sitemap4", "https://www.valenciaciudaddelrunning.com/post-sitemap4.xml", r"^https?://\S+/$"),
    # ("vlc_maraton_sitemap", "https://www.valenciaciudaddelrunning.com/maraton-sitemap.xml", r"^https?://\S+/$"),
    # ("aemet_avisos_vlc", "https://www.aemet.es/documentos_d/eltiempo/prediccion/avisos/rss/CAP_AFAZ774602_RSS.xml",
    # r"Estado completo de avisos"),
]


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8", errors="replace")


def lines_of(raw, pattern):
    meta = re.findall(r'<meta[^>]+property="article:modified_time"[^>]*>', raw)
    raw = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", raw)
    raw = re.sub(r"(?i)<br\s*/?>|</(p|div|li|h\d|title|item|tr|a)>", "\n", raw)
    text = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    out = set(meta) if re.search(pattern, "article:modified_time") else set()
    rx = re.compile(pattern, re.I)
    for ln in text.splitlines():
        ln = re.sub(r"\s+", " ", ln).strip()
        if 8 <= len(ln) <= 400 and rx.search(ln):
            out.add(ln)
    return out


def hot(now):
    # 12-01 00:00 UTC (ARC verification window, FDP/GLP hearings) through the Valencia cutoff 12-05 06:00 UTC
    return now.month == 12 and (1 <= now.day <= 4 or (now.day == 5 and now.hour < 6))


def one_pass(state, verbose=False):
    signals = []
    for name, url, pat in TARGETS:
        try:
            cur = lines_of(fetch(url), pat)
        except Exception as e:
            if verbose:
                print(f"{name}: ERROR {e}")
            continue
        if verbose:
            print(f"{name}: {len(cur)} matching lines")
        prev = state.get(name)
        if prev is not None:
            new = sorted(cur - set(prev))
            if new:
                signals.append((name, url, new))
        state[name] = sorted(cur)
        time.sleep(2)
    return signals


def main():
    once = "--once" in sys.argv
    state = json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {}
    while True:
        sig = one_pass(state, verbose=once)
        with open(STATE, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=1)
        now = datetime.now(timezone.utc)
        if sig:
            for name, url, new in sig:
                for ln in new[:8]:
                    print(now.strftime("%Y-%m-%dT%H:%M:%SZ"), "SIGNAL", name, url, "|", ln[:300], flush=True)
            return
        if once:
            return
        time.sleep(600 if hot(now) else 1800)


if __name__ == "__main__":
    main()
