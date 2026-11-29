"""Tests for scripts/freshness_check.py.

Run from dephi_agent/:  .venv/Scripts/python.exe -I -m unittest discover -s scripts/tests -v
"""
import pathlib
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import freshness_check as fc  # noqa: E402

M = "0xaaa"
DROPS = [
    {"window_start": "2026-11-27T17:00:00Z", "window_end": "2026-11-27T17:15:00Z", "market": M, "amount_usdc": "1.0"},
    {"window_start": "2026-11-27T20:00:00Z", "window_end": "2026-11-27T20:15:00Z", "market": M, "amount_usdc": "0.5"},
    {"window_start": "2026-11-27T21:00:00Z", "window_end": "2026-11-27T21:15:00Z", "market": "0xbbb", "amount_usdc": "2.0"},
]
LAST_POLL = "2026-11-28T10:00:00Z"


class VerdictTest(unittest.TestCase):
    def test_published_after_last_claim_window_is_fresh(self):
        v = fc.verdict(DROPS, M, "2026-11-27T20:30:00Z", LAST_POLL)
        self.assertEqual(v["status"], "FRESH")

    def test_published_before_last_claim_is_stale(self):
        v = fc.verdict(DROPS, M, "2026-11-27T19:00:00Z", LAST_POLL)
        self.assertEqual(v["status"], "STALE")
        self.assertEqual(v["last_claim_end"], "2026-11-27T20:15:00Z")

    def test_published_inside_last_claim_window_is_unsure(self):
        v = fc.verdict(DROPS, M, "2026-11-27T20:05:00Z", LAST_POLL)
        self.assertEqual(v["status"], "UNSURE")

    def test_other_markets_claims_are_ignored(self):
        v = fc.verdict(DROPS, M, "2026-11-27T20:30:00Z", LAST_POLL)
        self.assertEqual(v["claims"], 2)

    def test_market_never_claimed_is_fresh(self):
        v = fc.verdict(DROPS, "0xccc", "2026-11-20T00:00:00Z", LAST_POLL)
        self.assertEqual(v["status"], "FRESH")
        self.assertEqual(v["claims"], 0)

    def test_live_pot_below_last_recorded_pot_means_unseen_claim(self):
        # a claim happened after the last poll; its time is unknown, so a record published before now is UNSURE
        v = fc.verdict(DROPS, M, "2026-11-28T10:30:00Z", LAST_POLL, last_pot=18.5, live_pot=18.0)
        self.assertEqual(v["status"], "UNSURE")

    def test_live_pot_equal_keeps_fresh(self):
        v = fc.verdict(DROPS, M, "2026-11-28T10:30:00Z", LAST_POLL, last_pot=18.5, live_pot=18.5)
        self.assertEqual(v["status"], "FRESH")

    def test_claim_before_first_poll_counts(self):
        # pot already below 20 at the first poll: a claim happened before it (time unknown, up to first poll)
        v = fc.verdict([], "0xddd", "2026-11-27T17:00:00Z", LAST_POLL, first_poll="2026-11-27T17:11:50Z", first_pot=17.9)
        self.assertEqual(v["status"], "STALE")
        self.assertEqual(v["claims"], 1)
        v2 = fc.verdict([], "0xddd", "2026-11-27T18:00:00Z", LAST_POLL, first_poll="2026-11-27T17:11:50Z", first_pot=17.9)
        self.assertEqual(v2["status"], "FRESH")

    def test_full_pot_at_first_poll_adds_no_claim(self):
        v = fc.verdict([], "0xddd", "2026-11-27T17:00:00Z", LAST_POLL, first_poll="2026-11-27T17:11:50Z", first_pot=20.0)
        self.assertEqual(v["claims"], 0)
        self.assertEqual(v["status"], "FRESH")

    def test_address_match_is_case_insensitive(self):
        v = fc.verdict(DROPS, M.upper().replace("0X", "0x"), "2026-11-27T19:00:00Z", LAST_POLL)
        self.assertEqual(v["status"], "STALE")


if __name__ == "__main__":
    unittest.main()
