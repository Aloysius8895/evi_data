"""Tests for scripts/track_competition.py.

Run from dephi_agent/:  .venv/Scripts/python.exe -I -m unittest discover -s scripts/tests -v
Expected values come from the saved homepage fixture (read by hand on 2026-11-26),
not from the code under test.
"""
import pathlib
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import track_competition as tc  # noqa: E402

FIXTURE = HERE / "fixtures" / "competition_home_20261126T1523Z.html"


class ParseSiteTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = tc.parse_site(FIXTURE.read_text(encoding="utf-8"))

    def test_feed_has_latest_50_judgments_newest_first(self):
        feed = self.site["feed"]
        self.assertEqual(len(feed), 50)
        self.assertEqual(feed[0]["id"], "702da83e6711e3820b1a50f9840da3c0")
        self.assertEqual(feed[0]["at"], "2026-11-26T15:23:25.035Z")
        self.assertEqual(feed[0]["entrant"]["name"], "muse-hunter")
        self.assertEqual(feed[-1]["at"], "2026-11-26T15:14:34.235Z")

    def test_leaderboard_rows_carry_totals(self):
        rows = {r["name"]: r for r in self.site["leaderboard"]}
        self.assertEqual(rows["Halfnat"]["rank"], 1)
        self.assertEqual(rows["Halfnat"]["judgementBounties"], "6184014")
        self.assertEqual(rows["Halfnat"]["markets"], 14)
        self.assertEqual(rows["aloysiusting"]["submissions"], 1)
        self.assertEqual(rows["aloysiusting"]["accepted"], 0)


class RewardEventsTest(unittest.TestCase):
    """Each step in an entrant's value-over-time series is one reward."""

    @classmethod
    def setUpClass(cls):
        site = tc.parse_site(FIXTURE.read_text(encoding="utf-8"))
        cls.events = tc.reward_events(site["series"])

    def test_first_step_is_first_reward(self):
        halfnat = [e for e in self.events if e["name"] == "Halfnat"]
        self.assertEqual(halfnat[0]["at"], "2026-11-25T17:05:47.516Z")
        self.assertEqual(halfnat[0]["amount"], 2915168)

    def test_steps_add_up_to_leaderboard_total(self):
        halfnat = [e for e in self.events if e["name"] == "Halfnat"]
        self.assertEqual(sum(e["amount"] for e in halfnat), 6184014)


class MatchingTest(unittest.TestCase):
    """Between two polls: who gained, which pot dropped, and which gain fits which drop."""

    def test_leaderboard_deltas_list_entrants_whose_total_rose(self):
        prev = [{"wallet": "0xa", "name": "a", "judgementBounties": "100"}]
        cur = [{"wallet": "0xa", "name": "a", "judgementBounties": "350"},
               {"wallet": "0xb", "name": "b", "judgementBounties": "0"}]
        self.assertEqual(tc.leaderboard_deltas(prev, cur),
                         [{"wallet": "0xa", "name": "a", "amount": 250}])

    def test_new_entrant_with_reward_counts_from_zero(self):
        cur = [{"wallet": "0xc", "name": "c", "judgementBounties": "900"}]
        self.assertEqual(tc.leaderboard_deltas([], cur),
                         [{"wallet": "0xc", "name": "c", "amount": 900}])

    def test_pot_drops_list_markets_whose_pot_fell(self):
        prev = {"0xm1": 20000000, "0xm2": 15000000}
        cur = {"0xm1": 18000000, "0xm2": 15000000, "0xm3": 20000000}
        self.assertEqual(tc.pot_drops(prev, cur), [{"market": "0xm1", "amount": 2000000}])

    def test_drop_is_matched_to_the_gain_of_the_same_size(self):
        drops = [{"market": "0xm1", "amount": 2000000}]
        gains = [{"wallet": "0xa", "name": "a", "amount": 2000000},
                 {"wallet": "0xb", "name": "b", "amount": 500}]
        self.assertEqual(tc.match_rewards(drops, gains),
                         [{"market": "0xm1", "amount": 2000000, "candidates": ["a"]}])

    def test_unmatched_drop_keeps_empty_candidates(self):
        drops = [{"market": "0xm1", "amount": 777}]
        self.assertEqual(tc.match_rewards(drops, []),
                         [{"market": "0xm1", "amount": 777, "candidates": []}])


if __name__ == "__main__":
    unittest.main()
