"""US NFP Nov-2026 >= +90k: read ADP's November 2026 National Employment Report (2026-12-02 08:15 ET =
13:15 UTC), apply the pre-registered decision rule, and write note.txt + the CSV attachment ONLY on SEND.

Usage (python -I; quote paths with spaces):
  python -I fill_note.py --fetch                       download the release (ADP press-release list -> 2026-12-02 NER
                                                       page), save it in sources/, then parse it
  python -I fill_note.py --release <saved.html|.txt>   parse a copy you saved yourself
     [--adp 123,000]        optional cross-check: the headline number as you read it; refuse on mismatch
     [--read-utc "2026-12-02 13:20"]   default: now (UTC)
     [--out <dir>]          default: dephi_agent/submissions/20261127_us-nfp
     [--parse-only]         print the extracted quotes and the model numbers, write nothing
     [--force-month November --force-date 2026-12-02]  expected month/date (defaults shown)

Exit codes: 0 SEND (files written), 3 DO NOT SEND, 2 parse/check failure.
Decision rule (pre-registered 2026-11-27, see notes.md): SEND YES if both P_normal and P_empirical >= 0.70;
SEND NO if both <= 0.30; otherwise DO NOT SEND. Also DO NOT SEND after the evidence cutoff or if the release
is not ADP's November 2026 report dated 2026-12-02.
"""
import csv
import datetime as dt
import html
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)  # python -I drops the script dir
import nfp_model as nm  # noqa: E402

SOURCES = os.path.join(HERE, "sources")
DEFAULT_OUT = os.path.normpath(os.path.join(HERE, "..", "..", "submissions", "20261127_us-nfp"))
CUTOFF = dt.datetime(2026, 12, 3, 12, 30)
LIST_URL = "https://mediacenter.adp.com/press-releases"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


def arg(a, name, default=None):
    return a[a.index(name) + 1] if name in a else default


def curl(url, path):
    r = subprocess.run(["curl", "-s", "-f", "-L", "--max-time", "60", "-A", UA, "-o", path, url])
    return r.returncode == 0


def fetch(date="2026-12-02"):
    tmp = os.path.join(SOURCES, "_adp_press_list.html")
    if not curl(LIST_URL, tmp):
        raise SystemExit("could not download " + LIST_URL)
    links = sorted(set(re.findall(r'href="(https://mediacenter\.adp\.com/' + date +
                                  r'-ADP-National-Employment-Report[^"]*)"', open(tmp, encoding="utf-8",
                                                                               errors="replace").read())))
    os.remove(tmp)
    links = [u for u in links if "Preliminary" not in u and not u.endswith("?asPDF")]
    if not links:
        raise SystemExit(f"no {date} National Employment Report link on {LIST_URL} yet; retry in a minute")
    url = links[0]
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%MZ")
    path = os.path.join(SOURCES, f"adp_ner_nov2026_{date.replace('-', '')}_retrieved{stamp}.html")
    if not curl(url, path):
        raise SystemExit("could not download " + url)
    print("saved", url, "->", path)
    return url, path


def text_of(path):
    t = open(path, encoding="utf-8", errors="replace").read()
    if path.lower().endswith((".html", ".htm")):
        t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)
        t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return re.sub(r"\s+", " ", t).replace(chr(0xA0), " ").replace(chr(0xFFFD), "")


def parse(t, month="November"):
    """Return dict with headline sentence, signed change (k), revision sentence, dateline."""
    m = re.search(r"(Private[- ]sector employment (increased|decreased|rose|fell|declined|was unchanged|shed|"
                  r"was flat|changed little)(?: by)? ?(-?[\d,]+)? jobs? in " + month + r")(?![a-z])", t)
    m2 = re.search(r"Change in U\.S\. Private Employment ?: ?(-?[\d,]+)", t)
    if not m and not m2:
        raise ValueError("headline sentence not found; read the release by hand")
    signed = None
    if m2:
        signed = float(m2.group(1).replace(",", "")) / 1000.0
    if m and m.group(3):
        v = float(m.group(3).replace(",", "")) / 1000.0
        if m.group(2) in ("decreased", "fell", "declined", "shed"):
            v = -v
        if signed is not None and abs(v - signed) > 1e-9:
            raise ValueError(f"headline {v}k and table {signed}k disagree")
        signed = v
    if signed is None:
        raise ValueError("no number found")
    rev = re.search(r"(The [A-Z][a-z]+ total number of jobs added was revised from (-?[\d,]+) to (-?[\d,]+)\.)", t)
    dl = re.search(r"ROSELAND, N\.J\. ?,? ?([A-Z][a-z]+\.? \d{1,2}, \d{4})", t)
    return {"headline": m.group(1) if m else f"Change in U.S. Private Employment: {m2.group(1)}",
            "adp_k": signed, "revision": rev.group(1) if rev else None, "dateline": dl.group(1) if dl else None}


def fmt_k(x):
    return f"{x:+,.0f},000".replace("+-", "-") if abs(x - round(x)) < 1e-9 else f"{x * 1000:+,.0f}"



def write_csv(path, adp_k, res, P):
    """Attachment: the 3-line model summary, then the November 2026 inputs, then every pair newest first."""
    mu, pn, pe, mu2, pn2 = res
    p, q = P["pooled"], P["recent"]
    rows = list(csv.reader(open(os.path.join(HERE, "adp_nfp_first_prints.csv"), encoding="utf-8")))
    hdr, body = rows[0], rows[1:]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["# Thousands of jobs, each series as first published. Model fitted on these rows "
                    "(2012-04..2019-12 and 2022-11..2026-10 pooled; COVID 2020-21 and the ADP pause excluded)."])
        w.writerow([f"# Pooled: NFP_first = {p['c']:.1f} + {p['b_adp']:.3f} x ADP_first + {p['b_prev3']:.3f} x "
                    f"mean(NFP_first of prior 3 months); n={p['n']}; leave-one-out error SD {p['sd_loo']:.1f}. "
                    f"2024-01..2026-10 only: {q['c']:.1f} + {q['b_adp']:.3f} x ADP + {q['b_prev3']:.3f} x prev3; "
                    f"n={q['n']}; SD {q['sd_loo']:.1f}."])
        w.writerow([f"# November 2026: ADP_first = {adp_k:.0f}; prev3 = mean({', '.join(str(round(v)) for v in P['prev3_values'])}) "
                    f"= {P['prev3']:.1f}; expected NFP {mu:.0f} (pooled) / {mu2:.0f} (2024+); "
                    f"P(NFP>=90) {pn:.2f} normal, {pe:.2f} empirical (pooled), {pn2:.2f} normal (2024+)."])
        w.writerow(hdr + ["in_fit"])
        for r in reversed(body):
            w.writerow(r + [int(nm.in_pooled(r[0].replace("-", ":")))])


def build_note(info, url, read_utc, adp_k, res, P, direction):
    mu, pn, pe, mu2, pn2 = res
    p, q = P["pooled"], P["recent"]
    rev = f" {info['revision']}" if info["revision"] else ""
    side = "at or above" if direction == "YES" else "below"
    pv = ", ".join(f"{v:+.0f}k" for v in P["prev3_values"])
    return f"""ADP's National Employment Report for November 2026 (published 2026-12-02 08:15 ET = 13:15 UTC, read {read_utc} UTC) gives private-sector employment change of {fmt_k(adp_k)}: "{info['headline']}."{rev}

Source: ADP Research press release, {url}

Relevance: the market resolves Yes if the BLS Employment Situation for November 2026 reports a first-print total nonfarm payroll change of +90,000 or more. ADP's November figure covers the pay period including November 12, the BLS reference period. The calculation below puts the BLS first print {side} +90,000.

Working (our calculation, not stated by ADP or BLS). Inputs: ADP first prints from ALFRED vintages (series NPPTTL to 2022, ADPMNUSNERSA after); BLS first prints from the Philadelphia Fed Real-Time Data Set (EMPLOY) and the BLS release of 2026-11-06. Regression of the BLS first print on the ADP first print and the mean of the three prior BLS first prints, 2012-04 to 2019-12 plus 2022-11 to 2026-10 (n={p['n']}): NFP = {p['c']:.1f} + {p['b_adp']:.3f} x ADP + {p['b_prev3']:.3f} x prev3, leave-one-out error SD {p['sd_loo']:.0f}k. Prior three first prints (Aug-Oct 2026): {pv}, mean {P['prev3']:.1f}k. With ADP = {adp_k:.0f}k: expected NFP = {mu:.0f}k; P(first print >= +90k) = {pn:.2f} with a normal error, {pe:.2f} from the {p['n']} historical errors. Same model on 2024-01 to 2026-10 only (n={q['n']}, SD {q['sd_loo']:.0f}k): expected {mu2:.0f}k, P = {pn2:.2f}. Rows in the attached CSV.
"""


def main():
    a = sys.argv[1:]
    month = arg(a, "--force-month", "November")
    date = arg(a, "--force-date", "2026-12-02")
    if "--fetch" in a:
        url, path = fetch(date)
    else:
        path = arg(a, "--release")
        url = arg(a, "--url", "(link of the 2026-12-02 ADP NER press release on mediacenter.adp.com)")
        if not path:
            raise SystemExit(__doc__)
    read_utc = arg(a, "--read-utc", dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M"))
    try:
        info = parse(text_of(path), month)
    except ValueError as e:
        print("PARSE FAILURE:", e)
        return 2
    print("headline :", info["headline"])
    print("ADP (k)  :", info["adp_k"])
    print("revision :", info["revision"])
    print("dateline :", info["dateline"])
    typed = arg(a, "--adp")
    if typed is not None:
        tv = float(typed.replace(",", ""))
        tv = tv / 1000.0 if abs(tv) >= 1000 else tv
        if abs(tv - info["adp_k"]) > 1e-6:
            print(f"MISMATCH: typed {tv}k vs release {info['adp_k']}k")
            return 2
    exp_dl = dt.date.fromisoformat(date)
    if info["dateline"] and not re.match(exp_dl.strftime("%b").rstrip(".") + r"[a-z]*\.? " + str(exp_dl.day) +
                                         ", " + str(exp_dl.year), info["dateline"]):
        print("DO NOT SEND: dateline is", info["dateline"], "expected", date)
        return 3
    P = nm.model_params()
    res = nm.prob_yes(info["adp_k"], P)
    mu, pn, pe, mu2, pn2 = res
    rule = nm.rule(pn, pe, pn2)
    print(f"prev3    : {[round(v) for v in P['prev3_values']]} -> {P['prev3']:.1f}k")
    print(f"pooled   : mean {mu:.1f}k  P normal {pn:.3f}  empirical {pe:.3f}")
    print(f"2024+    : mean {mu2:.1f}k  P normal {pn2:.3f}")
    now = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
    if now >= CUTOFF and "--parse-only" not in a:
        print("DO NOT SEND: past evidence cutoff", CUTOFF)
        return 3
    print("RULE     :", rule)
    if rule == "DO NOT SEND":
        return 3
    direction = rule.split()[-1]
    note = build_note(info, url, read_utc, info["adp_k"], res, P, direction)
    if "--parse-only" in a:
        print("\n--parse-only: nothing written. Note would be:\n")
        print(note)
        return 0
    out = arg(a, "--out", DEFAULT_OUT)
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "note.txt"), "w", encoding="utf-8").write(note)
    write_csv(os.path.join(out, "adp_vs_bls_first_prints.csv"), info["adp_k"], res, P)
    print(f"\nSEND {direction}: wrote {os.path.join(out, 'note.txt')} ({len(note)} chars) and "
          f"adp_vs_bls_first_prints.csv\n")
    print(note)
    return 0


if __name__ == "__main__":
    sys.exit(main())
