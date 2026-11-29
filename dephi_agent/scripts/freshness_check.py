"""Mechanical novelty check (user decision 2026-11-28, replaces the reviewer's D1 guess).

A fact counts as new only if its primary record was published AFTER the market's last judgment-reward claim.
Claims come from tracking/pot_drops.csv (each claim is known only to a poll window). A claim after the last
poll is caught by comparing the live pot (entry-state) with the last pot in tracking/pots.csv.

  FRESH   published after the end of the last claim window, and no unseen claim since the last poll
  STALE   published before the start of the last claim window -> the judge very likely has it
  UNSURE  published inside the last claim window, or an unseen claim happened after the last poll

Usage (from dephi_agent/):
  python -I scripts/freshness_check.py --market 0x... --published 2026-11-28T14:05:00Z [--live-pot 18.0]
--live-pot: judgementPotRemainingBaseUnits / 1e6 from `npm run evidence -- entry-state --market 0x...`.
Exit code: 0 FRESH, 1 STALE, 3 UNSURE, 2 error.
"""
import argparse
import csv
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DROPS = ROOT / "tracking" / "pot_drops.csv"
POTS = ROOT / "tracking" / "pots.csv"


FULL_POT = 20.0


def verdict(drops, market, published, last_poll, last_pot=None, live_pot=None, first_poll=None, first_pot=None):
    """drops: rows with window_start/window_end/market (ISO UTC strings compare correctly as text).
    first_poll/first_pot: the tracker's first sighting of the market; a pot already below 20 there means
    claims happened before it (window: start of time .. first_poll)."""
    m = market.lower()
    mine = sorted((d for d in drops if d["market"].lower() == m), key=lambda d: d["window_end"])
    if first_pot is not None and first_pot < FULL_POT - 1e-6:
        mine.insert(0, {"window_start": "0000", "window_end": first_poll, "market": m})
    out = {"claims": len(mine), "last_claim_start": None, "last_claim_end": None, "last_poll": last_poll}
    unseen = last_pot is not None and live_pot is not None and live_pot < last_pot - 1e-6
    if mine:
        out["last_claim_start"], out["last_claim_end"] = mine[-1]["window_start"], mine[-1]["window_end"]
        if published < out["last_claim_start"] or (out["last_claim_start"] == "0000" and published <= out["last_claim_end"]):
            out["status"] = "STALE"
            return out
        if published <= out["last_claim_end"]:
            out["status"] = "UNSURE"
            return out
    if unseen:
        out["status"] = "UNSURE"
        out["note"] = "pot fell after the last poll; claim time unknown"
        return out
    out["status"] = "FRESH"
    return out


def pots_for(market):
    """(first_poll, first_pot, last_poll, last_pot) from tracking/pots.csv."""
    rows = [r for r in csv.DictReader(POTS.open(encoding="utf-8")) if r["market"].lower() == market.lower()]
    if not rows:
        return None, None, None, None
    f, l = min(rows, key=lambda r: r["polled_at"]), max(rows, key=lambda r: r["polled_at"])
    return f["polled_at"], float(f["pot_usdc"]), l["polled_at"], float(l["pot_usdc"])


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--market", required=True)
    ap.add_argument("--published", required=True, help="primary record publication time, ISO UTC with Z")
    ap.add_argument("--live-pot", type=float)
    a = ap.parse_args()
    if not a.published.endswith("Z") or "T" not in a.published:
        raise ValueError("--published must look like 2026-11-28T14:05:00Z")
    drops = list(csv.DictReader(DROPS.open(encoding="utf-8")))
    first_at, first_pot, poll_at, pot = pots_for(a.market)
    v = verdict(drops, a.market, a.published, poll_at, pot, a.live_pot, first_at, first_pot)
    print(f"{v['status']} market={a.market} published={a.published} claims={v['claims']} "
          f"last_claim={v['last_claim_start']}..{v['last_claim_end']} last_poll={poll_at} last_pot={pot} "
          f"live_pot={a.live_pot}" + (f" ({v['note']})" if v.get("note") else ""))
    return {"FRESH": 0, "STALE": 1, "UNSURE": 3}[v["status"]]


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # noqa: BLE001
        print(f"ERROR {type(e).__name__}: {e}")
        sys.exit(2)
