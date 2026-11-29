"""Build the submission CSV from sources/ (run after wiki_count.py forecast and deletions.py).

  python -I build_attachment.py  -> ../../submissions/20261127_wikipedia/wikipedia_count_deletions.csv
"""
import csv
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wiki_count as w  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "sources")
OUT = os.path.join(HERE, "..", "..", "submissions", "20261127_wikipedia", "wikipedia_count_deletions.csv")
BATCH_URL = ("https://en.wikipedia.org/w/api.php?action=query&list=logevents&leaction=delete/delete&leuser=Explicit"
             "&lenamespace=0&lestart=2026-10-22T14:44:00Z&leend=2026-10-20T00:35:00Z&lelimit=500&format=json")
DEL_API = ("https://en.wikipedia.org/w/api.php?action=query&list=logevents&leaction=delete/delete&lenamespace=0"
           "&lestart={d}T23:59:59Z&leend={d}T00:00:00Z&lelimit=500&format=json")


def main():
    rows = []
    for fn in sorted(os.listdir(SRC)):
        if fn.startswith("mainpage_counts") and fn.endswith(".csv"):
            with open(os.path.join(SRC, fn)) as f:
                for r in csv.DictReader(f):
                    t = r["parse_ts"] or r["capture_ts"]
                    if r["articles"] and t >= "20261001":
                        tt = w.ts(t).strftime("%Y-%m-%dT%H:%M:%SZ")
                        rows.append(["article_count", "Main Page NUMBEROFARTICLES (parser-cache time)", tt,
                                     r["articles"], "articles", r["capture_url"]])
    with open(os.path.join(SRC, "siteinfo_log.csv")) as f:
        for r in csv.DictReader(f):
            rows.append(["article_count", "siteinfo API query.statistics.articles", r["read_utc"], r["articles"],
                         "articles", r["url"]])
    rows.sort(key=lambda x: x[2])
    with open(os.path.join(SRC, "deletions_daily.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows.append(["deletions", "all main-namespace deletions", r["date"], r["all_ns0_deletions"], "pages",
                         DEL_API.format(d=r["date"]) + " (paged)"])
            rows.append(["deletions", "of which 'Expired LLMPROD'", r["date"], r["expired_llmprod"], "pages",
                         "same log, comment starts 'Expired [[WP:LLMPROD|LLMPROD]]'"])
    with open(os.path.join(SRC, "deletions_llmprod_2026-10-18_23.csv"), encoding="utf-8") as f:
        cg = [r for r in csv.DictReader(f) if "Carigval.97" in r["ai_noticeboard_cases_cited"]
              and "2026-10-20T00:35" <= r["timestamp"] <= "2026-10-22T14:44"]
    alone = sum(1 for r in cg if "+" not in r["ai_noticeboard_cases_cited"])
    rows.append(["batch", f"Expired-LLMPROD deletions whose summary cites Wikipedia:AI noticeboard/Carigval.97 "
                 f"({alone} cite it alone, {len(cg) - alone} also cite another case), all by admin Explicit",
                 f"{cg[0]['timestamp']} to {cg[-1]['timestamp']}", len(cg), "pages",
                 BATCH_URL + " (page through 'continue' for the full set)"])
    for r in cg:
        rows.append(["batch_entry", r["title"] + " | cites: " + r["ai_noticeboard_cases_cited"] + " | admin "
                     + r["admin"] + " | logid " + r["logid"], r["timestamp"], 1, "page", r["page_log_api_url"]])
    batch_n = len(cg)
    # calculations
    s = w.load_series()
    t_now, n_now = s[-1]
    days_left = (w.TARGET - t_now).total_seconds() / 86400
    req = (w.THRESHOLD - n_now) / days_left

    def pace(t0):
        n0 = w.value_at(s, t0)
        return n0, (n_now - n0) / ((t_now - t0).total_seconds() / 86400)

    t_oct2 = datetime(2026, 10, 2, 0, 0, tzinfo=timezone.utc)
    n2, p2 = pace(t_oct2)
    nb, pb = pace(w.BATCH_END)
    calc = [
        ("required pace", f"(7,275,500 - {n_now}) / {days_left:.2f} days", f"{req:.1f}"),
        ("pace incl. batch", f"({n_now} - {n2:.0f}) / days from 2026-10-02T00:00Z", f"{p2:.1f}"),
        ("pace incl. batch with the batch added back",
         f"({n_now} - {n2:.0f} + {batch_n}) / days from 2026-10-02T00:00Z",
         f"{(n_now - n2 + batch_n) / ((t_now - t_oct2).total_seconds() / 86400):.1f}"),
        ("pace since batch", f"({n_now} - {nb:.0f}) / days from 2026-10-23T01:01Z", f"{pb:.1f}"),
        ("last 7 days pace", f"({n_now} - count 7 days earlier) / 7",
         f"{(n_now - w.value_at(s, t_now - __import__('datetime').timedelta(days=7))) / 7:.1f}"),
        ("projection at post-batch pace", f"{n_now} + {pb:.1f} x {days_left:.2f}", f"{n_now + pb * days_left:.0f}"),
    ]
    for name, formula, val in calc:
        rows.append(["calc", name + ": " + formula, t_now.strftime("%Y-%m-%dT%H:%M:%SZ"), val, "", "computed"])
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["section", "item", "period_utc", "value", "unit", "source"])
        wr.writerows(rows)
    for r in rows[-5:]:
        print(r)
    print(len(rows), "rows ->", os.path.abspath(OUT))


if __name__ == "__main__":
    main()
