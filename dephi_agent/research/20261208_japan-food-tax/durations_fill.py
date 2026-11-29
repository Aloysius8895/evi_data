"""Meeting durations of the House of Councillors 消費税・支援金法案に関する特別委員会, from the official minutes (NDL Diet record API).

Usage:  python -I durations_fill.py
Writes: committee_durations.csv (one row per meeting, with source URL) and prints the calendar calculation.
Rows whose minutes are not yet in the NDL database are written with status=NOT_YET_PUBLISHED.

Minutes record times like 「午後一時開会」「午後三時二十分休憩」「午後四時再開」「午後五時三十一分散会」.
Net sitting time = (散会 - 開会) - sum(再開 - 休憩).
"""
import csv, io, json, os, re, sys, urllib.parse, urllib.request, datetime as dt

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
API = "https://kokkai.ndl.go.jp/api/meeting?"
UA = {"User-Agent": "Mozilla/5.0 (research client)"}
# date, kind, scheduled start (from 参議院公報 委員会日程; ni1100442.htm / ko110…)
MEETINGS = [
    ("2026-11-13", "questioning (PM attended), 第2回", "13:00"),
    ("2026-11-16", "questioning, 第3回", "13:00"),
    ("2026-11-18", "questioning, 第4回", "10:00"),
    ("2026-11-19", "questioning, 第5回", "15:00"),
    ("2026-11-24", "central public hearing (公聴会 第1回)", "13:00"),
]
# 11-20 local hearing (Aomori) is a 委員派遣; it has no separate NDL minutes, its report is entered in a later meeting.
KN = {"〇": 0, "零": 0, "一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}


def kanji_num(s):
    if not s:
        return 0
    if "十" in s:
        a, _, b = s.partition("十")
        return (KN[a] if a else 1) * 10 + (KN[b] if b else 0)
    return KN[s]


def parse_time(ampm, h, m):
    hh = kanji_num(h) % 12 + (12 if ampm == "午後" else 0)
    return hh * 60 + kanji_num(m)


def fetch(date):
    q = urllib.parse.urlencode({"nameOfMeeting": "消費税・支援金法案", "from": date, "until": date, "recordPacking": "json", "maximumRecords": "10"})
    d = json.loads(urllib.request.urlopen(urllib.request.Request(API + q, headers=UA), timeout=60).read().decode("utf-8"))
    return [m for m in d.get("meetingRecord", []) if "消費税・支援金" in m.get("nameOfMeeting", "") and m.get("date") == date and m.get("nameOfHouse") == "参議院"]


def main():
    rows = []
    pat = re.compile(r"(午[前後])([一二三四五六七八九十〇]+)時(?:([一二三四五六七八九十〇]+)分)?(開会|散会|休憩|再開)")
    for date, kind, sched in MEETINGS:
        try:
            recs = fetch(date)
        except Exception as e:
            recs = []
            print("ERR", date, e)
        if not recs:
            rows.append(dict(date=date, kind=kind, scheduled_start=sched, opened="", closed="", recess_min="", net_hours="", status="NOT_YET_PUBLISHED", source="https://kokkai.ndl.go.jp/api/meeting?nameOfMeeting=消費税・支援金法案&from=%s&until=%s" % (date, date)))
            continue
        for m in recs:
            txt = "\n".join(s["speech"] for s in m.get("speechRecord", []))
            ev = [(e, parse_time(a, h, mi)) for a, h, mi, e in pat.findall(txt)]
            op = next((t for e, t in ev if e == "開会"), None)
            cl = next((t for e, t in reversed(ev) if e == "散会"), None)
            rec, last = 0, None
            for e, t in ev:
                if e == "休憩":
                    last = t
                elif e == "再開" and last is not None:
                    rec += t - last; last = None
            net = (cl - op - rec) / 60 if op is not None and cl is not None else None
            fmt = lambda t: "%02d:%02d" % divmod(t, 60) if t is not None else ""
            rows.append(dict(date=date, kind=kind + " | " + m["nameOfMeeting"] + " " + m["issue"], scheduled_start=sched, opened=fmt(op), closed=fmt(cl), recess_min=rec, net_hours=round(net, 2) if net is not None else "", status="OK" if net is not None else "PARSE_FAIL", source=m.get("meetingURL", "")))
    with open(os.path.join(HERE, "committee_durations.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    for r in rows:
        print(r)
    q = [r for r in rows if r["kind"].startswith("questioning")]
    if any(r["status"] != "OK" for r in q):
        print("\nINCOMPLETE: %d of %d questioning meetings published. Do not use the calculation yet." % (sum(r["status"] == "OK" for r in q), len(q)))
        return
    total = sum(float(r["net_hours"]) for r in q)
    pace = total / len(q)
    need = max(0.0, 30.0 - total)
    days = [dt.date(2026, 11, 30) + dt.timedelta(d) for d in range(10)]
    wk = [d for d in days if d.weekday() < 5 and d <= dt.date(2026, 12, 9)]
    print("\nQuestioning total (net, from minutes): %.2f h over %d meetings; average %.2f h/meeting" % (total, len(q), pace))
    print("Hours still needed to reach 30 h: %.2f" % need)
    for label, per in (("full day 7h", 7.0), ("full day 6h", 6.0), ("past pace", pace)):
        n = -(-need // per) if need > 0 else 0
        last_q = wk[int(n) - 1] if 0 < n <= len(wk) else None
        print("  %-12s -> %d meetings; if held on consecutive weekdays from 11-30, last questioning day = %s; weekdays left in window after it = %s" % (
            label, n, last_q, [d.isoformat() for d in wk if last_q and d > last_q]))
    print("Weekdays 11-30..12-09:", [d.isoformat() for d in wk])


if __name__ == "__main__":
    main()
