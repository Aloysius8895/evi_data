"""Tests for scripts/auto_submit.py (the pure gate logic; no network).

Run from dephi_agent/scripts:  ../.venv/Scripts/python.exe -I -m unittest discover -s tests -p "test_auto*" -v
"""
import pathlib
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import auto_submit as a  # noqa: E402

OK = dict(
    market="0xabc", direction="No", locked=None, can_submit=True, remaining=2, left_this_hour=3,
    tier="standard", yield_value=0.003, yield_floor=0.0, freshness="FRESH", note="Fact and date. Game 5 ended in a draw.", n_links=1, n_files=1,
)


def gate(**kw):
    s = dict(OK)
    s.update(kw)
    return a.gate(s)


class GateTest(unittest.TestCase):
    def test_all_good_passes(self):
        self.assertEqual(gate(), (True, "ok"))

    def test_direction_lock_mismatch_aborts(self):
        ok, why = gate(locked="Yes")
        self.assertFalse(ok)
        self.assertIn("direction", why)

    def test_same_direction_lock_passes(self):
        self.assertTrue(gate(locked="No")[0])

    def test_cannot_submit_aborts(self):
        self.assertFalse(gate(can_submit=False)[0])

    def test_no_slots_left_aborts(self):
        self.assertFalse(gate(remaining=0)[0])

    def test_hourly_limit_zero_aborts(self):
        ok, why = gate(left_this_hour=0)
        self.assertFalse(ok)
        self.assertIn("hour", why)

    def test_restricted_tier_aborts(self):
        self.assertFalse(gate(tier="restricted")[0])

    def test_yield_below_a_live_floor_aborts(self):
        ok, why = gate(yield_value=0.003, yield_floor=0.01)
        self.assertFalse(ok)
        self.assertIn("yield", why)

    def test_yield_floor_off_passes(self):
        self.assertTrue(gate(yield_value=0.0, yield_floor=0.0)[0])

    def test_stale_or_unsure_aborts(self):
        self.assertFalse(gate(freshness="STALE")[0])
        self.assertFalse(gate(freshness="UNSURE")[0])

    def test_allow_stale_lets_stale_through(self):
        self.assertTrue(gate(freshness="STALE", allow_stale=True)[0])

    def test_too_many_items_aborts(self):
        self.assertFalse(gate(n_links=2, n_files=1)[0])

    def test_long_note_aborts(self):
        self.assertFalse(gate(note="x" * 8001)[0])

    def test_judge_directed_wording_aborts(self):
        for bad in ["The judge should rate this", "Please resolve Yes", "you should accept"]:
            self.assertFalse(gate(note=bad)[0], bad)

    def test_placeholder_left_aborts(self):
        self.assertFalse(gate(note="Game <N> ended")[0])

    def test_bad_direction_value_aborts(self):
        self.assertFalse(gate(direction="maybe")[0])


class ParseTest(unittest.TestCase):
    def test_parse_json_after_npm_noise(self):
        self.assertEqual(a.parse_json('> noise\n{"a": 1}\n'), {"a": 1})


class NoveltyGateTest(unittest.TestCase):
    def test_novelty_new_passes(self):
        self.assertTrue(gate(freshness="NEW")[0])

    def test_novelty_known_or_unsure_aborts(self):
        self.assertFalse(gate(freshness="KNOWN")[0])
        self.assertFalse(gate(freshness="UNSURE")[0])
        self.assertFalse(gate(freshness="ERROR")[0])


class CheckCmdTest(unittest.TestCase):
    PY = "python"

    def test_without_novelty_options_runs_plain_freshness_check_as_before(self):
        cmd = a.check_cmd("0xabc", "2026-11-29T17:35:42Z", 18.0, py=self.PY)
        self.assertEqual(cmd, [self.PY, "-I", str(a.ROOT / "scripts" / "freshness_check.py"), "--market", "0xabc",
                               "--published", "2026-11-29T17:35:42Z", "--live-pot", "18.0"])

    def test_gdelt_query_switches_to_novelty_check(self):
        cmd = a.check_cmd("0xabc", "2026-11-29T17:35:42Z", 18.0, gdelt_query="Sindarov Gukesh game 6", py=self.PY)
        self.assertEqual(cmd[2], str(a.ROOT / "scripts" / "novelty_check.py"))
        self.assertEqual(cmd[3:9], ["--market", "0xabc", "--published", "2026-11-29T17:35:42Z", "--live-pot", "18.0"])
        self.assertEqual(cmd[cmd.index("--query") + 1], "Sindarov Gukesh game 6")
        self.assertNotIn("--value", cmd)

    def test_value_and_key_switch_to_novelty_check(self):
        cmd = a.check_cmd("0xabc", "2026-11-29T17:35:42Z", 18.0, value="4.5", key="score_gap", py=self.PY)
        self.assertEqual(cmd[2], str(a.ROOT / "scripts" / "novelty_check.py"))
        self.assertEqual(cmd[cmd.index("--value") + 1], "4.5")
        self.assertEqual(cmd[cmd.index("--key") + 1], "score_gap")
        self.assertNotIn("--query", cmd)

    def test_value_without_key_is_refused(self):
        with self.assertRaises(ValueError):
            a.check_cmd("0xabc", "2026-11-29T17:35:42Z", 18.0, value="4.5", py=self.PY)
        with self.assertRaises(ValueError):
            a.check_cmd("0xabc", "2026-11-29T17:35:42Z", 18.0, key="score_gap", py=self.PY)


if __name__ == "__main__":
    unittest.main()
