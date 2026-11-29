"""Parse every saved NBS page into two tidy CSVs.

Usage: python -I build_data.py
  reads  sources/xun_en/*.html  (English ten-day releases, 2024-05..)
         sources/xun_zh/*.html  (Chinese ten-day releases 2023-07..2024-04, before the English series starts)
         sources/ppi_en/*.html  (English PPI release, only where the Chinese one is missing: May 2024)
         sources/ppi_zh/*.html  (Chinese monthly PPI releases)
  writes xun_prices.csv  : year,month,xun,product_key,category,product,unit,price,chg_pct,page_time,url,file
         ppi_monthly.csv : year,month,yoy,mom,page_time,first_sentence,file

Ten-day history uses the English pages from May 2024 (identical numbers to the Chinese pages, checked on
Nov 11-20, 2026) and the Chinese pages before that.
NBS publishes no English or Chinese page for some ten-day periods around holidays (e.g. October 1-10).
Products are keyed by their normalised English name, so a basket change only drops the changed products.
"""
import csv
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parse_xun  # noqa: E402
from html2text import page_text  # noqa: E402

SRC = os.path.join(HERE, "sources")


def norm(s):
    s = s.lower().replace("（", "(").replace("）", ")")
    return re.sub(r"[^0-9a-zφ]", "", s)


def key_for(name, lang):
    """English pages: normalised English name. Chinese pages (only 2023-07..2024-04, before the English
    series starts): 'zh:' + the Chinese name without spaces and brackets. A month is only compared with the
    previous month when both use the same language, so the two key sets never need to match."""
    if lang == "zh":
        return "zh:" + re.sub(r"[\s（）()，,]", "", name)
    return norm(name)


def url_for(path):
    """Original URL from the release index (by the tYYYYMMDD_id.html basename)."""
    base = re.sub(r"^[a-z]+_", "", os.path.basename(path))
    for r in csv.DictReader(open(os.path.join(HERE, "release_index.csv"), encoding="utf-8")):
        if r["url"].endswith("/" + base):
            return r["url"]
    return ""


def ppi_from_page(path):
    t = page_text(path)
    # first paragraph of the release: "<年>年<月>月份，[...]全国工业生产者出厂价格..."
    m = re.search(r"(\d{4})\s*年\s*(\d{1,2})\s*月份\s*，[^\n]{0,40}?全国工业生产者出厂价格[^\n]*", t)
    if not m:
        return None
    y, mo = int(m.group(1)), int(m.group(2))
    para = re.sub(r"\s+", "", m.group(0))
    rest = para[para.index("全国工业生产者出厂价格"):]

    def grab(word):
        c = re.search(word + r"([^，。；]*)", rest)
        if not c:
            return None
        clause = c.group(1)
        if "转为" in clause:          # "环比由上月上涨0.2%转为下降0.2%": the new value follows 转为
            clause = clause.split("转为")[-1]
        r = re.search(r"(上涨|下降)([\d.]+)", clause)
        if r:
            v = float(r.group(2))
            return -v if r.group(1) == "下降" else v
        if "持平" in clause or "转平" in clause:
            return 0.0
        return None

    yoy, mom = grab("同比"), grab("环比")
    pt = re.search(r"(\d{4}/\d{2}/\d{2} \d{2}:\d{2})", t)
    return dict(year=y, month=mo, yoy=yoy, mom=mom, page_time=pt.group(1) if pt else "",
                first_sentence=para, file=os.path.relpath(path, HERE))


def ppi_from_en_page(path):
    """English release, used only where the Chinese release is missing from the saved lists (May 2024)."""
    t = page_text(path)
    m = re.search(r"In ([A-Z][a-z]+) (\d{4}), the national producer prices for industrial products (fell|rose) by "
                  r"([\d.]+) percent year on year.*?(fell|rose) by ([\d.]+) percent month on month", t)
    if not m:
        return None
    months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
              "November", "December"]
    sign = {"fell": -1, "rose": 1}
    pt = re.search(r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2})", t)
    return dict(year=int(m.group(2)), month=months.index(m.group(1)) + 1, yoy=sign[m.group(3)] * float(m.group(4)),
                mom=sign[m.group(5)] * float(m.group(6)), page_time=pt.group(1) if pt else "",
                first_sentence=m.group(0), file=os.path.relpath(path, HERE))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    files = sorted(glob.glob(os.path.join(SRC, "xun_en", "*.html"))) + \
        sorted(glob.glob(os.path.join(SRC, "xun_zh", "*.html")))
    seen, out = {}, []
    for f in files:
        if "</html>" not in open(f, encoding="utf-8", errors="replace").read():
            print("skip incomplete", os.path.relpath(f, HERE))
            continue
        try:
            d = parse_xun.parse(f)
        except ValueError as e:
            print("skip", e)
            continue
        key = (d["year"], d["month"], d["xun"])
        if key in seen:
            continue
        if len(d["rows"]) != 50:
            print(f"warning {os.path.relpath(f, HERE)}: {len(d['rows'])} rows (expected 50)")
        seen[key] = f
        u = url_for(f)
        for r in d["rows"]:
            out.append([d["year"], d["month"], d["xun"], key_for(r["product"], d["lang"]), r["category"], r["product"], r["unit"],
                        r["price"], r["pct"], d["page_time"], u, os.path.relpath(f, HERE)])
    out.sort(key=lambda r: (r[0], r[1], r[2]))
    with open(os.path.join(HERE, "xun_prices.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["year", "month", "xun", "product_key", "category", "product", "unit", "price", "chg_pct",
                    "page_time", "url", "file"])
        w.writerows(out)
    periods = sorted(seen)
    print(f"xun_prices.csv: {len(out)} rows, {len(seen)} ten-day periods {periods[0]}..{periods[-1]}")

    ppi = {}
    for f in sorted(glob.glob(os.path.join(SRC, "ppi_zh", "*.html"))):
        if "</html>" not in open(f, encoding="utf-8", errors="replace").read():
            print("skip incomplete", os.path.relpath(f, HERE))
            continue
        p = ppi_from_page(f)
        if not p:
            print("no PPI sentence in", os.path.relpath(f, HERE))
            continue
        ppi.setdefault((p["year"], p["month"]), p)
    for f in sorted(glob.glob(os.path.join(SRC, "ppi_en", "*.html"))):
        p = ppi_from_en_page(f)
        if p:
            ppi.setdefault((p["year"], p["month"]), p)
        else:
            print("no PPI sentence in", os.path.relpath(f, HERE))
    with open(os.path.join(HERE, "ppi_monthly.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["year", "month", "yoy", "mom", "page_time", "first_sentence", "file"])
        for k in sorted(ppi):
            p = ppi[k]
            w.writerow([p["year"], p["month"], p["yoy"], p["mom"], p["page_time"], p["first_sentence"], p["file"]])
    miss = [k for k in sorted(ppi) if ppi[k]["yoy"] is None or ppi[k]["mom"] is None]
    print(f"ppi_monthly.csv: {len(ppi)} months {min(ppi)}..{max(ppi)}; missing values: {miss}")


if __name__ == "__main__":
    main()
