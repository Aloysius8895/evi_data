"""Extract TurkStat "food and non-alcoholic beverages" (Gıda ve alkolsüz içecekler) and headline CPI monthly %
changes from saved CBRT "Aylık Fiyat Gelişmeleri" PDFs (Table 1, "TÜFE ve Alt Kalemler (% Değişim)").

Each report restates TurkStat's release for its month (first-release values; TurkStat does not revise CPI).
Text comes from pdftotext -layout (poppler). The PDF fonts drop some Turkish letters and the table columns are
sometimes printed one or more lines away from their labels, so every value is cross-checked:

  candidates for month t:
    own      Table 1 row of report t, chosen as the row whose 3rd number equals the food y/y stated in the
             report's text; if the text has no y/y sentence, the labelled row itself
    text     sentence "gıda ve alkolsüz içecek(ler) fiyatları ... yüzde X oranında art/azal..." in report t
    next     report t+12, Table 1 prior-year columns (2nd and 4th numbers of its food row)
  accepted value: own == next (both present), else own == text, else a candidate that passes the chain identity
    (1 + A_t) = (1 + A_{t-1}) (1 + m_t) / (1 + m_{t-12}) within 0.06 pt, where A is food y/y.

Writes sources/tuik_food_history/tuik_food_monthly.csv:
  year, month, tuik_headline_mom, tuik_food_mom, tuik_food_yoy, check (which candidates agreed), own_row_raw,
  text_food_mom, next_year_report_values, pdf_url, file

Usage: python -I parse_tcmb_food.py
"""
import csv
import html
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
DIR = HERE / "sources" / "tuik_food_history"
NUM = r"-?\d+,\d+"
NUMRE = r"(?<![\d,])%s(?![\d,])" % NUM
AY = {"ocak": 1, "şubat": 2, "mart": 3, "nisan": 4, "mayıs": 5, "haziran": 6, "temmuz": 7, "ağustos": 8,
      "eylül": 9, "ekim": 10, "kasım": 11, "aralık": 12}


def pdftext(path):
    return subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True).stdout.decode("utf-8", "replace")


def f(s):
    return float(s.replace(",", "."))


def text_food_yoy(text):
    for m in re.finditer(r"G.{0,2}da ve alkols.{0,2}z i.{0,2}ecek", text, re.I):
        seg = text[m.end(): m.end() + 300]
        k = re.search(r"y.{0,2}ll.{0,2}k\s+enflasyon", seg, re.I)
        if not k or k.start() > 200:
            continue
        n = re.search(r"y.{0,2}zde\s+(%s)" % NUM, seg[k.end():])
        if n:
            return f(n.group(1))
    return None


def text_food_mom(text):
    pats = [r"G.{0,2}da ve alkols.{0,2}z i.{0,2}ecek\S*\s+fiyatlar.{0,2}\s+ayl.{0,2}k bazda\s+y.{0,2}zde\s+(%s)" % NUM,
            r"G.{0,2}da ve alkols.{0,2}z i.{0,2}ecek\S*\s+fiyatlar.{0,2}\s+\S+\s+ay.{0,2}nda\s+(?:ayl.{0,2}k\s+)?y.{0,2}zde\s+(%s)" % NUM]
    for p in pats:
        m = re.search(p, text, re.I)
        if m:
            v = f(m.group(1))
            if re.match(r"\s+oran\S*\s+(azal|geril|d.{0,3}m)", text[m.end(): m.end() + 40]):
                v = -v
            return v
    return None


def parse(text):
    i = text.find("Tablo 1:")
    t1 = text[i:] if i >= 0 else text
    lines = [l.strip() for l in t1.splitlines()][:80]
    head = None
    for k, s in enumerate(lines):
        if re.match(r"^T.{0,2}FE(\s|$)", s):
            nums = re.findall(NUMRE, s)
            if not nums and k + 1 < len(lines):
                nums = re.findall(NUMRE, lines[k + 1])
            if nums:
                head = f(nums[0])
                break
    ty = text_food_yoy(text)
    own, how = None, ""
    lab = next((k for k, s in enumerate(lines) if re.match(r"^G.{0,2}da\s+ve\s+Alkols", s, re.I)), None)
    if lab is not None:
        cands = []
        for k in range(max(0, lab - 3), min(len(lines), lab + 5)):
            nums = re.findall(NUMRE, lines[k])
            if len(nums) >= 3 and ty is not None and abs(f(nums[2]) - ty) < 0.001:
                cands.append((abs(k - lab), k, nums))
        if cands:
            cands.sort()
            _, k, own = cands[0]
            how = "y/y-matched row" + ("" if k == lab else f" ({k - lab:+d} line)")
        else:
            nums = re.findall(NUMRE, lines[lab])
            if len(nums) >= 4:
                own, how = nums, "label row"
    return head, own, how, text_food_mom(text), ty


def urls_from_index():
    s = (DIR / "tcmb_aylik_fiyat_gelismeleri_index_retrieved20261127.html").read_text(encoding="utf-8")
    out = {}
    for href, title in re.findall(r'<a[^>]+href="([^"]+\.pdf[^"]*)"[^>]*title="([^"]+)"', s):
        m = re.match(r"(20\d\d)\s+(\S+)\s+Ayı\s+Fiyat\s+Gelişmeleri", html.unescape(title).strip())
        if m and m.group(2).lower() in AY:
            out.setdefault((int(m.group(1)), AY[m.group(2).lower()]), "https://www.tcmb.gov.tr" + html.unescape(href))
    return out


def prev(k, n=1):
    y, m = k
    m -= n
    while m <= 0:
        m += 12
        y -= 1
    return (y, m)


def same(a, b):
    return a is not None and b is not None and abs(a[0] - b[0]) < 0.001 and (
        a[1] is None or b[1] is None or abs(a[1] - b[1]) < 0.001)


def main():
    urls = urls_from_index()
    rep = {}
    for p in sorted(DIR.glob("tcmb_afiyat_*_retrieved*.pdf")):
        k = tuple(map(int, re.search(r"_(\d{4})-(\d{2})_", p.name).groups()))
        head, own, how, tmom, ty = parse(pdftext(p))
        rep[k] = dict(head=head, own=own, how=how, tmom=tmom, ty=ty, file=p.name, url=urls.get(k, ""))
    val = {}
    for k, r in rep.items():
        c = {}
        if r["own"]:
            c["own"] = (f(r["own"][0]), f(r["own"][2]))
        if r["tmom"] is not None:
            c["text"] = (r["tmom"], r["ty"])
        nk = (k[0] + 1, k[1])
        if nk in rep and rep[nk]["own"] and len(rep[nk]["own"]) >= 4 and "y/y" in rep[nk]["how"]:
            c["next"] = (f(rep[nk]["own"][1]), f(rep[nk]["own"][3]))
        val[k] = c
    chosen = {}
    for k in sorted(val):
        c = val[k]
        if same(c.get("own"), c.get("next")):
            chosen[k] = (c["own"], "own = next-year report")
        elif same(c.get("own"), c.get("text")):
            chosen[k] = (c["own"], "own = text")
        elif same(c.get("next"), c.get("text")):
            chosen[k] = (c["next"], "next-year report = text")
    for _ in range(4):  # chain check, repeated so newly accepted months can anchor others
        for k in sorted(val):
            if k in chosen:
                continue
            c = val[k]
            k12, k1 = prev(k, 12), prev(k, 1)
            m12 = chosen[k12][0][0] if k12 in chosen else None
            a1 = chosen[k1][0][1] if k1 in chosen else None
            if m12 is None and rep[k]["own"] and len(rep[k]["own"]) >= 4 and "y/y" in rep[k]["how"]:
                m12 = f(rep[k]["own"][1])  # t-12 as restated in report t
            if m12 is None or a1 is None:
                continue
            for src in ("next", "own", "text"):
                if src not in c or c[src][1] is None:
                    continue
                mm, aa = c[src]
                implied = ((1 + a1 / 100) * (1 + mm / 100) / (1 + m12 / 100) - 1) * 100
                if abs(implied - aa) < 0.06:
                    chosen[k] = (c[src], f"{src} passes chain check ({implied:.2f} vs {aa:.2f})")
                    break
    out = []
    for k in sorted(rep):
        r, c = rep[k], val[k]
        ch = chosen.get(k)
        out.append(dict(year=k[0], month=k[1], tuik_headline_mom=r["head"] if r["head"] is not None else "",
                        tuik_food_mom=ch[0][0] if ch else "", tuik_food_yoy=ch[0][1] if ch else "",
                        check=ch[1] if ch else "UNRESOLVED", own_row_raw=" ".join(r["own"] or []) + f" [{r['how']}]",
                        text_food_mom=r["tmom"] if r["tmom"] is not None else "",
                        next_year_report_values=" / ".join(map(str, c["next"])) if "next" in c else "",
                        pdf_url=r["url"], file=r["file"]))
    with open(DIR / "tuik_food_monthly.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    for o in out:
        print(o["year"], o["month"], o["tuik_headline_mom"], o["tuik_food_mom"], o["tuik_food_yoy"], o["check"],
              "| own:", o["own_row_raw"], "| text:", o["text_food_mom"], "| next:", o["next_year_report_values"])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
