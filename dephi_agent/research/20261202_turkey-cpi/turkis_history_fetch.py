"""Fetch Türk-İş monthly "Açlık ve Yoksulluk Sınırı" article pages (2020 onward) and save raw copies.

Links come from second/turkis_food_monthly.csv (built from the site's WordPress REST API dump of category 500).
One GET per article, 3.5 s apart, User-Agent evidence-mining-agent/0.1 (robots.txt: Allow /, use=reference).
Skips files already saved. Writes sources/turkis_history/index.csv: year, month, link, http, published_time,
modified_time, mutfak_aylik (verbatim headline number), file.

Usage: python -I turkis_history_fetch.py [--from-year 2020]
"""
import argparse
import csv
import html
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "sources" / "turkis_history"
UA = {"User-Agent": "evidence-mining-agent/0.1"}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:  # network error: record and move on
        return f"ERR {e.__class__.__name__}", ""


def meta(page, prop):
    m = re.search(r'property="%s"\s+content="([^"]+)"' % re.escape(prop), page)
    return m.group(1) if m else ""


def headline(page):
    text = html.unescape(re.sub(r"<[^>]+>", " ", page))
    text = re.sub(r"\s+", " ", text)
    m = re.search(r"MUTFAK\s+ENFLASYONU\s+(?:BİR\s+)?AYLIK\s*(?:%|YÜZDE)\s*(EKSİ\s*)?(-?[\d]+(?:,[\d]+)?)", text)
    if not m:
        return ""
    return ("-" if m.group(1) else "") + m.group(2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from-year", type=int, default=2020)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    rows = [r for r in csv.DictReader(open(HERE / "second" / "turkis_food_monthly.csv", encoding="utf-8"))
            if int(r["year"]) >= a.from_year]
    idx = []
    for r in rows:
        y, m = int(r["year"]), int(r["month"])
        f = OUT / f"turkis_{y}-{m:02d}_retrieved20261127.html"
        if f.exists():
            page, st = f.read_text(encoding="utf-8"), 200
        else:
            st, page = get(r["link"])
            if st == 200:
                f.write_text(page, encoding="utf-8")
            time.sleep(3.5)
        idx.append(dict(year=y, month=m, link=r["link"], http=st,
                        published_time=meta(page, "article:published_time"),
                        modified_time=meta(page, "article:modified_time"),
                        mutfak_aylik=headline(page), file=f.name if st == 200 else ""))
        print(y, m, st, idx[-1]["published_time"], idx[-1]["mutfak_aylik"], flush=True)
    with open(OUT / "index.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(idx[0].keys()))
        w.writeheader()
        w.writerows(idx)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
