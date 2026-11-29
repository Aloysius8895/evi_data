"""Re-read the live ballot for draft-ietf-mpls-mna-ioam, recompute the historical rates for the current point in
time, apply the sending rule fixed on 2026-11-26, and write a note only when the rule says SEND.

Usage (python -I; run from anywhere):
  python -I check_cutoff.py --sent none|yes      what this account has already sent on this market
         [--now 2026-12-02T09:00Z]               pretend-time for tests (default: real UTC now)
         [--offline <dir>]                       read ballot.json / telechat.json / doc.json from <dir> (tests)
         [--out <dir>]                           default: dephi_agent/submissions/20261126_ietf-mna-ioam
Fresh API copies are saved to sources/live_<yyyymmddThhmm>/ (not in --offline mode).

Rule (written 2026-11-26 before any of these branches were observed):
  R0  now >= evidence cutoff 2026-12-02 12:00 UTC                       -> DO NOT SEND
  R1  a formal DISCUSS exists on the ballot after 2026-11-24 09:08:32 UTC:
        sent == yes                                                     -> DO NOT SEND (same direction, the fact
                                                                           is on the market's listed source)
        sent == none and the newest DISCUSS event is < 12 h old         -> SEND YES (fresh-state note)
        sent == none otherwise                                          -> DO NOT SEND (likely already submitted)
  R2  no DISCUSS, draft no longer on the 2026-12-03 agenda              -> DO NOT SEND, report to the main agent
  R3  no DISCUSS, sent == yes                                           -> DO NOT SEND (one direction per market)
  R4  no DISCUSS, sent == none: p = share of current-IESG Proposed Standard drafts with no DISCUSS at the same
      offset before telechat day that got one by D+20h, n = their number:
        n >= 30 and p >= 0.60                                           -> SEND YES (refreshed base-rate note)
        n >= 15 and p <= 0.20                                           -> SEND NO (late-DISCUSS note)
        otherwise                                                       -> DO NOT SEND
"""
import datetime as dt
import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)  # own code directory (python -I drops it)
import analyze as an  # noqa: E402

Z = dt.timezone.utc
DOC = "draft-ietf-mpls-mna-ioam"
WIN_START = dt.datetime(2026, 11, 24, 9, 8, 32, 526000, tzinfo=Z)
CUTOFF = dt.datetime(2026, 12, 2, 12, 0, tzinfo=Z)
D = "2026-12-03"
D0 = dt.datetime(2026, 12, 3, 0, 0, tzinfo=Z)
END = dt.timedelta(hours=20)
API = "https://datatracker.ietf.org/api/v1"
BALLOT_URL = f"https://datatracker.ietf.org/doc/{DOC}/ballot/"
MNA_LINK = (f"{API}/doc/ballotpositiondocevent/?format=json&pos=discuss&doc__name__in=draft-ietf-mpls-mna-hdr,"
            f"draft-ietf-mpls-mna-nrp-selector,draft-ietf-mpls-mna-ps-hdr,{DOC}")
OWN_DISCUSS_LINK = f"{API}/doc/ballotpositiondocevent/?format=json&pos=discuss&doc__name={DOC}"
DEFAULT_OUT = os.path.normpath(os.path.join(HERE, "..", "..", "submissions", "20261126_ietf-mna-ioam"))


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "evidence-mining-agent/0.1"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def live(offline, now):
    if offline:
        j = lambda n: json.load(open(os.path.join(offline, n), encoding="utf-8"))
        return j("ballot.json"), j("telechat.json"), j("doc.json")
    b = get(f"{API}/doc/ballotpositiondocevent/?format=json&limit=300&doc__name={DOC}")
    t = get(f"{API}/doc/telechatdocevent/?format=json&limit=50&doc__name={DOC}")
    d = get(f"{API}/doc/document/{DOC}/?format=json")
    sd = os.path.join(HERE, "sources", f"live_{now:%Y%m%dT%H%M}")
    os.makedirs(sd, exist_ok=True)
    for n, o in (("ballot.json", b), ("telechat.json", t), ("doc.json", d)):
        json.dump(o, open(os.path.join(sd, n), "w", encoding="utf-8"), ensure_ascii=False)
    print(f"saved live copies to {sd}")
    return b, t, d


def hist(now):
    """Rates for current-IESG Proposed Standard drafts at offset (D0 - now)."""
    P, T, B, TD = an.load(os.path.join(HERE, "sources", "api_retrieved20261126"))
    rows, names, _ = an.build(P, T, B, TD)
    M = json.load(open(os.path.join(HERE, "sources", "docmeta_retrieved20261126.json"), encoding="utf-8"))
    lv = lambda r: an.tid((M["docs"].get(r["doc"]) or {}).get("intended_std_level") or "x/?/")
    off = D0 - now
    ps = [r for r in rows if "2026-04-02" <= r["telechat"] <= "2026-11-05" and lv(r) == "ps"]
    by = lambda r, lim: any(t <= r["D0"] + lim for (t, _) in r["discuss_events"])
    nn = [r for r in ps if not by(r, -off)]
    k = sum(by(r, END) for r in nn)
    vv = [r for r in nn if not any(b in ("105099", "108304") and t <= r["D0"] + END for (t, b) in r["discuss_events"])]
    kv = sum(by(r, END) for r in vv)
    return {"n_all": len(ps), "k_all": sum(by(r, END) for r in ps), "n": len(nn), "k": k,
            "nv": len(vv), "kv": kv, "off": off}


def offset_txt(off):
    s = int(off.total_seconds())
    sign = "-" if s >= 0 else "+"
    s = abs(s)
    return f"D{sign}{s // 86400}d{(s % 86400) // 3600}h{(s % 3600) // 60:02d}m"


def human(off):
    s = int(off.total_seconds())
    d_, h_, m_ = s // 86400, (s % 86400) // 3600, (s % 3600) // 60
    return (f"{d_} day{'s' if d_ != 1 else ''} " if d_ else "") + f"{h_} hours {m_} minutes"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    sent = a[a.index("--sent") + 1] if "--sent" in a else None
    if sent not in ("none", "yes"):
        print("DO NOT SEND: give --sent none|yes"); return 2
    now = (dt.datetime.fromisoformat(a[a.index("--now") + 1].replace("Z", "+00:00")) if "--now" in a
           else dt.datetime.now(Z)).replace(second=0, microsecond=0)
    offline = a[a.index("--offline") + 1] if "--offline" in a else None
    out = a[a.index("--out") + 1] if "--out" in a else DEFAULT_OUT
    if now >= CUTOFF:
        print(f"DO NOT SEND (R0): {now:%Y-%m-%d %H:%M} UTC is not before the evidence cutoff"); return 1

    b, t, d = live(offline, now)
    evs = sorted(b["objects"], key=lambda o: o["time"])
    latest = {}
    for o in evs:
        nm = o["desc"].split("recorded for ")[-1].strip() if "recorded for " in o["desc"] else None
        latest.setdefault(an.tid(o["balloter"]), {})
        latest[an.tid(o["balloter"])].update({"pos": an.tid(o["pos"]) if o["pos"] else None, "time": o["time"]})
        if nm:
            latest[an.tid(o["balloter"])]["name"] = nm
    disc = [o for o in evs if o["pos"] and o["pos"].endswith("/discuss/") and an.ts(o["time"]) > WIN_START]
    sched = sorted(t["objects"], key=lambda o: o["time"])
    on_date = sched[-1]["telechat_date"] if sched else None
    print(f"read {now:%Y-%m-%d %H:%M} UTC ({offset_txt(D0 - now)}); rev -{d.get('rev')}; scheduled telechat {on_date}")
    for k_, v in sorted(latest.items(), key=lambda kv: kv[1]["time"]):
        print(f"   {v.get('name', k_):24s} {v['pos']:8s} {v['time']}")
    print(f"   positions recorded: {len(latest)} of 14; DISCUSS events in window: {len(disc)}")

    H = hist(now)
    print(f"history (current IESG, Proposed Standard): no DISCUSS at {offset_txt(H['off'])} -> DISCUSS by D+20h "
          f"{H['k']}/{H['n']}; of those, no DISCUSS from Vyncke/Van de Velde -> {H['kv']}/{H['nv']}")

    def write(name, text):
        os.makedirs(out, exist_ok=True)
        p = os.path.join(out, name)
        if len(text) > 8000 or "{" in text:
            print(f"DO NOT SEND: generated note failed checks ({len(text)} chars)"); return 1
        open(p, "w", encoding="utf-8").write(text)
        print(f"wrote {p} ({len(text)} chars)")
        return 0

    pos_lines = "; ".join(f"{v.get('name', k_)} {v['pos']} ({v['time'][:16].replace('T', ' ')} UTC)"
                          for k_, v in sorted(latest.items(), key=lambda kv: kv[1]["time"]))
    if disc:
        newest = an.ts(disc[-1]["time"])
        if sent == "yes":
            print("DO NOT SEND (R1): a DISCUSS exists and this account already sent Yes"); return 1
        if now - newest >= dt.timedelta(hours=12):
            print(f"DO NOT SEND (R1): newest DISCUSS {newest:%Y-%m-%d %H:%M} UTC is 12 h or older"); return 1
        first = disc[0]
        who = first["desc"].split("recorded for ")[-1].strip() if "recorded for " in first["desc"] else first["desc"]
        txt = " ".join((first.get("discuss") or "").split())[:600]
        note = (f"1) Fact: A formal DISCUSS ballot position on {DOC} was recorded in the IETF Datatracker at "
                f"{first['time'][:16].replace('T', ' ')} UTC ({first['desc'].strip()}). Read {now:%Y-%m-%d %H:%M} UTC. "
                f"DISCUSS events after 2026-11-24 09:08 UTC: {len(disc)}.\n\n"
                f"2) Source: IETF Datatracker ballot position API for {DOC}: {OWN_DISCUSS_LINK} (ballot page "
                f"{BALLOT_URL}). Start of the recorded DISCUSS text: \"{txt}\"\n\n"
                f"3) Relevance and direction: The market resolves Yes if at least one IESG member records a formal "
                f"Discuss position on {DOC} after 2026-11-24T09:08:32.526Z and at or before 2026-12-03T20:00:00Z. "
                f"The position above was recorded by {who} inside that window, which points to Yes.\n\n"
                f"4) Working: event time {first['time']} is later than 2026-11-24T09:08:32.526Z and earlier than "
                f"2026-12-03T20:00:00Z. Positions on the ballot at read time: {pos_lines}.\n")
        print("SEND YES (R1): fresh DISCUSS")
        return write("note_fresh_discuss.txt", note)
    if on_date != D:
        print(f"DO NOT SEND (R2): no DISCUSS and the draft is now scheduled for {on_date}, not {D}"); return 1
    if sent == "yes":
        print("DO NOT SEND (R3): no DISCUSS yet; this account already sent Yes (one direction per market)"); return 1
    p = H["k"] / H["n"] if H["n"] else float("nan")
    if H["n"] >= 30 and p >= 0.60:
        same = sorted((v.get("name"), v["pos"]) for v in latest.values()) == sorted(
            [("Jim Guichard", "yes"), ("Éric Vyncke", "noobj"), ("Gunter Van de Velde", "noobj")])
        if same:
            print(f"SEND YES (R4): p = {p:.3f}, n = {H['n']}. Positions unchanged since 2026-11-26 15:23 UTC, so "
                  f"note.txt stands as written (its counts are for that read point).")
        else:
            t_ = now.strftime("%Y-%m-%dT%H:%MZ")
            print(f"SEND YES (R4) AFTER REFRESH: p = {p:.3f}, n = {H['n']}. Positions changed since note.txt was "
                  f"written. Re-run, then rewrite every count in note.txt from the new output and send the note "
                  f"to review again:\n  python -I analyze.py --now {t_} --csv iesg_ballots_2025_2026.csv\n"
                  f"  python -I robustness.py --now {t_}\n  new read offset {offset_txt(D0 - now)}; "
                  f"positions: {pos_lines}")
        return 0
    if H["n"] >= 15 and p <= 0.20:
        note = (f"1) Fact: As of {now:%Y-%m-%d %H:%M} UTC ({human(D0 - now)} before 00:00 UTC on its 2026-12-03 "
                f"telechat day), {DOC} has no DISCUSS position in the IETF Datatracker; {len(latest)} of 14 IESG "
                f"members have recorded a position. In the current IESG's ballots on Proposed Standard drafts "
                f"(telechats 2026-04-02 to 2026-11-05), {H['n']} drafts had no DISCUSS at the same offset and "
                f"{H['k']} of them ({p:.1%}) received one by 20:00 UTC on telechat day.\n\n"
                f"2) Source: IETF Datatracker ballot position API for {DOC}: {OWN_DISCUSS_LINK} (returns no events) "
                f"and ballot page {BALLOT_URL}; historical counts from /api/v1/doc/ballotpositiondocevent/, "
                f"/api/v1/doc/telechatdocevent/ and /api/v1/doc/ballotdocevent/ (read 2026-11-26 15:26 UTC), one row "
                f"per ballot in the attached CSV.\n\n"
                f"3) Relevance and direction: The market resolves Yes only if an IESG member records a formal Discuss "
                f"position on {DOC} by 2026-12-03T20:00:00Z. The 2026-12-03 formal telechat runs 15:00-17:00 UTC "
                f"(Datatracker timeslot for interim-2026-iesg-23). The low historical rate of first DISCUSS positions "
                f"this late points to No.\n\n"
                f"4) Working: cohort and definitions as in the CSV header (first telechat D after ballot creation; "
                f"DISCUSS = any position event 'discuss'). Positions now: {pos_lines}. Rate = {H['k']}/{H['n']}.\n")
        print(f"SEND NO (R4): p = {p:.3f}, n = {H['n']}")
        return write("note_no_late.txt", note)
    print(f"DO NOT SEND (R4): p = {p:.3f}, n = {H['n']} (between the thresholds)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
