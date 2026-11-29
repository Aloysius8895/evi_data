"""Extract the headline seasonally adjusted q/q change in capex (all industries excl. finance and
insurance) from page 1 of MOF's quarterly Financial Statements Statistics release PDFs.

Usage:
  python -I mof_parse.py <pdf> [<pdf> ...]          prints one line per file
  python -I mof_parse.py --csv <out.csv> <pdf> ...  also writes a CSV

Page 1 of each release has the table "季節調整済前期比の推移（金融業、保険業を除く）" (Percent change
compared with the previous quarter, seasonally adjusted) with five quarters; its row "設備投資" is
read and the last number (the survey quarter) is returned. "▲" means minus. The release date and the
note on whether software is included are read from the same page. Requires pdftotext (poppler).
"""
import csv
import os
import re
import shutil
import subprocess
import sys

PDFTOTEXT = shutil.which("pdftotext") or r"C:\Program Files\Git\mingw64\bin\pdftotext.exe"
ERA = {"令和": 2018, "平成": 1988}


def page_text(pdf, first=1, last=1):
    r = subprocess.run([PDFTOTEXT, "-table", "-enc", "UTF-8", "-f", str(first), "-l", str(last), pdf, "-"],
                       capture_output=True)
    return r.stdout.decode("utf-8", errors="replace")


def nums(s):
    s = re.sub("▲[\\s　]*", "-", s)
    s = re.sub(r"(\d) \. (\d)", r"\1.\2", s)
    return [float(x) for x in re.findall(r"-?\d+\.\d", s)]


def parse(pdf):
    t = page_text(pdf)
    i = t.find("季節調整済前期比")
    if i < 0:
        raise ValueError("s.a. table not found")
    sa = t[i:]
    line = next((l for l in sa.splitlines() if l.strip().startswith("設備投資")), None)
    if line is None:
        raise ValueError("capex row not found")
    body = re.split(r"Investment in [Pp]lant and [Ee]quipment\)?", line)[-1] if "nvestment in" in line else line[4:]
    vals = nums(body)[:5]
    flat = re.sub(r"[\s　]", "", t[:i]).translate(str.maketrans("０１２３４５６７８９", "0123456789"))
    m = re.search(r"(令和|平成)(\d+|元)年(\d+)月(\d+)日", flat)
    date = ""
    if m:
        y = ERA[m.group(1)] + (1 if m.group(2) == "元" else int(m.group(2)))
        date = f"{y}-{int(m.group(3)):02d}-{int(m.group(4)):02d}"
    m2 = re.search(r"(\d{4})（(令和|平成)\S*）\s+(?:\S+\s+){0,3}", t)
    head = t[:i]
    note = re.search(r"設備投資はソフトウェアを(含む|除く)", sa)
    sw = {"含む": "incl. software", "除く": "excl. software"}[note.group(1)] if note else "?"
    title = re.search(r"四半期別法人企業統計調査[(（](.*?)[)）]", flat)
    return {"file": os.path.basename(pdf), "title": title.group(1) if title else "", "release_date": date,
            "capex_sa_qoq_latest": vals[-1] if vals else None, "capex_sa_qoq_5q": " ".join(f"{v:.1f}" for v in vals),
            "software": sw}


def inventory(pdf):
    """From the table "在庫投資と在庫率の推移" (Increases in inventories): for 仕掛品 (work in process) and
    原材料・貯蔵品 (raw materials and supplies), each quarter has (inventory investment, its change from the
    same quarter a year earlier), 100 million yen, original series. Returns the latest and previous
    quarter's year-on-year change, summed over the two items."""
    for p in range(5, 14):
        t = page_text(pdf, p, p)
        if re.search(r"在\s*庫\s*投\s*資\s*と", t):
            break
    else:
        raise ValueError("inventory table not found")
    t = t.replace("△", "▲")
    out = {}
    for key, pat in (("wip", r"^\s*仕\s*掛\s*品"), ("rm", r"^\s*原\s*材\s*料\s*・\s*貯\s*蔵\s*品")):
        line = next((l for l in t.splitlines() if re.search(pat, l)), None)
        if line is None:
            raise ValueError(f"{key} row not found")
        v = [float(x) for x in re.findall(r"-?\d+(?:,\d{3})*", re.sub("▲[\\s　]*", "-", re.sub(pat, "", line)).replace(",", "")) ]
        if len(v) < 10:
            raise ValueError(f"{key}: {len(v)} numbers")
        out[key] = v[:10]
    yoy_latest = out["wip"][9] + out["rm"][9]
    yoy_prev = out["wip"][7] + out["rm"][7]
    return {"inv_wip_rm_level_latest": out["wip"][8] + out["rm"][8], "inv_wip_rm_yoy_latest": yoy_latest,
            "inv_wip_rm_yoy_prev": yoy_prev}


def capex_levels(pdf):
    """From the table "第５表 設備投資の推移" (Investment in plant and equipment, all industries excluding
    finance and insurance, 100 million yen, original series): the row 全産業 gives five quarters of
    (level incl. software, y/y %), and the next line gives the same excluding software in parentheses.
    Returns the levels excluding software for the latest and previous quarter and their ratio."""
    for p in range(4, 14):
        t = page_text(pdf, p, p)
        if re.search(r"第\s*[５5]\s*表", t) and re.search(r"設\s*備\s*投\s*資\s*の\s*推\s*移", t):
            break
    else:
        raise ValueError("table 5 not found")
    lines = t.splitlines()
    k = next((i for i, l in enumerate(lines) if re.match(r"^\s*全\s*産\s*業", l)), None)
    if k is None:
        raise ValueError("全産業 row not found")
    par = next((l for l in lines[k + 1:k + 5] if "(" in l), None)
    if par is None:
        raise ValueError("excl.-software line not found within 4 lines of 全産業")
    par_n = re.sub("[▲△][\\s　]*", "-", par)
    lvl_tok = re.findall(r"\((-?[\d,]+)\)", par_n)
    yoy_tok = re.findall(r"\(\s*(-?\d+\.\d)\s*\)", par_n)
    vals = [float(x.replace(",", "")) for x in lvl_tok]
    if len(vals) < 5 or len(yoy_tok) < 5:
        raise ValueError(f"excl.-software line: {len(vals)} levels, {len(yoy_tok)} y/y values")
    incl = [float(x.replace(",", "")) for x in re.findall(r"(?<![\d.,(])(\d{1,3}(?:,\d{3})+)(?![\d.])", lines[k])]
    return {"capex_exsw_level_prev": vals[3], "capex_exsw_level_latest": vals[4],
            "capex_exsw_raw_qoq": (vals[4] / vals[3] - 1) * 100,
            "capex_insw_level_prev": incl[3] if len(incl) >= 5 else None,
            "capex_insw_level_latest": incl[4] if len(incl) >= 5 else None,
            "table5_page": p, "exsw_level_tokens": lvl_tok[:5], "exsw_yoy_tokens": yoy_tok[:5],
            "exsw_level_year_ago": vals[0], "exsw_line": par.strip()}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    out = None
    if a and a[0] == "--csv":
        out, a = a[1], a[2:]
    rows = []
    for pdf in a:
        try:
            r = parse(pdf)
            try:
                r.update(inventory(pdf))
            except Exception as e:
                r["inv_error"] = str(e)
            try:
                r.update(capex_levels(pdf))
            except Exception as e:
                r["lvl_error"] = str(e)
        except Exception as e:  # report and continue
            r = {"file": os.path.basename(pdf), "error": str(e)}
        rows.append(r)
        print(r)
    if out:
        keys = ["file", "title", "release_date", "capex_sa_qoq_latest", "capex_sa_qoq_5q", "software",
                "inv_wip_rm_level_latest", "inv_wip_rm_yoy_latest", "inv_wip_rm_yoy_prev",
                "capex_exsw_level_prev", "capex_exsw_level_latest", "capex_exsw_raw_qoq",
                "capex_insw_level_prev", "capex_insw_level_latest"]
        with open(out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
            w.writeheader()
            w.writerows([r for r in rows if "error" not in r])


if __name__ == "__main__":
    main()
