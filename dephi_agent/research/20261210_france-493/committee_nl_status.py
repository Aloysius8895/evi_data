"""PLFSS 2027 new reading (nouvelle lecture) at the Assemblee nationale: read the committee stage state.

INFO only. Precedent check (notes.md, section "委员会新一读快速通道") found that the committee result does
not predict whether 49.3 is used, so nothing here is a send signal.

Reads the PLFSS_2027 dossier page (and optionally the committee amendment list for text n° 3488) and prints
key=value lines:
  nl_block=present|absent              "Nouvelle lecture à l'Assemblée nationale" block on the dossier page
  nl_report=<line> / nl_report_online=<line>   "Rapport, en nouvelle lecture ..." and its "Mise en ligne" line
  nl_cion_text=<line>                  "Texte de la commission" line, if any (absent when the committee rejects)
  nl_seance=<line>                     "Discussion en séance publique" date line, if any
  art493=<line>                        any "Engagement de responsabilité ... (Art.49.3)" line after the NL block
  amd_total=<n> amd_adopte=<n> amd_rejete=<n>  committee amendments (first results page only for the sorts)
Last line: STATUS=<NO_REPORT|REPORT|SEANCE|ART493|ERROR>

Usage (stdlib only, python -I):
  python -I committee_nl_status.py                 # fetch live pages (2 requests, 31 s apart: robots Crawl-delay 30)
  python -I committee_nl_status.py dossier.html [amendments.html]   # read saved copies
"""
import html
import re
import sys
import time
import urllib.request

DOSSIER = "https://www.assemblee-nationale.fr/dyn/17/dossiers/PLFSS_2027"
AMD = ("https://www.assemblee-nationale.fr/dyn/17/amendements?dossier_legislatif=DLR5L17N54951"
       "&examen=EXANR5L17PO420120B3488P0D1")
UA = "Mozilla/5.0 (evidence-research-watch/0.1; low request rate)"


def get(src):
    if src.startswith("http"):
        req = urllib.request.Request(src, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.read().decode("utf-8", errors="replace")
    with open(src, encoding="utf-8", errors="replace") as f:
        return f.read()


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


def dossier_state(raw):
    ls = lines(raw)
    heads = [i for i, l in enumerate(ls) if l == "Nouvelle lecture à l'Assemblée nationale"]
    res = {}
    # the detail block is the last occurrence that is followed by a "(17 e législature)" line
    det = [i for i in heads if any("législature" in x for x in ls[i + 1:i + 4])]
    if not det:
        res["nl_block"] = "absent"
        return res
    i = det[-1]
    end = len(ls)
    for k in range(i + 1, len(ls)):
        if ls[k] in ("Nouvelle lecture au Sénat", "Lecture définitive à l'Assemblée nationale", "LCP"):
            end = k
            break
    blk = ls[i:end]
    res["nl_block"] = "present"
    for j, l in enumerate(blk):
        if l.startswith("Rapport, en nouvelle lecture"):
            res["nl_report"] = l + " " + " ".join(blk[j + 1:j + 2])
            for x in blk[j + 1:j + 4]:
                if x.startswith("Mise en ligne"):
                    res["nl_report_online"] = x
        if "Texte de la commission" in l or "texte adopté par la commission" in l.lower():
            res["nl_cion_text"] = l
        if l == "Discussion en séance publique" and j + 1 < len(blk):
            res["nl_seance"] = blk[j + 1]
        if "Art.49.3" in l or "article 49, alinéa 3" in l:
            res.setdefault("art493", l[:300])
        if l.startswith("Texte adopté") or l.startswith("Texte rejeté"):
            res.setdefault("nl_stage_badge_seance_not_committee", l)
    return res


def amd_state(raw):
    ls = lines(raw)
    res = {}
    for l in ls:
        m = re.match(r"\((\d+) résultats?\)", l)
        if m:
            res["amd_total"] = int(m.group(1))
    res["amd_adopte"] = sum(1 for l in ls if l == "Adopté")
    res["amd_rejete"] = sum(1 for l in ls if l == "Rejeté")
    return res


def main(argv):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass
    try:
        d = get(argv[1] if len(argv) > 1 else DOSSIER)
        st = dossier_state(d)
        if len(argv) > 2:
            st.update(amd_state(get(argv[2])))
        elif len(argv) == 1:
            time.sleep(31)
            st.update(amd_state(get(AMD)))
    except Exception as e:  # noqa: BLE001
        print("error=" + repr(e)[:300])
        print("STATUS=ERROR")
        return 0
    for k, v in st.items():
        print(f"{k}={v}")
    if "art493" in st:
        s = "ART493"
    elif "nl_seance" in st:
        s = "SEANCE"
    elif "nl_report" in st:
        s = "REPORT"
    else:
        s = "NO_REPORT"
    print("STATUS=" + s)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
