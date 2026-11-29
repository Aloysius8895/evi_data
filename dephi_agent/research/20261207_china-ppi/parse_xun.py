"""Parse NBS ten-day releases on market prices of important means of production in circulation.

Chinese pages: "<年>年<月>月<上旬|中旬|下旬>流通领域重要生产资料市场价格变动情况"
English pages: "Market Prices of Important Means of Production in Circulation, <Month> <d1>-<d2>, <year>"

Usage: python -I parse_xun.py <saved release html> [...]
       prints one CSV line per product: year,month,xun,category,product,unit,price,chg_yuan,chg_pct,page_time

As a module: parse(path) -> dict(year, month, xun (1/2/3), page_time, summary, prev_note, lang, rows)
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from html2text import page_text  # noqa: E402

XUN = {"上旬": 1, "中旬": 2, "下旬": 3}
MONTHS = {m: i + 1 for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July",
                                          "August", "September", "October", "November", "December"])}
NUM = re.compile(r"^-?\d+(\.\d+)?$")
CAT_ZH = re.compile(r"^[一二三四五六七八九十]+、")
CAT_EN = re.compile(r"^(I|II|III|IV|V|VI|VII|VIII|IX|X)\.\s")


def parse(path):
    text = page_text(path)
    lang = "zh"
    m = re.search(r"(\d{4})\s*年\s*(\d{1,2})\s*月\s*(上旬|中旬|下旬)\s*流通领域重要生产资料市场价格变动情况", text)
    if m:
        year, month, xun = int(m.group(1)), int(m.group(2)), XUN[m.group(3)]
    else:
        m = re.search(r"Means of Production in Circulation\s*,?\s*\(?\s*([A-Z][a-z]+)\s+(\d{1,2})\s*[-–]\s*(\d{1,2})\s*,\s*(\d{4})",
                      text)
        if not m:
            raise ValueError(f"{path}: title not found")
        lang = "en"
        year, month, d1 = int(m.group(4)), MONTHS[m.group(1)], int(m.group(2))
        xun = 1 if d1 < 11 else (2 if d1 < 21 else 3)
    pt = re.search(r"(\d{4}[/-]\d{2}[/-]\d{2} \d{2}:\d{2})", text)
    summ = re.search(r"(据对全国流通领域|In (early|mid|late)-?\s?[A-Z][a-z]+ \d{4}, according to the monitoring)[^\n]*", text)
    prev = re.search(r"(注：上期为|Notes?: The previous period)[^\n]*", text)
    lines = text.split("\n")
    head = "产品名称" if lang == "zh" else "Products"
    try:
        start = next(i for i, x in enumerate(lines) if x.startswith(head))
        end = next(i for i, x in enumerate(lines) if i > start and (x.startswith("注：") or x.startswith("Note")))
    except StopIteration:
        raise ValueError(f"{path}: table bounds not found")
    body = lines[start:end]
    cat_re = CAT_ZH if lang == "zh" else CAT_EN
    rows, cat = [], ""
    i = 0
    while i < len(body):
        x = body[i]
        if cat_re.match(x):
            cat = cat_re.sub("", x).strip()
            i += 1
            continue
        seg = body[i:i + 5]
        if cat and len(seg) == 5 and not NUM.match(seg[0]) and all(NUM.match(s) for s in seg[2:5]):
            name = re.sub(r"\s+", "", seg[0]) if lang == "zh" else re.sub(r"\s+", " ", seg[0]).strip()
            rows.append(dict(category=cat, product=name, unit=seg[1], price=float(seg[2]), chg=float(seg[3]),
                             pct=float(seg[4])))
            i += 5
            continue
        i += 1
    return dict(year=year, month=month, xun=xun, page_time=pt.group(1) if pt else "", lang=lang,
                summary=summ.group(0) if summ else "", prev_note=prev.group(0) if prev else "", rows=rows)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for p in sys.argv[1:]:
        d = parse(p)
        print(f"# {p}: {d['year']}-{d['month']:02d} xun{d['xun']} {d['lang']} page {d['page_time']} rows {len(d['rows'])}")
        print("# " + d["summary"])
        print("# " + d["prev_note"])
        for r in d["rows"]:
            print(f"{d['year']},{d['month']},{d['xun']},{r['category']},{r['product']},{r['unit']},"
                  f"{r['price']},{r['chg']},{r['pct']},{d['page_time']}")
