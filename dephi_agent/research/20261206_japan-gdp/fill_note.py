"""Japan GDP market: turn MOF's Jul-Sep 2026 Financial Statements Statistics release into a note, apply
the send rule and the freshness gate, and write note_final.txt + a readable text copy of the MOF pages
ONLY when everything passes. Otherwise print DO NOT SEND and every reason. No branch asks the user.

Real run (python -I; quote paths with spaces):
  python -I fill_note.py --mof-pdf <pdf> --level <N> --read-utc "2026-12-01 HH:MM"
                         --pot-baseline <X> --pot-now <Y> --thinktank none [--out <dir>] [--overwrite]
    <pdf>     https://www.mof.go.jp/pri/reference/ssc/results/r8.7-9.pdf saved in its own empty folder
    --level   the Jul-Sep 2026 figure in parentheses in Table 5, row 全産業, column 7～9, typed by hand
              after looking at the page (100 million yen, e.g. 121,500). Must equal the parsed value.
    --read-utc     when the PDF was downloaded (UTC). Must be in [2026-11-30 23:50, 2026-12-01 03:00).
    --pot-baseline judgment pot from entry-state at about 23:45 UTC; --pot-now from entry-state just
                   before sending. A fall of 1.0 or more stops the note.
    --thinktank    must be the word none: a search for "法人企業統計 2次QE予測 2026年7-9月期" (Daiwa,
                   NLI, Dai-ichi Life, MRI, MUFG) and wire headlines found no second-preliminary forecast.
    --out     default dephi_agent/submissions/20261201_japan-gdp; refuses to overwrite earlier output
              unless --overwrite.
Tests:
  python -I fill_note.py --parse-only <pdf> --out <scratch dir>    parse + write the text copy, no rule
  python -I fill_note.py --simulate-q3 <N> [--simulate-sa X] [--simulate-yoy Y] --level <N>
                         --read-utc ... --pot-baseline ... --pot-now ... --thinktank none --out <scratch>
    no PDF; Apr-Jun 115,141 and Jul-Sep 2025 122,225 as printed in the Apr-Jun 2026 release;
    --simulate-sa defaults to nan (the output check must then refuse). Never writes under submissions/.

Send rule (models from ip_model.py), reviewer PASS zones only:
  SEND No  : M1, M1b, M1c, M2 all have P(unrounded SAAR >= -0.05) <= 0.35   (about <= 123,500)
  SEND Yes : M1, M1b, M1c, M2 all have P(unrounded SAAR >= 0.00) >= 0.75    (about >= 137,200)
  anything else: DO NOT SEND.
Checks (any failure = DO NOT SEND): page-1 date 2026-12-01; title 令和8年7-9月期; Apr-Jun level in
Table 5 within 0.5% of 115,141; --level equals parsed Jul-Sep level; y/y from levels equals the y/y
printed in the 7～9 column within 0.05 pp; Jul-Sep/Apr-Jun growth in [0%, 25%]; read time window;
pot fall < 1.0; --thinktank none; note and copy contain no "nan", "{", "}" or "TEMPLATE"; note <= 8,000
characters; pdftotext copy non-empty.
"""
import datetime as dt
import hashlib
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mof_parse as mp  # noqa: E402
import ip_model as im  # noqa: E402

WIN_START = dt.datetime(2026, 11, 30, 23, 50)
WIN_END = dt.datetime(2026, 12, 1, 3, 0)
SUBMISSIONS = os.path.normpath(os.path.join(HERE, "..", "..", "submissions"))
DEFAULT_OUT = os.path.join(SUBMISSIONS, "20261201_japan-gdp")
MOF_URL = "https://www.mof.go.jp/pri/reference/ssc/results/r8.7-9.pdf"
JKK_URL = "https://www.esri.cao.go.jp/jp/sna/data/data_list/sokuhou/files/2026/qe263/tables/jkksuikei.csv"
GUIDE_URL = "https://www.esri.cao.go.jp/jp/sna/data/reference1/pdf/kaisetsu_q_20261126.pdf"
NOTICE_URL = "https://www.esri.cao.go.jp/jp/sna/data/reference1/siryou/2026/pdf/announce_20261126.pdf"
JKK_FILE = os.path.join(HERE, "sources", "jkk", "jkksuikei_2026_qe263_retrieved20261126.csv")
MODELS = ("M1", "M1b", "M1c", "M2")
TITLE_RE = r"令和\s*8\s*年\s*[7７]\s*[-－ー～〜~–‐]\s*[9９]\s*月期"
FORBIDDEN = [(r"(?i)\bnan\b", "nan"), (r"[{}]", "brace"), (r"TEMPLATE", "TEMPLATE")]


def decide(res):
    if all(res[k]["p_m005"] <= 0.35 for k in MODELS):
        return "SEND", "No"
    if all(res[k]["p_0"] >= 0.75 for k in MODELS):
        return "SEND", "Yes"
    return "NONE", None


def jkk_lines():
    t = open(JKK_FILE, "rb").read().decode("cp932").splitlines()
    i = next(n for n, l in enumerate(t) if l.startswith("2026/ 1- 3."))
    q2 = next(l for l in t[i + 1:] if l.startswith("4- 6."))
    q3 = next(l for l in t[i + 1:] if l.startswith("7- 9."))
    return q2, q3


def page_txt(pdf, p):
    r = subprocess.run([mp.PDFTOTEXT, "-table", "-enc", "UTF-8", "-f", str(p), "-l", str(p), pdf, "-"],
                       capture_output=True)
    return r.returncode, r.stdout.decode("utf-8", errors="replace")


def make_copy(pdf, page, read, out_path):
    sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
    parts = []
    for p in (1, page):
        rc, txt = page_txt(pdf, p)
        if rc != 0 or len(txt.strip()) < 200:
            raise ValueError(f"pdftotext gave no usable text for page {p} (rc {rc})")
        parts.append(f"===== page {p} =====\n{txt.rstrip()}\n")
    head = (f"出典：財務省「四半期別法人企業統計調査（令和8年7-9月期）」1・{page}頁のテキストを抽出\n"
            f"Source: Ministry of Finance Japan, Financial Statements Statistics of Corporations by Industry, "
            f"Quarterly (Jul.-Sep. 2026), pages 1 and {page}; text extracted with pdftotext (xpdf 4.00, -table). "
            f"Licence: 公共データ利用規約（第1.0版） (PDL1.0).\n"
            f"URL: {MOF_URL}\nRead (UTC): {read}\nSHA-256 of the PDF: {sha}\nPages: 1, {page}\n\n")
    body = head + "\n".join(parts)
    return body, sha


def robust_line(rows):
    big = [r for r in rows if abs(r["mech_gdp_rev"]) >= 0.7]
    same = sum(1 for r in big if (r["mech_gdp_rev"] > 0) == (r["actual_gdp_rev"] > 0))
    neg = [r for r in big if r["mech_gdp_rev"] < 0]
    neg_same = sum(1 for r in neg if r["actual_gdp_rev"] < 0)
    ratios = sorted(r["actual_gdp_rev"] / r["mech_gdp_rev"] for r in big)
    n = len(ratios)
    med = (ratios[n // 2] if n % 2 else (ratios[n // 2 - 1] + ratios[n // 2]) / 2)
    tab = "; ".join(f"{r['year']}Q{r['q']} {r['mech_gdp_rev']:+.2f}/{r['actual_gdp_rev']:+.2f}" for r in big)
    return (f"Of the {n} quarters since 2019Q2 with a mechanical effect of 0.7 pp or more, the actual GDP revision "
            f"had the same sign in {same} ({neg_same} of {len(neg)} negative); median size {med:.2f} of the mechanical "
            f"effect. Mechanical/actual, pp SAAR: {tab}.")


def note_text(v):
    lower = v["g"] < v["g1"]
    m = v["models"]
    return f"""1) Fact
MOF capex excluding software (all industries excluding finance and insurance, original series) rose {v['g'] * 100:.2f}% from Apr-Jun to Jul-Sep 2026; ESRI's first preliminary GDP estimate had assumed {v['g1'] * 100:.2f}% for this step in its demand-side capex value. MOF release of {v['mof_date']}, Table 5 (page {v['page']}), row 全産業, figures in parentheses: 4～6 "({v['q2_tok']}) ({v['yoy2_tok']})", 7～9 "({v['q3_tok']}) ({v['yoy3_tok']})" (100 million yen, y/y %); Jul-Sep 2025 in the same row "({v['q3_25_tok']})". Note 3 of the table: "３．（　　）書きは、ソフトウェア投資額を除いたものである。" (figures in parentheses exclude software investment). (The page-1 seasonally adjusted q/q change, {v['sa']:+.1f}%, includes software and is not an ESRI input.)
ESRI first preliminary (16 November 2026), jkksuikei.csv, columns 6-8 = 民間企業設備（名目原系列） 並行推計項目 需要側推計値 / 供給側推計値, 共通推計項目 (単位:10億円), rows verbatim:
{v['jkk_q2']}
{v['jkk_q3']}
CSV footnote: "いずれも、民間企業設備の推計過程において用いている控除可能な消費税額を差し引く前のグロス値である。" (gross of deductible consumption tax). Demand side 18,478.2 to 20,902.7 = +{v['g1'] * 100:.2f}%.

2) Source
- MOF release PDF (link): {MOF_URL}, published {v['mof_date']} 08:50 JST, read {v['read']} UTC. The attached TXT is a pdftotext extract of pages 1 and {v['page']} of that PDF; URL, read time and SHA-256 are in its header.
- ESRI jkksuikei.csv: {JKK_URL} (released 2026-11-16, read 2026-11-26).
- ESRI QE methods guide, 2020 base, revised 2026-11-26, section 3 民間企業設備: {GUIDE_URL}. First preliminary: "１次QEでは、需要側推計値は作成できないが、その季節調整済前期比（Ｔ×Ｃ×Ｉ）増減率が供給側推計値のトレンドサイクル成分（Ｔ×Ｃ）増減率と同じであると仮定して需要側推計値を作り" (the demand-side value cannot be compiled; it is set by assuming its seasonally adjusted growth equals the trend-cycle growth of the supply-side estimate). Second preliminary: "需要側推計値は、２次QE以降で作成する" and "速報の延長推計は補助系列の前期比を用いる" (from the second preliminary the demand-side value is built from the MOF quarterly survey and extended with the q/q change of that auxiliary series). Integration: 民間企業設備統合値 = k*Ip + (1-k)*(It-Ig), "ウェイト k ＝0.4901"; R&D and software are separate common items.
- ESRI notice of 2026-11-26 ({NOTICE_URL}): the 8 December 2026 release is the second preliminary estimate and also reflects the FY2025 annual estimates.

3) Relevance and direction
The market resolves Yes if ESRI's second preliminary Jul-Sep 2026 real GDP growth (seasonally adjusted, q/q annualized, 8 December 2026) is 0.0% or above. The first preliminary was -0.1% (unrounded -0.095%: 599,598.8 to 599,455.9 billion chained 2020 yen, gaku-jk2631.csv). The first preliminary demand-side value is a placeholder derived from the supply-side trend; the second preliminary rebuilds it from the MOF quarterly survey. MOF growth of {v['g'] * 100:.2f}% is {abs(v['g'] - v['g1']) * 100:.2f} pp {'below' if lower else 'above'} the {v['g1'] * 100:.2f}% placeholder, which, under ESRI's documented method, {'lowers' if lower else 'raises'} Jul-Sep capex in the second preliminary. Direction: {v['direction']}. ESRI prints one decimal: -0.05 is the lowest unrounded value that prints as -0.0 and 0.00 the lowest that prints as 0.0, so both probabilities are given below.

4) Working
Demand-side change: 18,478.2 x ({v['g']:.4f} - {v['g1']:.4f}) = {v['dip']:+,.1f} billion yen. Capex change: 0.4901 x {v['dip']:+,.1f} = {v['dcap']:+,.1f} billion yen = {v['capr']:+.2f}% of Jul-Sep gross capex (0.4901 x 20,902.7 + 0.5099 x 23,668.3 + 13,182.4 = 35,495.3 billion yen). GDP effect: {v['capr']:+.2f}% x capex share of real GDP 0.1835 x 4 = {v['mech']:+.2f} pp annualized (mechanical).
Backtest over 29 quarters, 2019Q2-2026Q2 (ESRI first and second preliminary jkksuikei.csv and gaku-jk files, MOF release PDFs): ESRI's second-preliminary demand-side growth minus MOF raw growth has median {v['gap_med']:+.2f} pp (within 1 pp in {v['gap_n1']} of 29). The mechanical capex revision has the same sign as the actual capex revision in {v['sign_cap']} of 29 quarters (actual = {v['cap_a']:+.2f} + {v['cap_b']:.2f} x mechanical, R2 {v['cap_r2']:.2f}). For GDP the fit is weaker because inventories and other items are also revised: actual = a + b x mechanical with b = {m['M1']['b']:.2f} (all 29), {m['M1b']['b']:.2f} (excluding 2020), {m['M1c']['b']:.2f} (quarters with mechanical effect within 1.2 pp); same sign in {v['sign_gdp']} of 29.
{v['robust']}
Estimated second-preliminary SAAR, then P(unrounded >= -0.05) / P(unrounded >= 0.00) under a normal error with SD 0.77-0.97 pp: all-29 fit {m['M1']['pred']:+.2f}%, {m['M1']['p_m005']:.2f}/{m['M1']['p_0']:.2f}; excluding 2020 {m['M1b']['pred']:+.2f}%, {m['M1b']['p_m005']:.2f}/{m['M1b']['p_0']:.2f}; moderate-size quarters {m['M1c']['pred']:+.2f}%, {m['M1c']['p_m005']:.2f}/{m['M1c']['p_0']:.2f}; mechanical only {m['M2']['pred']:+.2f}%, {m['M2']['p_m005']:.2f}/{m['M2']['p_0']:.2f}. Break-even MOF growth across the four: {v['be_lo'] * 100:.2f}% to {v['be_hi'] * 100:.2f}% (Jul-Sep level {v['be_lo_lvl']:,.0f} to {v['be_hi_lvl']:,.0f} hundred million yen).
Not modelled: the FY2025 annual revision, seasonal re-estimation, inventories (MOF work-in-process and raw materials replace an ARIMA value in the first preliminary) and public investment (September construction statistics).
"""


def opts(argv):
    flags = {"overwrite"}
    opt, i = {}, 0
    while i < len(argv):
        k = argv[i].lstrip("-")
        if k in flags:
            opt[k] = True; i += 1
        else:
            opt[k] = argv[i + 1]; i += 2
    return opt


def num(s):
    return float(str(s).replace(",", ""))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    opt = opts(sys.argv[1:])
    if "parse-only" in opt:
        pdf = opt["parse-only"]
        head, lv = mp.parse(pdf), mp.capex_levels(pdf)
        print(head); print({k: lv[k] for k in ("table5_page", "exsw_level_tokens", "exsw_yoy_tokens", "exsw_line")})
        calc = (lv["capex_exsw_level_latest"] / lv["exsw_level_year_ago"] - 1) * 100
        print(f"y/y from levels {calc:.3f} vs printed {lv['exsw_yoy_tokens'][4]}")
        if "out" in opt:
            body, sha = make_copy(pdf, lv["table5_page"], "PARSE TEST", None)
            os.makedirs(opt["out"], exist_ok=True)
            path = os.path.join(opt["out"], "mof_extract_test.txt")
            open(path, "w", encoding="utf-8").write(body)
            print(f"wrote {path} ({len(body)} characters), sha256 {sha[:16]}...")
        return 0

    stop = []
    sim = "simulate-q3" in opt
    out = os.path.normpath(opt.get("out", DEFAULT_OUT))
    if sim:
        nc = lambda p: os.path.normcase(os.path.abspath(p))
        if "out" not in opt or nc(out).startswith(nc(SUBMISSIONS)) or "submissions" in nc(out):
            print("DO NOT SEND: simulation needs --out outside dephi_agent/submissions"); return 2
        q3 = num(opt["simulate-q3"])
        q2, q3_25 = 115141.0, 122225.0
        yoy_calc = (q3 / q3_25 - 1) * 100
        lv = {"capex_exsw_level_prev": q2, "capex_exsw_level_latest": q3, "exsw_level_year_ago": q3_25,
              "table5_page": 7, "exsw_level_tokens": ["122,225", "", "", "115,141", f"{q3:,.0f}"],
              "exsw_yoy_tokens": ["", "", "", "3.6", opt.get("simulate-yoy", f"{yoy_calc:.1f}")]}
        head = {"release_date": "2026-12-01", "title": "令和8年7-9月期",
                "capex_sa_qoq_latest": float(opt.get("simulate-sa", "nan"))}
        pdf = None
    else:
        if "mof-pdf" not in opt:
            print("DO NOT SEND: --mof-pdf missing"); return 2
        pdf = opt["mof-pdf"]
        head, lv = mp.parse(pdf), mp.capex_levels(pdf)
        if head["release_date"] != "2026-12-01":
            stop.append(f"page-1 date {head['release_date']!r} is not 2026-12-01")
        if not re.search(TITLE_RE, head["title"]):
            stop.append(f"title {head['title']!r} is not 令和8年7-9月期")
    print(f"Table 5 found on page {lv['table5_page']}; parentheses tokens {lv['exsw_level_tokens']} {lv['exsw_yoy_tokens']}")

    rows, variants, c, other = im.build(HERE)
    q2, q3, q3_25 = lv["capex_exsw_level_prev"], lv["capex_exsw_level_latest"], lv["exsw_level_year_ago"]
    if abs(q2 / c["mof_q2"] - 1) > 0.005:
        stop.append(f"Apr-Jun level {q2:,.0f} differs from {c['mof_q2']:,.0f} by more than 0.5%")
    elif q2 != c["mof_q2"]:
        print(f"WARNING: Apr-Jun level printed {q2:,.0f} vs {c['mof_q2']:,.0f}; using printed (state it in the note)")
    if "level" not in opt:
        stop.append("--level (hand-read Table 5 7～9 figure) missing")
    elif num(opt["level"]) != q3:
        stop.append(f"--level {num(opt['level']):,.0f} does not equal parsed Jul-Sep level {q3:,.0f}")
    yoy_calc = (q3 / q3_25 - 1) * 100
    yoy_print = float(lv["exsw_yoy_tokens"][4])
    if abs(yoy_calc - yoy_print) > 0.05:
        stop.append(f"y/y from levels {yoy_calc:.3f} differs from printed {yoy_print} by more than 0.05 pp")
    g = q3 / q2 - 1
    if not 0.0 <= g <= 0.25:
        stop.append(f"Jul-Sep/Apr-Jun growth {g * 100:.2f}% outside 0-25%")
    try:
        rd = dt.datetime.strptime(opt.get("read-utc", "").replace("T", " ").rstrip("Z"), "%Y-%m-%d %H:%M")
        if not WIN_START <= rd < WIN_END:
            stop.append(f"read time {rd} not in [2026-11-30 23:50, 2026-12-01 03:00) UTC")
    except ValueError:
        stop.append("--read-utc missing or not 'YYYY-MM-DD HH:MM'")
    try:
        drop = num(opt["pot-baseline"]) - num(opt["pot-now"])
        if drop >= 1.0:
            stop.append(f"judgment pot fell by {drop:.2f} since the baseline (>= 1.0)")
    except (KeyError, ValueError):
        stop.append("--pot-baseline / --pot-now missing")
    if opt.get("thinktank") != "none":
        stop.append("--thinktank none not given (a second-preliminary forecast may be public)")

    mech, res = im.score(variants, c, g)
    status, direction = decide(res)
    be = im.break_even(variants, c)
    print(f"MOF Jul-Sep 2026 capex excl. software {q3:,.0f} vs Apr-Jun {q2:,.0f}: {g * 100:+.2f}% "
          f"(placeholder {c['g1'] * 100:.2f}%); y/y {yoy_calc:+.2f}% (printed {yoy_print}); "
          f"page-1 s.a. incl. software {head['capex_sa_qoq_latest']:+.1f}%")
    for k in MODELS:
        r = res[k]
        print(f"  {k:4s} pred SAAR {r['pred']:+.2f}  P(>=-0.05) {r['p_m005']:.3f}  P(>=0) {r['p_0']:.3f}")
    print(f"Rule: {status} {direction or ''}")
    if status != "SEND":
        stop.append("reading outside the PASS zones (No: all four P(>=-0.05) <= 0.35; Yes: all four P(>=0) >= 0.75)")

    dif = [r["ip2_minus_mof"] for r in rows]
    a_, b_, s_, se_, r2_, _ = im.ols([r["mech_capex_rev"] for r in rows], [r["actual_capex_rev"] for r in rows])
    jq2, jq3 = jkk_lines()
    dip = c["ip_q2"] * (g - c["g1"])
    v = {"mof_date": head["release_date"], "read": opt.get("read-utc", ""), "page": lv["table5_page"],
         "q2_tok": lv["exsw_level_tokens"][3], "q3_tok": lv["exsw_level_tokens"][4], "q3_25_tok": lv["exsw_level_tokens"][0],
         "yoy2_tok": lv["exsw_yoy_tokens"][3], "yoy3_tok": lv["exsw_yoy_tokens"][4], "sa": head["capex_sa_qoq_latest"],
         "g": g, "g1": c["g1"], "direction": direction or ("No" if g < c["g1"] else "Yes"),
         "jkk_q2": jq2, "jkk_q3": jq3, "dip": dip, "dcap": im.K * dip, "capr": im.K * dip / c["total_q3"] * 100,
         "mech": mech, "gap_med": sorted(dif)[len(dif) // 2], "gap_n1": sum(1 for x in dif if abs(x) <= 1),
         "sign_cap": sum(1 for r in rows if (r["mech_capex_rev"] > 0) == (r["actual_capex_rev"] > 0)),
         "sign_gdp": sum(1 for r in rows if (r["mech_gdp_rev"] > 0) == (r["actual_gdp_rev"] > 0)),
         "cap_a": a_, "cap_b": b_, "cap_r2": r2_, "robust": robust_line(rows),
         "be_lo": min(be.values()), "be_hi": max(be.values()),
         "be_lo_lvl": q2 * (1 + min(be.values())), "be_hi_lvl": q2 * (1 + max(be.values())),
         "models": {k: {"b": variants[k]["b"], **res[k]} for k in MODELS}}
    text = note_text(v)
    copy_body = None
    if pdf is not None:
        try:
            copy_body, sha = make_copy(pdf, lv["table5_page"], opt.get("read-utc", ""), None)
            print(f"PDF sha256 {sha}")
        except ValueError as e:
            stop.append(f"text copy failed: {e} (use the PNG fallback in notes.md)")
    for label, body in (("note", text), ("copy", copy_body)):
        if body is None:
            continue
        for pat, name in FORBIDDEN:
            if re.search(pat, body):
                stop.append(f"{label} contains forbidden text: {name}")
    if len(text) > 8000:
        stop.append(f"note has {len(text)} characters (> 8,000)")
    note_path = os.path.join(out, "note_final.txt")
    copy_path = os.path.join(out, "mof_r8_7-9_extract_p1_p{}.txt".format(lv["table5_page"]))
    if not sim and not opt.get("overwrite") and (os.path.exists(note_path) or os.path.exists(copy_path)):
        stop.append(f"{out} already holds note_final.txt or the copy (use --overwrite after checking)")
    if stop:
        print("DO NOT SEND:\n  - " + "\n  - ".join(stop))
        return 1
    os.makedirs(out, exist_ok=True)
    open(note_path, "w", encoding="utf-8").write(text)
    if copy_body is not None:
        open(copy_path, "w", encoding="utf-8").write(copy_body)
    print(f"SEND {direction.upper()}: wrote {note_path} ({len(text)} characters)"
          + (f" and {copy_path}" if copy_body is not None else " (simulation: no MOF copy)"))
    print(f"Submit exactly 3 items: note text, links[] = {MOF_URL}, file = {os.path.basename(copy_path)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
