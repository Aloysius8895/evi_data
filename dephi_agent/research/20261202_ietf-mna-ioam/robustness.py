"""Robustness checks for analyze.py (same inputs, same definitions; see analyze.py docstring).

Usage: python -I robustness.py [--api sources/api_retrieved20261126] [--docs sources/docmeta_retrieved20261126.json]

Checks:
 R1  Wilson 95% intervals for the headline rates.
 R2  Conditional on this draft's state on 2026-11-26 15:22 UTC (D - 6d8h38m): no DISCUSS yet; Eric Vyncke has
     recorded a non-DISCUSS position; >= 2 non-responsible ADs have recorded No Objection.
 R3  Empirical rate that at least one of the 11 ADs still at "No Record" on this ballot records a DISCUSS by D+20h,
     on ballots whose responsible AD is not one of those 11 (no independence assumption).
 R4  How often an AD who already recorded No Objection later records DISCUSS on the same ballot by D+20h.
 R5  Cohort start sensitivity: telechats from 2026-06-01 and from 2026-08-01.
 R6  The ballots whose first DISCUSS came after D-12h (what they were).
"""
import datetime as dt
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)  # own code directory (python -I drops it)
import analyze as an  # noqa: E402
import json  # noqa: E402

PENDING = ["106296", "112611", "113536", "123703", "104331", "122661", "122823", "107859", "116439", "112869",
           "105815"]  # Andy Newton .. Roman Danyliw: "No Record" on draft-ietf-mpls-mna-ioam at 2026-11-26 15:23 UTC
VYNCKE, GUNTER, JIM = "105099", "108304", "105906"
H_NOW = an.OFF
END = dt.timedelta(hours=20)
CUT = dt.timedelta(hours=12)


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def fmt(k, n):
    lo, hi = wilson(k, n)
    return f"{k}/{n} = {k / n:.3f} (95% CI {lo:.2f}-{hi:.2f})" if n else f"{k}/0"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    api = a[a.index("--api") + 1] if "--api" in a else os.path.join(HERE, "sources", "api_retrieved20261126")
    docs_path = a[a.index("--docs") + 1] if "--docs" in a else os.path.join(HERE, "sources",
                                                                          "docmeta_retrieved20261126.json")
    P, T, B, TD = an.load(api)
    rows, names, _ = an.build(P, T, B, TD)
    M = json.load(open(docs_path, encoding="utf-8"))
    docs = M["docs"]
    level = lambda r: an.tid((docs.get(r["doc"]) or {}).get("intended_std_level") or "x/?/")
    resp = lambda r: an.tid((docs.get(r["doc"]) or {}).get("ad") or "x/?/")
    cur = [r for r in rows if "2026-04-02" <= r["telechat"] <= "2026-11-05"]
    ps = [r for r in cur if level(r) == "ps"]
    disc_by = lambda r, lim: any(t <= r["D0"] + lim for (t, _) in r["discuss_events"])
    out = []

    out.append("R1 headline rates with Wilson 95% intervals")
    for lab, S in (("current IESG, all drafts", cur), ("current IESG, Proposed Standard", ps)):
        out.append(f"  {lab}: DISCUSS by D+20h {fmt(sum(disc_by(r, END) for r in S), len(S))}")
        nn = [r for r in S if not disc_by(r, -H_NOW)]
        out.append(f"  {lab}: none by {an.LABEL} -> DISCUSS by D+20h {fmt(sum(disc_by(r, END) for r in nn), len(nn))}")
        nc = [r for r in S if not disc_by(r, -CUT)]
        out.append(f"  {lab}: none by D-12h -> DISCUSS by D+20h {fmt(sum(disc_by(r, END) for r in nc), len(nc))}")

    out.append(f"\nR2 conditional on this draft's state at {an.LABEL}")
    for lab, S in (("all drafts", cur), ("Proposed Standard", ps)):
        base = [r for r in S if not disc_by(r, -H_NOW)]
        v = [r for r in base if any(b == VYNCKE and p != "discuss" and t <= r["D0"] - H_NOW
                                     for (t, b, p) in r["positions"])]
        out.append(f"  {lab}, no DISCUSS yet and Vyncke already non-DISCUSS: {fmt(sum(disc_by(r, END) for r in v), len(v))}")
        two = [r for r in base if len({b for (t, b, p) in r["positions"]
                                       if p == "noobj" and t <= r["D0"] - H_NOW and b != resp(r)}) >= 2]
        out.append(f"  {lab}, no DISCUSS yet and >=2 No Objection already: {fmt(sum(disc_by(r, END) for r in two), len(two))}")
        both = [r for r in v if r in two]
        out.append(f"  {lab}, both conditions: {fmt(sum(disc_by(r, END) for r in both), len(both))}")

    out.append("\nR3 at least one of the 11 pending ADs records a DISCUSS by D+20h (responsible AD not among them)")
    for lab, S in (("all drafts", cur), ("Proposed Standard", ps)):
        E = [r for r in S if resp(r) not in PENDING]
        k = sum(any(b in PENDING and t <= r["D0"] + END for (t, b) in r["discuss_events"]) for r in E)
        out.append(f"  {lab}: {fmt(k, len(E))}")
        E2 = [r for r in E if not any(b in PENDING and t <= r["D0"] - H_NOW for (t, b) in r["discuss_events"])]
        k2 = sum(any(b in PENDING and r["D0"] - H_NOW < t <= r["D0"] + END for (t, b) in r["discuss_events"]) for r in E2)
        out.append(f"  {lab}, none of them by {an.LABEL}: {fmt(k2, len(E2))}")
        E3 = [r for r in E if not any(b in PENDING and t <= r["D0"] - CUT for (t, b) in r["discuss_events"])]
        k3 = sum(any(b in PENDING and r["D0"] - CUT < t <= r["D0"] + END for (t, b) in r["discuss_events"]) for r in E3)
        out.append(f"  {lab}, none of them by D-12h: {fmt(k3, len(E3))}")
    E = [r for r in cur if resp(r) in (JIM, GUNTER, VYNCKE)]
    k = sum(any(b in PENDING and t <= r["D0"] + END for (t, b) in r["discuss_events"]) for r in E)
    out.append(f"  responsible AD Jim Guichard, Gunter Van de Velde or Eric Vyncke: {fmt(k, len(E))}")

    out.append("\nR4 No Objection first, DISCUSS later by the same AD on the same ballot (current IESG, all drafts)")
    pairs = flips = 0
    for r in cur:
        seen = {}
        for (t, b, p) in r["positions"]:
            if t > r["D0"] + END:
                continue
            if p == "noobj" and b not in seen:
                seen[b] = t
            if p == "discuss" and b in seen:
                flips += 1
                seen[b] = None  # count once
        pairs += len(seen)
    out.append(f"  (ballot, AD) pairs that started with No Objection: {pairs}; later DISCUSS: {flips} "
               f"({flips / pairs:.3f})")
    for who, nm in ((VYNCKE, "Vyncke"), (GUNTER, "Van de Velde")):
        pr = fl = 0
        for r in cur:
            ps_ = [(t, p) for (t, b, p) in r["positions"] if b == who and t <= r["D0"] + END]
            if ps_ and ps_[0][1] == "noobj":
                pr += 1
                fl += any(p == "discuss" for (_, p) in ps_[1:])
        out.append(f"  {nm}: started No Objection on {pr} ballots, later DISCUSS on {fl}")

    out.append("\nR5 cohort start sensitivity (Proposed Standard)")
    for start in ("2026-06-01", "2026-08-01"):
        S = [r for r in ps if r["telechat"] >= start]
        nn = [r for r in S if not disc_by(r, -H_NOW)]
        out.append(f"  telechats {start}..2026-11-05: DISCUSS by D+20h {fmt(sum(disc_by(r, END) for r in S), len(S))}; "
                   f"none by {an.LABEL} -> {fmt(sum(disc_by(r, END) for r in nn), len(nn))}")

    out.append("\nR6 ballots whose first DISCUSS came after D-12h (current IESG)")
    for r in cur:
        if r["first_discuss"] and -12 < r["first_discuss_h"] <= 20:
            out.append(f"  {r['telechat']} {r['doc']} ({level(r)}) first DISCUSS {r['first_discuss']:%Y-%m-%d %H:%M} UTC by "
                       f"{names.get(r['discuss_events'][0][1], '?')}")
    out.append("\nR7 ballots on which neither Vyncke nor Van de Velde recorded a DISCUSS by D+20h: does anyone else?")
    for lab, S in (("all drafts", cur), ("Proposed Standard", ps)):
        E = [r for r in S if not any(b in (VYNCKE, GUNTER) and t <= r["D0"] + END for (t, b) in r["discuss_events"])]
        k = sum(any(b in PENDING and t <= r["D0"] + END for (t, b) in r["discuss_events"]) for r in E)
        out.append(f"  {lab}: >=1 of the 11 pending ADs DISCUSS {fmt(k, len(E))}")
        E2 = [r for r in E if not any(t <= r["D0"] - H_NOW for (t, _) in r["discuss_events"])]
        k2 = sum(any(b in PENDING and t <= r["D0"] + END for (t, b) in r["discuss_events"]) for r in E2)
        out.append(f"  {lab}, and no DISCUSS by {an.LABEL}: {fmt(k2, len(E2))}")
        E3 = [r for r in E if resp(r) not in PENDING]
        k3 = sum(any(b in PENDING and t <= r["D0"] + END for (t, b) in r["discuss_events"]) for r in E3)
        out.append(f"  {lab}, responsible AD not among the 11: {fmt(k3, len(E3))}")

    out.append(f"\nR8 by number of non-responsible ADs with a recorded non-DISCUSS position at {an.LABEL} "
               "(ballots with no DISCUSS by then)")
    for lab, S in (("all drafts", cur), ("Proposed Standard", ps)):
        base = [r for r in S if not disc_by(r, -H_NOW)]
        for kk in (0, 1, 2, 3):
            G = [r for r in base if (len({b for (t, b, p) in r["positions"] if t <= r["D0"] - H_NOW and b != resp(r)})
                                     == kk if kk < 3 else
                                     len({b for (t, b, p) in r["positions"] if t <= r["D0"] - H_NOW and b != resp(r)}) >= 3)]
            out.append(f"  {lab}, {kk}{'+' if kk == 3 else ''} early positions: {fmt(sum(disc_by(r, END) for r in G), len(G))}")
        G = [r for r in base if len({b for (t, b, p) in r["positions"] if t <= r["D0"] - H_NOW and b != resp(r)}) >= 2]
        out.append(f"  {lab}, 2 or more early positions: {fmt(sum(disc_by(r, END) for r in G), len(G))}")

    out.append(f"\nR9 ballots matching both R2 conditions (Vyncke non-DISCUSS and >=2 No Objection at {an.LABEL})")
    for r in cur:
        if disc_by(r, -H_NOW):
            continue
        v = any(b == VYNCKE and p != "discuss" and t <= r["D0"] - H_NOW for (t, b, p) in r["positions"])
        two = len({b for (t, b, p) in r["positions"] if p == "noobj" and t <= r["D0"] - H_NOW and b != resp(r)}) >= 2
        if v and two:
            who = sorted({names.get(b, b) for (t, b) in r["discuss_events"] if t <= r["D0"] + END})
            out.append(f"  {r['telechat']} {r['doc']} ({level(r)}): DISCUSS by D+20h: {who or 'none'}")

    groups = M["groups"]

    def area(r):
        g = (docs.get(r["doc"]) or {}).get("group")
        gm = groups.get(g) if g else None
        if not gm:
            return "?"
        if gm["type"] and gm["type"].endswith("/area/"):
            return gm["acronym"]
        return groups.get(gm.get("parent"), {}).get("acronym", "?") if gm.get("parent") else "?"

    rtg = [r for r in cur if area(r) == "rtg"]
    out.append(f"\nR10 Routing-area drafts, current IESG (n={len(rtg)}): per pending AD DISCUSS rate (AD not responsible)")
    for b in PENDING:
        E = [r for r in rtg if resp(r) != b and any(x == b for (_, x, _) in r["positions"])]
        k = sum(any(x == b and t <= r["D0"] + END for (t, x) in r["discuss_events"]) for r in E)
        out.append(f"  {names.get(b, b):22s} {k}/{len(E)}")
    E = [r for r in rtg if not any(b in (VYNCKE, GUNTER) and t <= r["D0"] + END for (t, b) in r["discuss_events"])]
    k = sum(any(b in PENDING and t <= r["D0"] + END for (t, b) in r["discuss_events"]) for r in E)
    out.append(f"  Routing drafts with no DISCUSS from Vyncke or Van de Velde: >=1 of the 11 pending ADs DISCUSS {fmt(k, len(E))}")
    E2 = [r for r in E if not disc_by(r, -H_NOW)]
    k2 = sum(any(b in PENDING and t <= r["D0"] + END for (t, b) in r["discuss_events"]) for r in E2)
    out.append(f"  same, and no DISCUSS by {an.LABEL}: {fmt(k2, len(E2))}")
    for r in sorted(E, key=lambda r: r["telechat"]):
        who = sorted({names.get(b, b) for (t, b) in r["discuss_events"] if t <= r["D0"] + END})
        out.append(f"    {r['telechat']} {r['doc']} ({level(r)}): {who or 'none'}")

    # R11: "as scheduled" cohort. For every telechat X (2026-04-02..2026-11-05) and every draft whose IESG ballot
    # existed and whose latest scheduling event at X - 6d8h38m named X, did a DISCUSS appear on that ballot by
    # X + 20h? Deferred or pulled drafts stay in the cohort under their originally scheduled date.
    sched = {}
    for o in T["objects"]:
        sched.setdefault(an.tid(o["doc"]), []).append((an.ts(o["time"]), o.get("telechat_date")))
    for v in sched.values():
        v.sort()
    ball = {}
    for o in B["objects"]:
        if o["type"] == "created_ballot" and o.get("ballot_type", "").endswith("/ballottype/4/"):
            ball.setdefault(an.tid(o["doc"]), []).append((an.ts(o["time"]), str(o["id"])))
    from collections import defaultdict
    dpos = defaultdict(list)
    for o in P["objects"]:
        if o.get("ballot") and o["pos"] and o["pos"].endswith("/discuss/"):
            dpos[an.tid(o["ballot"])].append(an.ts(o["time"]))
    tdates = sorted({o["date"] for o in TD["objects"] if "2026-04-02" <= o["date"] <= "2026-11-05"})
    items = []
    for X in tdates:
        X0 = dt.datetime.fromisoformat(X + "T00:00:00+00:00")
        snap = X0 - H_NOW
        for doc, evs in sched.items():
            last = None
            for t, td in evs:
                if t <= snap:
                    last = td
            if last != X or doc not in ball:
                continue
            bl = [b for (t, b) in ball[doc] if t <= snap]
            if not bl:
                continue
            bid = bl[-1]
            moved = None
            for t, td in evs:
                if snap < t < X0 + dt.timedelta(hours=12):
                    moved = td
            ds = dpos.get(bid, [])
            items.append({"X": X, "doc": doc, "deferred": moved not in (None, X),
                          "early": any(t <= snap for t in ds), "by_end": any(t <= X0 + END for t in ds)})
    lv = lambda d: an.tid((docs.get(d) or {}).get("intended_std_level") or "x/?/")
    out.append(f"\nR11 'as scheduled at {an.LABEL}' cohort (deferred drafts kept under the original date)")
    for lab, S in (("all drafts with docmeta", [i for i in items if i["doc"] in docs]),
                   ("Proposed Standard", [i for i in items if lv(i["doc"]) == "ps"])):
        nn = [i for i in S if not i["early"]]
        out.append(f"  {lab}: items {len(S)}, moved off the date before D 12:00 UTC: {sum(i['deferred'] for i in S)}; "
                   f"no DISCUSS by {an.LABEL} -> DISCUSS by D+20h {fmt(sum(i['by_end'] for i in nn), len(nn))}")
    out.append(f"  ({len(items) - len([i for i in items if i['doc'] in docs])} items without docmeta are counted only in the first line's totals)")
    print("\n".join(out))


if __name__ == "__main__":
    main()
