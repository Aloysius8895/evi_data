"""Base rates for "any IESG DISCUSS on a draft by the end of its telechat day", from Datatracker records.

Usage:
  python -I analyze.py [--api sources/api_retrieved20261126] [--docs sources/docmeta_retrieved20261126.json]
                       [--fetch-docmeta] [--csv out.csv] [--now 2026-11-26T15:22Z]

Inputs (made by fetch_api.py; --fetch-docmeta downloads intended status/group of every cohort draft once):
  positions.json  every ballotpositiondocevent since 2025-03-01
  telechat.json   every telechatdocevent since 2025-01-01
  ballots.json    every ballotdocevent (created_ballot / closed_ballot) since 2024-11-01
  telechatdates.json

Definitions (written before looking at the results):
  * Cohort ballot: an IESG "Approve" ballot (ballottype 4, drafts) created 2025-03-01 or later, whose document was on
    the agenda of a formal telechat D on or after the ballot's creation day. D = the first such telechat. A document
    is "on the agenda of D" when its last scheduling event dated before D 12:00 UTC names telechat date D.
  * The market's clock, mapped onto each ballot: market window opens 2026-11-24 09:08 UTC = D - 8d14h52m (the
    ballot for draft-ietf-mpls-mna-ioam already existed then, so for history we count every DISCUSS from ballot
    creation; a DISCUSS before the window would make no difference here because none exists). Evidence cutoff
    2026-12-02 12:00 UTC = D - 12h. Window end 2026-12-03 20:00 UTC = D + 20h. "Now" 2026-11-26 15:22 UTC =
    D - 6d8h38m.
  * A DISCUSS is any ballot position event whose position is "discuss" (new, changed or text-updated).
  * Cohorts: "current IESG" = telechats 2026-04-02 .. 2026-11-05 (Charles Eckel and Christopher Inacio first
    balloted 2026-03-29/30; the last departing ADs last balloted 2026-03-18). "previous IESG" = telechats
    2025-04-03 .. 2026-03-05.
"""
import csv
import datetime as dt
import json
import os
import sys
import time
import urllib.request
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
UA = "evidence-mining-agent/0.1"
Z = dt.timezone.utc

# Read time of the live ballot. Default = the first read (2026-11-26 15:22 UTC). Pass --now <ISO UTC> to this script
# or to robustness.py (which imports this module) to recompute every "no DISCUSS by the read point" figure for a
# later read; column names and labels follow the offset.
MARKET_D0 = dt.datetime(2026, 12, 3, tzinfo=Z)
READ = dt.datetime.fromisoformat(
    (sys.argv[sys.argv.index("--now") + 1] if "--now" in sys.argv else "2026-11-26T15:22Z").replace("Z", "+00:00"))
OFF = MARKET_D0 - READ
_s = int(OFF.total_seconds())
LABEL = f"D-{_s // 86400}d{(_s % 86400) // 3600}h{(_s % 3600) // 60:02d}m"


def ts(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def tid(uri):
    return uri.rstrip("/").split("/")[-1]


def load(api):
    j = lambda n: json.load(open(os.path.join(api, n + ".json"), encoding="utf-8"))
    return j("positions"), j("telechat"), j("ballots"), j("telechatdates")


def fetch_docmeta(names, path):
    out = {}
    names = sorted(names)
    for i in range(0, len(names), 40):
        chunk = names[i:i + 40]
        url = ("https://datatracker.ietf.org/api/v1/doc/document/?format=json&limit=100&name__in=" + ",".join(chunk))
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=120) as r:
            d = json.loads(r.read().decode("utf-8"))
        for o in d["objects"]:
            out[o["name"]] = {"intended_std_level": o.get("intended_std_level"), "group": o.get("group"),
                              "ad": o.get("ad"), "stream": o.get("stream")}
        time.sleep(1)
    groups = sorted({v["group"] for v in out.values() if v["group"]})
    gmeta = {}
    for g in groups:
        req = urllib.request.Request("https://datatracker.ietf.org" + g + "?format=json", headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=60) as r:
            o = json.loads(r.read().decode("utf-8"))
        gmeta[g] = {"acronym": o.get("acronym"), "parent": o.get("parent"), "type": o.get("type")}
        time.sleep(1)
    parents = sorted({v["parent"] for v in gmeta.values() if v["parent"]})
    for p in parents:
        req = urllib.request.Request("https://datatracker.ietf.org" + p + "?format=json", headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=60) as r:
            o = json.loads(r.read().decode("utf-8"))
        gmeta[p] = {"acronym": o.get("acronym"), "parent": o.get("parent"), "type": o.get("type")}
        time.sleep(1)
    json.dump({"fetched_utc": dt.datetime.now(Z).strftime("%Y-%m-%dT%H:%M:%SZ"), "docs": out, "groups": gmeta},
              open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=0)


def build(P, T, B, TD):
    tdates = sorted({o["date"] for o in TD["objects"]})
    sched = defaultdict(list)  # doc name -> [(time, telechat_date)]
    for o in T["objects"]:
        sched[tid(o["doc"])].append((ts(o["time"]), o.get("telechat_date")))
    for v in sched.values():
        v.sort()

    def on_agenda(doc, d):
        cut = dt.datetime.fromisoformat(d + "T12:00:00+00:00")
        last = None
        for t, td in sched.get(doc, []):
            if t < cut:
                last = td
        return last == d

    created = {}
    for o in B["objects"]:
        if o["type"] == "created_ballot" and o.get("ballot_type", "").endswith("/ballottype/4/"):
            created[str(o["id"])] = (tid(o["doc"]), ts(o["time"]))
    pos = defaultdict(list)
    names = {}
    for o in P["objects"]:
        if not o.get("ballot"):
            continue
        pos[tid(o["ballot"])].append(o)
        if "recorded for " in o["desc"]:
            names[tid(o["balloter"])] = o["desc"].split("recorded for ")[-1].strip()
    rows = []
    for bid, (doc, ct) in created.items():
        if ct < dt.datetime(2025, 3, 1, tzinfo=Z):
            continue
        D = None
        for d in tdates:
            if d >= ct.date().isoformat() and on_agenda(doc, d):
                D = d
                break
        if not D:
            continue
        D0 = dt.datetime.fromisoformat(D + "T00:00:00+00:00")
        evs = sorted(pos.get(bid, []), key=lambda o: o["time"])
        disc = [o for o in evs if o["pos"] and o["pos"].endswith("/discuss/")]
        first = ts(disc[0]["time"]) if disc else None
        rows.append({
            "ballot": bid, "doc": doc, "ballot_created": ct, "telechat": D, "D0": D0,
            "n_pos_events": len(evs),
            "discuss_events": [(ts(o["time"]), tid(o["balloter"])) for o in disc],
            "first_discuss": first,
            "first_discuss_h": None if not first else (first - D0).total_seconds() / 3600,
            "balloters": {tid(o["balloter"]) for o in evs},
            "positions": [(ts(o["time"]), tid(o["balloter"]), tid(o["pos"]) if o["pos"] else None) for o in evs],
        })
    return rows, names, tdates


def summarize(rows, label, out):
    H_NOW = -OFF.total_seconds() / 3600
    n = len(rows)
    by_end = [r for r in rows if r["first_discuss"] and r["first_discuss_h"] <= 20]
    before_cut = [r for r in rows if r["first_discuss"] and r["first_discuss_h"] <= -12]
    late = [r for r in rows if r["first_discuss"] and -12 < r["first_discuss_h"] <= 20]
    none_by_cut = n - len(before_cut)
    none_by_now = [r for r in rows if not (r["first_discuss"] and r["first_discuss_h"] <= H_NOW)]
    yes_after_now = [r for r in none_by_now if r["first_discuss"] and r["first_discuss_h"] <= 20]
    f = lambda a, b: f"{a}/{b} = {a / b:.3f}" if b else f"{a}/0"
    out.append(f"\n## {label}: {n} ballots on {len({r['telechat'] for r in rows})} telechats")
    out.append(f"  any DISCUSS by D+20h (window end):            {f(len(by_end), n)}")
    out.append(f"  any DISCUSS by D-12h (evidence cutoff):       {f(len(before_cut), n)}")
    out.append(f"  first DISCUSS in (D-12h, D+20h]:              {f(len(late), n)}")
    out.append(f"  P(DISCUSS by D+20h | none by D-12h):          {f(len(late), none_by_cut)}")
    out.append(f"  P(DISCUSS by D+20h | none by {LABEL} 'now'): {f(len(yes_after_now), len(none_by_now))}")
    return {"n": n, "by_end": len(by_end), "before_cut": len(before_cut), "late": len(late),
            "none_by_cut": none_by_cut, "none_by_now": len(none_by_now), "yes_after_now": len(yes_after_now)}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    api = a[a.index("--api") + 1] if "--api" in a else os.path.join(HERE, "sources", "api_retrieved20261126")
    docs_path = a[a.index("--docs") + 1] if "--docs" in a else os.path.join(HERE, "sources",
                                                                          "docmeta_retrieved20261126.json")
    P, T, B, TD = load(api)
    rows, names, tdates = build(P, T, B, TD)
    if "--fetch-docmeta" in a or not os.path.exists(docs_path):
        fetch_docmeta({r["doc"] for r in rows}, docs_path)
    M = json.load(open(docs_path, encoding="utf-8"))
    docs, groups = M["docs"], M["groups"]

    def level(r):
        v = (docs.get(r["doc"]) or {}).get("intended_std_level") or ""
        return tid(v) if v else "?"

    def area(r):
        g = (docs.get(r["doc"]) or {}).get("group")
        if not g or g not in groups:
            return "?"
        gm = groups[g]
        if gm["type"] and gm["type"].endswith("/area/"):
            return gm["acronym"]
        p = gm.get("parent")
        return groups.get(p, {}).get("acronym", "?") if p else "?"

    def wg(r):
        g = (docs.get(r["doc"]) or {}).get("group")
        return groups.get(g, {}).get("acronym", "?") if g else "?"

    def resp_ad(r):
        v = (docs.get(r["doc"]) or {}).get("ad")
        return tid(v) if v else "?"

    cur = [r for r in rows if "2026-04-02" <= r["telechat"] <= "2026-11-05"]
    prev = [r for r in rows if "2025-04-03" <= r["telechat"] <= "2026-03-05"]
    out = [f"positions fetched {P['fetched_utc']}; telechat events {T['fetched_utc']}; docmeta {M['fetched_utc']}",
           f"all cohort ballots: {len(rows)}"]
    res = {}
    res["cur_all"] = summarize(cur, "Current IESG (telechats 2026-04-02..2026-11-05), all drafts", out)
    ps = [r for r in cur if level(r) == "ps"]
    res["cur_ps"] = summarize(ps, "Current IESG, intended Proposed Standard", out)
    res["cur_ps_rtg"] = summarize([r for r in ps if area(r) == "rtg"], "Current IESG, Proposed Standard, Routing area", out)
    res["cur_rtg"] = summarize([r for r in cur if area(r) == "rtg"], "Current IESG, Routing area, any status", out)
    res["cur_jim"] = summarize([r for r in cur if resp_ad(r) == "105906"], "Current IESG, responsible AD Jim Guichard", out)
    res["cur_mpls"] = summarize([r for r in cur if wg(r) == "mpls"], "Current IESG, MPLS WG", out)
    res["prev_all"] = summarize(prev, "Previous IESG (telechats 2025-04-03..2026-03-05), all drafts", out)
    res["prev_ps"] = summarize([r for r in prev if level(r) == "ps"], "Previous IESG, Proposed Standard", out)
    out.append("\nintended status counts, current IESG: " + str(Counter(level(r) for r in cur).most_common()))
    out.append("area counts, current IESG: " + str(Counter(area(r) for r in cur).most_common()))

    # timing of first DISCUSS (current IESG)
    hrs = sorted(r["first_discuss_h"] for r in cur if r["first_discuss"])
    bins = [(-1e9, -7 * 24), (-7 * 24, -3 * 24), (-3 * 24, -36), (-36, -12), (-12, 0), (0, 20), (20, 1e9)]
    lab = ["before D-7d", "D-7d..D-3d", "D-3d..D-36h", "D-36h..D-12h", "D-12h..D 00:00", "D 00:00..D+20h", "after D+20h"]
    out.append("\nFirst-DISCUSS timing, current IESG (hours relative to telechat day 00:00 UTC):")
    for (lo, hi), l in zip(bins, lab):
        out.append(f"  {l:16s} {sum(1 for h in hrs if lo < h <= hi)}")
    tday = Counter(int(ts_.hour) for r in cur for (ts_, _) in r["discuss_events"] if ts_.date().isoformat() == r["telechat"])
    out.append("  hour (UTC) of all DISCUSS events on telechat day: " + str(sorted(tday.items())))

    # per-AD rates (current IESG): share of cohort ballots, where the AD was seated and not responsible AD,
    # on which the AD recorded a DISCUSS
    roster = ["105906", "105099", "108304", "106296", "112611", "113536", "123703", "104331", "122661", "122823",
              "107859", "116439", "112869", "105815"]
    tenure = {}
    for r in rows:
        for (t, b, _) in r["positions"]:
            lo, hi = tenure.get(b, (t, t))
            tenure[b] = (min(lo, t), max(hi, t))
    out.append("\nPer-AD DISCUSS rate, current IESG cohort (ballots during tenure, not responsible AD):")
    rates = {}
    for b in roster:
        lo, hi = tenure.get(b, (None, None))
        if lo is None:
            continue
        elig = [r for r in cur if lo.date().isoformat() <= r["telechat"] and resp_ad(r) != b]
        k = sum(1 for r in elig if any(x == b and t <= r["D0"] + dt.timedelta(hours=20) for (t, x) in r["discuss_events"]))
        rates[b] = (k, len(elig))
        out.append(f"  {names.get(b, b):22s} {k:3d}/{len(elig):3d} = {k / len(elig) if elig else 0:.3f}")
    pending = [b for b in roster if b not in ("105906", "105099", "108304")]
    p_none = 1.0
    for b in pending:
        k, m = rates.get(b, (0, 0))
        if m:
            p_none *= 1 - k / m
    out.append(f"  independence model, 11 ADs with No Record on 2026-11-26: P(>=1 DISCUSS) = {1 - p_none:.3f}")

    # docs where the first two non-Yes positions recorded were No Objection and >=3 positions existed at D-6d8h38m
    H_NOW = OFF
    sim = []
    for r in cur:
        early = [(t, b, p) for (t, b, p) in r["positions"] if t <= r["D0"] - H_NOW]
        if r["first_discuss"] and r["first_discuss"] <= r["D0"] - H_NOW:
            continue
        if len({b for (_, b, _) in early}) >= 3:
            sim.append(r)
    res["cur_3early"] = summarize(sim, f"Current IESG, >=3 positions and no DISCUSS by {LABEL}", out)

    # MNA siblings
    out.append("\nMPLS WG and MNA ballots in the data:")
    for r in sorted([r for r in rows if wg(r) == "mpls"], key=lambda r: r["telechat"]):
        out.append(f"  {r['telechat']} {r['doc']:40s} {level(r):5s} first DISCUSS {r['first_discuss_h'] if r['first_discuss'] is None else round(r['first_discuss_h'], 1)} h; "
                   f"DISCUSS by: {sorted({names.get(b, b) for (_, b) in r['discuss_events']})}")
    print("\n".join(out))

    if "--csv" in a:
        p = a[a.index("--csv") + 1]
        end, now = dt.timedelta(hours=20), H_NOW
        with open(p, "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["cohort (current = telechats 2026-04-02..2026-11-05)", "telechat_date", "document",
                        "intended_status", "area", "wg", "ballot_id", "ballot_created_utc", "first_discuss_utc",
                        "first_discuss_hours_vs_telechat_day_0000utc", "discuss_by_D+20h",
                        f"discuss_by_{LABEL}", "discuss_by_D-12h", "vyncke_or_vandevelde_discuss_by_D+20h",
                        f"at_{LABEL}_vyncke_non_discuss_and_2plus_noobj", "responsible_ad",
                        "ads_with_discuss_by_D+20h", "ballot_page"])
            order = {"current": 0, "previous": 1, "other": 2}
            coh = lambda r: "current" if r in cur else ("previous" if r in prev else "other")
            for r in sorted(rows, key=lambda r: (order[coh(r)], r["telechat"], r["doc"])):
                fh_ = r["first_discuss_h"]
                by = lambda lim: int(any(t <= r["D0"] + lim for (t, _) in r["discuss_events"]))
                vv = int(any(b in ("105099", "108304") and t <= r["D0"] + end for (t, b) in r["discuss_events"]))
                snap = r["D0"] - now
                v_ok = any(b == "105099" and p != "discuss" and t <= snap for (t, b, p) in r["positions"])
                n_no = len({b for (t, b, p) in r["positions"] if p == "noobj" and t <= snap and b != resp_ad(r)})
                early_state = int(v_ok and n_no >= 2)
                w.writerow([coh(r), r["telechat"], r["doc"], level(r), area(r), wg(r), r["ballot"],
                            r["ballot_created"].strftime("%Y-%m-%dT%H:%M:%SZ"),
                            r["first_discuss"].strftime("%Y-%m-%dT%H:%M:%SZ") if r["first_discuss"] else "",
                            "" if fh_ is None else f"{fh_:.1f}", by(end), by(-now), by(-dt.timedelta(hours=12)), vv,
                            early_state, names.get(resp_ad(r), resp_ad(r)),
                            "; ".join(sorted({names.get(b, b) for (t, b) in r["discuss_events"] if t <= r["D0"] + end})),
                            f"https://datatracker.ietf.org/doc/{r['doc']}/ballot/"])
        print(f"\nwrote {p}")
    return res


if __name__ == "__main__":
    main()
