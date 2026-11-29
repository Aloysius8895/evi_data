"""Tests for scripts/gdelt.py (no network: a fake HTTP getter, clock and sleep are injected).

Run from dephi_agent/scripts:  ../.venv/Scripts/python.exe -I -m unittest discover -s tests -p "test_gdelt*" -v
"""
import json
import pathlib
import sys
import tempfile
import unittest
import urllib.parse

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import gdelt  # noqa: E402

RATE_TEXT = "Please limit requests to one every 5 seconds or contact kalev.leetaru5@gmail.com for large queries."


def art(seen, domain="example.com", title="t", url=None):
    return {"url": url or f"https://{domain}/{seen}", "title": title, "seendate": seen, "domain": domain,
            "sourcecountry": "X", "language": "English"}


class FakeNet:
    """Replays (status, body) responses; records the URLs asked for, and the fake time of each request."""

    def __init__(self, responses, clock):
        self.responses = list(responses)
        self.urls = []
        self.times = []
        self.clock = clock

    def __call__(self, url):
        self.urls.append(url)
        self.times.append(self.clock.t)
        return self.responses.pop(0)


class Clock:
    def __init__(self, t=1000.0):
        self.t = t
        self.slept = []

    def now(self):
        return self.t

    def sleep(self, s):
        self.slept.append(s)
        self.t += s


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.stamp = pathlib.Path(self.tmp.name) / ".gdelt_last_request"
        self.clock = Clock()

    def tearDown(self):
        self.tmp.cleanup()

    def kw(self, net):
        return dict(get=net, clock=self.clock.now, sleep=self.clock.sleep, stamp=self.stamp)


class FirstSeenTest(Base):
    def test_earliest_seendate_count_and_sample(self):
        body = json.dumps({"articles": [art("20261128T121500Z", "b.com"), art("20261127T090000Z", "a.com", "First"),
                                        art("20261128T130000Z", "c.com")]})
        net = FakeNet([(200, body)], self.clock)
        first, count, sample = gdelt.first_seen("Eisenkot government", "2026-11-20T00:00:00Z", "2026-11-29T00:00:00Z",
                                                **self.kw(net))
        self.assertEqual(first, "2026-11-27T09:00:00Z")
        self.assertEqual(count, 3)
        self.assertEqual(sample[0], ("2026-11-27T09:00:00Z", "a.com", "First", "https://a.com/20261127T090000Z"))
        self.assertEqual(len(sample), 3)

    def test_request_uses_artlist_json_dateasc_and_datetime_window(self):
        net = FakeNet([(200, json.dumps({"articles": []}))], self.clock)
        gdelt.first_seen("Eisenkot government", "2026-11-20T00:00:00Z", "2026-11-29T06:30:00Z", **self.kw(net))
        q = urllib.parse.parse_qs(urllib.parse.urlparse(net.urls[0]).query)
        self.assertEqual(q["query"], ["Eisenkot government"])
        self.assertEqual(q["mode"], ["ArtList"])
        self.assertEqual(q["format"], ["json"])
        self.assertEqual(q["sort"], ["DateAsc"])
        self.assertEqual(q["maxrecords"], ["250"])
        self.assertEqual(q["startdatetime"], ["20261120000000"])
        self.assertEqual(q["enddatetime"], ["20261129063000"])

    def test_sample_is_capped_at_five(self):
        arts = [art(f"2026112{d}T000000Z") for d in range(1, 9)]
        net = FakeNet([(200, json.dumps({"articles": arts}))], self.clock)
        first, count, sample = gdelt.first_seen("x y z", "2026-11-20T00:00:00Z", "2026-11-29T00:00:00Z", **self.kw(net))
        self.assertEqual(count, 8)
        self.assertEqual(len(sample), 5)
        self.assertEqual(first, "2026-11-21T00:00:00Z")

    def test_empty_object_means_no_articles(self):
        net = FakeNet([(200, "{}")], self.clock)
        self.assertEqual(gdelt.first_seen("x y z", "2026-11-20T00:00:00Z", "2026-11-29T00:00:00Z", **self.kw(net)),
                         (None, 0, []))

    def test_empty_body_means_no_articles(self):
        net = FakeNet([(200, "")], self.clock)
        self.assertEqual(gdelt.first_seen("x y z", "2026-11-20T00:00:00Z", "2026-11-29T00:00:00Z", **self.kw(net)),
                         (None, 0, []))

    def test_non_json_body_is_an_error(self):
        net = FakeNet([(200, "The specified phrase is too short.")], self.clock)
        with self.assertRaises(gdelt.GdeltError):
            gdelt.first_seen("Go", "2026-11-20T00:00:00Z", "2026-11-29T00:00:00Z", **self.kw(net))


class RecentTest(Base):
    def test_recent_uses_timespan_minutes_and_returns_articles(self):
        net = FakeNet([(200, json.dumps({"articles": [art("20261129T110000Z")]}))], self.clock)
        arts = gdelt.recent("Riigikogu budget", 20, **self.kw(net))
        q = urllib.parse.parse_qs(urllib.parse.urlparse(net.urls[0]).query)
        self.assertEqual(q["timespan"], ["20min"])
        self.assertNotIn("startdatetime", q)
        self.assertEqual(arts[0]["seendate"], "20261129T110000Z")


class RateLimitTest(Base):
    def test_waits_until_six_seconds_after_last_request_recorded_by_any_process(self):
        self.stamp.write_text(str(self.clock.t - 2.0))  # another process asked 2 s ago
        net = FakeNet([(200, "{}")], self.clock)
        gdelt.recent("a b c", 20, **self.kw(net))
        self.assertAlmostEqual(sum(self.clock.slept), gdelt.MIN_GAP - 2.0, places=3)
        self.assertAlmostEqual(float(self.stamp.read_text()), net.times[0], places=3)

    def test_no_wait_when_last_request_is_old(self):
        self.stamp.write_text(str(self.clock.t - 60))
        net = FakeNet([(200, "{}")], self.clock)
        gdelt.recent("a b c", 20, **self.kw(net))
        self.assertEqual(sum(self.clock.slept), 0)

    def test_two_calls_in_a_row_are_six_seconds_apart(self):
        net = FakeNet([(200, "{}"), (200, "{}")], self.clock)
        gdelt.recent("a b c", 20, **self.kw(net))
        gdelt.recent("a b c", 20, **self.kw(net))
        self.assertGreaterEqual(net.times[1] - net.times[0], gdelt.MIN_GAP)

    def test_429_retries_with_backoff_then_succeeds(self):
        net = FakeNet([(429, RATE_TEXT), (200, json.dumps({"articles": [art("20261129T110000Z")]}))], self.clock)
        arts = gdelt.recent("a b c", 20, **self.kw(net))
        self.assertEqual(len(arts), 1)
        self.assertEqual(len(net.urls), 2)
        self.assertGreaterEqual(net.times[1] - net.times[0], gdelt.BACKOFF[0])

    def test_rate_limit_text_with_status_200_counts_as_429(self):
        net = FakeNet([(200, RATE_TEXT), (200, "{}")], self.clock)
        self.assertEqual(gdelt.recent("a b c", 20, **self.kw(net)), [])
        self.assertEqual(len(net.urls), 2)

    def test_gives_up_after_three_retries_with_clear_error(self):
        n = len(gdelt.BACKOFF) + 1
        net = FakeNet([(429, RATE_TEXT)] * n, self.clock)
        with self.assertRaises(gdelt.GdeltError) as cm:
            gdelt.recent("a b c", 20, **self.kw(net))
        self.assertIn("429", str(cm.exception))
        self.assertEqual(len(net.urls), n)

    def test_other_http_error_is_raised_without_retry(self):
        net = FakeNet([(500, "oops")], self.clock)
        with self.assertRaises(gdelt.GdeltError):
            gdelt.recent("a b c", 20, **self.kw(net))
        self.assertEqual(len(net.urls), 1)


class SeendateTest(unittest.TestCase):
    def test_seendate_to_iso(self):
        self.assertEqual(gdelt.iso("20261128T120000Z"), "2026-11-28T12:00:00Z")


if __name__ == "__main__":
    unittest.main()
