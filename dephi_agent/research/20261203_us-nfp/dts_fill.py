"""Fill script for the DTS withheld-tax evidence on the US Nov-2026 NFP >= +90k market (cutoff 2026-12-03 12:30 UTC).

Run after the DTS for Monday 2026-11-30 is out (Fiscal Data release calendar: 2026-12-01 21:00 UTC):
    python -I dts_fill.py --fetch            download live rows, compute, print the one-line decision
    python -I dts_fill.py --file <json>      same, from a saved Fiscal Data JSON
    python -I dts_fill.py --fetch --dry-run  allow a partial month (writes note_dts_DRYRUN.txt, never a sendable note)

Pre-registered rule (2026-11-27, before the November data; do not change after seeing it):
  SEND YES only if ALL hold:
    a) the 2026-11-30 record is present and daily sums reproduce the 2026-11-30 month-to-date figure
    b) now < 2026-12-03 12:30 UTC
    c) acc_wk >= +10 pp (only the tails carry information in the backtest) and acc_wk2 > 0 (2024 base, no shutdown)
    d) pooled-normal, pooled-empirical and recent-normal P(first print >= 90k) all >= 0.70
    e) the DTS term itself adds >= +0.05 to P in both the pooled and the recent model (vs acceleration = 0)
  SEND NO: mirror image (acc_wk <= -10, acc_wk2 < 0, all P <= 0.30, DTS term <= -0.05 in both models).
  Otherwise DO NOT SEND (with the reason).
Writes (SEND): ../../submissions/20261203_us-nfp/note_dts.txt + dts_withheld_nov2026.csv
Writes (dry run or DO NOT SEND): note_dts_DRYRUN.txt + dts_withheld_nov2026_DRYRUN.csv (not for submission)
"""
import csv
import datetime as dt
import json
import os
import statistics as st
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dts_backtest as db  # noqa: E402
import nfp_model as nm  # noqa: E402

SUB = os.path.normpath(os.path.join(HERE, "..", "..", "submissions", "20261203_us-nfp"))
CUTOFF = dt.datetime(2026, 12, 3, 12, 30, tzinfo=dt.timezone.utc)
TARGET, MONTH_END = "2026:11", dt.date(2026, 11, 30)
API = ("https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/dts/"
       "deposits_withdrawals_operating_cash")
QUERY = ("?filter=transaction_catg:eq:Taxes%20-%20Withheld%20Individual/FICA,record_date:gte:2024-10-01"
         "&fields=record_date,transaction_catg,transaction_today_amt,transaction_mtd_amt"
         "&sort=record_date&page%5Bsize%5D=1000")
UA = "evidence-mining-agent/0.1"


def fetch():
    now = dt.datetime.now(dt.timezone.utc)
    req = urllib.request.Request(API + QUERY, headers={"User-Agent": UA})
    raw = urllib.request.urlopen(req, timeout=60).read()
    data = json.loads(raw)["data"]
    last = max(r["record_date"] for r in data)
    path = os.path.join(HERE, "sources", "dts",
                        f"dts_withheld_live_to{last}_retrieved{now:%Y%m%dT%H%MZ}.json")
    with open(path, "wb") as fh:
        fh.write(raw)
    return data, path, now


def fmt(x, nd=2):
    return f"{x:+.{nd}f}"


def main():
    a = sys.argv[1:]
    dry = "--dry-run" in a
    if "--fetch" in a:
        rows, path, read = fetch()
    elif "--file" in a:
        path = a[a.index("--file") + 1]
        rows = json.load(open(path, encoding="utf-8"))["data"]
        read = dt.datetime.fromtimestamp(os.path.getmtime(path), dt.timezone.utc)
    else:
        sys.exit(__doc__)
    now = dt.datetime.now(dt.timezone.utc)
    daily = db.load_daily(extra_new=[r for r in rows if r.get("transaction_today_amt") not in (None, "", "null")])
    built = db.build(daily)
    rows_b, sig, nfp, daily = built
    nov = [r for r in rows if r["record_date"].startswith("2026-11")]
    last = dt.date.fromisoformat(max(r["record_date"] for r in nov))
    complete = last == MONTH_END
    mtd = float(next(r for r in nov if r["record_date"] == last.isoformat())["transaction_mtd_amt"])
    s = db.signals(daily, TARGET, last=None if complete else last)
    checks = {"complete month (2026-11-30 record)": complete,
              "daily sum == month-to-date": abs(s["sum"] - mtd) < 1.5,
              "before cutoff": now < CUTOFF}
    prev = [sig[nm.ym_add(TARGET, -k)] for k in (3, 2, 1)]  # Aug, Sep, Oct
    acc = (s["wk"] - st.mean(p["wk"] for p in prev)) * 100
    acc2 = (s["wk2"] - st.mean(p["wk2"] for p in prev)) * 100
    Mp = db.model(key="wk", sample="pooled", built=built)
    Mr = db.model(key="wk", sample="recent", built=built)
    mu, pn, pe = db.prob(acc, Mp)
    mu2, pn2, _ = db.prob(acc, Mr)
    d_pool = pn - db.prob(0, Mp)[1]
    d_rec = pn2 - db.prob(0, Mr)[1]
    P = (pn, pe, pn2)
    # backtest tail facts quoted in the note
    pool = [r for r in rows_b if db.SAMPLES["pooled"](r["month"]) and r.get("acc_wk") is not None]
    hi = [r for r in pool if r["acc_wk"] >= 0.10]
    lo = [r for r in pool if r["acc_wk"] <= -0.10]
    mid = [r for r in pool if abs(r["acc_wk"]) < 0.10]
    c_mid = st.correlation([r["acc_wk"] for r in mid], [r["y"] for r in mid])

    rule = rule_decision(acc, acc2, P, d_pool, d_rec, pn, pe, pn2)
    if not all(checks.values()):
        why = ", ".join(k for k, v in checks.items() if not v)
        decision = f"DO NOT SEND - failed check: {why} (rule on these numbers alone: {rule})"
    else:
        decision = rule

    side = "Yes" if decision == "SEND YES" else ("No" if decision == "SEND NO" else
                                                 ("Yes" if acc > 0 else "No") + " (weakly)")
    _finish(locals())


def rule_decision(acc, acc2, P, d_pool, d_rec, pn, pe, pn2):
    if acc >= 10 and acc2 > 0 and min(P) >= 0.70 and d_pool >= 0.05 and d_rec >= 0.05:
        decision = "SEND YES"
    elif acc <= -10 and acc2 < 0 and max(P) <= 0.30 and d_pool <= -0.05 and d_rec <= -0.05:
        decision = "SEND NO"
    else:
        why = []
        if abs(acc) < 10:
            why.append(f"acceleration {acc:+.2f} pp inside +/-10 pp (no relation in backtest)")
        if acc >= 10 and acc2 <= 0:
            why.append("two-year version disagrees")
        if not (min(P) >= 0.70 or max(P) <= 0.30):
            why.append(f"P = {pn:.2f}/{pe:.2f}/{pn2:.2f} not all >= 0.70 or <= 0.30")
        if abs(d_pool) < 0.05 or abs(d_rec) < 0.05:
            why.append(f"DTS term adds only {d_pool:+.2f}/{d_rec:+.2f} to P")
        decision = "DO NOT SEND - " + "; ".join(why)
    return decision


def _finish(L):
    (s, last, read, prev, acc, acc2, side, Mp, Mr, mu, pn, pe, mu2, pn2, hi, lo, c_mid, decision, dry, daily, rows_b,
     path, mtd, complete, checks, d_pool, d_rec) = (L[k] for k in (
        "s", "last", "read", "prev", "acc", "acc2", "side", "Mp", "Mr", "mu", "pn", "pe", "mu2", "pn2", "hi", "lo",
        "c_mid", "decision", "dry", "daily", "rows_b", "path", "mtd", "complete", "checks", "d_pool", "d_rec"))
    b = s["wk_base"]
    fill = dict(last_date=last.isoformat(), read_utc=f"{read:%Y-%m-%d %H:%M}", cur=f"{s['sum']:,.0f}",
                n=s["n"], first=s["first"].isoformat(), last=s["last"].isoformat(), bfirst=b[0].isoformat(),
                blast=b[1].isoformat(), base=f"{b[2]:,.0f}", wk=fmt(s["wk"] * 100), aug=fmt(prev[0]["wk"] * 100),
                sep=fmt(prev[1]["wk"] * 100), oct=fmt(prev[2]["wk"] * 100), acc=fmt(acc), acc2=fmt(acc2),
                api_url=API + QUERY, side=side, n_pool=Mp["n"], c=f"{Mp['c']:.1f}", b=f"{Mp['b_acc']:.2f}",
                w=f"{Mp['b_prev3']:.3f}", mu=f"{mu:.0f}", sd=f"{Mp['sd']:.0f}", pn=f"{pn:.2f}", pe=f"{pe:.2f}",
                n_rec=Mr["n"], mu2=f"{mu2:.0f}", pn2=f"{pn2:.2f}", n_hi=len(hi),
                k_hi=sum(r["y"] > 0 for r in hi), c_mid=f"{c_mid:+.2f}")
    tmpl = open(os.path.join(SUB, "note_dts_TEMPLATE.txt"), encoding="utf-8").read()
    note = tmpl.format(**fill)
    send = decision.startswith("SEND") and not dry
    tag = "" if send else "_DRYRUN"
    os.makedirs(SUB, exist_ok=True)
    with open(os.path.join(SUB, f"note_dts{tag}.txt"), "w", encoding="utf-8") as fh:
        fh.write(note)
    write_csv(os.path.join(SUB, f"dts_withheld_nov2026{tag}.csv"), daily, s, prev, rows_b, path)

    print(f"source file: {path}")
    print(f"latest Nov record {last} (complete={complete}); mtd {mtd:,.0f}; window {s['first']}..{s['last']} "
          f"n={s['n']} sum {s['sum']:,.0f} vs {b[0]}..{b[1]} n={b[3]} sum {b[2]:,.0f}")
    print(f"wk y/y {s['wk'] * 100:+.2f}% | Aug/Sep/Oct {[round(p['wk'] * 100, 2) for p in prev]} | acc {acc:+.2f} pp | "
          f"two-year acc {acc2:+.2f} pp")
    print(f"pooled: mean {mu:.1f}k P {pn:.3f} (emp {pe:.3f}), DTS term {d_pool:+.3f} | recent: mean {mu2:.1f}k "
          f"P {pn2:.3f}, DTS term {d_rec:+.3f}")
    print(f"backtest tails: acc>=+10 {sum(r['y'] > 0 for r in hi)}/{len(hi)} positive surprise; acc<=-10 "
          f"{sum(r['y'] > 0 for r in lo)}/{len(lo)}; middle corr {c_mid:+.2f}")
    print(f"checks: {checks}")
    print(f"note: {len(note)} chars -> {os.path.join(SUB, f'note_dts{tag}.txt')}")
    print(("DRY RUN: " if dry else "") + "DECISION: " + decision)


def write_csv(path, daily, s, prev, rows_b, src):
    srcname = "Fiscal Data DTS API deposits_withdrawals_operating_cash, Taxes - Withheld Individual/FICA"
    b = s["wk_base"]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["section", "item", "period", "value", "unit", "source"])
        for d in sorted(daily):
            if s["first"] <= d <= s["last"]:
                w.writerow(["daily_2026", "withheld deposits today", d.isoformat(), daily[d][0], "$ mn", srcname])
        for d in sorted(daily):
            if b[0] <= d <= b[1]:
                w.writerow(["daily_base_364d", "withheld deposits today", d.isoformat(), daily[d][0], "$ mn", srcname])
        for p, lab in zip(prev + [s], ("2026-08", "2026-09", "2026-10", "2026-11")):
            w.writerow(["monthly", "weekday-aligned y/y growth", lab, round(p["wk"] * 100, 3), "%",
                        f"computed from {srcname}"])
        for r in rows_b:
            if r.get("acc_wk") is None:
                continue
            w.writerow(["backtest", "acceleration_pp | NFP first print k | prior-3 mean k", r["month"].replace(":", "-"),
                        f"{r['acc_wk'] * 100:.2f} | {r['nfp']:.0f} | {r['prev3']:.1f}", "pp | k | k",
                        "DTS (old Table IV to 2023-02-13, new table after) / Philadelphia Fed RTDSM EMPLOY, BLS API"])


if __name__ == "__main__":
    main()
