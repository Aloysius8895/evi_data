"""Fast-submit check for 0xda5d046f5bac4bbfa5abe32bc52787725548d4ee (DISCUSS on draft-ietf-mpls-mna-ioam).

Usage (python -I, from any directory):
  python -I fill.py            live: read the Datatracker ballot API; SEND YES on a formal Discuss in the window
  python -I fill.py --test     past example: the first Discuss on draft-ietf-mpls-mna-ps-hdr (2026-07-30), window
                               2026-07-01..2026-08-31; writes fast_submit/test_note_final.txt, not submissions/
Decisive condition (resolution criteria, verbatim terms): an IESG member records a ballot position of type
"Discuss" on the draft strictly after 2026-11-24T09:08:32.526Z and at or before 2026-12-03T20:00:00Z.
(The question title says 23:59 UTC; the criteria say 20:00 UTC. The criteria win.)
Only a formal position counts: Datatracker pos == /api/v1/name/ballotpositionname/discuss/.
A No signal cannot appear before the evidence cutoff (2026-12-02 12:00 UTC), so this script only sends Yes.
Never submits. Prints the commands for the main session.
"""
import datetime as dt
import json
import pathlib
import re
import sys
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]                      # dephi_agent/
Z = dt.timezone.utc
MARKET = "0xda5d046f5bac4bbfa5abe32bc52787725548d4ee"
SHORT = "ietf-mna-ioam"
API = "https://datatracker.ietf.org/api/v1"
LIVE = dict(doc="draft-ietf-mpls-mna-ioam", win_start="2026-11-24T09:08:32.526Z", win_end="2026-12-03T20:00:00Z")
TEST = dict(doc="draft-ietf-mpls-mna-ps-hdr", win_start="2026-07-01T00:00:00Z", win_end="2026-08-31T23:59:59Z")
CUTOFF = dt.datetime(2026, 12, 2, 12, 0, tzinfo=Z)
BANNED = re.compile(r"\b(judge|reviewer|forecaster|clearly|obviously|definitely|certainly|strongly|undeniabl\w*|"
                    r"must|should|confirms?|proves?|guarantee\w*)\b", re.I)


def ts(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "evidence-mining-agent/0.1"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def tid(uri):
    return uri.rstrip("/").split("/")[-1] if uri else None


POS = {"yes": "Yes", "noobj": "No Objection", "discuss": "Discuss", "abstain": "Abstain", "recuse": "Recuse",
       "norecord": "No Record", "block": "Block"}


def name_of(desc):
    m = re.search(r"recorded for (.+?)\s*$", desc) or re.search(r"Position for (.+?) has been changed", desc)
    return m.group(1).strip() if m else None


def check_note(text, template):
    """Length and placeholders on the filled note; wording only on our own template text (quotes are the source's)."""
    problems = []
    if len(text) > 2000:
        problems.append(f"{len(text)} chars > 2000")
    if re.search(r"\{[a-z_0-9]+\}", text):
        problems.append("unfilled placeholder")
    bad = sorted(set(m.group(0).lower() for m in BANNED.finditer(template)))
    if bad:
        problems.append("words to remove: " + ", ".join(bad))
    return problems


def decide(events, win_start, win_end):
    """Return (discuss_events_in_window, latest_position_per_balloter)."""
    evs = sorted(events, key=lambda o: o["time"])
    latest = {}
    for o in evs:
        b = tid(o["balloter"])
        cur = latest.setdefault(b, {})
        cur.update({"pos": tid(o["pos"]), "time": o["time"]})
        if name_of(o["desc"]):
            cur["name"] = name_of(o["desc"])
    s, e = ts(win_start), ts(win_end)
    disc = [o for o in evs if tid(o["pos"]) == "discuss" and s < ts(o["time"]) <= e]
    return disc, latest


def commands(note_path, link, published):
    sk = ROOT / "gensyn-delphi-skills"
    p = "DELPHI_AGENT_ID=chill-miner-2"
    return "\n".join([
        f'cd "{sk}"',
        f"{p} npm run evidence -- entry-state --market {MARKET}",
        f"{p} python -I ../scripts/freshness_check.py --market {MARKET} --published {published} --live-pot <judgementPotRemainingBaseUnits/1e6 from entry-state>",
        f"{p} npm run evidence -- list --market {MARKET}",
        f"{p} npm run evidence -- limits",
        f'{p} npm run evidence -- claim --market {MARKET} --note "Datatracker formal DISCUSS on draft-ietf-mpls-mna-ioam"',
        f'{p} npm run evidence -- submit --market {MARKET} --note-file "{note_path}" --link "{link}"',
        f"{p} npm run evidence -- result --id <id from submit> --wait",
    ])


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    test = "--test" in sys.argv
    cfg = TEST if test else LIVE
    now = dt.datetime.now(Z).replace(microsecond=0)
    if not test and now >= CUTOFF:
        print(f"NO SIGNAL evidence cutoff {CUTOFF:%Y-%m-%d %H:%M} UTC has passed (now {now:%Y-%m-%d %H:%M} UTC)")
        return 1
    doc = cfg["doc"]
    api_link = f"{API}/doc/ballotpositiondocevent/?format=json&doc__name={doc}&pos=discuss"
    data = get(f"{API}/doc/ballotpositiondocevent/?format=json&limit=500&doc__name={doc}")
    disc, latest = decide(data["objects"], cfg["win_start"], cfg["win_end"])
    pos_lines = "; ".join(f"{v.get('name', k)} {POS.get(v['pos'], v['pos'])}" for k, v in sorted(latest.items(), key=lambda kv: kv[1]["time"]))
    if not disc:
        print(f"NO SIGNAL {doc}: 0 formal Discuss events after {cfg['win_start']}; {len(latest)} positions "
              f"({pos_lines}); read {now:%Y-%m-%d %H:%M} UTC")
        return 1
    first = disc[0]
    who = name_of(first["desc"]) or f"person {tid(first['balloter'])}"
    excerpt = " ".join((first.get("discuss") or "").split())[:300].replace('"', "'")
    fill = dict(doc=doc, balloter=who, event_id=first["id"], event_time=first["time"],
                read_time=f"{now:%Y-%m-%d %H:%M}", win_start=cfg["win_start"], win_end=cfg["win_end"],
                n_disc=len(disc), api_link=api_link, ballot_page=f"https://datatracker.ietf.org/doc/{doc}/ballot/",
                desc=first["desc"].strip(), pos=first["pos"], discuss_excerpt=excerpt,
                ballot_id=f"ballot event {tid(first['ballot'])}", pos_lines=pos_lines)
    template = (HERE / "note_template.txt").read_text(encoding="utf-8")
    note = template.format(**fill)
    if len(note) > 2000:                         # long ballots: shorten the quote, then summarise positions
        fill["discuss_excerpt"] = excerpt[:150]
        note = template.format(**fill)
    if len(note) > 2000:
        cnt = {}
        for v in latest.values():
            cnt[POS.get(v["pos"], v["pos"])] = cnt.get(POS.get(v["pos"], v["pos"]), 0) + 1
        fill["pos_lines"] = ", ".join(f"{k} {n}" for k, n in sorted(cnt.items()))
        note = template.format(**fill)
    problems = check_note(note, template)
    if test:
        out = HERE / "test_note_final.txt"
    else:
        out = ROOT / "submissions" / f"{now:%Y%m%d}_{SHORT}" / "note_final.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(note, encoding="utf-8")
    if problems:
        print(f"NO SIGNAL note failed checks ({'; '.join(problems)}); draft at {out}")
        return 1
    print("SEND YES" + ("  [TEST MODE: past example, do not submit]" if test else ""))
    print(f"record time (UTC): {first['time']}  read at {now:%Y-%m-%dT%H:%M:%SZ} from {api_link}")
    print(f"link: {api_link}")
    print(f"note: {out} ({len(note)} chars)")
    print(commands(out, api_link, first["time"].replace(".000", "")[:19] + "Z"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
