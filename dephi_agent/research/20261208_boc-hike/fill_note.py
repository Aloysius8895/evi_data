"""Fill script for the BoC 2026-12-09 market (0x61be752b...). Pre-registered rules are in notes.md.

Usage (from this folder):
  python -I fill_note.py gdp            # on/after 2026-11-30 13:30 UTC: Q3 GDP + October advance estimate
  python -I fill_note.py lfs            # on/after 2026-12-04 13:30 UTC: November Labour Force Survey
  python -I fill_note.py gdp --test     # dry run on the latest data available now (Q2 / October), no draft written

It fetches StatCan WDS and The Daily, saves raw responses into sources/ with a UTC timestamp,
prints the computation and the decision (SUBMIT_NO / HOLD / CONTRADICTS_NO), and on SUBMIT_NO
writes a draft to ../../submissions/20261127_boc-hike/note_<kind>.txt plus a CSV of inputs.
The draft still goes through evidence-reviewer (or the pre-reviewed checklist) before any submission.
"""
import csv, datetime as dt, html, json, re, sys, urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
SRC = HERE / "sources"
SUB = HERE.parent.parent / "submissions" / "20261127_boc-hike"
UA = {"User-Agent": "Mozilla/5.0 (research script; public statistics)"}
WDS = "https://www150.statcan.gc.ca/t1/wds/rest/"
NOW = dt.datetime.now(dt.timezone.utc)
STAMP = NOW.strftime("%Y%m%dT%H%MZ")

# ---- Bank of Canada October 2026 MPR, Table 3 (sources/boc_mpr-2026-10_projections_retrieved20261126.html)
MPR_Q3_ANN = 2.0   # 2026Q3 real GDP, q/q % at annual rates
MPR_Q4_ANN = 0.8   # 2026Q4
MPR_Q2_ANN = 3.3   # 2026Q2 as published at the time
MPR_URL = "https://www.bankofcanada.ca/publications/mpr/mpr-2026-10-28/projections/"

# ---- pre-registered thresholds (see notes.md, "Pre-registered rules")
GDP_SUBMIT_MAX = 1.5      # Q3 annualized <= 1.5 (>= 0.5 pp below MPR) -> SUBMIT_NO
GDP_CONTRA_MIN = 2.5      # Q3 annualized >= 2.5 -> CONTRADICTS_NO (do not submit)
LFS_UR_SUBMIT = 6.8       # unemployment rate >= 6.8 -> SUBMIT_NO
LFS_EMP_SUBMIT = -30.0    # or employment change <= -30k -> SUBMIT_NO
LFS_UR_CONTRA = 6.5       # UR <= 6.5 and employment >= +30k -> CONTRADICTS_NO
LFS_EMP_CONTRA = 30.0


def get(url, data=None):
    req = urllib.request.Request(url, data=data, headers={**UA, **({"Content-Type": "application/json"} if data else {})})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def save(name, raw):
    stem, ext = name.rsplit(".", 1)
    p = SRC / f"{stem}_retrieved{STAMP}.{ext}"
    p.write_bytes(raw)
    return p.name


def wds_vectors(vecs, n):
    body = json.dumps([{"vectorId": v, "latestN": n} for v in vecs]).encode()
    raw = get(WDS + "getDataFromVectorsAndLatestNPeriods", body)
    fname = save("wds_" + "_".join(f"v{v}" for v in vecs) + ".json", raw)
    out = {}
    for x in json.loads(raw):
        o = x["object"]
        out[o["vectorId"]] = [(p["refPer"][:7], p["value"], p["releaseTime"]) for p in o["vectorDataPoint"]]
    return out, fname


def text(raw):
    t = raw.decode("utf-8", "replace")
    t = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", t, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", html.unescape(t))


def find_daily(yymmdd, title_re):
    for s in "abcdefgh":
        url = f"https://www150.statcan.gc.ca/n1/daily-quotidien/{yymmdd}/dq{yymmdd}{s}-eng.htm"
        try:
            raw = get(url)
        except Exception:
            continue
        m = re.search(r"<title>(.*?)</title>", raw.decode("utf-8", "replace"), re.S)
        if m and re.search(title_re, html.unescape(m.group(1))):
            return url, raw
    return None, None


def ann(q):  # quarterly growth (fraction) -> annualized %
    return ((1 + q) ** 4 - 1) * 100


def gdp(test):
    vec, f_wds = wds_vectors([62305752, 65201210], 15)
    q = vec[62305752]   # real GDP expenditure-based, chained 2017, SAAR (table 36-10-0104-01)
    m = vec[65201210]   # real GDP by industry, all industries, monthly (table 36-10-0434-01)
    last_q = q[-1][0]
    target = "2026-04" if test else "2026-07"
    if last_q != target:
        print(f"WDS latest quarter is {last_q}, expected {target}. Release not in yet; rerun later.")
        return
    lv = {p: v for p, v, _ in q}
    keys = [p for p, _, _ in q]
    i = keys.index(target)
    q3 = lv[keys[i]] / lv[keys[i - 1]] - 1
    q2 = lv[keys[i - 1]] / lv[keys[i - 2]] - 1
    q3a, q2a = ann(q3), ann(q2)
    rel_time = q[-1][2]
    print(f"[WDS v62305752] {keys[i]} level {lv[keys[i]]:.0f}, q/q {q3*100:.2f}%, annualized {q3a:.2f}% (release {rel_time})")
    print(f"  previous quarter {keys[i-1]} annualized {q2a:.2f}% (MPR had {MPR_Q2_ANN})")

    # Daily headline + advance monthly estimate
    yymmdd = NOW.strftime("%y%m%d") if not test else "260828"
    url_e, raw_e = find_daily(yymmdd, r"Gross domestic product, income and expenditure")
    url_i, raw_i = find_daily(yymmdd, r"Gross domestic product by industry")
    head = adv = None
    if raw_e:
        save(f"statcan_daily_{yymmdd}_gdp_expenditure.html", raw_e)
        t = text(raw_e)
        mm = re.search(r"Real gross domestic product \(\s*GDP\s*\) .{0,80}? in the (?:first|second|third|fourth) quarter of 20\d\d", t)
        head = mm.group(0) if mm else None
        print(f"[Daily] {url_e}\n  headline: {head}")
    if raw_i:
        save(f"statcan_daily_{yymmdd}_gdp_by_industry.html", raw_i)
        t = text(raw_i)
        mm = re.search(r"Advance information indicates that real GDP ([^.]*?)(?:in|for) (\w+)\.", t)
        if mm:
            adv_txt = mm.group(1)
            num = re.search(r"(-?\d+\.\d)%", adv_txt)
            sign = -1 if re.search(r"decreas|declin|fell|contract|down", adv_txt) else 1
            adv = 0.0 if "unchanged" in adv_txt else (sign * float(num.group(1)) if num else None)
            print(f"[Daily] {url_i}\n  advance: '{mm.group(0)}' -> {adv}%")

    # Q4 carry-over: monthly by-industry index; next month = last official * (1+adv); flat after
    mv = [(p, v) for p, v, _ in m]
    q4a = None
    if adv is not None:
        last_p, last_v = mv[-1]
        months_q3 = [v for p, v in mv if p in (("2026-07", "2026-08", "2026-09") if not test else ("2026-04", "2026-05", "2026-06"))]
        if len(months_q3) == 3:
            nxt = last_v * (1 + adv / 100)
            q4a = ann(nxt / (sum(months_q3) / 3) - 1)
            print(f"  carry-over: last official month {last_p} {last_v:.0f}; next month {nxt:.0f}; flat for the quarter -> {q4a:.2f}% annualized (MPR Q4 {MPR_Q4_ANN})")

    surprise = q3a - MPR_Q3_ANN
    decision = "SUBMIT_NO" if q3a <= GDP_SUBMIT_MAX else ("CONTRADICTS_NO" if q3a >= GDP_CONTRA_MIN else "HOLD")
    print(f"\nQ3 annualized {q3a:.1f}% vs MPR {MPR_Q3_ANN}% -> surprise {surprise:+.1f} pp -> DECISION {decision}")
    if test or decision != "SUBMIT_NO":
        return
    SUB.mkdir(parents=True, exist_ok=True)
    rows = [["item", "period", "value", "unit", "source"]]
    rows += [["real GDP, expenditure-based, chained 2017 SAAR", p, v, "C$ millions", "StatCan table 36-10-0104-01, WDS vector v62305752"] for p, v, _ in q]
    rows += [["real GDP by industry, all industries, chained 2017", p, v, "C$ millions", "StatCan table 36-10-0434-01, WDS vector v65201210"] for p, v in mv]
    rows += [["BoC MPR Oct-2026 Table 3 real GDP q/q annualized", "2026Q3", MPR_Q3_ANN, "%", MPR_URL],
             ["BoC MPR Oct-2026 Table 3 real GDP q/q annualized", "2026Q4", MPR_Q4_ANN, "%", MPR_URL]]
    with open(SUB / "gdp_q3_vs_mpr.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)
    q4_line = (f"October advance estimate {adv:+.1f}% (same release); holding November and December at the October level gives "
               f"2026Q4 growth of {q4a:.1f}% annualized against the Bank's {MPR_Q4_ANN}%.") if q4a is not None else ""
    note = f"""Statistics Canada's GDP release for the third quarter of 2026 (The Daily, published 2026-11-30 08:30 ET, read {NOW:%Y-%m-%d %H:%M} UTC) gives real GDP growth of {q3*100:.1f}% quarter on quarter, {q3a:.1f}% at an annual rate. The Bank of Canada's October 2026 Monetary Policy Report (Table 3) projected 2.0% for 2026Q3. The outcome is {surprise:+.1f} percentage points versus the Bank's own projection.

Source: {url_e} ; table 36-10-0104-01 (WDS vector v62305752, release time {rel_time}). Bank projection: {MPR_URL} (Table 3, "Real GDP (quarter-over-quarter percentage change at annual rates)": 2026Q3 2.0, 2026Q4 0.8).

Relevance: the market resolves Yes only if the 2026-12-09 press release sets the overnight rate target above 2.50%. The 2026-10-28 press release and the Summary of Deliberations (2026-11-10) give "growth has picked up this year" and "the improved outlook for growth meant slack would be absorbed" as part of the case for the October increase. Third-quarter growth below the Bank's projection bears on that condition in the direction of No.

Working: Q3 level {lv[keys[i]]:.0f} / Q2 level {lv[keys[i-1]]:.0f} = {1+q3:.5f}; annualized (1+q)^4 - 1 = {q3a:.2f}%; minus 2.0 = {surprise:+.2f} pp. Previous quarter now {q2a:.1f}% annualized (MPR used {MPR_Q2_ANN}). {q4_line} Rows in the attached CSV.
"""
    (SUB / "note_gdp.txt").write_text(note, encoding="utf-8")
    print(f"wrote {SUB/'note_gdp.txt'} ({len(note)} chars) and gdp_q3_vs_mpr.csv")


def lfs(test):
    vec, f_wds = wds_vectors([2062815, 2062811, 2062810, 2062814], 6)
    ur, emp = vec[2062815], vec[2062811]
    target = "2026-10" if test else "2026-11"
    if ur[-1][0] != target:
        print(f"WDS latest month {ur[-1][0]}, expected {target}. Not released yet.")
        return
    u, u0 = ur[-1][1], ur[-2][1]
    e, e0 = emp[-1][1], emp[-2][1]
    de = e - e0
    rel_time = ur[-1][2]
    print(f"[WDS] {target}: unemployment rate {u}% (prev {u0}), employment {e:.1f}k (change {de:+.1f}k), release {rel_time}")
    if u >= LFS_UR_SUBMIT or de <= LFS_EMP_SUBMIT:
        decision = "SUBMIT_NO"
    elif u <= LFS_UR_CONTRA and de >= LFS_EMP_CONTRA:
        decision = "CONTRADICTS_NO"
    else:
        decision = "HOLD"
    print(f"DECISION {decision}")
    if test or decision != "SUBMIT_NO":
        return
    yymmdd = NOW.strftime("%y%m%d")
    url, raw = find_daily(yymmdd, r"Labour Force Survey")
    if raw:
        save(f"statcan_daily_{yymmdd}_lfs.html", raw)
    SUB.mkdir(parents=True, exist_ok=True)
    note = f"""Statistics Canada's Labour Force Survey for November 2026 (The Daily, published 2026-12-04 08:30 ET, read {NOW:%Y-%m-%d %H:%M} UTC) gives a seasonally adjusted unemployment rate of {u}% (October {u0}%) and employment of {e:,.1f} thousand, a change of {de:+.1f} thousand from October.

Source: {url} ; table 14-10-0287-01 (WDS vectors v2062815 unemployment rate, v2062811 employment; release time {rel_time}).

Relevance: the market resolves Yes only if the 2026-12-09 press release sets the overnight rate target above 2.50%. In the Summary of Deliberations for the October decision (published 2026-11-10), Governing Council described labour market conditions as "moving sideways" with the unemployment rate "around 6½%", and listed remaining economic slack among the arguments for holding the rate. A November reading of {u}% with employment {de:+.1f} thousand is the last labour market release before the decision and bears on that condition in the direction of No.

Working: unemployment rate change {u-u0:+.1f} pp; employment change {e:.1f} - {e0:.1f} = {de:+.1f} thousand.
"""
    (SUB / "note_lfs.txt").write_text(note, encoding="utf-8")
    print(f"wrote {SUB/'note_lfs.txt'} ({len(note)} chars)")


if __name__ == "__main__":
    kind = sys.argv[1] if len(sys.argv) > 1 else ""
    test = "--test" in sys.argv
    {"gdp": gdp, "lfs": lfs}.get(kind, lambda t: print(__doc__))(test)
