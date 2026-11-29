"""Tests for chess_7p5.py: score, independent-game comparison model, 2013-2024 base rate, Lichess parsing.

Run: python -I -m unittest discover -s tests   (from research/20261210_chess-no-tiebreak)

Expected values are literals worked out by hand or taken from the match records, not recomputed
the way the script does it.
"""
import pathlib
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import chess_7p5 as m  # noqa: E402

EVEN = {"W": (0.25, 0.25), "B": (0.25, 0.25)}  # win 0.25, loss 0.25, draw 0.5 in every game


class Score(unittest.TestCase):
    def test_three_draws_is_level_with_eleven_games_left(self):
        st = m.state(["D", "D", "D"])
        self.assertEqual((st["s"], st["g"], st["lead2"]), (1.5, 1.5, 0))
        self.assertEqual(st["remaining"], list(range(4, 15)))
        self.assertFalse(st["decided"])

    def test_sindarov_win_in_game_4(self):
        st = m.state(m.parse_results("d,d,d,s"))
        self.assertEqual((st["s"], st["g"], st["lead2"]), (2.5, 1.5, 2))

    def test_match_stops_when_a_player_reaches_7p5(self):
        st = m.state(["S"] * 7 + ["D"])  # 7.5 - 0.5 after Game 8
        self.assertTrue(st["decided"])
        self.assertEqual(st["remaining"], [])

    def test_games_after_the_match_is_decided_are_rejected(self):
        with self.assertRaises(ValueError):
            m.state(["S"] * 7 + ["D", "D"])

    def test_bad_letter_is_rejected(self):
        with self.assertRaises(ValueError):
            m.parse_results("D,X")


class NoTiebreakProbability(unittest.TestCase):
    def test_two_games_left_from_level(self):
        # 6-6 after 12: 7-7 needs draw+draw (0.25) or one win each (2 * 0.25 * 0.25 = 0.125)
        res = ["D"] * 12
        self.assertAlmostEqual(m.p_no_tiebreak(m.state(res), EVEN), 1 - 0.375, places=12)

    def test_last_game_from_level_is_one_minus_draw_rate(self):
        # 6.5-6.5 after 13; gap>=50 history is +14 =40 -4 in 58 games, so P(decisive) = 18/58
        res = ["D"] * 13
        self.assertAlmostEqual(m.p_no_tiebreak(m.state(res), m.variant_models()["A_gap50_pooled"]), 18 / 58, places=12)

    def test_one_point_lead_before_last_game_needs_the_trailer_to_win(self):
        # Sindarov 7-6 after 13, Black in Game 14: 7-7 only if he loses (4/58)
        res = ["S"] + ["D"] * 12
        self.assertAlmostEqual(m.p_no_tiebreak(m.state(res), m.variant_models()["A_gap50_pooled"]), 1 - 4 / 58, places=12)

    def test_decided_match_is_certain(self):
        self.assertEqual(m.p_no_tiebreak(m.state(["S"] * 7 + ["D"]), EVEN), 1.0)

    def test_seven_all_after_14_is_zero(self):
        self.assertEqual(m.p_no_tiebreak(m.state(["D"] * 14), EVEN), 0.0)

    def test_after_three_draws_central_model(self):
        # hand calculation (multinomial sum over k wins = k losses in 11 games, p = 14/58, 4/58, 40/58):
        # 0.0168 + 0.0647 + 0.0407 + 0.0066 + 0.0003 = 0.129 -> 0.871
        v = m.variants(m.state(["D", "D", "D"]))
        self.assertAlmostEqual(v["A_gap50_pooled"], 0.871, delta=0.002)

    def test_gukesh_win_gives_lower_value_than_sindarov_win(self):
        # the higher-rated player is expected to catch up, so a Gukesh lead leaves 7-7 more likely
        s = m.variants(m.state(["D", "D", "D", "S"]))["A_gap50_pooled"]
        g = m.variants(m.state(["D", "D", "D", "G"]))["A_gap50_pooled"]
        self.assertGreater(s, g + 0.10)

    def test_equal_strength_reference_is_symmetric(self):
        s = m.variants(m.state(["D", "D", "D", "S"]))["E_equal_strength_ref"]
        g = m.variants(m.state(["D", "D", "D", "G"]))["E_equal_strength_ref"]
        self.assertAlmostEqual(s, g, places=12)


class EarlyFinish(unittest.TestCase):
    def test_two_point_lead_after_12_ends_in_13_unless_leader_loses(self):
        # Sindarov 7-5 after 12, White in Game 13: he has 7.5+ after Game 13 unless he loses (4/58)
        res = ["S", "S"] + ["D"] * 10
        self.assertAlmostEqual(m.p_early_finish(m.state(res), m.variant_models()["A_gap50_pooled"]), 54 / 58, places=12)

    def test_level_after_12_cannot_end_before_game_14(self):
        self.assertAlmostEqual(m.p_early_finish(m.state(["D"] * 12), EVEN), 0.0, places=12)


class BaseRate(unittest.TestCase):
    def setUp(self):
        self.br = m.base_rate()

    def test_scheduled_lengths(self):
        sched = {r["match"]: r["scheduled"] for r in self.br["matches"]}
        self.assertEqual(sched, {"2013": 12, "2014": 12, "2016": 12, "2018": 12, "2021": 14, "2023": 14, "2024": 14})

    def test_three_of_seven_went_to_tiebreaks(self):
        self.assertEqual(self.br["tiebreak_years"], ["2016", "2018", "2023"])
        self.assertEqual(self.br["n"], 7)

    def test_split_by_scheduled_length(self):
        self.assertEqual(self.br["by_length"], {12: (2, 4), 14: (2, 3)})  # (decided in classical, matches)

    def test_gap_55_95_matches(self):
        self.assertEqual(self.br["gap50_tiebreak_years"], ["2016"])
        self.assertEqual(self.br["gap50_n"], 5)

    def test_final_scores(self):
        fin = {r["match"]: (r["higher_pts"], r["lower_pts"], r["played"]) for r in self.br["matches"]}
        self.assertEqual(fin["2013"], (6.5, 3.5, 10))
        self.assertEqual(fin["2021"], (7.5, 3.5, 11))
        self.assertEqual(fin["2023"], (7.0, 7.0, 14))

    def test_matches_level_after_game_3(self):
        # 2023 is the only one not level after three games (Nepomniachtchi led 2-1)
        lv = m.same_margin_after(3, 0)
        self.assertEqual([r["match"] for r in lv], ["2013", "2014", "2016", "2018", "2021", "2024"])
        self.assertEqual([r["match"] for r in lv if r["tiebreak"]], ["2016", "2018"])


# The old Yes send rule (decide) and the Yes note template were removed after review_preround.md:
# the No send rule and the No note are tested in test_state_model.py.


class LichessResults(unittest.TestCase):
    # round PGNs saved by the sibling market's tests (Lichess relay of the official feed)
    FIX = HERE.parents[1] / "20261202_chess-wch" / "tests" / "fixtures"
    SEP = "\n\n"

    def _read(self, name):
        return (self.FIX / name).read_text(encoding="utf-8")

    def test_stops_at_first_unfinished_game(self):
        g3 = self._read("lichess_game3.pgn")
        g1 = g3.replace('[Round "3.1"]', '[Round "1.1"]')
        tour = self.SEP.join([g1, self._read("lichess_game2.pgn"), g3, self._read("lichess_game4_unstarted.pgn")])
        self.assertEqual(m.results_from_lichess(tour), ["D", "D", "D"])

    def test_gap_in_rounds_ends_the_list(self):
        self.assertEqual(m.results_from_lichess(self._read("lichess_game3.pgn")), [])

    def test_decisive_game_4_with_gukesh_white(self):
        g3 = self._read("lichess_game3.pgn")
        g1, g2 = g3.replace('"3.1"', '"1.1"'), g3.replace('"3.1"', '"2.1"')
        g4 = self._read("lichess_game4_unstarted.pgn").replace('[Result "*"]', '[Result "1-0"]')
        self.assertEqual(m.results_from_lichess(self.SEP.join([g1, g2, g3, g4])), ["D", "D", "D", "G"])


if __name__ == "__main__":
    unittest.main()
