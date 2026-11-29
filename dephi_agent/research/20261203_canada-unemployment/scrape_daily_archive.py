"""Download past LFS releases from The Daily (Statistics Canada) and extract
the first-release national figures from Table 1.

Usage (run from anywhere; downloads go to sources/daily_archive/):
    python -I scrape_daily_archive.py [N_RELEASES]

Starts at the 2026-11-06 release (October 2026 data) and follows the
"Previous release" link backwards. For each release it saves the release page
and Table 1 (t001a-eng.htm) as HTML, then writes daily_first_release.csv with:
    release_date, ref_month, prev_month,
    lf_prev, unemp_prev  (previous month as shown in this release, i.e. revised)
    lf_cur,  unemp_cur   (reference month, first release)
    rate_cur_pub, rate_prev_pub (published rounded rates)
Counts are thousands, 15 years and over, both genders, seasonally adjusted.
"""
import csv
import html
import os
import re
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "sources", "daily_archive")
BASE = "https://www150.statcan.gc.ca/n1"
START = "/daily-quotidien/261106/dq261106a-eng.htm"
UA = {"User-Agent": "Mozilla/5.0 (research script; contact via statcan public site)"}

MONTHS = {m: i + 1 for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June", "July",
     "August", "September", "October", "November", "December"])}


def get(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        return open(path, encoding="utf-8", errors="replace").read()
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read().decode("utf-8", errors="replace")
    with open(path, "w", encoding="utf-8") as f:
        f.write(data)
    time.sleep(1.0)
    return data


def cells(row_html):
    out = []
    for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", row_html, re.S):
        c = re.sub(r"<[^>]+>", " ", c)
        c = html.unescape(c).replace("\xa0", " ")
        out.append(re.sub(r"\s+", " ", c).strip())
    return out


def num(s):
    s = s.replace(",", "").replace("−", "-").strip()
    try:
        return float(s)
    except ValueError:
        return None


def parse_table1(t):
    tab = re.search(r"<table.*?</table>", t, re.S).group(0)
    rows = [cells(r) for r in re.findall(r"<tr.*?</tr>", tab, re.S)]
    # header row with the two month names
    hdr_months = []
    for r in rows[:6]:
        for c in r:
            mm =re.match(r"([A-Za-z]+)\s*(\d{4})", c.replace(" ", " "))
            if mm and mm.group(1) in MONTHS and len(c) < 20:
                hdr_months.append((int(mm.group(2)), MONTHS[mm.group(1)]))
    if len(hdr_months) < 2:
        raise ValueError("month headers not found")
    prev_m, cur_m = hdr_months[0], hdr_months[1]
    # first block = 15 years and over, total
    vals = {}
    started = False
    for r in rows:
        if not r:
            continue
        lab = r[0]
        if re.match(r"15 years and over", lab) and not started:
            started = True
            continue
        if started:
            if re.match(r"(15 to 24|25 years|25 to 54|55 years)", lab):
                break
            key = lab.split("  ")[0].strip()
            key = re.sub(r"\s*\d+$", "", key)  # drop footnote markers
            if key in ("Labour force", "Unemployment", "Unemployment rate") and key not in vals:
                vals[key] = (num(r[1]), num(r[2]))
    return prev_m, cur_m, vals


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    os.makedirs(OUT, exist_ok=True)
    rel = START
    res = []
    for _ in range(n):
        m = re.search(r"/(\d{6})/(dq\d{6}[a-z])-eng\.htm", rel)
        d, stem = m.group(1), m.group(2)
        page = get(BASE + rel, os.path.join(OUT, f"{stem}.html"))
        if "Labour Force Survey" not in page[:20000]:
            print("not an LFS release?", rel)
        t1 = get(f"{BASE}/daily-quotidien/{d}/t001a-eng.htm", os.path.join(OUT, f"{stem}_t001a.html"))
        try:
            prev_m, cur_m, v = parse_table1(t1)
            res.append({
                "release_date": f"20{d[:2]}-{d[2:4]}-{d[4:6]}",
                "ref_month": f"{cur_m[0]}-{cur_m[1]:02d}",
                "prev_month": f"{prev_m[0]}-{prev_m[1]:02d}",
                "lf_prev": v["Labour force"][0], "unemp_prev": v["Unemployment"][0],
                "lf_cur": v["Labour force"][1], "unemp_cur": v["Unemployment"][1],
                "rate_prev_pub": v["Unemployment rate"][0], "rate_cur_pub": v["Unemployment rate"][1],
            })
            print(res[-1])
        except Exception as e:  # keep going, report
            print("parse failed", rel, e)
        pm = re.search(r'href="(/daily-quotidien/\d{6}/dq\d{6}[a-z]-eng\.htm)"[^>]*>\s*Previous release', page)
        if not pm:
            pm = re.search(r'href="(/n1/daily-quotidien/\d{6}/dq\d{6}[a-z]-eng\.htm)"[^>]*>\s*Previous release', page)
            if pm:
                rel = pm.group(1)[3:]
                continue
            print("no previous link; stop at", rel)
            break
        rel = pm.group(1)
    with open(os.path.join(HERE, "daily_first_release.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(res[0].keys()))
        w.writeheader()
        w.writerows(res)
    print("rows", len(res))


if __name__ == "__main__":
    main()
