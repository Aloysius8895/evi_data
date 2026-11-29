"""Download CBRT (TCMB) "Aylık Fiyat Gelişmeleri" PDFs for a range of months.

The CBRT index page (saved as sources/tuik_food_history/tcmb_aylik_fiyat_gelismeleri_index_retrieved20261127.html)
lists every monthly report with an anchor title "<YYYY> <Ay> Ayı Fiyat Gelişmeleri". Each report restates
TurkStat's CPI release for that month, including the monthly change of "gıda ve alkolsüz içecekler".
One GET per PDF, 3 s apart, User-Agent evidence-mining-agent/0.1. Skips files already saved.
Writes sources/tuik_food_history/tcmb_pdf_index.csv: year, month, title, url, file, http.

Usage: python -I tcmb_pricedev_fetch.py [--from 2020-01] [--to 2026-10]
"""
import argparse
import csv
import html
import pathlib
import re
import sys
import time
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
DIR = HERE / "sources" / "tuik_food_history"
INDEX = DIR / "tcmb_aylik_fiyat_gelismeleri_index_retrieved20261127.html"
UA = {"User-Agent": "evidence-mining-agent/0.1"}
AY = {"ocak": 1, "şubat": 2, "mart": 3, "nisan": 4, "mayıs": 5, "haziran": 6, "temmuz": 7, "ağustos": 8,
      "eylül": 9, "ekim": 10, "kasım": 11, "aralık": 12}


def listing():
    s = INDEX.read_text(encoding="utf-8")
    out = {}
    for href, title in re.findall(r'<a[^>]+href="([^"]+\.pdf[^"]*)"[^>]*title="([^"]+)"', s):
        t = html.unescape(title).strip()
        m = re.match(r"(20\d\d)\s+(\S+)\s+Ayı\s+Fiyat\s+Gelişmeleri", t)
        if not m:
            continue
        mon = AY.get(m.group(2).lower().replace("i̇", "i"))
        if mon:
            out.setdefault((int(m.group(1)), mon), (t, "https://www.tcmb.gov.tr" + html.unescape(href)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="frm", default="2020-01")
    ap.add_argument("--to", default="2026-10")
    a = ap.parse_args()
    lo, hi = tuple(map(int, a.frm.split("-"))), tuple(map(int, a.to.split("-")))
    lst = listing()
    rows = []
    for (y, m), (t, url) in sorted(lst.items()):
        if not (lo <= (y, m) <= hi):
            continue
        f = DIR / f"tcmb_afiyat_{y}-{m:02d}_retrieved20261127.pdf"
        st = 200
        if not f.exists():
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                    st = r.status
                    f.write_bytes(r.read())
            except Exception as e:
                st = f"ERR {e}"
            time.sleep(3)
        rows.append(dict(year=y, month=m, title=t, url=url, file=f.name if f.exists() else "", http=st))
        print(y, m, st, flush=True)
    missing = [(y, m) for y in range(lo[0], hi[0] + 1) for m in range(1, 13)
               if lo <= (y, m) <= hi and (y, m) not in lst]
    print("not in index:", missing)
    with open(DIR / "tcmb_pdf_index.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
