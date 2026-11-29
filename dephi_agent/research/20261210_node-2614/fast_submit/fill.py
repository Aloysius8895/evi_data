"""Fast submit for market 0x3c8a...b4b0: nodejs.org/dist/index.json lists v26.14.0 or later (stable),
date on or before 2026-12-11, first appearing after 2026-11-24T09:13:13.143Z.

Polling reads only paths that nodejs.org/robots.txt allows or GitHub:
  - https://nodejs.org/dist/latest/SHASUMS256.txt (robots: Allow /dist/latest/), cache-busting query
  - gh api repos/nodejs/node/releases
robots.txt has "Disallow: /dist/", so index.json (the resolution source) is read only once a signal
appears (or with --index): one cache-busting read plus one plain read to see what the CDN serves.
The CDN caches index.json up to 4 h (s-maxage=14400), so a plain read can lag the origin.

On a hit it fills note_template.txt, writes submissions/<YYYYMMDD>_node-2614/note_final.txt and prints
SEND YES with the commands. Otherwise prints NO SIGNAL and the current state on one line.

Usage (any directory):
  python -I fill.py                    live check
  python -I fill.py --index            also read index.json now, without waiting for a signal
  python -I fill.py --test v26.13.1    pretend the threshold is this existing version (window start
                                       moved before it); writes fast_submit/test_note_filled.txt
  python -I fill.py --selftest         matching rules on made-up entries
Exit code: 0 SEND, 1 NO SIGNAL, 2 error.
No decisive No is possible before the evidence cutoff (2026-12-10 23:59 UTC), so no SEND NO.
"""
import argparse
import json
import pathlib
import re
import subprocess
import sys
import time
import urllib.request
from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

MARKET = "0x3c8a98eb4ebca3156af93bf85c76bb3ac13ab4b0"
SHORT = "node-2614"
GH = "C:/Users/User/tools/gh/bin/gh.exe"
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]  # dephi_agent/
SKILLS = ROOT / "gensyn-delphi-skills"
SNAP = HERE.parent / "sources" / "index_20261126T1819Z.json"
SNAP_READ = "2026-11-26 18:19 UTC"
SNAP_LM = "Thu, 26 Nov 2026 08:44:21 GMT"
THRESHOLD = "v26.14.0"
WIN_START = "2026-11-24T09:13:13.143Z"
DATE_LIMIT = "2026-12-11"
INDEX = "https://nodejs.org/dist/index.json"
LATEST = "https://nodejs.org/dist/latest/SHASUMS256.txt"
UA = "evidence-research-watch/0.1"
VER_RE = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")  # stable only; v27.0.0-alpha.* is excluded
BANNED = ["judge", "reviewer", "forecaster", "clearly", "definitely", "certainly", "strongly",
          "obviously", "undeniabl", "must be", "should ", "confirms", "proves", "guarantee"]


def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def ver(v):
    m = VER_RE.match(v or "")
    return tuple(int(x) for x in m.groups()) if m else None


def qualifies(v, thr):
    """>= threshold within the same major, or any later major (both are >= thr as tuples)."""
    t = ver(v)
    return t is not None and t >= thr


def http(url, bust=False):
    if bust:
        url += ("&" if "?" in url else "?") + "t=%d" % int(time.time())
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8"), r.headers.get("Last-Modified"), r.headers.get("CF-Cache-Status")


def gh(path):
    out = subprocess.run([GH, "api", path], capture_output=True, text=True, encoding="utf-8",
                         errors="replace", timeout=60)
    if out.returncode != 0:
        raise RuntimeError("gh api %s: %s" % (path, out.stderr.strip()[:200]))
    return json.loads(out.stdout)


def lm_iso(lm):
    return parsedate_to_datetime(lm).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") if lm else None


def index_hits(entries, thr, date_limit):
    return [e for e in entries if qualifies(e.get("version"), thr) and e.get("date", "9999") <= date_limit]


def selftest():
    thr = ver(THRESHOLD)
    cases = [
        ({"version": "v26.14.0", "date": "2026-11-30"}, True, "exact threshold"),
        ({"version": "v26.14.1", "date": "2026-12-11"}, True, "higher patch, date at limit"),
        ({"version": "v26.100.0", "date": "2026-12-01"}, True, "numeric, not text, ordering"),
        ({"version": "v27.0.0", "date": "2026-12-01"}, True, "later major, stable"),
        ({"version": "v26.14.0", "date": "2026-12-12"}, False, "date after limit"),
        ({"version": "v26.13.2", "date": "2026-12-01"}, False, "lower minor"),
        ({"version": "v24.23.0", "date": "2026-11-30"}, False, "other release line"),
        ({"version": "v27.0.0-alpha.0.2.0", "date": "2026-11-25"}, False, "prerelease: not counted here"),
        ({"version": "v26.14.0-rc.1", "date": "2026-11-30"}, False, "release candidate"),
    ]
    bad = 0
    for e, want, why in cases:
        got = bool(index_hits([e], thr, DATE_LIMIT))
        bad += got != want
        print("%s %-22s %s -> %-5s (%s)" % ("ok  " if got == want else "FAIL", e["version"], e["date"], got, why))
    print("selftest:", "PASS" if not bad else "%d FAIL" % bad)
    return 0 if not bad else 2


def check_note(note):
    problems = []
    if len(note) > 2000:
        problems.append("note is %d chars (> 2000)" % len(note))
    if re.search(r"\{[a-z_]+\}", note):
        problems.append("unfilled placeholder")
    low = note.lower()
    problems += ["banned word: " + w.strip() for w in BANNED if w in low]
    return problems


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


def send_without_index(read_at, latest_v, latest_lm, gh_rel, thr, thr_s):
    """Note from robots-allowed records only: GitHub release and nodejs.org/dist/latest/SHASUMS256.txt."""
    cands = sorted({r["tag_name"] for r in gh_rel} | ({latest_v} if latest_v and qualifies(latest_v, thr) else set()),
                   key=ver)
    v = cands[0]
    ghr = next((r for r in gh_rel if r["tag_name"] == v), None)
    facts, srcs, times = [], [], []
    if ghr:
        facts.append('The nodejs/node GitHub release "%s" (tag %s) has published_at %s.' % (ghr["name"], v, ghr["published_at"]))
        srcs.append("%s (GitHub releases API, read %s)" % (ghr["html_url"], read_at))
        times.append(ghr["published_at"])
    if latest_v == v:
        facts.append("%s lists node-%s files (Last-Modified %s)." % (LATEST, v, latest_lm))
        srcs.append("%s (read %s)" % (LATEST, read_at))
        times.append(latest_lm)
    published = min(times)
    note = (
        "1) Fact and date: Node.js %s was released. %s\n\n"
        "2) Source: %s.\n\n"
        "3) Relevance: Yes requires https://nodejs.org/dist/index.json to list Node.js %s or later with a release "
        "date on or before %s. %s is that version or later and was published on %s, before %s.\n\n"
        "4) Calculation: version %s compared with %s as numbers: (%s) %s (%s).\n"
    ) % (v, " ".join(facts), "; ".join(srcs), thr_s, DATE_LIMIT, v, published[:10], DATE_LIMIT, v, thr_s,
         "%d, %d, %d" % ver(v), "=" if ver(v) == thr else ">", "%d, %d, %d" % thr)
    problems = check_note(note)
    out = ROOT / "submissions" / (datetime.now(timezone.utc).strftime("%Y%m%d") + "_" + SHORT) / "note_final.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(note, encoding="utf-8")
    rel_note = (pathlib.Path("..") / out.relative_to(ROOT)).as_posix()
    link = ghr["html_url"] if ghr else LATEST
    print("SEND YES (index.json not read: robots Disallow /dist/)")
    print("record: %s, earliest public time %s" % (v, published))
    print("link:", link)
    print("note: %s (%d chars)" % (out, len(note)))
    print("note check:", "OK" if not problems else "FAIL " + "; ".join(problems))
    p = "DELPHI_AGENT_ID=chill-miner-2 "
    print("commands (bash; cd \"%s\" first; POT = judgementPotRemainingBaseUnits / 1e6):" % SKILLS.as_posix())
    for c in [p + "npm run evidence -- entry-state --market " + MARKET,
              p + "python -I ../scripts/freshness_check.py --market %s --published %s --live-pot POT" % (MARKET, published),
              p + "npm run evidence -- list --market " + MARKET, p + "npm run evidence -- limits",
              p + "npm run evidence -- claim --market %s --note \"Node.js %s released %s\"" % (MARKET, v, published),
              p + "npm run evidence -- submit --market %s --note-file %s --link %s" % (MARKET, rel_note, link),
              p + "npm run evidence -- result --id <id> --wait"]:
        print("  " + c)
    print("--- note ---")
    print(note, end="")
    print()
    auto_send(out, published, link, "Node.js %s released %s" % (v, published), problems)
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", metavar="VERSION", help="pretend the threshold is this existing version")
    ap.add_argument("--index", action="store_true", help="read index.json now")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    thr_s, win_start = THRESHOLD, WIN_START
    if a.test:
        if ver(a.test) is None:
            sys.exit("--test needs a version like v26.13.1")
        thr_s = a.test
    thr = ver(thr_s)
    read_at = now_iso()

    # 1. signals from robots-allowed path and GitHub
    latest_v, latest_lm = None, None
    try:
        body, lm, _ = http(LATEST, bust=True)
        m = re.search(r"node-(v\d+\.\d+\.\d+)-", body)
        latest_v, latest_lm = (m.group(1) if m else None), lm_iso(lm)
    except Exception as e:  # noqa: BLE001
        print("warn: dist/latest read failed:", e)
    gh_rel = []
    try:
        gh_rel = [r for r in gh("repos/nodejs/node/releases?per_page=20")
                  if not r.get("draft") and qualifies(r.get("tag_name"), thr)]
    except Exception as e:  # noqa: BLE001
        print("warn: GitHub releases read failed:", e)
    signal = (latest_v and qualifies(latest_v, thr)) or bool(gh_rel)
    if not (signal or a.index or a.test):
        print("NO SIGNAL | read %s | dist/latest = %s (Last-Modified %s) | GitHub stable releases >= %s: none "
              "| index.json not read (robots Disallow /dist/)" % (read_at, latest_v, latest_lm, thr_s))
        return 1
    if signal and not (a.index or a.test):
        # 2026-11-28 session B: robots.txt disallows /dist/ (index.json), so the default path never reads it.
        return send_without_index(read_at, latest_v, latest_lm, gh_rel, thr, thr_s)

    # 2. the resolution source, read once (origin via cache-busting) and once plain (what the CDN serves)
    try:
        body, idx_lm, _ = http(INDEX, bust=True)
        entries = json.loads(body)
    except Exception as e:  # noqa: BLE001
        print("ERROR reading index.json:", e)
        return 2
    hits = index_hits(entries, thr, DATE_LIMIT)
    if a.test:
        d0 = min(e["date"] for e in hits) if hits else None
        win_start = (datetime.strptime(d0, "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%dT00:00:00.000Z") if d0 else WIN_START
        print("[TEST] threshold %s, window start %s, date limit %s" % (thr_s, win_start, DATE_LIMIT))
    if not hits:
        top26 = next((e["version"] for e in entries if (ver(e["version"]) or (0,))[0] == thr[0]), None)
        print("NO SIGNAL | read %s | signal from dist/latest=%s / GitHub=%s but index.json has no stable >= %s "
              "with date <= %s; highest v%d entry %s; index Last-Modified %s" % (
                  read_at, latest_v, [r["tag_name"] for r in gh_rel], thr_s, DATE_LIMIT, thr[0], top26, lm_iso(idx_lm)))
        return 1
    e = min(hits, key=lambda x: ver(x["version"]))  # the lowest qualifying version is the cleanest record
    try:
        plain = json.loads(http(INDEX)[0])
        cdn_ok = any(x.get("version") == e["version"] for x in plain)
    except Exception:  # noqa: BLE001
        cdn_ok = None

    # 3. first appearance: absent from the copy read 2026-11-26 18:19 UTC (after windowStart)
    try:
        snap = json.loads(SNAP.read_text(encoding="utf-8"))
        in_snap = any(x.get("version") == e["version"] for x in snap)
        snap_top = next((x for x in snap if (ver(x["version"]) or (0,))[0] == thr[0]), None)
    except Exception:  # noqa: BLE001
        in_snap, snap_top = None, None
    if in_snap is False:
        appear_line = ("The copy of the same file read %s (Last-Modified %s) had no %s entry; its highest v%d entry "
                       "was %s, date %s." % (SNAP_READ, SNAP_LM, e["version"], thr[0], snap_top["version"], snap_top["date"]))
        appear_rel = ", and it is absent from the copy read %s, which is after %s" % (SNAP_READ, WIN_START)
    elif in_snap:
        appear_line = "The entry was already present in the copy read %s." % SNAP_READ
        appear_rel = "; it was already present in the copy read %s" % SNAP_READ
    else:
        appear_line, appear_rel = "", ""

    ghr = next((r for r in gh_rel if r["tag_name"] == e["version"]), None)
    other = []
    if ghr:
        other.append('The nodejs/node GitHub release "%s" has published_at %s (%s).' % (ghr["name"], ghr["published_at"], ghr["html_url"]))
    if latest_v == e["version"]:
        other.append("%s lists node-%s files, Last-Modified %s." % (LATEST, latest_v, latest_lm))
    keys = ["version", "date", "npm", "v8", "modules", "lts", "security"]
    entry_quote = "{" + ",".join('"%s":%s' % (k, json.dumps(e[k])) for k in keys if k in e) + "}"
    lts = e.get("lts")
    tpl = (HERE / "note_template.txt").read_text(encoding="utf-8")
    v, t = ver(e["version"]), thr
    note = tpl.format(
        read_at=read_at, version=e["version"], date=e["date"],
        lts_clause=(', lts "%s"' % lts) if lts else "", appear_line=appear_line, entry_quote=entry_quote,
        other_line=" ".join(other), threshold=thr_s, thr_major=thr[0], date_limit=DATE_LIMIT,
        win_start=win_start, appear_rel=appear_rel, ver_tuple="%d, %d, %d" % v, thr_tuple="%d, %d, %d" % t,
        cmp_sign="=" if v == t else ">",
        days_before=(date.fromisoformat(DATE_LIMIT) - date.fromisoformat(e["date"])).days,
    ).replace("\n\n\n", "\n\n").strip() + "\n"
    problems = check_note(note)

    times = [x for x in [latest_lm if latest_v == e["version"] else None, ghr and ghr["published_at"]] if x]
    published = min(times) if times else lm_iso(idx_lm)
    if a.test:
        out = HERE / "test_note_filled.txt"
    else:
        out = ROOT / "submissions" / (datetime.now(timezone.utc).strftime("%Y%m%d") + "_" + SHORT) / "note_final.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(note, encoding="utf-8")
    rel_note = (pathlib.Path("..") / out.relative_to(ROOT)).as_posix()
    print(("[TEST] " if a.test else "") + "SEND YES")
    print("record: index.json entry %s date %s, read %s from %s; earliest public time %s "
          "(dist/latest Last-Modified %s; GitHub published_at %s; index.json Last-Modified %s)" % (
              e["version"], e["date"], read_at, INDEX, published,
              latest_lm if latest_v == e["version"] else "n/a", ghr and ghr["published_at"], lm_iso(idx_lm)))
    if cdn_ok is False:
        print("WARNING: the plain URL (CDN copy) does not list %s yet; it may lag up to 4 h. Re-run before submit." % e["version"])
    if len(hits) > 1:
        print("also qualifying:", ", ".join(x["version"] for x in hits if x is not e))
    print("link:", INDEX)
    print("note: %s (%d chars)" % (out, len(note)))
    print("note check:", "OK" if not problems else "FAIL " + "; ".join(problems))
    p = "DELPHI_AGENT_ID=chill-miner-2 "
    print("commands (bash; cd \"%s\" first; read entry-state's judgementPotRemainingBaseUnits / 1e6 as POT):" % SKILLS.as_posix())
    for c in [
        p + "npm run evidence -- entry-state --market " + MARKET,
        p + "python -I ../scripts/freshness_check.py --market %s --published %s --live-pot POT" % (MARKET, published),
        p + "npm run evidence -- list --market " + MARKET,
        p + "npm run evidence -- limits",
        p + "npm run evidence -- claim --market %s --note \"index.json lists %s date %s\"" % (MARKET, e["version"], e["date"]),
        p + "npm run evidence -- submit --market %s --note-file %s --link %s" % (MARKET, rel_note, INDEX),
        p + "npm run evidence -- result --id <id> --wait",
    ]:
        print("  " + c)
    print("--- note ---")
    print(note, end="")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
