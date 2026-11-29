"""Search Polymarket's public API for open events matching a keyword.

Polymarket odds are never evidence for Delphi (see gensyn-delphi-skills/reference/evidence.md).
Use this only to find leads (comments, linked sources) or to sanity-check direction.

Usage (from dephi_agent/):
    python scripts/polymarket_search.py "Bank of Canada" "Fed dissent"
    python scripts/polymarket_search.py --json "Turkey inflation"     # raw open events as JSON

No API key needed: https://gamma-api.polymarket.com is public and read-only.
"""

import argparse
import json
import sys
import urllib.parse
import urllib.request

API = "https://gamma-api.polymarket.com/public-search"


def search(query, limit=20):
    url = f"{API}?{urllib.parse.urlencode({'q': query, 'limit_per_type': limit, 'events_status': 'active'})}"
    req = urllib.request.Request(url, headers={"User-Agent": "evidence-mining-agent/0.1"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.load(resp)
    return [e for e in data.get("events") or [] if not e.get("closed")]


def yes_price(market):
    try:
        outcomes = json.loads(market.get("outcomes") or "[]")
        prices = json.loads(market.get("outcomePrices") or "[]")
        return dict(zip(outcomes, prices)).get("Yes")
    except (ValueError, TypeError):
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("queries", nargs="+")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max-events", type=int, default=5)
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    for q in args.queries:
        events = search(q)[: args.max_events]
        if args.json:
            print(json.dumps({"query": q, "events": events}, ensure_ascii=False))
            continue
        print(f"## {q}: {len(events)} open event(s)")
        for e in events:
            print(f"- {e.get('title')} | ends {str(e.get('endDate'))[:10]} | "
                  f"vol ${float(e.get('volume') or 0):,.0f} | https://polymarket.com/event/{e.get('slug')}")
            for m in [m for m in e.get("markets") or [] if not m.get("closed")][:6]:
                print(f"    * {m.get('question')} | Yes={yes_price(m)}")
        print()


if __name__ == "__main__":
    main()
