"""Is this fact new to Delphi? Three checks in one (user approved 2026-11-29, after repeated "duplicate" verdicts).

  a. freshness_check: record published after the market's last reward claim (FRESH / STALE / UNSURE).
  b. news (only with --query): GDELT articles matching the query seen before the last claim's end
     (before --published if the market was never claimed). >= 2 -> KNOWN, 1 -> UNSURE, 0 -> OK.
     A GDELT failure makes this check SKIPPED, never KNOWN.
  c. change (only with --value and --key): compare with the last stored reading for that key in
     tracking/readings.json ({market: {key: [{"value", "at"}]}}). Same value -> KNOWN ("no change since last
     reading"); otherwise the reading is recorded (FIRST / CHANGED). A reading is identified by its value and
     --published, so re-running the same check (dry run, then real run) does not count as "no change".

Final: KNOWN if any check is KNOWN or freshness is STALE; NEW only if freshness is FRESH and nothing is UNSURE;
otherwise UNSURE.

Usage (from dephi_agent/):
  python -I scripts/novelty_check.py --market 0x... --published 2026-11-29T17:35:42Z [--live-pot 18.0] \
      [--query "Eisenkot government"] [--news-since 2026-11-20T00:00:00Z] [--value 2.9 --key cpi_yoy]
Exit: 0 NEW, 1 KNOWN, 3 UNSURE, 2 error. Prints one line.
"""
import argparse
import csv
import datetime as dt
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import freshness_check as fc  # noqa: E402
import gdelt  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
READINGS = ROOT / "tracking" / "readings.json"
GDELT_DAYS = 88  # GDELT DOC covers about the last 3 months
EXIT = {"NEW": 0, "KNOWN": 1, "UNSURE": 3}


def combine(freshness, news, change):
    """freshness FRESH/STALE/UNSURE; news KNOWN/UNSURE/OK/SKIPPED/None; change KNOWN/FIRST/CHANGED/None."""
    if freshness == "STALE" or "KNOWN" in (news, change):
        return "KNOWN"
    if freshness == "FRESH" and news != "UNSURE":
        return "NEW"
    return "UNSURE"


def _same(a, b):
    try:
        return float(a) == float(b)
    except (TypeError, ValueError):
        return str(a).strip() == str(b).strip()


def change_check(readings_path, market, key, value, at):
    """-> (status, previous reading or None). Records the reading unless it repeats the last one."""
    path = pathlib.Path(readings_path)
    data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    rows = data.setdefault(market.lower(), {}).setdefault(key, [])
    earlier = sorted((r for r in rows if r["at"] < at), key=lambda r: r["at"])
    prev = earlier[-1] if earlier else None
    if prev and _same(prev["value"], value):
        return "KNOWN", prev
    if any(r["at"] == at and _same(r["value"], value) for r in rows):  # the same reading checked again
        return ("CHANGED" if prev else "FIRST"), prev
    rows.append({"value": str(value), "at": at})
    rows.sort(key=lambda r: r["at"])
    path.write_text(json.dumps(data, indent=1, sort_keys=True, ensure_ascii=False), encoding="utf-8")
    return ("CHANGED" if prev else "FIRST"), prev


def _minus_days(iso_utc, days):
    t = dt.datetime.strptime(iso_utc, "%Y-%m-%dT%H:%M:%SZ") - dt.timedelta(days=days)
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def evaluate(market, published, live_pot=None, query=None, value=None, key=None, news_since=None,
             drops=None, pots=None, readings_path=READINGS, first_seen=gdelt.first_seen, now=None):
    """-> {"status": NEW/KNOWN/UNSURE, "line": one-line summary, "freshness", "news", "change"}.
    drops/pots default to tracking/pot_drops.csv and pots.csv; pots = (first_poll, first_pot, last_poll, last_pot)."""
    if not published.endswith("Z") or "T" not in published:
        raise ValueError("--published must look like 2026-11-28T14:05:00Z")
    if drops is None:
        drops = list(csv.DictReader(fc.DROPS.open(encoding="utf-8")))
    first_at, first_pot, poll_at, pot = pots if pots is not None else fc.pots_for(market)
    fv = fc.verdict(drops, market, published, poll_at, pot, live_pot, first_at, first_pot)
    parts = [f"freshness={fv['status']} claims={fv['claims']} last_claim={fv['last_claim_start']}..{fv['last_claim_end']}"
             + (f" ({fv['note']})" if fv.get("note") else "")]

    news = None
    if query:
        cutoff = fv["last_claim_end"] if fv["claims"] else published
        now = now or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        start = news_since or _minus_days(now, GDELT_DAYS)
        if start >= cutoff:
            news = "OK"
            parts.append(f"news=OK window empty ({start}..{cutoff})")
        else:
            try:
                first, count, sample = first_seen(query, start, cutoff)
                news = "KNOWN" if count >= 2 else ("UNSURE" if count == 1 else "OK")
                desc = f"news={news} {count}{'+' if count >= 250 else ''} articles before {cutoff}"
                if sample:
                    desc += f", first {first} {sample[0][1]} {sample[0][3]}"
                if news == "KNOWN":
                    desc += " (already in the news before the last claim)"
                parts.append(desc + f" query={query!r}")
            except gdelt.GdeltError as e:
                news = "SKIPPED"
                parts.append(f"news=SKIPPED (GDELT error: {e})")

    change = None
    if value is not None and key:
        change, prev = change_check(readings_path, market, key, value, published)
        if change == "KNOWN":
            parts.append(f"change=KNOWN {key}={value} same as reading at {prev['at']} (no change since last reading)")
        elif change == "CHANGED":
            parts.append(f"change=CHANGED {key}: {prev['value']} at {prev['at']} -> {value}")
        else:
            parts.append(f"change=FIRST {key}={value} recorded")

    status = combine(fv["status"], news, change)
    line = f"{status} market={market} published={published} live_pot={live_pot} | " + " | ".join(parts)
    return {"status": status, "line": line, "freshness": fv["status"], "news": news, "change": change}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--market", required=True)
    ap.add_argument("--published", required=True, help="primary record publication time, ISO UTC with Z")
    ap.add_argument("--live-pot", type=float)
    ap.add_argument("--query", help="GDELT query for the fact (news check)")
    ap.add_argument("--news-since", help="start of the news window, ISO UTC (default: 88 days ago)")
    ap.add_argument("--value", help="the reading's value (change check, needs --key)")
    ap.add_argument("--key", help="name of the reading, e.g. cpi_yoy (change check)")
    a = ap.parse_args()
    v = evaluate(a.market, a.published, a.live_pot, a.query, a.value, a.key, a.news_since)
    print(v["line"])
    return EXIT[v["status"]]


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # noqa: BLE001
        print(f"ERROR {type(e).__name__}: {e}")
        sys.exit(2)
