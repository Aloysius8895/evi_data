"""Build an index of NBS releases from saved list pages (Chinese sj/zxfb and English PressRelease).

Usage: python -I list_index.py <sources dir>
Writes <sources dir>/../release_index.csv with: lang,url,title
"""
import csv
import glob
import os
import re
import sys

ZH_BASE = "https://www.stats.gov.cn/sj/zxfb/"
EN_BASE = "https://www.stats.gov.cn/english/PressRelease/"


def links(path):
    t = open(path, encoding="utf-8", errors="replace").read()
    for m in re.finditer(r'href="\.?/?(\d{6}/t\d{8}_\d+\.html)"[^>]*>\s*([^<]{4,200})<', t):
        title = re.sub(r"^\d+\.", "", m.group(2).strip()).strip()
        yield m.group(1), title


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    src = sys.argv[1]
    out, seen = [], set()
    for lang, pat, base in (("zh", "lists/zxfb_index_*.html", ZH_BASE), ("zh", "nbs_zxfb_list_*.html", ZH_BASE),
                            ("en", "lists_en/en_index*.html", EN_BASE)):
        for f in glob.glob(os.path.join(src, pat)):
            for rel, title in links(f):
                url = base + rel
                if url not in seen:
                    seen.add(url)
                    out.append((lang, url, title))
    out.sort(key=lambda r: (r[0], r[1]))
    dst = os.path.join(src, "..", "release_index.csv")
    with open(dst, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["lang", "url", "title"])
        w.writerows(out)
    print(f"{len(out)} releases -> {os.path.normpath(dst)}")


if __name__ == "__main__":
    main()
