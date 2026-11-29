"""Snapshot the public competition market list and print a triage table.

Usage (from dephi_agent/):
    python scripts/fetch_markets.py            # markets still taking evidence
    python scripts/fetch_markets.py --all      # include markets past their cutoff

Writes:
    markets/<UTC timestamp>.json   raw snapshot (never edited afterwards)
    markets/latest.json            copy of the newest snapshot
    markets/latest.md              the triage table as Markdown

Needs no API key: https://competition.delphi.fyi/markets.json is public.
"""

import argparse
import json
import shutil
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

URL = "https://competition.delphi.fyi/markets.json"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "markets"


def parse_ts(value):
    if not value:
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def fetch():
    req = urllib.request.Request(URL, headers={"User-Agent": "evidence-mining-agent/0.1"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true", help="include markets past their evidence cutoff")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    raw = fetch()
    markets = json.loads(raw)
    now = datetime.now(timezone.utc)

    OUT.mkdir(exist_ok=True)
    snap = OUT / f"{now:%Y%m%dT%H%MZ}.json"
    snap.write_bytes(raw)
    shutil.copyfile(snap, OUT / "latest.json")

    rows = []
    for m in markets:
        cutoff = parse_ts(m.get("evidenceCutoffAt"))
        hours_left = (cutoff - now).total_seconds() / 3600 if cutoff else None
        if not args.all and (hours_left is None or hours_left <= 0 or m.get("status") != "open"):
            continue
        yes = (m.get("odds") or {}).get("yes")
        band = "Y" if yes is not None and 0.20 <= yes <= 0.80 else "-"
        rows.append((cutoff or now, {
            "cutoff_utc": f"{cutoff:%m-%d %H:%M}" if cutoff else "?",
            "h_left": f"{hours_left:.0f}" if hours_left is not None else "?",
            "yes": f"{yes:.2f}" if yes is not None else "?",
            "20-80": band,
            "tier": m.get("marketTier") or "",
            "category": m.get("category") or "",
            "address": m.get("address") or "",
            "question": (m.get("question") or "").replace("|", "/"),
        }))
    rows.sort(key=lambda r: r[0])
    cols = ["cutoff_utc", "h_left", "yes", "20-80", "tier", "category", "address", "question"]

    lines = [
        f"# Competition markets, snapshot {now:%Y-%m-%d %H:%M} UTC",
        "",
        f"Source: {URL}. {len(rows)} of {len(markets)} markets shown"
        + (" (all)." if args.all else " (open and before evidence cutoff)."),
        "",
        "| " + " | ".join(cols) + " |",
        "|" + "---|" * len(cols),
    ]
    for _, r in rows:
        lines.append("| " + " | ".join(r[c] for c in cols) + " |")
    table = "\n".join(lines) + "\n"
    (OUT / "latest.md").write_text(table, encoding="utf-8")

    print(table)
    print(f"Saved {snap.relative_to(ROOT)} and markets/latest.(json|md)")


if __name__ == "__main__":
    main()
