"""Session B: report markets that are new since the last run. Read-only toward the competition site.

Fetches https://competition.delphi.fyi/markets.json and compares addresses with
tracking/markets_seen_b.json (session B's own state file). Prints one NEW line per new market and
records it as seen. First run only records a baseline. Session B does not research new markets:
they belong to session A unless the user says otherwise (docs/market-split.md).
Usage: python -I scripts/check_new_markets_b.py
"""
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
SEEN = os.path.join(HERE, "..", "tracking", "markets_seen_b.json")
URL = "https://competition.delphi.fyi/markets.json"


def items(d):
    return d if isinstance(d, list) else (d.get("markets") or d.get("items") or d.get("data") or [])


def addr(m):
    return (m.get("address") or m.get("marketAddress") or m.get("id") or "").lower()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    req = urllib.request.Request(URL, headers={"User-Agent": "evidence-research/0.1"})
    with urllib.request.urlopen(req, timeout=60) as r:
        markets = items(json.loads(r.read().decode("utf-8")))
    first = not os.path.exists(SEEN)
    seen = {} if first else json.load(open(SEEN, encoding="utf-8"))
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    new = [m for m in markets if addr(m) and addr(m) not in seen]
    for m in new:
        seen[addr(m)] = now
        if not first:
            q = m.get("question") or m.get("title") or ""
            cut = m.get("evidenceCutoffAt") or m.get("evidenceCutoff") or m.get("cutoff") or m.get("evidence_cutoff") or ""
            print("NEW", addr(m), cut, m.get("category", ""), m.get("marketTier", ""), "wave", m.get("wave", ""), q[:160])
    with open(SEEN, "w", encoding="utf-8") as f:
        json.dump(seen, f, indent=1)
    print(now, "total", len(markets), "new", 0 if first else len(new), "(baseline)" if first else "")


if __name__ == "__main__":
    main()
