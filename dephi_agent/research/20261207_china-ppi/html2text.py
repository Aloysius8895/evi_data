"""Print the readable text of a saved stats.gov.cn release page (paragraphs and table rows).

Usage: python -I html2text.py <saved.html> [more.html ...]
"""
import html
import re
import sys


def page_text(path):
    t = open(path, encoding="utf-8", errors="replace").read()
    t = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", t)
    t = re.sub(r"(?i)</(p|div|tr|h\d|li|br)>|<br\s*/?>", "\n", t)
    t = re.sub(r"(?i)</t[dh]>", " | ", t)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t).replace("　", " ").replace("\xa0", " ")
    lines = [re.sub(r"[ \t]+", " ", x).strip() for x in t.split("\n")]
    lines = [re.sub(r"^\|\s*", "", x).strip() for x in lines]
    return "\n".join(x for x in lines if x and x != "|")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for p in sys.argv[1:]:
        print(f"===== {p}")
        print(page_text(p))
