"""Turn Türk-İş's November 2026 kitchen-inflation reading into a send decision and a filled note.

Usage (python -I):
  python -I fill_turkis.py --reading=1,85 [--published 2026-11-30T07:00:00+00:00] [--page <saved html>]
                           [--read-utc "2026-11-30 07:10"] [--out-dir <dir>] [--locked yes|no|none]
                           [--month-label Kasım --year 2026] [--no-page-check]

What it does
  1. Page check (default on): opens the article page saved by turkis_watch.py (newest
     sources/turkis_kasim2026_retr*.html unless --page is given), pulls the headline
     "MUTFAK ENFLASYONU AYLIK %x ...", the "bir önceki aya göre yüzde x" sentence and article:published_time, and
     stops with DO NOT SEND if the --reading does not match the page or the page is not the expected month.
  2. Time check: now must be before the evidence cutoff 2026-12-02T05:00:00Z.
  3. Model: turkis_model.py (P(yes) range over 6 variants).
  4. Rule: SEND only if every variant gives P <= 0.35 (NO) or every variant gives P >= 0.65 (YES),
     AND the direction agrees with any direction already locked on this market (evidence-log.jsonl notes for the
     market address, notes.md results table, submissions/20261126_turkey-cpi/note_final.txt, or --locked).
  5. On SEND: writes note_turkis.txt and turkstat_food_vs_turkis_2020_2026.csv to --out-dir
     (default submissions/20261202_turkey-cpi/). Otherwise writes nothing.
Negative readings: write --reading=-0,40 (with "=") so the minus sign is not read as an option.
Prints one first line: SEND YES / SEND NO / DO NOT SEND, then the probabilities and the reason.
"""
import argparse
import csv
import datetime as dt
import html
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import turkis_model as tm  # noqa: E402

ROOT = HERE.parent.parent  # dephi_agent
MARKET = "0x48c2f4d761be00f8d9342a7de34d54673c506631"
CUTOFF = dt.datetime(2026, 12, 2, 5, 0, tzinfo=dt.timezone.utc)
DEFAULT_OUT = ROOT / "submissions" / "20261202_turkey-cpi"
SMP_URL = "https://www.tcmb.gov.tr/wps/wcm/connect/7d0b1e66-2858-4b82-80fe-78592a41945f/SMP_Report.pdf?MOD=AJPERES"
HMB_URL = "https://ms.hmb.gov.tr/uploads/sites/2/2026/02/Consumer-Price-Index-January-2026-8f378316a845e63d.pdf"
CBRT_CPI = "https://www.tcmb.gov.tr/wps/wcm/connect/EN/TCMB+EN/Main+Menu/Statistics/Inflation+Data/Consumer+Prices"
TR_EN_MONTH = {"OCAK": "January", "ŞUBAT": "February", "MART": "March", "NİSAN": "April", "MAYIS": "May",
               "HAZİRAN": "June", "TEMMUZ": "July", "AĞUSTOS": "August", "EYLÜL": "September", "EKİM": "October",
               "KASIM": "November", "ARALIK": "December"}


def num(s):
    return float(s.replace(".", "").replace(",", ".")) if s.count(",") else float(s)


def page_facts(path):
    raw = pathlib.Path(path).read_text(encoding="utf-8", errors="replace")
    pub = re.search(r'article:published_time"\s+content="([^"]+)"', raw)
    title = re.search(r'<meta property="og:title" content="([^"]+)"', raw)
    canon = re.search(r'<link rel="canonical" href="([^"]+)"', raw)
    text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<script.*?</script>|<style.*?</style>", " ", raw))))
    h = re.search(r"(MUTFAK\s+ENFLASYONU\s+AYLIK\s*%\s*(-?[\d]+(?:,[\d]+)?)[^.]{0,160}\.)", text)
    s = (re.search(r"(Ankara[^.:]{0,200}bir önceki aya göre[^.]{0,40}?(?:yüzde|%)\s*(eksi\s*)?(-?[\d]+,[\d]+)[^.]{0,80}\.)", text)
         or re.search(r"([^.:]{0,220}bir önceki aya göre[^.]{0,40}?(?:yüzde|%)\s*(eksi\s*)?(-?[\d]+,[\d]+)[^.]{0,80}\.)", text))
    return dict(published=pub.group(1) if pub else None, title=html.unescape(title.group(1)) if title else "",
                url=canon.group(1) if canon else "", headline=h.group(1).strip() if h else None,
                headline_val=num(h.group(2)) if h else None, sentence=s.group(1).strip() if s else None,
                sentence_val=(num(s.group(3)) * (-1 if s.group(2) else 1)) if s else None)


def locked_direction(cli):
    """(direction or None, evidence string). 'unknown' if something was sent but the side cannot be read."""
    if cli and cli != "none":
        return cli.upper(), "--locked"
    found = []
    log = ROOT / "gensyn-delphi-skills" / "evidence-log.jsonl"
    if log.exists():
        for line in log.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get("marketAddress", "").lower() == MARKET and r.get("note"):
                m = re.search(r"points to (Yes|No)\b", r["note"])
                found.append((m.group(1).upper() if m else "UNKNOWN", f"evidence-log {r.get('at')}"))
    nf = ROOT / "submissions" / "20261126_turkey-cpi" / "note_final.txt"
    if nf.exists():
        m = re.search(r"points to (Yes|No)\b", nf.read_text(encoding="utf-8"))
        found.append((m.group(1).upper() if m else "UNKNOWN", "note_final.txt exists"))
    notes = (HERE / "notes.md").read_text(encoding="utf-8")
    res = notes.split("## 结果")[-1].split("\n\n")[0]
    for row in re.findall(r"^\|\s*([0-9a-f]{6,}[^|]*)\|", res, re.M):
        found.append(("UNKNOWN", f"notes.md result row {row.strip()}"))
    dirs = {d for d, _ in found}
    if not found:
        return None, "no earlier send found"
    if len(dirs) == 1 and "UNKNOWN" not in dirs:
        return dirs.pop(), "; ".join(e for _, e in found)
    return "UNKNOWN", "; ".join(f"{d} ({e})" for d, e in found)


def headline_en(h):
    """English rendering of 'MUTFAK ENFLASYONU AYLIK %a ON İKİ AYLIK %b YILLIK ORTALAMA %c OLARAK HESAPLANDI.'"""
    nums = re.findall(r"%\s*(-?[\d]+(?:,[\d]+)?)", h)
    if len(nums) >= 3:
        return (f"Kitchen inflation calculated as {nums[0].replace(',', '.')}% monthly, {nums[1].replace(',', '.')}% over "
                f"twelve months, {nums[2].replace(',', '.')}% annual average.")
    return f"Kitchen inflation monthly {nums[0].replace(',', '.')}%." if nums else ""


def fmt(v, nd=2):
    return f"{v:.{nd}f}"


def build_note(x, pub_utc, read_utc, url, headline, sentence, model, ref_vals, direction, lo, hi, month_en, year):
    a, b, s, n, r2 = model["a"], model["b"], model["s"], model["n"], model["r2"]
    fhat = tm.food_hat(model, x)
    c, fprev = model["c"], model["f_prev"]
    refs_txt = "; ".join(f"{fmt(v)}% ({k.replace('median TK ', 'median of ')})" for k, v in ref_vals.items())
    mus = [tm.S_SURVEY + tm.W_FOOD * b * (x - v) for v in ref_vals.values()]
    side = "Yes" if direction == "YES" else "No"
    oos = tm.rolling_oos2(*load_for_oos())
    be_x = [v + (tm.BE - tm.S_SURVEY) / (tm.W_FOOD * b) for v in ref_vals.values()]
    t = []
    t.append(f"Türk-İş's {month_en} {year} hunger-line release (posted {pub_utc} UTC, read {read_utc} UTC) puts the "
             f"month-on-month change in the minimum food spend of a four-person family in Ankara at {fmt(x)}%. "
             f"Mapped through 2022-2026 monthly pairs, that implies TurkStat food m/m of about {fmt(fhat)}% and a "
             f"TurkStat November headline m/m of {fmt(min(mus))}-{fmt(max(mus))}%; a 30.00% annual print needs at "
             f"least 1.045%.")
    t.append("")
    body = ""
    if sentence and "dört kişilik" in sentence and "asgari harcama" in sentence:
        body = (f" Body line: \"{sentence}\" (\"The increase in the minimum amount a four-person family living in "
                f"Ankara must spend on food was {fmt(x)}% compared with the previous month.\")")
    t.append(f"Source: Türk-İş, {url}. Headline: \"{headline}\" (\"{headline_en(headline)}\").{body} "
             f"TurkStat food and headline m/m by month: CBRT \"Aylık Fiyat Gelişmeleri\" reports, Table 1 \"TÜFE ve Alt "
             f"Kalemler\" (one PDF per month, URL in each CSV row; headline equals the CBRT Consumer Prices page). "
             f"November expectation 1.09%: CBRT Survey of Market Participants, November 2026 (survey 9-11 Nov), {SMP_URL}.")
    t.append("")
    t.append(f"Relevance: Yes wins if TurkStat's November 2026 annual CPI is 30.00% or higher. With October at 29.77% "
             f"and November 2025 m/m at 0.87% (CBRT Consumer Prices page), November m/m must be at least 1.045% "
             f"(1.2977 x (1+m) / 1.0087 >= 1.29995). This reading points to {side}.")
    t.append("")
    t.append(f"Working (all pairs in the attached CSV):")
    t.append(f"- TurkStat food m/m = {a:+.3f} + {b:.3f} x Türk-İş m/m + {c:.3f} x previous month's TurkStat food m/m, "
             f"2022-01..2026-10, n={n}, residual SD {fmt(s)} pt, R2 {fmt(r2)}. With October TurkStat food {fmt(fprev)}%: "
             f"{fmt(fhat)}%. Rolling out-of-sample 2024-01..2026-10 (n={oos['n']}): RMSE {fmt(oos['rmse'])} vs "
             f"{fmt(oos['rmse_prev_only'])} with the previous month alone.")
    t.append(f"- Food weight 0.2443 = 1.61 / 6.59 (January 2026, first month of the 2025=100 basket: food contributed "
             f"1.61 pt of the 4.84% rise on a 6.59% food increase; Ministry of Treasury and Finance, Update on Turkish "
             f"Economy, 3 Feb 2026, {HMB_URL}). Headline = 1.09 + 0.2443 x {b:.3f} x (reading - reference), "
             f"where the reference is the Türk-İş reading the survey would have assumed: {refs_txt}. "
             f"Break-even reading: {fmt(min(be_x))}-{fmt(max(be_x))}%.")
    t.append(f"- With an assumed one-month error of 0.35-0.55 pt around that mean (normal), the share at or above 1.045% "
             f"is {fmt(lo)}-{fmt(hi)}.")
    t.append(f"- Limits: Türk-İş prices one city (Ankara) and a fixed diet basket; TurkStat is national. October 2026: "
             f"Türk-İş 0.59%, TurkStat food 3.50%.")
    return "\n".join(t)


def load_for_oos():
    tk, pub, food, head = tm.load()
    return tk, food


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reading", required=True, type=lambda s: float(s.replace(",", ".")))
    ap.add_argument("--published")
    ap.add_argument("--page")
    ap.add_argument("--no-page-check", action="store_true")
    ap.add_argument("--read-utc")
    ap.add_argument("--out-dir", default=str(DEFAULT_OUT))
    ap.add_argument("--locked", choices=["yes", "no", "none"])
    ap.add_argument("--month-label", default="KASIM")
    ap.add_argument("--year", default="2026")
    ap.add_argument("--now", help="override current UTC time for tests, ISO format")
    a = ap.parse_args()
    x = round(a.reading, 2)
    reasons = []
    now = dt.datetime.fromisoformat(a.now.replace("Z", "+00:00")) if a.now else dt.datetime.now(dt.timezone.utc)
    read_utc = a.read_utc or now.strftime("%Y-%m-%d %H:%M")
    month_tr = a.month_label.upper().replace("I", "İ") if a.month_label.upper() in ("EKIM", "NISAN", "EYLUL") else a.month_label.upper()
    month_tr = {"EKİM": "EKİM", "KASIM": "KASIM"}.get(month_tr, month_tr)
    month_en = TR_EN_MONTH.get(month_tr, a.month_label)

    pf = None
    if not a.no_page_check:
        page = a.page
        if not page:
            cands = sorted((HERE / "sources").glob("turkis_kasim2026_retr*.html"))
            page = str(cands[-1]) if cands else None
        if not page:
            reasons.append("no saved article page (run turkis_watch.py or pass --page)")
        else:
            pf = page_facts(page)
            if pf["headline_val"] is None:
                reasons.append("headline 'MUTFAK ENFLASYONU AYLIK %' not found on page")
            elif abs(pf["headline_val"] - x) > 0.001:
                reasons.append(f"reading {x} != page headline {pf['headline_val']}")
            if pf["sentence_val"] is not None and abs(pf["sentence_val"] - x) > 0.001:
                reasons.append(f"body sentence gives {pf['sentence_val']}, not {x}")
            if f"{month_tr} {a.year}" not in pf["title"].upper().replace("i", "İ").upper() and f"{month_tr} {a.year}" not in (pf["headline"] or ""):
                if month_tr.lower().replace("ı", "i") not in pf["url"] or a.year not in pf["url"]:
                    reasons.append(f"page is not the {month_tr} {a.year} release: {pf['title']} {pf['url']}")
            if a.published and pf["published"] and a.published[:16] != pf["published"][:16]:
                reasons.append(f"--published {a.published} != page {pf['published']}")
    pub = a.published or (pf and pf["published"]) or None
    if not pub:
        reasons.append("no published time")
    if now >= CUTOFF:
        reasons.append(f"now {now:%F %T}Z is not before cutoff 2026-12-02T05:00Z")

    tk, _, food, _ = tm.load()
    model = tm.main_model(tk, food)
    rv = tm.refs(tk)
    d, lo, hi = tm.decide(model, x, rv)
    lock, lock_ev = locked_direction(a.locked)
    if d == "NONE":
        reasons.append(f"P(yes) range {lo:.3f}-{hi:.3f} is not all <= {tm.P_NO} or all >= {tm.P_YES}")
    elif lock == "UNKNOWN":
        reasons.append(f"an earlier send exists but its direction cannot be read ({lock_ev}); pass --locked yes|no")
    elif lock and lock != d:
        reasons.append(f"direction {d} conflicts with locked {lock} ({lock_ev})")

    verdict = "DO NOT SEND" if reasons else f"SEND {d}"
    print(verdict)
    print(f"reading {x}%  food_hat {tm.food_hat(model, x):.3f}%  P(yes) {lo:.3f}-{hi:.3f}  model decision {d}  "
          f"locked: {lock} ({lock_ev})")
    for name, sg, mu, p in tm.probs(model, x, rv):
        print(f"  {name:32s} sigma {sg:.2f}  mean H {mu:.3f}  P(yes) {p:.3f}")
    for r in reasons:
        print("  reason:", r)
    if reasons:
        return 1
    pub_utc = dt.datetime.fromisoformat(pub.replace("Z", "+00:00")).astimezone(dt.timezone.utc).strftime("%Y-%m-%d %H:%M")
    url = (pf and pf["url"]) or "https://www.turkis.org.tr/turk-is-kasim-2026-aclik-ve-yoksulluk-siniri/"
    headline = (pf and pf["headline"]) or f"MUTFAK ENFLASYONU AYLIK %{fmt(x).replace('.', ',')}"
    sentence = (pf and pf["sentence"]) or "(not checked)"
    note = build_note(x, pub_utc, read_utc, url, headline, sentence, model, rv, d, lo, hi, month_en, a.year)
    if "{" in note or "}" in note:
        print("DO NOT SEND\n  reason: unfilled placeholder in note")
        return 1
    out = pathlib.Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "note_turkis.txt").write_text(note, encoding="utf-8")
    write_csv(out / "turkstat_food_vs_turkis_2020_2026.csv", x, pub, url)
    print(f"  wrote {out / 'note_turkis.txt'} ({len(note)} chars) and turkstat_food_vs_turkis_2020_2026.csv")
    print("  NEXT: fresh evidence-reviewer round before any submit (pre-scored about 6.0, below the 7.0 / D1>=7 bar; "
          "see notes.md 'Türk-İş 厨房通胀'). Sending first also locks this market's direction before ITO (12-01).")
    print("  links[]:", url)
    return 0


def write_csv(path, x, pub, url):
    tk, pubs, food, head = tm.load()
    rows = tm.paired_history(tk, pubs, food, head, path.with_suffix(".tmp"))
    path.with_suffix(".tmp").unlink()
    first = {k: "" for k in rows[0]}
    first.update(month="2026-11", turkis_ankara_food_mom_pct=x, turkis_published_utc=pub, used_in_main_fit="no (new reading)",
                 turkis_source=url)
    order = [first] + [r for r in reversed(rows)]  # newest first so the recent rows are read first
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(order)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
