"""Tests for scripts/watch_sources.py.

Run from dephi_agent/:  .venv/Scripts/python.exe -I -m unittest discover -s scripts/tests -v
Fixtures are raw responses saved by hand (curl, User-Agent evidence-mining-agent/0.1) on
2026-11-27 ~00:25 UTC; the nrp-selector ballot was saved 2026-11-26 for the IETF research.
Expected values were read off those files by hand, not computed by the code under test.
"""
import json
import pathlib
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import watch_sources as ws  # noqa: E402

FIX = HERE / "fixtures"


def raw(name):
    return (FIX / name).read_text(encoding="utf-8")


class ParseIetfBallotTest(unittest.TestCase):
    def test_latest_position_per_ad_on_the_ioam_ballot(self):
        snap = ws.parse_ietf_ballot(raw("ietf_ballot_20261127.json"))
        self.assertEqual(snap["positions"], {
            "Jim Guichard": {"pos": "yes", "time": "2026-11-09T13:13:50Z"},
            "Éric Vyncke": {"pos": "noobj", "time": "2026-11-26T13:21:59Z"},
            "Gunter Van de Velde": {"pos": "noobj", "time": "2026-11-26T14:48:54Z"},
        })

    def test_names_come_from_every_desc_wording_and_last_event_wins(self):
        # nrp-selector: "Position for X has been changed to No Objection from Discuss"
        # and "Ballot discuss text updated for X" events follow the first positions.
        snap = ws.parse_ietf_ballot(raw("ietf_ballot_nrp_selector_20261126.json"))
        self.assertEqual(sorted(snap["positions"]), [
            "Andy Newton", "Charles Eckel", "Christopher Inacio", "Deb Cooley",
            "Gorry Fairhurst", "Gunter Van de Velde", "Jim Guichard", "Ketan Talaulikar",
            "Mahesh Jethanandani", "Mike Bishop", "Mohamed Boucadair", "Roman Danyliw",
            "Tommy Jensen", "Éric Vyncke"])
        self.assertEqual(snap["positions"]["Ketan Talaulikar"],
                         {"pos": "noobj", "time": "2026-06-12T04:20:14Z"})
        self.assertEqual(snap["positions"]["Mohamed Boucadair"],
                         {"pos": "noobj", "time": "2026-05-04T12:25:11Z"})

    def test_ads_holding_discuss_are_listed(self):
        # The same real ballot as it stood on 2026-05-01 (events before that date only).
        full = json.loads(raw("ietf_ballot_nrp_selector_20261126.json"))
        full["objects"] = [o for o in full["objects"] if o["time"] < "2026-05-01"]
        snap = ws.parse_ietf_ballot(json.dumps(full))
        self.assertEqual(snap["discuss"], ["Ketan Talaulikar", "Mahesh Jethanandani",
                                           "Mohamed Boucadair", "Éric Vyncke"])

    def test_no_discuss_on_the_ioam_ballot(self):
        self.assertEqual(ws.parse_ietf_ballot(raw("ietf_ballot_20261127.json"))["discuss"], [])


class ParseBunReleaseTest(unittest.TestCase):
    def test_recent_tags_with_publish_times_and_the_latest_tag(self):
        snap = ws.parse_bun_release(raw("bun_releases_20261127.json"))
        self.assertEqual(snap, {
            "latest": "bun-v1.4.5",
            "releases": {"bun-v1.4.5": "2026-11-19T08:47:28Z",
                         "bun-v1.4.4": "2026-10-22T10:11:32Z",
                         "bun-v1.4.3": "2026-10-10T05:24:54Z",
                         "bun-v1.4.2": "2026-09-05T05:55:48Z",
                         "bun-v1.4.1": "2026-09-04T08:33:19Z"},
        })


class ParseNodeIndexTest(unittest.TestCase):
    def test_latest_versions_and_newest_26x_on_2026_11_27(self):
        snap = ws.parse_node_index(raw("node_index_20261127.json"))
        self.assertEqual(snap, {
            "latest": {"v27.0.0-alpha.0.2.0": "2026-11-25",
                       "v27.0.0-alpha.0.1.1": "2026-11-16",
                       "v27.0.0-alpha.0.1.0": "2026-11-12",
                       "v27.0.0-alpha.0.0.0": "2026-10-29",
                       "v26.13.1": "2026-11-10"},
            "v26_latest": {"version": "v26.13.1", "date": "2026-11-10"},
            "has_v26_14_plus": False,
        })

    def test_v26_14_0_on_top_of_the_real_index_is_flagged(self):
        rows = json.loads(raw("node_index_20261127.json"))
        rows.insert(4, dict(rows[4], version="v26.14.0", date="2026-11-30"))
        snap = ws.parse_node_index(json.dumps(rows))
        self.assertEqual(snap["v26_latest"], {"version": "v26.14.0", "date": "2026-11-30"})
        self.assertTrue(snap["has_v26_14_plus"])


class ParseNodePrTest(unittest.TestCase):
    def test_release_proposal_pr_state(self):
        self.assertEqual(ws.parse_node_pr(raw("node_pr67664_20261127.json")), {
            "state": "open", "merged": False,
            "title": "2026-11-30, Version 26.14.0 'Lithium' (LTS)"})


class ParseKoreaAgendaTest(unittest.TestCase):
    def test_each_plenary_meeting_with_date_time_and_agenda_text(self):
        snap = ws.parse_korea_agenda(raw("korea_agenda_20261127.json"))
        self.assertEqual(snap, {
            "제439-16차(의사일정)": {"date": "2026-12-09", "time": "14:00", "conts": ""},
            "제439-15차(의사일정)": {"date": "2026-12-02", "time": "14:00", "conts": ""},
            "제439-14차(의사일정)": {"date": "2026-12-01", "time": "14:00", "conts": ""},
            "제439-13차(의사일정)": {"date": "2026-11-19", "time": "14:00", "conts": (
                "1. 민주유공자 예우에 관한 법률안(원안, 전재수의원 대표발의)<br>"
                "2. 2026년도 무역보험계약 체결 한도 조정에 대한 동의안(원안, 정부 제출)<br>"
                "3. 2027년도 무역보험계약 체결 한도에 대한 동의안(원안, 정부 제출)<br>"
                "4. 2025회계연도 한국방송공사 결산 승인안(원안, 정부 제출)<br>"
                "5. 2025회계연도 한국교육방송공사 결산 승인안(원안, 정부 제출)<br><br>"
                "※ 사정에 따라 의사일정이 변경될 수 있음.<br>")},
            "제439-12차(의사일정)": {"date": "2026-11-05", "time": "15:00", "conts": (
                "<br>1. 국회의원(김태규) 제명 촉구 결의안(원안, 천준호의원 외 160인)<br>"
                "2. 지방주도성장을 위한 초광역권전략산업특구 특별위원회 구성결의안<br>"
                "3. 윤석열 정권 검찰청, 국가정보원, 감사원 등의 조작수사ㆍ조작기소 등 의혹의 "
                "진상규명을 위한 특별검사 임명 등에 관한 법률안(수정, 천준호의원 대표발의)<br><br>"
                "※ 사정에 따라 의사일정이 변경될 수 있음.<br>")},
        })

    def test_api_error_response_raises_with_its_code(self):
        # Real reply for UNIT_CD=999999: {"RESULT":{"CODE":"INFO-200",...}} and no rows.
        with self.assertRaisesRegex(ValueError, "INFO-200"):
            ws.parse_korea_agenda(raw("korea_agenda_nodata_20261127.json"))


class DiffTest(unittest.TestCase):
    """Snapshots in, human-readable change lines out."""

    def test_first_run_only_sets_a_baseline(self):
        cur = {"positions": {"Jim Guichard": {"pos": "yes", "time": "2026-11-09T13:13:50Z"}}}
        self.assertEqual(ws.diff({}, cur), [])
        self.assertEqual(ws.diff(None, cur), [])

    def test_new_discuss_position_is_spelled_out(self):
        prev = {"positions": {"Jim Guichard": {"pos": "yes", "time": "2026-11-09T13:13:50Z"}},
                "discuss": []}
        cur = {"positions": {"Jim Guichard": {"pos": "yes", "time": "2026-11-09T13:13:50Z"},
                             "Paul Wouters": {"pos": "discuss", "time": "2026-12-01T10:00:00Z"}},
               "discuss": ["Paul Wouters"]}
        self.assertEqual(ws.diff(prev, cur), [
            'positions/Paul Wouters: new {"pos": "discuss", "time": "2026-12-01T10:00:00Z"}',
            'discuss: [] -> ["Paul Wouters"]',
        ])

    def test_changed_and_removed_records_are_reported(self):
        prev = {"제439-15차(의사일정)": {"date": "2026-12-02", "time": "14:00", "conts": ""},
                "제439-16차(의사일정)": {"date": "2026-12-09", "time": "14:00", "conts": ""}}
        cur = {"제439-15차(의사일정)": {"date": "2026-12-02", "time": "10:00", "conts": "1. 법률안"}}
        self.assertEqual(ws.diff(prev, cur), [
            '제439-15차(의사일정)/time: "14:00" -> "10:00"',
            '제439-15차(의사일정)/conts: "" -> "1. 법률안"',
            '제439-16차(의사일정): gone (was {"date": "2026-12-09", "time": "14:00", "conts": ""})',
        ])

    def test_identical_snapshots_give_no_changes(self):
        snap = {"latest": "bun-v1.4.5", "releases": {"bun-v1.4.5": "2026-11-19T08:47:28Z"}}
        self.assertEqual(ws.diff(snap, json.loads(json.dumps(snap))), [])


if __name__ == "__main__":
    unittest.main()
