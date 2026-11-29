"""Nov-2026 PMI price sub-index -> Nov PPI m/m -> YoY vs 6.0% line. Writes the note only if the send rule says SEND NO.

Usage (after saving the NBS Chinese PMI page, due 2026-11-30 09:30 Beijing = 01:30 UTC):
  python -I fill_note_pmi.py <saved_pmi.html> --url <URL> --read-utc "YYYY-MM-DD HH:MM" [--dry]
Test on the October page:  python -I fill_note_pmi.py sources/nbs_pmi_2026-10_retrieved20261127.html --url X --read-utc "2026-11-27 00:00" --dry --test
"""
import argparse, csv, math, os, re, sys
from datetime import datetime, timezone
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from html2text import page_text

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "submissions", "20261129_china-ppi", "note.txt")
BE = 0.337   # m/m needed: 1.057*(1+m)/1.001-1 >= 5.95%
ID_SD = 0.065  # SD of published-vs-implied YoY identity, 2024-02..2026-10


def table2(txt):
    seg = txt.split("表 2 中国制造业 PMI 其他相关指标情况")[1].split("二、")[0]
    rows = re.findall(r"(\d{4}) 年 (\d{1,2}) 月\s+((?:-?\d+\.\d\s+){7}-?\d+\.\d)", seg)
    return [(int(y), int(m), [float(v) for v in vals.split()]) for y, m, vals in rows]


def ppi_mm():
    d = {}
    for r in csv.reader(open(os.path.join(HERE, "ppi_monthly.csv"), encoding="utf-8")):
        if r and r[0].isdigit():
            d[(int(r[0]), int(r[1]))] = float(r[3])
    return d


def fit(x, y):
    n = len(x); mx = sum(x) / n; my = sum(y) / n
    b = sum((a - mx) * (c - my) for a, c in zip(x, y)) / sum((a - mx) ** 2 for a in x)
    a = my - b * mx
    res = [c - (a + b * v) for v, c in zip(x, y)]
    sd = math.sqrt(sum(r * r for r in res) / (n - 2))
    return a, b, sd, res


def phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("page"); ap.add_argument("--url", required=True); ap.add_argument("--read-utc", required=True)
    ap.add_argument("--dry", action="store_true"); ap.add_argument("--out", default=OUT); ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    txt = page_text(a.page)
    rows = table2(txt)
    ty, tm, tv = rows[-1]
    stop = []
    if not a.test:
        if (ty, tm) != (2026, 11): stop.append(f"last row is {ty}-{tm}, not 2026-11")
        if "2026年11月中国采购经理指数运行情况" not in txt.replace(" ", ""): stop.append("title mismatch")
        if "2026/11/30 09:30" not in txt: stop.append("publication stamp 2026/11/30 09:30 not found; fix note line 1 by hand")
        rt = datetime.strptime(a.read_utc, "%Y-%m-%d %H:%M")
        if rt >= datetime(2026, 12, 7, 12, 0) or rt > datetime.now(timezone.utc).replace(tzinfo=None): stop.append("read time invalid")
    if len(rows) != 13: stop.append(f"table 2 has {len(rows)} rows, expected 13")
    mm = ppi_mm()
    hist = [(y, m, v) for y, m, v in rows[:-1] if (y, m) in mm]
    if len(hist) != 12: stop.append(f"only {len(hist)} history months matched PPI")
    out_x = [v[4] for _, _, v in hist]; in_x = [v[3] for _, _, v in hist]; yy = [mm[(y, m)] for y, m, _ in hist]
    res = {}
    for name, xs, xt in (("output", out_x, tv[4]), ("input", in_x, tv[3])):
        A, B, SD, R = fit(xs, yy)
        pred = A + B * xt
        p_yes = 1 - phi((BE - pred) / math.sqrt(SD ** 2 + ID_SD ** 2))
        yoy = (1.057 * (1 + pred / 100) / 1.001 - 1) * 100
        res[name] = dict(a=A, b=B, sd=SD, pred=pred, p=p_yes, yoy=yoy, idx=xt, be_idx=(BE - A) / B, maxres=max(R))
        print(f"{name}: idx {xt} a={A:.3f} b={B:.3f} sd={SD:.3f} pred m/m {pred:+.2f}% YoY {yoy:.2f}% P(Yes) {p_yes:.3f} break-even idx {res[name]['be_idx']:.1f} max resid {max(R):+.2f}")
    if a.test:
        print("test: actual PPI m/m for target month =", mm.get((ty, tm)))
    o, i = res["output"], res["input"]
    send = o["p"] <= 0.10 and i["p"] <= 0.25 and o["idx"] < 50.0 and o["yoy"] <= 5.75
    print("STOP: " + "; ".join(stop) if stop else "", "SEND NO" if send and not stop else "DO NOT SEND")
    if a.dry or stop or not send:
        return
    pr = {f"{y}-{m:02d}": v for y, m, v in rows}
    hist_s = "; ".join(f"{y}-{m:02d} {v[4]:.1f}/{mm[(y, m)]:+.1f}" for y, m, v in hist)
    note = f"""1) Fact and date
NBS and CFLP, "2026年11月中国采购经理指数运行情况", published 2026-11-30 09:30 Beijing time (01:30 UTC), read {a.read_utc} UTC. Table 2 ("中国制造业 PMI 其他相关指标情况（经季节调整）") gives for November 2026: main raw material purchase price index {i['idx']:.1f} and output (ex-factory) price index {o['idx']:.1f}. Both are diffusion indexes (share of firms reporting higher prices plus half reporting no change); below 50 means more manufacturers reported lower selling prices than higher.

2) Original source
{a.url}
Quoted table row (original Chinese): "2026 年 11 月 ... 主要原材料购进价格 {i['idx']:.1f} ... 出厂价格 {o['idx']:.1f}".
PPI m/m values: NBS monthly PPI releases (e.g. "2026年10月份，全国工业生产者出厂价格同比上涨5.7%，环比上涨0.7%", 2026-11-09). November 2025 base: "环比均上涨0.1%" (2025-12-10).

3) Relevance to the resolution criteria
The market resolves on the November 2026 PPI YoY in the 2026-12-09 NBS release, Yes at >= 6.0%. NBS publishes one decimal, so 6.0 needs an unrounded YoY of at least 5.95%. With October YoY +5.7% and the November 2025 m/m +0.1%, November YoY = 1.057 x (1 + m) / 1.001 - 1, so the November m/m must be at least +0.34%. The output price index is a survey of the same manufacturers' selling prices for the same month.

4) Calculation
The same Table 2 lists the output price index for the previous 12 months; paired with NBS PPI m/m (index/m-m): {hist_s}. Least squares, PPI m/m = {o['a']:.3f} + {o['b']:.3f} x index (R-squared over 12 months shown by the pairs above; residual SD {o['sd']:.2f} pp, largest positive residual {o['maxres']:+.2f}). The +0.34% m/m needed for 6.0% corresponds to an index of {o['be_idx']:.1f}. At {o['idx']:.1f} the fit gives m/m {o['pred']:+.2f}% and YoY {o['yoy']:.2f}%. With normal errors (residual SD combined with 0.065 pp rounding/identity error), P(YoY >= 5.95%) = {o['p']:.3f}. Same method with the input price index ({i['idx']:.1f}): m/m {i['pred']:+.2f}%, YoY {i['yoy']:.2f}%, P = {i['p']:.3f}.
Limits: 12 monthly points; PMI covers manufacturing only, while PPI also covers mining and utilities (October: oil and gas extraction m/m +6.0%).
"""
    note = re.sub(r"\(R-squared over 12 months shown by the pairs above; ", "(", note)
    if len(note) > 2500:
        print("TOO LONG", len(note)); return
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    open(a.out, "w", encoding="utf-8").write(note)
    print("wrote", a.out, len(note), "chars")


if __name__ == "__main__":
    main()
