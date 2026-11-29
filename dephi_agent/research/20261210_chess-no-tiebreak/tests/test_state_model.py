"""Tests for state_model.py (score-state model, 13 title matches 2000-2024) and the No send rule in chess_7p5.py.

Run: python -I -m unittest discover -s tests   (from research/20261210_chess-no-tiebreak)

Expected values are the reviewer's hand cases and counts (review_preround.md sections 1 and 4.3) or hand
calculations written out below, not recomputed the way the module does it.
"""
import csv
import pathlib
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import build_history_2000_2012 as bh  # noqa: E402
import chess_7p5 as m  # noqa: E402
import state_model as sm  # noqa: E402

def _new_rows():
    with (HERE.parent / "sources" / "wch_2000_2012_classical_games.csv").open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


BANNED = ("judge", "should", "please", "mispriced", "clearly", "we believe", "underprice", "forecaster")


class HistoryData(unittest.TestCase):
    def test_new_csv_has_the_six_matches(self):
        rows = _new_rows()
        per = {}
        for r in rows:
            per[r["match"]] = per.get(r["match"], 0) + 1
        self.assertEqual(per, {"2000": 15, "2004": 14, "2006": 12, "2008": 11, "2010": 12, "2012": 12})
        self.assertTrue(all("oldid=" in r["source"] for r in rows))

    def test_forfeit_is_flagged(self):
        rows = _new_rows()
        g5 = [r for r in rows if r["match"] == "2006" and r["game"] == "5"][0]
        self.assertIn("forfeit", g5["note"])
        self.assertEqual((g5["higher_rated"], g5["higher_score"]), ("Topalov", "1"))
        self.assertEqual(sum("forfeit" in r["note"] for r in rows), 1)

    def test_transcription_matches_saved_wikitext(self):
        for y in bh.M:
            bh.check(y)   # raises on any cell mismatch

    def test_combined_history_is_13_matches_160_games(self):
        rows = sm.history()
        self.assertEqual(len(rows), 160)
        self.assertEqual(sorted({r["match"] for r in rows}),
                         ["2000", "2004", "2006", "2008", "2010", "2012", "2013", "2014", "2016", "2018", "2021", "2023", "2024"])

    def test_wins_listed_by_the_reviewer(self):
        # review_preround.md section 1: per-match decisive games
        def wins(year, who):
            return [int(r["game"]) for r in sm.history() if r["match"] == year and
                    r["higher_score"] == (1.0 if who == "hi" else 0.0)]
        self.assertEqual(wins("2000", "lo"), [2, 10])
        self.assertEqual((wins("2004", "hi"), wins("2004", "lo")), ([1, 14], [5, 8]))
        self.assertEqual((wins("2006", "lo"), wins("2006", "hi")), ([1, 2, 10], [5, 8, 9]))
        self.assertEqual((wins("2008", "hi"), wins("2008", "lo")), ([3, 5, 6], [10]))
        self.assertEqual((wins("2010", "hi"), wins("2010", "lo")), ([1, 8], [2, 4, 12]))
        self.assertEqual((wins("2012", "lo"), wins("2012", "hi")), ([7], [8]))


class MatchRecord(unittest.TestCase):
    def test_six_level_matches_with_scores(self):
        lv = [(x["match"], x["higher_pts"], x["lower_pts"]) for x in sm.match_table() if x["level"]]
        self.assertEqual(lv, [("2004", 7, 7), ("2006", 6, 6), ("2012", 6, 6), ("2016", 6, 6), ("2018", 6, 6), ("2023", 7, 7)])

    def test_three_of_eight_gap50_level(self):
        big = [x for x in sm.match_table() if x["gap"] >= 50]
        self.assertEqual(len(big), 8)
        self.assertEqual([x["match"] for x in big if x["level"]], ["2006", "2012", "2016"])

    def test_catch_ups_14_of_19(self):
        c = sm.catch_ups()
        self.assertEqual((c["leads"], c["levelled"]), (19, 14))
        self.assertEqual((c["leads_incl_last_game"], c["levelled_incl_last_game"]), (21, 14))
        self.assertEqual(sorted(c["last_game_leads"]), [("2010", 12), ("2024", 14)])

    def test_trailing_player_wins_16_leader_10(self):
        t = sm.lead_games()
        self.assertEqual((t["games"], t["trailer_wins"], t["leader_wins"], t["draws"]), (74, 16, 10, 48))

    def test_state_counts_of_the_higher_rated_player(self):
        c = sm.state_counts(sm.history())
        self.assertEqual(c["level"], (13, 65, 8))      # (win, draw, loss) of the higher-rated player
        self.assertEqual(c["higher"], (8, 22, 9))
        self.assertEqual(c["lower"], (7, 26, 2))


class StateModel(unittest.TestCase):
    def setUp(self):
        self.f = sm.fit("S13")

    def test_level_after_12_two_games_left(self):
        # P(level) = d0^2 + w0 * l(higher ahead) + l0 * w(lower ahead)
        #          = (65/86)^2 + (13/86)(9/39) + (8/86)(7/35) = 0.57126 + 0.03488 + 0.01860 = 0.62475
        self.assertAlmostEqual(sm.p_yes(0, 2, self.f), 0.3753, places=4)
        self.assertAlmostEqual(sm.p_yes(0, 2, self.f), 1 - ((65 / 86) ** 2 + 13 / 86 * 9 / 39 + 8 / 86 * 7 / 35), places=12)

    def test_level_now_eleven_left(self):
        self.assertAlmostEqual(sm.p_yes(0, 11, self.f), 0.640, delta=0.0006)

    def test_last_game_from_level(self):
        self.assertAlmostEqual(sm.p_yes(0, 1, self.f), 21 / 86, places=12)

    def test_one_point_lead_before_last_game(self):
        # higher-rated ahead by one, one game left: level only if he loses (9/39)
        self.assertAlmostEqual(sm.p_yes(2, 1, self.f), 1 - 9 / 39, places=12)
        self.assertAlmostEqual(sm.p_yes(-2, 1, self.f), 1 - 7 / 35, places=12)

    def test_game4_cases_from_the_review(self):
        self.assertAlmostEqual(sm.p_yes(2, 10, self.f), 0.697, delta=0.0006)
        self.assertAlmostEqual(sm.p_yes(0, 10, self.f), 0.630, delta=0.0006)
        self.assertAlmostEqual(sm.p_yes(-2, 10, self.f), 0.627, delta=0.0006)

    def test_variants_from_the_review(self):
        v = sm.variants(0, 11)
        self.assertAlmostEqual(v["S13"], 0.640, delta=0.0006)
        self.assertAlmostEqual(v["S8_gap50"], 0.701, delta=0.0006)
        self.assertAlmostEqual(v["S12_drop2000"], 0.596, delta=0.0006)

    def test_gap50_variant_uses_eight_matches(self):
        c = sm.state_counts(sm.history(min_gap=50))
        self.assertEqual(sum(sum(x) for x in c.values()), 15 + 12 + 12 + 10 + 11 + 12 + 11 + 14)

    def test_ahead_after_matches_level_complement(self):
        a, lv = sm.p_ahead_level(0, 5, self.f)
        self.assertAlmostEqual(1 - lv, sm.p_yes(0, 5, self.f), places=12)
        self.assertTrue(0 < a < 1 - lv)


class Backtest(unittest.TestCase):
    def test_independent_model_expected_level(self):
        b = sm.backtest_independent()
        self.assertAlmostEqual(b["expected"], 1.91, delta=0.006)
        self.assertEqual(b["observed"], 6)
        self.assertAlmostEqual(b["p_at_least_observed"], 0.0062, delta=0.0003)

    def test_state_model_expected_level(self):
        self.assertAlmostEqual(sm.backtest_state()["expected"], 4.49, delta=0.006)

    def test_poisson_binomial(self):
        self.assertAlmostEqual(sm.p_at_least([0.5, 0.5], 1), 0.75, places=12)
        self.assertAlmostEqual(sm.p_at_least([0.1, 0.2, 0.3], 3), 0.006, places=12)


class SendRuleNo(unittest.TestCase):
    V = {"S13": 0.630, "S8_gap50": 0.684, "S12_drop2000": 0.585}

    def test_price_far_above_all_sends_no(self):
        ok, why = m.decide_no(self.V, 0.75, lead2=0)
        self.assertTrue(ok)
        self.assertIn("SEND No", m.verdict_line(ok))

    def test_edge_below_010_blocks(self):
        self.assertFalse(m.decide_no(self.V, 0.72, lead2=0)[0])   # 0.72 - 0.63 = 0.09

    def test_price_below_a_variant_blocks(self):
        v = dict(self.V, S8_gap50=0.76)
        self.assertFalse(m.decide_no(v, 0.75, lead2=0)[0])

    def test_price_below_centre_never_sends_yes(self):
        ok, why = m.decide_no(self.V, 0.40, lead2=0)
        self.assertFalse(ok)
        self.assertNotIn("SEND Yes", m.verdict_line(ok))
        self.assertIn("Yes is never sent", why)

    def test_sindarov_lead_needs_085(self):
        v = {"S13": 0.697, "S8_gap50": 0.827, "S12_drop2000": 0.670}
        self.assertFalse(m.decide_no(v, 0.84, lead2=2)[0])         # meets the base rule, below the 0.85 extra bar
        self.assertTrue(m.decide_no(v, 0.86, lead2=2)[0])

    def test_verdict_line_never_says_yes(self):
        for ok in (True, False):
            self.assertNotIn("Yes", m.verdict_line(ok))


class NoNote(unittest.TestCase):
    def setUp(self):
        self.txt = m.build_note(["D", "D", "D", "G"], fide_line="Round 4 · Gukesh D (White) v Javokhir Sindarov (Black) · 1–0",
                                fide_read="2026-11-28T18:40:00Z", finished="2026-11-28T18:21:07Z")

    def test_first_sentence_is_the_catch_up_record(self):
        first = self.txt.split(". ")[0]
        self.assertIn("19 times", first)
        self.assertIn("14 of those leads were later levelled", first)
        self.assertTrue(self.txt.startswith("In the 13 classical World Championship title matches from 2000 to 2024"))

    def test_trailer_and_leader_wins(self):
        self.assertIn("the trailing player won 16 and the leader 10", self.txt)

    def test_level_matches_years_and_scores(self):
        self.assertIn("2004 7-7, 2006 6-6, 2012 6-6, 2016 6-6, 2018 6-6, 2023 7-7", self.txt)
        self.assertIn("3 of the 8 with a rating gap of 50 or more (2006, 2012, 2016)", self.txt)

    def test_quotes(self):
        self.assertIn("play stops the moment that score is reached — a match can therefore end before game fourteen", self.txt)
        self.assertIn('"summed across all completed games up to and including Game 14"', self.txt)

    def test_score_and_state_values(self):
        self.assertIn("Gukesh leads Sindarov 2.5-1.5", self.txt)
        self.assertIn("P(7-7 after Game 14) = 0.373", self.txt)
        self.assertIn("1.91 level finishes", self.txt)
        self.assertIn("0.006", self.txt)

    def test_direction_is_no(self):
        self.assertIn('It points toward "No, tiebreaks required".', self.txt)
        self.assertNotIn("Yes, no tiebreak needed\".", self.txt.replace('"No, tiebreaks required".', ""))

    def test_four_parts_in_order_and_no_placeholders(self):
        i = [self.txt.index(k) for k in ("Source:", "Relevance:", "Working:")]
        self.assertEqual(i, sorted(i))
        self.assertNotIn("<", self.txt)
        self.assertNotIn("{", self.txt)

    def test_does_not_address_the_reader(self):
        low = self.txt.lower()
        for w in BANNED:
            self.assertNotIn(w, low)

    def test_length(self):
        self.assertLess(len(self.txt), 2600)

    def test_level_score_sentence(self):
        txt = m.build_note(["D", "D", "D", "D"])
        self.assertIn("the score is level at 2-2", txt)
        self.assertIn("<FIDE_LINE>", txt)


class Attachment(unittest.TestCase):
    def test_csv_has_160_history_rows_and_state_table(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "a.csv"
            m.write_csv(p, ["D", "D", "D", "G"])
            with p.open(encoding="utf-8") as fh:
                rows = list(csv.reader(fh))
        sec = [r[0] for r in rows[1:]]
        self.assertEqual(sec.count("history"), 160)
        self.assertIn("state_model", sec)
        self.assertIn("independent_comparison", sec)
        self.assertLess(sec.index("2026_rule"), 20)
        self.assertTrue(all("oldid=" in r[4] for r in rows[1:] if r[0] == "history"))


if __name__ == "__main__":
    unittest.main()
