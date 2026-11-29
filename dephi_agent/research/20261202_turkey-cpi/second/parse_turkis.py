"""Parse Türk-İş "Açlık ve Yoksulluk Sınırı" posts (WordPress REST API dumps) into a monthly table.

Usage:
  python -I parse_turkis.py <json1> [<json2> ...] --out <csv>

Each output row: year, month, food_mom_pct (Ankara 4-person family minimum food spend, change vs previous month),
food_12m_pct, hunger_line_tl, date_gmt (post publication time), link, sentence (verbatim Turkish sentence).
Only numbers that appear verbatim in the post text are written.
"""
import argparse
import csv
import html
import json
import re
import sys

MONTHS = {"OCAK": 1, "ŞUBAT": 2, "SUBAT": 2, "MART": 3, "NİSAN": 4, "NISAN": 4, "MAYIS": 5, "HAZİRAN": 6,
          "HAZIRAN": 6, "TEMMUZ": 7, "AĞUSTOS": 8, "AGUSTOS": 8, "EYLÜL": 9, "EYLUL": 9, "EKİM": 10,
          "EKIM": 10, "KASIM": 11, "ARALIK": 12}


def tr_upper(s):
    return s.replace("i", "İ").replace("ı", "I").upper()


def text_of(content_html):
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", content_html, flags=re.S)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return re.sub(r"\s+", " ", t)


def num(s):
    return float(s.replace(".", "").replace(",", "."))


def parse_period(title, body):
    up = tr_upper(html.unescape(title))
    m = re.search(r"(OCAK|ŞUBAT|SUBAT|MART|NİSAN|NISAN|MAYIS|HAZİRAN|HAZIRAN|TEMMUZ|AĞUSTOS|AGUSTOS|EYLÜL|EYLUL|EKİM|EKIM|KASIM|ARALIK)\s*(20\d\d)?", up)
    if not m:
        return None, None
    mon = MONTHS[m.group(1)]
    yr = int(m.group(2)) if m.group(2) else None
    return yr, mon


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows = []
    for f in a.files:
        for p in json.load(open(f, encoding="utf-8")):
            title = p["title"]["rendered"]
            body = text_of(p["content"]["rendered"])
            yr, mon = parse_period(title, body)
            if yr is None:  # title without a year: the post is published in the reference month (checked 2022 posts)
                yr = int(p["date_gmt"][:4])
            # monthly food change sentence; wording used since at least 2018
            m = re.search(r"([^.]{0,200}bir önceki aya göre[^.]{0,80}?yüzde\s*(eksi\s*)?(-?[0-9]+[,.][0-9]+)[^.]{0,80})", body)
            mom = None
            sent = ""
            h = re.search(r"(MUTFAK ENFLASYONU[^.!]{0,60}?(?<!İKİ )(?<!ONİKİ )(?<!ON İKİ )(?<!BİR )AYLIK\s*(?:YÜZDE\s*|%\s*)(EKSİ\s*)?(-?[0-9]+(?:,[0-9]+)?))", body)
            if h is None:
                h = re.search(r"(MUTFAK ENFLASYONU[^.!]{0,60}?BİR AYLIK\s*(?:YÜZDE\s*|%\s*)(EKSİ\s*)?(-?[0-9]+(?:,[0-9]+)?))", body)
            if h:
                sent = h.group(1).strip()
                mom = num(h.group(3)) * (-1 if h.group(2) else 1)
            elif m:
                sent = m.group(1).strip()
                mom = num(m.group(3)) * (-1 if m.group(2) else 1)
                if re.search(r"azal|düş|geriledi", sent) and mom > 0:
                    mom = -mom
            m12 = re.search(r"[Oo]n iki aylık (?:değişim|artış) oranı (?:ise )?yüzde\s*(-?[0-9]+[,.][0-9]+)", body)
            hl = re.search(r"açlık sınırı\s*\)?\s*([0-9.]+,[0-9]+)\s*TL", body)
            rows.append(dict(year=yr, month=mon, food_mom_pct=mom,
                             food_12m_pct=num(m12.group(1)) if m12 else None,
                             hunger_line_tl=num(hl.group(1)) if hl else None,
                             date_gmt=p["date_gmt"], link=p["link"], title=html.unescape(title), sentence=sent))
    rows.sort(key=lambda r: (r["year"] or 0, r["month"] or 0, r["date_gmt"]))
    with open(a.out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    bad = [r for r in rows if r["food_mom_pct"] is None or r["year"] is None]
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"{len(rows)} posts, {len(bad)} unparsed")
    for r in bad:
        print("UNPARSED", r["date_gmt"], r["title"], r["link"])


if __name__ == "__main__":
    main()
