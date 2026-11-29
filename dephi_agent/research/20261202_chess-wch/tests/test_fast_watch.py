"""Tests for fast_watch.py: Lichess relay parsing and the fast send rule.

Run: python -I -m unittest discover -s tests   (from research/20261202_chess-wch)
"""
import pathlib
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import fast_watch  # noqa: E402

FIX = HERE / "fixtures"


def read(name):
    return (FIX / name).read_text(encoding="utf-8")


class LichessResult(unittest.TestCase):
    def test_finished_draw_is_D(self):
        self.assertEqual(fast_watch.lichess_result(read("lichess_game3.pgn")), "D")

    def test_unstarted_game_is_None(self):
        self.assertIsNone(fast_watch.lichess_result(read("lichess_game4_unstarted.pgn")))

    def test_white_win_with_gukesh_white_is_G(self):
        pgn = read("lichess_game4_unstarted.pgn").replace('[Result "*"]', '[Result "1-0"]')
        self.assertEqual(fast_watch.lichess_result(pgn), "G")

    def test_black_win_with_sindarov_black_is_S(self):
        pgn = read("lichess_game4_unstarted.pgn").replace('[Result "*"]', '[Result "0-1"]')
        self.assertEqual(fast_watch.lichess_result(pgn), "S")


class FideConfirm(unittest.TestCase):
    # rendered worldchampionship.fide.com/game3 (Scrapling fetch, 2026-11-27)
    def test_finished_game_read_from_round_list(self):
        self.assertEqual(fast_watch.fide_round_result(read("fide_game3_rendered.md"), 3), "D")

    def test_unplayed_game_is_None(self):
        self.assertIsNone(fast_watch.fide_round_result(read("fide_game3_rendered.md"), 4))

    def test_decisive_result_maps_by_colour(self):
        md = read("fide_game3_rendered.md").replace(
            "Round 4 · Gukesh D (White) v Javokhir Sindarov (Black) · —",
            "Round 4 · Gukesh D (White) v Javokhir Sindarov (Black) · 0–1")
        self.assertEqual(fast_watch.fide_round_result(md, 4), "S")


class FideLine(unittest.TestCase):
    def test_line_is_quoted_verbatim(self):
        self.assertEqual(fast_watch.fide_round_line(read("fide_game3_rendered.md"), 3),
                         "Round 3 · Javokhir Sindarov (White) v Gukesh D (Black) · ½–½")


class FinishedAt(unittest.TestCase):
    def test_finished_round_time_from_tour_json(self):
        tour = {"rounds": [{"id": "fnmEB1kH", "finished": True, "finishedAt": 1795719055735}]}
        self.assertEqual(fast_watch.finished_at(tour, "fnmEB1kH"), "2026-11-26T18:50:55Z")

    def test_unfinished_round_is_None(self):
        self.assertIsNone(fast_watch.finished_at({"rounds": [{"id": "x"}]}, "x"))


class FastDecision(unittest.TestCase):
    # values from the 2026-11-26 run of chess_prob.py (after Game 3, market 0.63)
    def test_small_edge_still_sends_on_model_side(self):
        self.assertEqual(fast_watch.fast_decision(0.562, 0.63, None), (True, "No"))

    def test_yes_side(self):
        self.assertEqual(fast_watch.fast_decision(0.885, 0.63, None), (True, "Yes"))

    def test_locked_direction_conflict_blocks(self):
        self.assertEqual(fast_watch.fast_decision(0.885, 0.63, "No"), (False, "Yes"))

    def test_locked_direction_match_sends(self):
        self.assertEqual(fast_watch.fast_decision(0.212, 0.63, "No"), (True, "No"))

    def test_no_edge_blocks(self):
        self.assertEqual(fast_watch.fast_decision(0.63, 0.63, None), (False, None))


if __name__ == "__main__":
    unittest.main()
