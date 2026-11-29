"""Fill the Turkey-CPI note from ITO's November 2026 bulletin, apply the decision rule, and write
note_final.txt + the reordered CSV ONLY when the rule says SEND. Otherwise print DO NOT SEND and why.

Usage (run with python -I; paths may contain spaces, quote them):
  python -I fill_note.py --ito2023 <m/m> --ito2023-yoy <y/y> --bulletin <bulten.pdf|.txt> --read-utc "2026-12-01 10:30"
         [--ito1995 <m/m>]                 console context only, never written into the note
         [--tcmb-fresh <html>]             fresh copy of the CBRT Consumer Prices page: inputs must be unchanged
         [--ito-table-fresh <html>]        fresh POST result of view/rapor03/index.php IndeksId=1&Yil=2016
         [--out <dir>]                     default: dephi_agent/submissions/20261126_turkey-cpi
         [--expect-date 01.12.2026] [--expect-month Kasım]
         [--parse-only]                    only extract and print the bulletin quotes (format test)

The ITO figures must be typed exactly as the bulletin prints them (e.g. 1,23 or 1.23). The script checks
them against the sentences it extracts from the bulletin and refuses on any mismatch.
"""
import csv
import datetime as dt
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)  # our own code directory, needed because python -I drops it
import cpi_model as cm  # noqa: E402

SOURCES = os.path.join(HERE, "sources")
DEFAULT_OUT = os.path.normpath(os.path.join(HERE, "..", "..", "submissions", "20261126_turkey-cpi"))
CUTOFF = dt.datetime(2026, 12, 2, 5, 0)
BULLETIN_URL = "https://ististatistik.ito.org.tr/public/files/bulten.pdf"
PORTAL_URL = "https://ististatistik.ito.org.tr/index.php"
TCMB_URL = "https://www.tcmb.gov.tr/wps/wcm/connect/EN/TCMB+EN/Main+Menu/Statistics/Inflation+Data/Consumer+Prices"
MONTHS_EN = {"Ocak": "January", "Şubat": "February", "Mart": "March", "Nisan": "April", "Mayıs": "May",
             "Haziran": "June", "Temmuz": "July", "Ağustos": "August", "Eylül": "September", "Ekim": "October",
             "Kasım": "November", "Aralık": "December"}
VERB_EN = {"artışı": "increase", "değişimi": "change", "düşüşü": "decrease", "azalışı": "decrease",
           "değişim oranı": "rate of change"}


def num(s):
    return float(s.replace(" ", "").replace(",", "."))


def tr_num(v):
    return f"{v:.2f}".replace(".", ",")


def bulletin_text(path):
    if path.lower().endswith(".txt"):
        return open(path, encoding="utf-8").read()
    exe = shutil.which("pdftotext")
    for cand in (r"C:\Program Files\Git\mingw64\bin\pdftotext.exe", "/mingw64/bin/pdftotext"):
        if not exe and os.path.exists(cand):
            exe = cand
    if exe:
        r = subprocess.run([exe, "-enc", "UTF-8", path, "-"], capture_output=True)
        if r.returncode == 0:
            return r.stdout.decode("utf-8", errors="replace")
    from pypdf import PdfReader  # fallback
    return "\n".join(p.extract_text() or "" for p in PdfReader(path).pages)


def extract_quotes(text, month_tr):
    """Return (monthly_sentence, verb, mom, annual_sentence, yoy) or raise ValueError."""
    t = re.sub(r"\s+", " ", text)
    m1 = re.search(r"(2026 " + month_tr + r" ayında İstanbul.{1,4}da perakende fiyat hareketlerinin göstergesi olan "
                   r"İTO İstanbul Tüketici Fiyat İndeksi aylık (artışı|değişimi|düşüşü|azalışı|değişim oranı) "
                   r"% ?(-?\d+ ?, ?\d+) olarak gerçekleşmiştir\.)", t)
    m2 = re.search(r"(2025 " + month_tr + r" ayına göre 2026 " + month_tr + r" ayında İstanbul.{1,4}da yaşanan fiyat "
                   r"değişimlerini gösteren bir önceki yılın aynı ayına göre değişim oranı İTO 2023=100 bazlı İTO "
                   r"İstanbul Tüketici Fiyat İndeksinde % ?(-?\d+ ?, ?\d+) olarak gerçekleşmiştir\.)", t)
    if not m1 or not m2:
        raise ValueError("bulletin sentences not found in the expected wording "
                         f"(monthly found: {bool(m1)}, annual found: {bool(m2)}); quote by hand")
    return m1.group(1), m1.group(2), num(m1.group(3)), m2.group(1), num(m2.group(2))


def build_csv(path, tuik, ito95, ito23, x):
    h_tk_m = "turkstat_cpi_mom_pct (TCMB Consumer Prices page, 'CPI (Month to Month % Changes)')"
    h_tk_y = "turkstat_cpi_yoy_pct (same page, 'CPI (Year to Year % Changes)')"
    h_i23 = ("ito_2023_mom_pct (ististatistik.ito.org.tr, menu '2023=100 İstanbul Tüketici Fiyat indeksi' > "
             "'Aylık Değişim Oranları', table 'İstanbul Tüketici Fiyat İndeksi 2023=100 / Aylık Değişim Oranları'; "
             "2026-11 from BASIN BÜLTENİ 01.12.2026)")
    h_i95 = ("ito_1995_mom_pct (ististatistik.ito.org.tr/index4.php, menu 'İstanbul Ücretliler Geçinme 1995=100' > "
             "'Aylık Değişim Oranları'; context only, not in the models)")
    rows = [["2026-11 ITO reading", 2026, 11, "", "", f"{x:.2f}", "", "input (TurkStat not yet published)"]]
    model = [k for k in sorted(tuik) if (2024, 1) <= k <= (2026, 10)]
    for k in model:
        rows.append(["model sample", k[0], k[1], f"{tuik[k][1]:.2f}", f"{tuik[k][0]:.2f}", f"{ito23[k]:.2f}",
                     "" if k not in ito95 else f"{ito95[k]:.2f}", "2a, 2026" if k[0] == 2026 else "2a"])
    novs = [k for k in sorted(tuik) if k[1] == 11 and k < (2024, 1)]
    for k in novs:
        rows.append(["November 2005-2023 (context)", k[0], k[1], f"{tuik[k][1]:.2f}", f"{tuik[k][0]:.2f}", "",
                     "" if k not in ito95 else f"{ito95[k]:.2f}", "none"])
    rest = [k for k in sorted(tuik) if k < (2024, 1) and k[1] != 11]
    for k in rest:
        rows.append(["other months (context)", k[0], k[1], f"{tuik[k][1]:.2f}", f"{tuik[k][0]:.2f}", "",
                     "" if k not in ito95 else f"{ito95[k]:.2f}", "none"])
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["row_group", "year", "month", h_tk_m, h_tk_y, h_i23, h_i95, "used_in_model"])
        w.writerows(rows)
    return len(rows)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    opt = {}
    i = 0
    while i < len(a):
        k = a[i].lstrip("-")
        if k == "parse-only":
            opt[k] = True; i += 1
        else:
            opt[k] = a[i + 1]; i += 2
    month_tr = opt.get("expect-month", "Kasım")
    exp_date = opt.get("expect-date", "01.12.2026")
    stop = []

    # ---- bulletin
    if "bulletin" not in opt:
        print("DO NOT SEND: no --bulletin given; the note must quote the bulletin text."); return 2
    text = bulletin_text(opt["bulletin"])
    flat = re.sub(r"\s+", " ", text)
    try:
        s1, verb, mom_b, s2, yoy_b = extract_quotes(text, month_tr)
    except ValueError as e:
        print(f"DO NOT SEND: {e}"); return 2
    if exp_date not in flat:
        stop.append(f"bulletin does not carry the date {exp_date}")
    if f"2026 {month_tr.upper()}" not in flat and f"2026 {month_tr}" not in flat:
        stop.append(f"bulletin does not say 2026 {month_tr}")
    print("Bulletin monthly sentence:", s1)
    print("Bulletin annual sentence: ", s2)
    if opt.get("parse-only"):
        print(f"parsed: verb={verb} mom={mom_b} yoy={yoy_b}; date ok={exp_date in flat}")
        return 0

    for need in ("ito2023", "ito2023-yoy", "read-utc"):
        if need not in opt:
            print(f"DO NOT SEND: --{need} missing"); return 2
    x, y = num(opt["ito2023"]), num(opt["ito2023-yoy"])
    if abs(x - mom_b) > 1e-9:
        stop.append(f"--ito2023 {x} differs from the bulletin's {mom_b}")
    if abs(y - yoy_b) > 1e-9:
        stop.append(f"--ito2023-yoy {y} differs from the bulletin's {yoy_b}")
    read = dt.datetime.strptime(opt["read-utc"].replace("T", " ").rstrip("Z"), "%Y-%m-%d %H:%M")
    if read >= CUTOFF:
        stop.append(f"read time {read} UTC is not before the evidence cutoff {CUTOFF} UTC")

    # ---- data and optional freshness checks
    tuik, ito95, ito23 = cm.load_all(SOURCES)
    if "tcmb-fresh" in opt:
        fresh = cm.load_tuik(opt["tcmb-fresh"])
        diff = [k for k in tuik if fresh.get(k) != tuik[k]]
        if diff:
            stop.append(f"CBRT table changed since 2026-11-26 for {diff[:5]}")
    if "ito-table-fresh" in opt:
        fresh = cm.load_ito(opt["ito-table-fresh"])
        diff = [k for k in ito23 if fresh.get(k) != ito23[k]]
        if diff:
            stop.append(f"ITO 2023=100 history revised for {diff[:5]}")
        if (2026, 11) in fresh and abs(fresh[(2026, 11)] - x) > 1e-9:
            stop.append(f"ITO portal table shows 2026-11 = {fresh[(2026, 11)]}, not {x}")

    be = cm.breakeven(tuik)[0]
    models = cm.build_models(tuik, ito95, ito23)
    dec, why, res = cm.decide(models, x, be)
    print(f"\nITO2023 Nov-2026 m/m {x:.2f}% (y/y {y:.2f}%); break-even TurkStat m/m {be:.3f}%")
    for k in cm.RULE_KEYS:
        r = res[k]
        print(f"   {k:9s} pred {r['pred']:.2f}% -> annual {cm.annual_from_mom(tuik, r['pred']):.2f}% | "
              f"P(yes) empirical {r['p_emp']:.2f} normal {r['p_norm']:.2f} | ITO break-even {r['be_ito']:.2f}%")
    if "ito1995" in opt:
        v95 = num(opt["ito1995"])
        print(f"   context, ITO1995 {v95:.2f}%: " + "; ".join(
            f"{m['name'][:40]} P(yes) emp {cm.p_yes(m, v95, be)[2]:.2f}" for m in models
            if m["idx"] == "ito1995" and m["res"]))
    for w in why:
        print("   rule: " + w)
    if dec == "DO NOT SEND" or stop:
        print("\nDO NOT SEND")
        for s in ([] if dec != "DO NOT SEND" else why) + stop:
            print("   - " + s)
        return 1

    # ---- compose
    yes = dec == "YES"
    preds = {k: res[k]["pred"] for k in cm.RULE_KEYS}
    anns = {k: cm.annual_from_mom(tuik, preds[k]) for k in cm.RULE_KEYS}
    lo, hi = min(preds.values()), max(preds.values())
    alo, ahi = min(anns.values()), max(anns.values())
    flip = {k: (1 - res[k]["p_emp"]) if yes else res[k]["p_emp"] for k in cm.RULE_KEYS}
    M = {m["rule"]: m for m in models if m.get("rule") in cm.RULE_KEYS}
    ro, _, rg, _, n_oos, _ = cm.rolling_oos(tuik, ito23)
    mon_en = MONTHS_EN[month_tr]
    en1 = (f"In {mon_en} 2026, the monthly {VERB_EN[verb]} of the ITO Istanbul Consumer Price Index, the indicator "
           f"of retail price movements in Istanbul, was {tr_num(x).replace(',', '.')}%.")
    en2 = (f"The change over the same month of the previous year, showing the price changes in Istanbul in "
           f"{mon_en} 2026 compared with {mon_en} 2025, was {y:.2f}% in the 2023=100-based ITO Istanbul "
           f"Consumer Price Index.")
    side = "above" if yes else "below"
    lab = {"2a_ols": "2a regression", "2a_gap": "2a mean gap", "2026_ols": "2026 regression", "2026_gap": "2026 mean gap"}
    note = f"""Fact: The Istanbul Chamber of Commerce (ITO) Istanbul Consumer Price Index (2023=100) changed by {x:.2f}% month on month in November 2026 and by {y:.2f}% year on year (ITO press bulletin dated 01.12.2026). TurkStat's November 2026 CPI needs a month-on-month change of at least 1.045% for the annual rate to print 30.00% or higher. On the 2024-2026 relationship between the two series, the ITO reading implies a TurkStat November change of {lo:.2f}% to {hi:.2f}% (annual {alo:.2f}% to {ahi:.2f}%), {side} that break-even.

Source: ITO, "BASIN BÜLTENİ {exp_date}", İTO İstanbul Tüketici Fiyat İndeksi, 2026 {month_tr.upper()}, read {read:%Y-%m-%d %H:%M} UTC: {BULLETIN_URL}
Bulletin text: "{s1}" [English: "{en1}"] "{s2}" [English: "{en2}"]
The same figures are the headline on {PORTAL_URL}. ITO's monthly history is the portal table "İstanbul Tüketici Fiyat İndeksi 2023=100 / Aylık Değişim Oranları" (menu "2023=100 İstanbul Tüketici Fiyat indeksi" > "Aylık Değişim Oranları") on the same site. TurkStat's monthly and annual rates are the CBRT table "Consumer Price Index (2025=100) (TURKSTAT)", one of this market's listed sources, read 2026-11-26: {TCMB_URL}
The attached CSV holds the November 2026 ITO reading in row 1, then every month used in the models (Jan 2024 to Oct 2026), then earlier months for context.

Relevance and direction: The market resolves Yes only if TurkStat's official November 2026 annual CPI change is 30.00% or higher. ITO measures the same month's prices in Istanbul and published two days before TurkStat's release on 3 December 2026. The reading points to {dec.title()}: all four models below put TurkStat's November change {side} 1.045%, which corresponds to an annual rate {"at or above 30.00%" if yes else "below 30.00%"}.

Working:
1) Break-even. TurkStat October 2026 annual 29.77%, November 2025 m/m 0.87%. Annual Nov-2026 = 1.2977 x (1 + m) / 1.0087 - 1. The lowest value that rounds to 30.00 is 29.995%, so m >= 1.29995 x 1.0087 / 1.2977 - 1 = 1.045% (1.036% to 1.054% allowing for rounding of the inputs). Check: chaining the 12 published monthly rates from Nov 2025 to Oct 2026 gives 29.76%, against 29.77% published.
2) Models, TurkStat m/m against ITO 2023=100 m/m in the same month:
   a) Jan 2024 to Oct 2026 (n={M['2a_ols']['n']}): TurkStat = {M['2a_ols']['a']:.3f} + {M['2a_ols']['b']:.3f} x ITO, residual SD {M['2a_ols']['s']:.2f} pt (ITO break-even {res['2a_ols']['be_ito']:.2f}%). Mean-gap version: TurkStat = ITO {'-' if M['2a_gap']['a'] < 0 else '+'} {abs(M['2a_gap']['a']):.2f}, SD {M['2a_gap']['s']:.2f} (break-even {res['2a_gap']['be_ito']:.2f}%). Rolling out-of-sample test (fit on all earlier months, predict each month Jul 2025 to Oct 2026, n={n_oos}): RMSE {ro:.2f} pt for the regression, {rg:.2f} for the mean gap.
   b) Jan to Oct 2026 only (n={M['2026_ols']['n']}): TurkStat = {M['2026_ols']['a']:.3f} + {M['2026_ols']['b']:.3f} x ITO, SD {M['2026_ols']['s']:.2f} (break-even {res['2026_ols']['be_ito']:.2f}%). Mean gap {M['2026_gap']['a']:+.2f}, SD {M['2026_gap']['s']:.2f} (break-even {res['2026_gap']['be_ito']:.2f}%).
3) This month, ITO {x:.2f}%: """ + "; ".join(
        f"{lab[k]} {preds[k]:.2f}% (annual {anns[k]:.2f}%)" for k in cm.RULE_KEYS) + \
        ". Share of each model's historical residuals that would put TurkStat on the other side of 1.045%: " + \
        ", ".join(f"{lab[k]} {flip[k]:.2f}" for k in cm.RULE_KEYS) + ". Full rows are in the attached CSV.\n"

    problems = []
    if "{" in note or "}" in note:
        problems.append("note still contains a brace")
    if len(note) > 8000:
        problems.append(f"note is {len(note)} characters (> 8000)")
    if problems:
        print("\nDO NOT SEND"); [print("   - " + p) for p in problems]; return 1

    out = opt.get("out", DEFAULT_OUT)
    os.makedirs(out, exist_ok=True)
    note_path = os.path.join(out, "note_final.txt")
    csv_path = os.path.join(out, "turkstat_vs_ito_monthly_2005_2026.csv")
    open(note_path, "w", encoding="utf-8").write(note)
    n_rows = build_csv(csv_path, tuik, ito95, ito23, x)
    print(f"\nSEND {dec}: wrote {note_path} ({len(note)} chars) and {csv_path} ({n_rows} data rows)")
    print("Submit exactly 3 items: the note text, links[] = " + BULLETIN_URL + ", the CSV file.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
