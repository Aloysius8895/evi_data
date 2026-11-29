"""Fast submit for market 0x921e...ab82: oven-sh/bun release bun-v1.4.6 or later, published_at in
(2026-11-28T00:00:00Z, 2026-12-11T00:00:00Z].

Reads the decisive record itself (GitHub releases API via gh, authenticated). On a hit it fills
note_template.txt, writes submissions/<YYYYMMDD>_bun-146/note_final.txt and prints SEND YES with the
commands to run. Otherwise prints NO SIGNAL and the current state on one line.

Usage (any directory):
  python -I fill.py                 live check
  python -I fill.py --test bun-v1.4.5   pretend the threshold is that tag (window start moved before it);
                                        writes fast_submit/test_note_filled.txt, never submissions/
Exit code: 0 SEND, 1 NO SIGNAL, 2 error.
No decisive No is possible before the evidence cutoff (2026-12-10 00:00 UTC < window end), so no SEND NO.
"""
import argparse
import json
import pathlib
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone

MARKET = "0x921e39354e4bfc18251ad1b1c80eec1a3940ab82"
SHORT = "bun-146"
GH = "C:/Users/User/tools/gh/bin/gh.exe"
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]  # dephi_agent/
SKILLS = ROOT / "gensyn-delphi-skills"
THRESHOLD = "bun-v1.4.6"
WIN_START = datetime(2026, 11, 28, tzinfo=timezone.utc)  # strictly after
WIN_END = datetime(2026, 12, 11, tzinfo=timezone.utc)  # at or before
TAG_RE = re.compile(r"^bun-v(\d+)\.(\d+)\.(\d+)$")  # criteria: tag "of the form bun-vX.Y.Z"
BANNED = ["judge", "reviewer", "forecaster", "clearly", "definitely", "certainly", "strongly",
          "obviously", "undeniabl", "must be", "should ", "confirms", "proves", "guarantee"]


def iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def parse(ts):
    return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def gh(path):
    out = subprocess.run([GH, "api", path], capture_output=True, text=True, encoding="utf-8",
                         errors="replace", timeout=60)
    if out.returncode != 0:
        raise RuntimeError("gh api %s: %s" % (path, out.stderr.strip()[:200]))
    return json.loads(out.stdout)


def ver(tag):
    m = TAG_RE.match(tag or "")
    return tuple(int(x) for x in m.groups()) if m else None


def qualifying(releases, thr, win_start, win_end):
    """Releases meeting the criteria, earliest published first. Drafts have no published_at and
    are excluded; prereleases are not excluded by the criteria (flagged in the output)."""
    hits = []
    for r in releases:
        v = ver(r.get("tag_name"))
        if v is None or r.get("draft") or not r.get("published_at"):
            continue
        p = parse(r["published_at"])
        if v >= thr and win_start < p <= win_end:
            hits.append(r)
    return sorted(hits, key=lambda r: r["published_at"])


def fill(rel, releases, read_at, thr_tag, win_start, win_end):
    thr = ver(thr_tag)
    v = ver(rel["tag_name"])
    p = parse(rel["published_at"])
    older = [r for r in releases if r.get("published_at") and r["published_at"] < rel["published_at"]
             and not r.get("draft") and ver(r.get("tag_name"))]
    prev = max(older, key=lambda r: r["published_at"]) if older else None
    tpl = (HERE / "note_template.txt").read_text(encoding="utf-8")
    return tpl.format(
        read_at=read_at, name=rel.get("name") or rel["tag_name"], tag=rel["tag_name"],
        published_at=rel["published_at"], prerelease_json=json.dumps(bool(rel.get("prerelease"))),
        draft_json=json.dumps(bool(rel.get("draft"))), target=rel.get("target_commitish", ""),
        api_url="https://api.github.com/repos/oven-sh/bun/releases/tags/" + rel["tag_name"],
        html_url=rel["html_url"], prev_tag=prev["tag_name"] if prev else "none",
        prev_published=prev["published_at"] if prev else "n/a", threshold_tag=thr_tag,
        win_start=iso(win_start), win_end=iso(win_end),
        ver_tuple="%d, %d, %d" % v, thr_tuple="%d, %d, %d" % thr, cmp_sign="=" if v == thr else ">",
        after_h="%.1f" % ((p - win_start).total_seconds() / 3600),
        before_h="%.1f" % ((win_end - p).total_seconds() / 3600),
    ).strip() + "\n"


def check_note(note):
    problems = []
    if len(note) > 2000:
        problems.append("note is %d chars (> 2000)" % len(note))
    if "{" in note or "}" in note:
        problems.append("unfilled placeholder")
    low = note.lower()
    problems += ["banned word: " + w.strip() for w in BANNED if w in low]
    return problems


def selftest():
    def r(tag, ts, draft=False, pre=False):
        return {"tag_name": tag, "published_at": ts, "draft": draft, "prerelease": pre}
    thr = ver(THRESHOLD)
    cases = [
        (r("bun-v1.4.6", "2026-12-01T10:00:00Z"), True, "exact threshold inside window"),
        (r("bun-v1.10.0", "2026-12-01T10:00:00Z"), True, "1.10.0 > 1.4.6 numerically, not as text"),
        (r("bun-v2.0.0", "2026-12-11T00:00:00Z"), True, "at window end (at or before)"),
        (r("bun-v1.4.6", "2026-11-28T00:00:00Z"), False, "at window start (strictly after)"),
        (r("bun-v1.4.6", "2026-12-11T00:00:01Z"), False, "after window end"),
        (r("bun-v1.4.5", "2026-12-01T10:00:00Z"), False, "lower version"),
        (r("bun-v1.4.6-canary.1", "2026-12-01T10:00:00Z"), False, "not of the form bun-vX.Y.Z"),
        (r("canary", "2026-12-01T10:00:00Z", pre=True), False, "canary tag"),
        (r("bun-v1.4.6", None, draft=True), False, "draft (no published_at)"),
        (r("bun-v1.4.6", "2026-12-01T10:00:00Z", pre=True), True, "prerelease flag not excluded by criteria"),
    ]
    bad = 0
    for rec, want, why in cases:
        got = bool(qualifying([rec], thr, WIN_START, WIN_END))
        bad += got != want
        print("%s %-22s %-22s -> %-5s (%s)" % ("ok  " if got == want else "FAIL", rec["tag_name"], rec["published_at"], got, why))
    print("selftest:", "PASS" if not bad else "%d FAIL" % bad)
    return 0 if not bad else 2


def auto_send(note_path, published, link, claim, problems, test=False):
    """2026-11-29 session B (CLAUDE.md step 6, user-approved auto-submit): with env AUTO_SUBMIT=1 hand the
    filled note to scripts/auto_submit.py, which re-checks every gate itself; AUTO_SUBMIT=dry runs it with
    --dry-run (allowed in --test mode). Without the env var nothing is sent."""
    import os
    mode = os.environ.get("AUTO_SUBMIT", "")
    if mode not in ("1", "dry") or (test and mode != "dry"):
        return
    if problems:
        print("AUTO_ABORT note check failed:", "; ".join(problems), flush=True)
        return
    cmd = [sys.executable, "-I", str(ROOT / "scripts" / "auto_submit.py"), "--market", MARKET, "--direction", "Yes",
           "--note-file", str(note_path), "--published", published, "--link", link, "--claim", claim[:300]]
    cmd += ["--dry-run"] if mode == "dry" else ["--wait"]
    env = dict(os.environ, DELPHI_AGENT_ID="chill-miner-2")
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env,
                       cwd=str(ROOT))
    print(r.stdout[-2000:], r.stderr[-600:], flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", metavar="TAG", help="pretend the threshold is this existing tag")
    ap.add_argument("--selftest", action="store_true", help="check the matching rules on made-up records")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    thr_tag, win_start, win_end = THRESHOLD, WIN_START, WIN_END
    if a.test:
        if ver(a.test) is None:
            sys.exit("--test needs a tag like bun-v1.4.5")
        thr_tag = a.test
    read_at = iso(datetime.now(timezone.utc))
    try:
        releases = gh("repos/oven-sh/bun/releases?per_page=30")
    except Exception as e:  # noqa: BLE001
        print("ERROR reading releases:", e)
        return 2
    if a.test:
        r0 = next((r for r in releases if r.get("tag_name") == a.test), None)
        if not r0:
            print("ERROR: tag %s not in the first 30 releases" % a.test)
            return 2
        win_start = parse(r0["published_at"]) - timedelta(days=1)
        win_end = parse(r0["published_at"]) + timedelta(days=13)
        print("[TEST] threshold %s, window (%s, %s]" % (thr_tag, iso(win_start), iso(win_end)))
    hits = qualifying(releases, ver(thr_tag), win_start, win_end)
    if not hits:
        latest = next((r for r in releases if ver(r.get("tag_name")) and r.get("published_at")), None)
        print("NO SIGNAL | read %s via gh api repos/oven-sh/bun/releases | latest bun-vX.Y.Z release %s "
              "published_at %s | need %s+ published in (%s, %s]" % (
                  read_at, latest and latest["tag_name"], latest and latest["published_at"], thr_tag,
                  iso(win_start), iso(win_end)))
        return 1
    rel = hits[0]
    note = fill(rel, releases, read_at, thr_tag, win_start, win_end)
    problems = check_note(note)
    if a.test:
        out = HERE / "test_note_filled.txt"
    else:
        out = ROOT / "submissions" / (datetime.now(timezone.utc).strftime("%Y%m%d") + "_" + SHORT) / "note_final.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(note, encoding="utf-8")
    link = "https://api.github.com/repos/oven-sh/bun/releases/tags/" + rel["tag_name"]
    rel_note = pathlib.Path("..") / out.relative_to(ROOT)
    print(("[TEST] " if a.test else "") + "SEND YES")
    print("record: %s published_at %s (GitHub), read %s via gh api repos/oven-sh/bun/releases" % (
        rel["tag_name"], rel["published_at"], read_at))
    if rel.get("prerelease"):
        print("WARNING: prerelease=true. The criteria do not exclude prereleases; tag form still bun-vX.Y.Z.")
    if len(hits) > 1:
        print("also qualifying:", ", ".join(r["tag_name"] for r in hits[1:]))
    print("link:", link)
    print("note: %s (%d chars)" % (out, len(note)))
    print("note check:", "OK" if not problems else "FAIL " + "; ".join(problems))
    p = "DELPHI_AGENT_ID=chill-miner-2 "
    print("commands (bash; cd \"%s\" first; read entry-state's judgementPotRemainingBaseUnits / 1e6 as POT):" % SKILLS.as_posix())
    for c in [
        p + "npm run evidence -- entry-state --market " + MARKET,
        p + "python -I ../scripts/freshness_check.py --market %s --published %s --live-pot POT" % (MARKET, rel["published_at"]),
        p + "npm run evidence -- list --market " + MARKET,
        p + "npm run evidence -- limits",
        p + "npm run evidence -- claim --market %s --note \"%s published %s\"" % (MARKET, rel["tag_name"], rel["published_at"]),
        p + "npm run evidence -- submit --market %s --note-file %s --link %s" % (MARKET, rel_note.as_posix(), link),
        p + "npm run evidence -- result --id <id> --wait",
    ]:
        print("  " + c)
    print("--- note ---")
    print(note, end="")
    print()
    auto_send(out, rel["published_at"], link, "%s published %s" % (rel["tag_name"], rel["published_at"]), problems,
              test=bool(a.test))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
