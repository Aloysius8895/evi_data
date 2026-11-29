"""Extract the daily Swiss heating-oil quote from HeizOel24 market-news articles.

Each article (https://www.heizoel24.ch/news/artikel/<id>) carries a table
"Heizölpreis <weekday> <dd.mm.yyyy> ... Schweiz <today> CHF <previous day> CHF <change>%",
"Ø 100l Preis bei 3.000 l" (national average, CHF per 100 l, 3,000 l order, incl. VAT).

Usage: python -I parse_heizoel24.py <dir with saved article html> <output csv>
"""
import csv
import html
import os
import re
import sys


def parse(path):
    t = open(path, encoding="utf-8", errors="replace").read()
    m = re.search(r'<link[^>]*rel="canonical"[^>]*href="([^"]+)"', t)
    url = m.group(1) if m else ""
    s = re.sub(r"<script.*?</script>", "", t, flags=re.S)
    s = re.sub(r"<style.*?</style>", "", s, flags=re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    s = re.sub(r"\s+", " ", s)
    m = re.search(
        r"Heizölpreis (Montag|Dienstag|Mittwoch|Donnerstag|Freitag|Samstag|Sonntag) "
        r"(\d\d)\.\s*(\d\d)\.(\d{4}).{0,80}?Veränderung zum Vortag "
        r"Deutschland ([\d,]+) € ([\d,]+) € ([+-][\d,]+)% "
        r"Österreich ([\d,]+) € ([\d,]+) € ([+-][\d,]+)% "
        r"Schweiz ([\d,]+) CHF ([\d,]+) CHF ([+-][\d,]+)%",
        s,
    )
    if not m:
        return None
    f = lambda x: float(x.replace(",", "."))
    return {
        "date": f"{m.group(4)}-{m.group(3)}-{m.group(2)}",
        "weekday": m.group(1),
        "ch_chf_per_100l": f(m.group(11)),
        "ch_prev_day_chf_per_100l": f(m.group(12)),
        "de_eur_per_100l": f(m.group(5)),
        "at_eur_per_100l": f(m.group(8)),
        "article_id": os.path.basename(path)[:6],
        "url": url,
    }


def main(src_dir, out_csv):
    rows = []
    for name in sorted(os.listdir(src_dir)):
        if name.endswith(".html"):
            r = parse(os.path.join(src_dir, name))
            if r:
                rows.append(r)
    rows.sort(key=lambda r: r["date"])
    with open(out_csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} rows -> {out_csv} ({rows[0]['date']} .. {rows[-1]['date']})")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
