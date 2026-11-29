"""Download ESRI real seasonally adjusted level tables (gaku-jk) for first and second preliminary
releases.

Usage:
  python -I fetch_history.py <sources_dir>            Jul-Sep releases 2003-2025 (menus already saved)
  python -I fetch_history.py <sources_dir> --all      every quarter 2016Q1-2026Q2 (also fetches menus)

Release menus come from https://www.esri.cao.go.jp/en/sna/data/sokuhou/files/<year>/qe<yy><q>[_2]/gdemenuea.html
and are saved to <sources_dir>/archive_menus/. The link to the real seasonally adjusted level CSV is
read from each menu and the CSV is saved to <sources_dir>/history/qe<yy><q>[_2]_gaku-jk_retrieved<date>.csv.
Every URL used is listed in <sources_dir>/history/urls.txt.
"""
import datetime as dt
import glob
import os
import re
import sys
import urllib.request

BASE = "https://www.esri.cao.go.jp"
UA = {"User-Agent": "research-script"}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def link_for(menu_html, menu_url):
    for h in re.findall(r'href="([^"]+)"', menu_html):
        if re.search(r"gaku[-_]jk\d{4}(_\d)?\.csv$", h) and "kgaku" not in h:
            return urllib.request.urljoin(menu_url, h)
    return None


def main():
    src = sys.argv[1]
    allq = "--all" in sys.argv
    hist = os.path.join(src, "history")
    menus = os.path.join(src, "archive_menus")
    os.makedirs(hist, exist_ok=True)
    os.makedirs(menus, exist_ok=True)
    stamp = dt.date.today().strftime("%Y%m%d")
    if allq:
        targets = [(y, q) for y in range(2016, 2027) for q in (1, 2, 3, 4) if (y, q) <= (2026, 2)]
    else:
        targets = [(y, 3) for y in range(2003, 2026)]
    out = []
    for y, q in targets:
        yy = f"{y - 2000:02d}"
        for suf in ("", "_2"):
            tag = f"qe{yy}{q}{suf}"
            menu_url = f"{BASE}/en/sna/data/sokuhou/files/{y}/{tag}/gdemenuea.html"
            found = glob.glob(os.path.join(menus, f"{tag}_menu_retrieved*.html"))
            if found:
                html = open(found[0], "rb").read().decode("utf-8", errors="replace")
            else:
                raw = get(menu_url)
                open(os.path.join(menus, f"{tag}_menu_retrieved{stamp}.html"), "wb").write(raw)
                html = raw.decode("utf-8", errors="replace")
            url = link_for(html, menu_url)
            if not url:
                print(tag, "NO LINK"); continue
            if not glob.glob(os.path.join(hist, f"{tag}_gaku-jk_retrieved*.csv")):
                open(os.path.join(hist, f"{tag}_gaku-jk_retrieved{stamp}.csv"), "wb").write(get(url))
            out.append((tag, url))
            print(tag, url)
    path = os.path.join(hist, "urls.txt")
    old = {}
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            k, v = line.rstrip("\n").split("\t")
            old[k] = v
    old.update(dict(out))
    with open(path, "w", encoding="utf-8") as f:
        for k in sorted(old):
            f.write(f"{k}\t{old[k]}\n")


if __name__ == "__main__":
    main()
