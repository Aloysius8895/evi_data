"""Tests for scripts/novelty_check.py (no network: the GDELT lookup is injected; readings go to a temp file).

Run from dephi_agent/scripts:  ../.venv/Scripts/python.exe -I -m unittest discover -s tests -p "test_novelty*" -v
"""
import json
import pathlib
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import gdelt  # noqa: E402
import novelty_check as nc  # noqa: E402

M = "0xaaa"
DROPS = [{"window_start": "2026-11-27T20:00:00Z", "window_end": "2026-11-27T20:15:00Z", "market": M}]
POTS = ("2026-11-27T10:00:00Z", 20.0, "2026-11-28T10:00:00Z", 19.5)  # first_poll, first_pot, last_poll, last_pot
NEVER = (None, None, None, None)


def news(n, first="2026-11-27T08:00:00Z"):
    """Fake gdelt.first_seen that returns n articles and records what it was asked."""
    calls = []

    def f(query, start, end):
        calls.append((query, start, end))
        return (first if n else None), n, [(first, "x.com", "t", "u")][:n]

    f.calls = calls
    return f


def broken(query, start, end):
    raise gdelt.GdeltError("HTTP 429 rate-limited 4 times, giving up")


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.readings = pathlib.Path(self.tmp.name) / "readings.json"

    def tearDown(self):
        self.tmp.cleanup()

    def ev(self, published="2026-11-28T12:00:00Z", market=M, drops=DROPS, pots=POTS, **kw):
        kw.setdefault("first_seen", news(0))
        return nc.evaluate(market, published, drops=drops, pots=pots, readings_path=self.readings,
                           now="2026-11-29T03:00:00Z", **kw)


class FreshnessOnlyTest(Base):
    def test_fresh_alone_is_new(self):
        self.assertEqual(self.ev()["status"], "NEW")

    def test_stale_is_known(self):
        self.assertEqual(self.ev(published="2026-11-27T19:00:00Z")["status"], "KNOWN")

    def test_published_inside_claim_window_is_unsure(self):
        self.assertEqual(self.ev(published="2026-11-27T20:05:00Z")["status"], "UNSURE")

    def test_gdelt_not_called_without_query(self):
        f = news(5)
        self.ev(first_seen=f)
        self.assertEqual(f.calls, [])


class NewsTest(Base):
    def test_two_articles_before_last_claim_is_known(self):
        v = self.ev(query="Eisenkot government", first_seen=news(2))
        self.assertEqual(v["status"], "KNOWN")
        self.assertIn("news=KNOWN", v["line"])

    def test_one_article_before_last_claim_is_unsure(self):
        self.assertEqual(self.ev(query="Eisenkot government", first_seen=news(1))["status"], "UNSURE")

    def test_no_articles_is_new(self):
        v = self.ev(query="Eisenkot government", first_seen=news(0))
        self.assertEqual(v["status"], "NEW")
        self.assertIn("news=OK", v["line"])

    def test_news_window_ends_at_last_claim_end(self):
        f = news(0)
        self.ev(query="Eisenkot government", first_seen=f)
        self.assertEqual(f.calls[0][0], "Eisenkot government")
        self.assertEqual(f.calls[0][2], "2026-11-27T20:15:00Z")

    def test_never_claimed_market_window_ends_at_published(self):
        f = news(0)
        v = self.ev(market="0xccc", pots=NEVER, query="Eisenkot government", first_seen=f)
        self.assertEqual(f.calls[0][2], "2026-11-28T12:00:00Z")
        self.assertEqual(v["status"], "NEW")

    def test_window_start_stays_inside_gdelt_three_month_coverage(self):
        f = news(0)
        self.ev(query="Eisenkot government", first_seen=f)
        self.assertGreaterEqual(f.calls[0][1], "2026-09-01T00:00:00Z")
        self.assertLess(f.calls[0][1], f.calls[0][2])

    def test_news_since_overrides_window_start(self):
        f = news(0)
        self.ev(query="Eisenkot government", first_seen=f, news_since="2026-11-25T00:00:00Z")
        self.assertEqual(f.calls[0][1], "2026-11-25T00:00:00Z")

    def test_gdelt_error_is_skipped_not_known(self):
        v = self.ev(query="Eisenkot government", first_seen=broken)
        self.assertEqual(v["status"], "NEW")
        self.assertIn("news=SKIPPED", v["line"])
        self.assertIn("429", v["line"])

    def test_stale_wins_even_without_news(self):
        self.assertEqual(self.ev(published="2026-11-27T19:00:00Z", query="q w e", first_seen=news(0))["status"], "KNOWN")


class ChangeTest(Base):
    def stored(self):
        return json.loads(self.readings.read_text(encoding="utf-8"))

    def test_first_reading_is_recorded_and_new(self):
        v = self.ev(value="2.8", key="cpi_yoy")
        self.assertEqual(v["status"], "NEW")
        self.assertEqual(self.stored(), {M: {"cpi_yoy": [{"value": "2.8", "at": "2026-11-28T12:00:00Z"}]}})

    def test_same_value_as_last_reading_is_known(self):
        self.ev(value="2.8", key="cpi_yoy", published="2026-11-28T11:00:00Z")
        v = self.ev(value="2.8", key="cpi_yoy", published="2026-11-28T12:00:00Z")
        self.assertEqual(v["status"], "KNOWN")
        self.assertIn("change=KNOWN", v["line"])

    def test_numeric_formatting_does_not_hide_equality(self):
        self.ev(value="2.80", key="cpi_yoy", published="2026-11-28T11:00:00Z")
        self.assertEqual(self.ev(value="2.8", key="cpi_yoy", published="2026-11-28T12:00:00Z")["status"], "KNOWN")

    def test_changed_value_is_recorded_and_new(self):
        self.ev(value="2.8", key="cpi_yoy", published="2026-11-28T11:00:00Z")
        v = self.ev(value="2.9", key="cpi_yoy", published="2026-11-28T12:00:00Z")
        self.assertEqual(v["status"], "NEW")
        self.assertEqual([r["value"] for r in self.stored()[M]["cpi_yoy"]], ["2.8", "2.9"])

    def test_rerunning_the_same_reading_is_not_a_repeat(self):
        # a dry run followed by the real run must not turn into "no change"
        self.ev(value="2.9", key="cpi_yoy")
        v = self.ev(value="2.9", key="cpi_yoy")
        self.assertEqual(v["status"], "NEW")
        self.assertEqual(len(self.stored()[M]["cpi_yoy"]), 1)

    def test_keys_and_markets_are_separate(self):
        self.ev(value="2.8", key="cpi_yoy", published="2026-11-28T11:00:00Z")
        self.assertEqual(self.ev(value="2.8", key="core_yoy", published="2026-11-28T12:00:00Z")["status"], "NEW")
        self.assertEqual(self.ev(value="2.8", key="cpi_yoy", market="0xccc", pots=NEVER,
                                 published="2026-11-28T12:00:00Z")["status"], "NEW")

    def test_value_without_key_is_ignored(self):
        v = self.ev(value="2.8")
        self.assertEqual(v["status"], "NEW")
        self.assertFalse(self.readings.exists())


class CombineTest(unittest.TestCase):
    def test_rules(self):
        self.assertEqual(nc.combine("FRESH", None, None), "NEW")
        self.assertEqual(nc.combine("FRESH", "SKIPPED", "CHANGED"), "NEW")
        self.assertEqual(nc.combine("FRESH", "OK", "FIRST"), "NEW")
        self.assertEqual(nc.combine("STALE", "OK", None), "KNOWN")
        self.assertEqual(nc.combine("UNSURE", "KNOWN", None), "KNOWN")
        self.assertEqual(nc.combine("FRESH", "OK", "KNOWN"), "KNOWN")
        self.assertEqual(nc.combine("FRESH", "UNSURE", None), "UNSURE")
        self.assertEqual(nc.combine("UNSURE", "OK", None), "UNSURE")


if __name__ == "__main__":
    unittest.main()
