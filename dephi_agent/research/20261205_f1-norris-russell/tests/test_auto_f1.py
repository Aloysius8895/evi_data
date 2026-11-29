"""Tests for auto_f1.py: formula1.com / FIA page parsing, the standings check, the send rule, the note.

Run: python -I -m unittest discover -s tests   (from research/20261205_f1-norris-russell)
Fixtures are saved formula1.com / FIA pages: Las Vegas 2026 race result (Norris P2 18, Russell P9 2),
Qatar race page before the race ("No results available"), drivers' standings 2026-11-28 (both 264),
FIA Qatar documents index 2026-11-28.
"""
import pathlib
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import auto_f1  # noqa: E402

FIX = HERE / "fixtures"
N, R = "Lando Norris", "George Russell"


def read(name):
    return (FIX / name).read_text(encoding="utf-8")


def standings_with(russell, norris):
    """The saved standings page with the two 264 cells (Russell first, then Norris) replaced."""
    h = read("drivers_20261128.html")
    h = h.replace(">264</td>", f">{russell}</td>", 1)
    return h.replace(">264</td>", f">{norris}</td>", 1)


class RaceResult(unittest.TestCase):
    def test_page_without_results_is_None(self):
        self.assertIsNone(auto_f1.parse_race(read("race_qatar_empty.html")))

    def test_las_vegas_positions_and_points(self):
        r = auto_f1.parse_race(read("race_las-vegas.html"))
        self.assertEqual((r[N]["pos"], r[N]["pts"]), ("2", 18))
        self.assertEqual((r[R]["pos"], r[R]["pts"]), ("9", 2))

    def test_not_classified_row(self):
        t = auto_f1.page_text(read("race_las-vegas.html")).replace(
            "9 63 George Russell RUS Mercedes 50 +13.192s 2", "NC 63 George Russell RUS Mercedes 12 DNF 0")
        r = auto_f1.parse_race(t)
        self.assertEqual((r[R]["pos"], r[R]["pts"], r[R]["status"], r[R]["laps"]), ("NC", 0, "DNF", "12"))
        self.assertEqual(r[N]["pos"], "2")

    def test_disqualified_row(self):
        t = auto_f1.page_text(read("race_las-vegas.html")).replace(
            "2 1 Lando Norris NOR McLaren 50 +0.639s 18", "DQ 1 Lando Norris NOR McLaren 50 DSQ 0")
        self.assertEqual(auto_f1.parse_race(t)[N]["pos"], "DQ")

    def test_qatar_grid(self):
        self.assertEqual(auto_f1.grid_positions(read("qatar_grid_text.html")), {N: "3", R: "1"})
        self.assertEqual(auto_f1.latest_grid_file().name, "qatar_starting-grid_2026-11-28T2140.html")

    def test_after_session_argument(self):
        self.assertEqual([auto_f1.pos_arg(p) for p in ("3", "NC", "DQ", "EX")], ["3", "NC", "NC", "NC"])

    def test_points_match_position_scale(self):
        r = auto_f1.parse_race(read("race_las-vegas.html"))
        self.assertTrue(auto_f1.points_consistent(r))
        r[N]["pts"] = 9  # half points, e.g. a shortened race
        self.assertFalse(auto_f1.points_consistent(r))


class Standings(unittest.TestCase):
    def test_saved_standings(self):
        s = auto_f1.parse_standings(read("drivers_20261128.html"))
        self.assertEqual((s[R]["rank"], s[R]["pts"]), (4, 264))
        self.assertEqual((s[N]["rank"], s[N]["pts"]), (5, 264))

    def test_updated_totals_match(self):
        race = {N: {"pos": "2", "pts": 18}, R: {"pos": "9", "pts": 2}}
        s = auto_f1.parse_standings(standings_with(266, 282))
        self.assertEqual(auto_f1.check_standings(s, race)[0], "match")

    def test_not_yet_updated_is_stale(self):
        race = {N: {"pos": "2", "pts": 18}, R: {"pos": "9", "pts": 2}}
        s = auto_f1.parse_standings(read("drivers_20261128.html"))
        self.assertEqual(auto_f1.check_standings(s, race)[0], "stale")

    def test_other_totals_mismatch(self):
        race = {N: {"pos": "2", "pts": 18}, R: {"pos": "9", "pts": 2}}
        s = auto_f1.parse_standings(standings_with(266, 273))
        self.assertEqual(auto_f1.check_standings(s, race)[0], "mismatch")


SESSION_OUT = """After Qatar: Norris 282, Russell 266, gap N-R 16; countback P1..P5 Norris (3, 3, 2, 3, 4) Russell (3, 4, 1, 3, 1)
Russell AD finish -> worst Norris AD finish that gives Yes (None = impossible):
  R 1 -> N 5
  R 2 -> N 8
""" + "".join(f"  R {k} -> N NC\n" for k in range(3, 23)) + """  R NC -> N 22
P(Yes) pool joint_all22: 0.864 (n=22)
P(Yes) pool joint_last8: 0.875 (n=8)
P(Yes) pool independent_all22: 0.907 (n=443)
wrote C:\\x\\sources\\after_qatar_2_9.csv
"""


class AfterSession(unittest.TestCase):
    def test_parse(self):
        a = auto_f1.parse_after_session(SESSION_OUT)
        self.assertEqual((a["tn"], a["tr"]), (282, 266))
        self.assertEqual(a["cn"][:2], (3, 3))
        self.assertEqual(a["cr"][:2], (3, 4))
        self.assertEqual(a["need"][1], 5)
        self.assertEqual(a["need"][3], 99)
        self.assertEqual(a["need"][99], 22)
        self.assertEqual(a["pools"]["joint_last8"], (0.875, 8))
        self.assertTrue(a["csv"].endswith("after_qatar_2_9.csv"))

    def test_impossible_is_None(self):
        a = auto_f1.parse_after_session(SESSION_OUT.replace("R 1 -> N 5", "R 1 -> N None"))
        self.assertIsNone(a["need"][1])


class SendRule(unittest.TestCase):
    def test_mean_of_pools(self):
        d, c = auto_f1.decide({"a": (0.864, 22), "b": (0.875, 8), "c": (0.907, 443)})
        self.assertEqual(d, "Yes")
        self.assertAlmostEqual(c, 0.882, places=3)

    def test_low_is_No(self):
        self.assertEqual(auto_f1.decide({"a": (0.2, 22), "b": (0.5, 8), "c": (0.3, 443)})[0], "No")

    def test_middle_is_not_sent(self):
        # the pre-Qatar pools: 0.515 / 0.766 / 0.481 -> mean 0.587
        self.assertIsNone(auto_f1.decide({"a": (0.515, 21), "b": (0.766, 8), "c": (0.481, 441)})[0])

    def test_boundaries(self):
        self.assertEqual(auto_f1.decide({"a": (0.6, 1)})[0], "Yes")
        self.assertEqual(auto_f1.decide({"a": (0.4, 1)})[0], "No")


class FiaDocs(unittest.TestCase):
    def test_saved_index_titles(self):
        docs = auto_f1.fia_docs(read("fia_qatar_20261128.html"))
        self.assertEqual(len(docs), 25)
        self.assertTrue(any("Infringement - Car 27" in t for _, t in docs))

    def test_cars(self):
        self.assertTrue(auto_f1.mentions_our_cars("Doc 50 - Decision - Car 63 - Causing a collision"))
        self.assertTrue(auto_f1.mentions_our_cars("Doc 51 - Summons - Cars 1 and 81 - Incident"))
        self.assertTrue(auto_f1.mentions_our_cars("Doc 52 - Offence - Cars 12, 63 - Unsafe release"))
        self.assertFalse(auto_f1.mentions_our_cars("Doc 1 - Competition Visa"))
        self.assertFalse(auto_f1.mentions_our_cars("Doc 20 - Infringement - Car 10 - Pit Lane Speeding"))
        self.assertFalse(auto_f1.mentions_our_cars("Doc 53 - Infringement - Car 16 - Track limits"))

    def test_trigger_after_result(self):
        t = "Doc 60 - Decision - Car 1 - Technical infringement"
        self.assertTrue(auto_f1.penalty_trigger(t, after_result=True))
        self.assertFalse(auto_f1.penalty_trigger("Doc 61 - Final Race Classification", after_result=True))
        self.assertFalse(auto_f1.penalty_trigger("Doc 62 - Decision - Car 44 - Collision", after_result=True))

    def test_trigger_during_race_only_for_pending_or_dsq(self):
        self.assertFalse(auto_f1.penalty_trigger("Doc 45 - Infringement - Car 63 - Track limits", after_result=False))
        self.assertTrue(auto_f1.penalty_trigger("Doc 46 - Summons - Car 63 - Unsafe release", after_result=False))
        self.assertTrue(auto_f1.penalty_trigger("Doc 47 - Disqualification - Car 1", after_result=False))


class Note(unittest.TestCase):
    def note(self, **kw):
        a = auto_f1.parse_after_session(SESSION_OUT)
        race = {N: {"pos": "2", "pts": 18, "status": "+0.639s"}, R: {"pos": "9", "pts": 2, "status": "+13.192s"}}
        args = dict(race=race, after=a, direction="Yes", centre=0.882,
                    race_read="2026-11-29T17:41:10Z", standings_read="2026-11-29T17:48:30Z")
        args.update(kw)
        return auto_f1.build_note(**args)

    def test_note_passes_auto_submit_wording_and_size(self):
        n = self.note()
        sys.path.insert(0, str(HERE.parent.parent.parent / "scripts"))
        import auto_submit
        self.assertLessEqual(len(n), 2500)
        self.assertNotIn("<", n)
        self.assertNotIn("{", n)
        self.assertIsNone(auto_submit.BAD_WORDS.search(n))
        self.assertNotIn("TEMPLATE", n)

    def test_note_facts(self):
        n = self.note()
        self.assertIn("Lando Norris P2 (18 pts)", n)
        self.assertIn("George Russell P9 (2 pts)", n)
        self.assertIn("Norris 282 and Russell 266", n)
        self.assertIn("17:41 UTC", n)
        self.assertIn("Russell P1: Norris P5 or better", n)
        self.assertIn("Russell P3-P22: any Norris finish", n)
        self.assertIn("19/22", n)  # 0.864 * 22
        self.assertIn("This points to Yes.", n)
        self.assertEqual(n.count("\n\n"), 3)  # four parts

    def test_not_classified_wording(self):
        a = auto_f1.parse_after_session(SESSION_OUT)
        race = {N: {"pos": "NC", "pts": 0, "status": "DNF", "laps": "12"}, R: {"pos": "9", "pts": 2, "status": "+13.192s"}}
        n = self.note(race=race, after=a)
        self.assertIn("Lando Norris as not classified (DNF after 12 laps, 0 pts)", n)


class Loop(unittest.TestCase):
    """watch() with saved pages served by a fake fetch and a fake clock (75 s per poll)."""

    def run_watch(self, race_pages, standings_pages, fia_pages, until=None):
        import datetime as dt
        clock = [dt.datetime(2026, 11, 29, 17, 30, tzinfo=dt.timezone.utc)]
        calls = {"race": 0, "standings": 0, "fia": 0}
        pages = {"race": race_pages, "standings": standings_pages, "fia": fia_pages}

        def fetch(kind):
            seq = pages[kind]
            page = seq[min(calls[kind], len(seq) - 1)]
            calls[kind] += 1
            return page

        def sleep(s):
            clock[0] += dt.timedelta(seconds=s)
        base = {h for h, _ in auto_f1.fia_docs(read("fia_qatar_20261128.html"))}
        logs = []
        out = auto_f1.watch(fetch, lambda: clock[0], sleep, base, until=until, log=logs.append)
        return out, logs

    def fia_with(self, title):
        return read("fia_qatar_20261128.html").replace(
            "</body>", f'<a href="/system/files/new_doc.pdf">{title}</a></body>')

    def test_happy_path_waits_after_first_result(self):
        empty, lv = read("race_qatar_empty.html"), read("race_las-vegas.html")
        out, logs = self.run_watch([empty, empty, lv], [read("drivers_20261128.html"), standings_with(266, 282)],
                                   [read("fia_qatar_20261128.html")])
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["published"], "2026-11-29T17:32:30Z")  # third poll, 2 x 75 s after 17:30
        self.assertEqual(out["standings_read"], "2026-11-29T17:33:45Z")
        self.assertEqual(out["race"][N]["pos"], "2")

    def test_penalty_doc_after_result_aborts(self):
        lv = read("race_las-vegas.html")
        fia = read("fia_qatar_20261128.html")
        out, _ = self.run_watch([lv], [standings_with(266, 282)],
                                [fia, fia, self.fia_with("Doc 70 - Decision - Car 63 - Technical infringement")])
        self.assertFalse(out["ok"])
        self.assertIn("Car 63", out["reason"])

    def test_other_car_doc_does_not_abort(self):
        lv = read("race_las-vegas.html")
        fia = read("fia_qatar_20261128.html")
        out, _ = self.run_watch([lv], [standings_with(266, 282)],
                                [fia, self.fia_with("Doc 70 - Decision - Car 44 - Collision")])
        self.assertTrue(out["ok"], out)

    def test_standings_never_update_aborts(self):
        out, _ = self.run_watch([read("race_las-vegas.html")], [read("drivers_20261128.html")],
                                [read("fia_qatar_20261128.html")])
        self.assertFalse(out["ok"])
        self.assertIn("standings never", out["reason"])

    def test_changed_result_aborts(self):
        lv = read("race_las-vegas.html")
        changed = auto_f1.page_text(lv).replace("9 63 George Russell RUS Mercedes 50 +13.192s 2",
                                                "8 63 George Russell RUS Mercedes 50 +13.192s 4")
        out, _ = self.run_watch([lv, changed], [standings_with(266, 282)], [read("fia_qatar_20261128.html")])
        self.assertFalse(out["ok"])
        self.assertIn("changed", out["reason"])

    def test_no_result_by_deadline(self):
        import datetime as dt
        out, _ = self.run_watch([read("race_qatar_empty.html")], [read("drivers_20261128.html")],
                                [read("fia_qatar_20261128.html")],
                                until=dt.datetime(2026, 11, 29, 17, 40, tzinfo=dt.timezone.utc))
        self.assertFalse(out["ok"])
        self.assertIn("no Qatar race result", out["reason"])


if __name__ == "__main__":
    unittest.main()
