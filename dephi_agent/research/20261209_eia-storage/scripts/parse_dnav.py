"""Parse EIA dnav weekly Lower-48 working gas (NW2_EPG0_SWO_R48_BCF) HTML into CSV of week_ending, stocks, net_change."""
import re, sys, csv, html, datetime as dt
sys.stdout.reconfigure(encoding='utf-8')
src, out = sys.argv[1], sys.argv[2]
t = open(src, encoding='utf-8', errors='replace').read()
rows = []
# each row: <td class='B6'>&nbsp;&nbsp;2010-Jan 01 to Jan 29</td> then up to 5 date/value pairs
for tr in re.findall(r'<tr>(.*?)</tr>', t, flags=re.S):
    m = re.search(r"class='B6'>\s*(?:&nbsp;)*\s*(\d{4})-(\w{3})", tr)
    if not m: continue
    year = int(m.group(1))
    cells = re.findall(r"<td class='B5'>(.*?)</td>\s*<td class='B3'>(.*?)</td>", tr, flags=re.S)
    startmon = m.group(2)
    for d, v in cells:
        d = html.unescape(re.sub('<[^>]+>', '', d)).strip()
        v = html.unescape(re.sub('<[^>]+>', '', v)).strip().replace(',', '')
        if not d or not v: continue
        mm, dd = d.split('/')
        y = year
        if startmon == 'Dec' and mm == '01': y = year + 1
        rows.append((dt.date(y, int(mm), int(dd)), int(v)))
rows.sort()
with open(out, 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['week_ending', 'stocks_bcf', 'net_change_bcf'])
    prev = None
    for d, v in rows:
        w.writerow([d.isoformat(), v, '' if prev is None else v - prev]); prev = v
print(len(rows), rows[0], rows[-1])
