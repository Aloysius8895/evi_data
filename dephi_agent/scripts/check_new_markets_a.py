"""Session A new-market check: print markets in tracking/.markets_poll.json whose address is not in
tracking/known_market_addresses.txt, one line each. Prints nothing when there are none.

Exit 2 on any error, so the polling loop can report it instead of treating a crash as "no new markets"
(2026-11-27: the old inline version crashed on '≥' under cp1252, and 2>/dev/null hid it; wave 2 went unseen for hours).

Usage: python -I scripts/check_new_markets_a.py
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    known = set(a.lower() for a in (ROOT / "tracking/known_market_addresses.txt").read_text().split())
    markets = json.loads((ROOT / "tracking/.markets_poll.json").read_text(encoding="utf-8"))
    if not isinstance(markets, list) or not markets:
        raise ValueError("markets.json is empty or not a list")
    for m in markets:
        if m["address"].lower() not in known:
            print(f"{m['address'].lower()} wave={m.get('wave')} cutoff={m['evidenceCutoffAt']} {m['question']}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # noqa: BLE001 - any failure must be visible to the loop
        print(f"ERROR {type(e).__name__}: {e}")
        sys.exit(2)
