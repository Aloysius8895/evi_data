"""Tests for scripts/news_radar.py (no network: the GDELT lookup is injected).

Run from dephi_agent/scripts:  ../.venv/Scripts/python.exe -I -m unittest discover -s tests -p "test_news*" -v
"""
import json
import pathlib
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import gdelt  # noqa: E402
import news_radar as nr  # noqa: E402

ENTRIES = [
    {"market": "0x111", "label": "knesset", "query": "Eisenkot government"},
    {"market": "0x222", "label": "riigikogu", "query": "Riigikogu budget"},
]


def a(url, seen="20261129T030000Z", title="Title\nwith  newline", domain="x.com"):
    return {"url": url, "title": title, "seendate": seen, "domain": domain}


class FakeRecent:
    def __init__(self, by_query):
        self.by_query = by_query
        self.calls = []

    def __call__(self, query, minutes):
        self.calls.append((query, minutes))
        r = self.by_query.get(query, [])
        if isinstance(r, Exception):
            raise r
        return r


class PassTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.seen = pathlib.Path(self.tmp.name) / ".radar_seen.json"

    def tearDown(self):
        self.tmp.cleanup()

    def run_pass(self, fake):
        return nr.run_pass(ENTRIES, self.seen, recent=fake, minutes=20, now="2026-11-29T03:20:00Z")

    def test_new_articles_are_printed_once(self):
        fake = FakeRecent({"Eisenkot government": [a("https://x.com/1")]})
        lines, errors = self.run_pass(fake)
        self.assertEqual(lines, ["RADAR 0x111 knesset 2026-11-29T03:00:00Z x.com Title with newline https://x.com/1"])
        self.assertEqual(errors, [])
        lines2, _ = self.run_pass(fake)
        self.assertEqual(lines2, [])

    def test_every_entry_is_queried_with_the_minutes_window(self):
        fake = FakeRecent({})
        self.run_pass(fake)
        self.assertEqual(fake.calls, [("Eisenkot government", 20), ("Riigikogu budget", 20)])

    def test_seen_urls_survive_between_runs(self):
        self.run_pass(FakeRecent({"Riigikogu budget": [a("https://e.ee/2")]}))
        self.assertIn("https://e.ee/2", json.loads(self.seen.read_text(encoding="utf-8")))

    def test_non_rate_limit_error_does_not_stop_the_others(self):
        fake = FakeRecent({"Eisenkot government": gdelt.GdeltError("HTTP 500 oops"),
                           "Riigikogu budget": [a("https://e.ee/2")]})
        lines, errors = self.run_pass(fake)
        self.assertEqual(len(lines), 1)
        self.assertTrue(errors[0].startswith("RADAR_ERROR 0x111 knesset"))

    def test_rate_limit_stops_the_pass_early(self):
        fake = FakeRecent({"Eisenkot government": gdelt.GdeltError("HTTP 429 rate-limited 2 times"),
                           "Riigikogu budget": [a("https://e.ee/2")]})
        lines, errors = self.run_pass(fake)
        self.assertEqual(len(lines), 0)
        self.assertIn("stopped early", errors[-1])
        self.assertTrue(errors[0].startswith("RADAR_ERROR 0x111 knesset"))
        self.assertIn("429", errors[0])

    def test_old_seen_entries_are_pruned(self):
        self.seen.write_text(json.dumps({"https://old": "2026-11-01T00:00:00Z", "https://new": "2026-11-28T00:00:00Z"}))
        self.run_pass(FakeRecent({}))
        self.assertEqual(set(json.loads(self.seen.read_text(encoding="utf-8"))), {"https://new"})


class KeywordsFileTest(unittest.TestCase):
    def test_seed_file_is_valid(self):
        entries = nr.load_keywords(pathlib.Path(nr.ROOT) / "data" / "radar_keywords.example.json")
        self.assertGreaterEqual(len(entries), 1)
        for e in entries:
            self.assertTrue(e["market"].strip())
            self.assertTrue(e["label"] and " " not in e["label"])
            self.assertTrue(e["query"].strip())


if __name__ == "__main__":
    unittest.main()
