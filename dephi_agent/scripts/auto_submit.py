"""Auto-submit one piece of evidence without the main session (user approved 2026-11-29, CLAUDE.md step 6).

Called by watcher scripts the moment a decisive record appears and the market's own sending rule is met.
It re-checks everything itself and submits only if every gate passes:
  direction lock (tracking/directions.json), entry-state canSubmit and slots left, hourly limit and tier
  (`limits`), freshness_check FRESH, note <= 8,000 chars, note + links + files <= 3, no judge-directed wording,
  no placeholders left.
Then: claim, submit, record the direction lock, append tracking/auto_submit.log, optionally wait for the verdict.

Usage (from dephi_agent/):
  python -I scripts/auto_submit.py --market 0x... --direction No --note-file submissions/x/note.txt \
      --published 2026-11-29T17:35:42Z [--link URL] [--file path] --claim "short label" [--wait] [--dry-run]
      [--gdelt-query "<news query>"] [--value 4.5 --key score_gap]
Any of --gdelt-query / --value+--key replaces freshness_check with novelty_check (freshness + GDELT news +
change since the last stored reading); then the submission goes ahead only if novelty_check says NEW.
Prints one final line: AUTO_SUBMITTED id=... | AUTO_ABORT <reason> | AUTO_DRY_RUN ok.
Exit: 0 submitted / dry-run ok, 1 aborted by a gate, 2 error.
"""
import argparse
import datetime as dt
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SDK = ROOT / "gensyn-delphi-skills"
LOCKS = ROOT / "tracking" / "directions.json"
LOG = ROOT / "tracking" / "auto_submit.log"
NPM = "npm.cmd" if sys.platform.startswith("win") else "npm"
BAD_WORDS = re.compile(r"\bjudge\b|\byou should\b|\bplease\b|\bmust resolve\b|\bclearly\b", re.I)


def gate(s):
    """s: dict with market, direction, locked, can_submit, remaining, left_this_hour, tier, freshness, note,
    n_links, n_files. Returns (ok, reason)."""
    if s["direction"] not in ("Yes", "No"):
        return False, f"bad direction {s['direction']!r}"
    if s["locked"] and s["locked"] != s["direction"]:
        return False, f"direction lock is {s['locked']}, refusing {s['direction']}"
    if not s["can_submit"]:
        return False, "entry-state canSubmit false"
    if s["remaining"] < 1:
        return False, "no submissions left on this market"
    if str(s["tier"]).lower() != "standard":
        return False, f"account tier {s['tier']}"
    if s.get("yield_floor", 0) > 0 and s.get("yield_value", 0) < s["yield_floor"]:
        return False, f"yield {s.get('yield_value')} below live floor {s['yield_floor']} (more low-reward submissions risk Restricted)"
    if s["left_this_hour"] < 1:
        return False, "hourly limit used up"
    if s["freshness"] not in ("FRESH", "NEW") and not s.get("allow_stale"):  # NEW from novelty_check, FRESH from freshness_check
        return False, f"freshness {s['freshness']}"
    if len(s["note"]) > 8000:
        return False, "note over 8,000 chars"
    if 1 + s["n_links"] + s["n_files"] > 3:
        return False, "more than 3 items"
    if BAD_WORDS.search(s["note"]):
        return False, "judge-directed or persuasive wording"
    if re.search(r"<[A-Z_]+>|<N>|\{[A-Z_]+\}", s["note"]):
        return False, "placeholder left in note"
    return True, "ok"


def check_cmd(market, published, pot, gdelt_query=None, value=None, key=None, py=sys.executable):
    """Command for the novelty gate: plain freshness_check unless a novelty option is given."""
    if (value is None) != (key is None):
        raise ValueError("--value and --key go together")
    if not gdelt_query and value is None:
        return [py, "-I", str(ROOT / "scripts" / "freshness_check.py"), "--market", market,
                "--published", published, "--live-pot", str(pot)]
    cmd = [py, "-I", str(ROOT / "scripts" / "novelty_check.py"), "--market", market,
           "--published", published, "--live-pot", str(pot)]
    if gdelt_query:
        cmd += ["--query", gdelt_query]
    if value is not None:
        cmd += ["--value", str(value), "--key", key]
    return cmd


def parse_json(text):
    """Last top-level JSON object in the output (`result --wait` prints one object per poll)."""
    dec, objs, i = json.JSONDecoder(), [], text.find("{")
    while i >= 0:
        try:
            obj, end = dec.raw_decode(text, i)
            objs.append(obj)
            i = text.find("{", end)
        except json.JSONDecodeError:
            i = text.find("{", i + 1)
    if not objs:
        raise ValueError(f"no JSON in output: {text[:300]}")
    return objs[-1]


def npm(*args):
    r = subprocess.run([NPM, "run", "-s", "evidence", "--", *args], cwd=SDK, capture_output=True, text=True,
                       encoding="utf-8")
    return r.stdout + r.stderr


def load_locks():
    return json.loads(LOCKS.read_text(encoding="utf-8")) if LOCKS.exists() else {}


def log(line):
    with LOG.open("a", encoding="utf-8") as f:
        f.write(f"{dt.datetime.now(dt.timezone.utc):%FT%TZ} {line}\n")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--market", required=True)
    ap.add_argument("--direction", required=True)
    ap.add_argument("--note-file", required=True)
    ap.add_argument("--published", required=True)
    ap.add_argument("--link", action="append", default=[])
    ap.add_argument("--file", action="append", default=[])
    ap.add_argument("--claim", required=True)
    ap.add_argument("--wait", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--allow-stale", action="store_true",
                    help="volume mode (user 2026-11-29: cover every open market): submit even if freshness is STALE/UNSURE")
    ap.add_argument("--gdelt-query", help="news query; switches the gate to novelty_check")
    ap.add_argument("--value", help="reading value for novelty_check's change check (needs --key)")
    ap.add_argument("--key", help="reading name for novelty_check's change check (needs --value)")
    a = ap.parse_args()
    check_cmd(a.market, a.published, 0, a.gdelt_query, a.value, a.key)  # refuse a lone --value/--key early
    m = a.market.lower()
    note_path = (ROOT / a.note_file) if not pathlib.Path(a.note_file).is_absolute() else pathlib.Path(a.note_file)
    note = note_path.read_text(encoding="utf-8")
    files = [str((ROOT / f) if not pathlib.Path(f).is_absolute() else pathlib.Path(f)) for f in a.file]
    for f in files:
        if not pathlib.Path(f).exists():
            raise FileNotFoundError(f)

    es = parse_json(npm("entry-state", "--market", m))
    lim = parse_json(npm("limits"))
    pot = int(es.get("judgementPotRemainingBaseUnits", "0")) / 1e6
    fr = subprocess.run(check_cmd(m, a.published, pot, a.gdelt_query, a.value, a.key), capture_output=True,
                        text=True, encoding="utf-8")
    fresh_line = fr.stdout.strip().splitlines()[-1] if fr.stdout.strip() else fr.stderr.strip()
    state = dict(
        market=m, direction=a.direction, locked=load_locks().get(m), can_submit=bool(es.get("canSubmit")),
        remaining=int(es.get("remainingOnMarket", 0)), left_this_hour=int(lim.get("submitsLeftThisHour", 0)),
        tier=(lim.get("standing") or {}).get("tier", "unknown"), freshness=fresh_line.split(" ")[0],
        yield_value=float(((lim.get("standing") or {}).get("yield") or {}).get("value", 0) or 0),
        yield_floor=float(((lim.get("standing") or {}).get("yield") or {}).get("floor", 0) or 0),
        note=note, n_links=len(a.link), n_files=len(files), allow_stale=a.allow_stale,
    )
    ok, why = gate(state)
    summary = (f"market={m} dir={a.direction} pot={pot} remaining={state['remaining']} "
               f"hour_left={state['left_this_hour']} tier={state['tier']} | {fresh_line}")
    if not ok:
        log(f"ABORT {why} {summary}")
        print(f"AUTO_ABORT {why} | {summary}")
        return 1
    if a.dry_run:
        print(f"AUTO_DRY_RUN ok | {summary}")
        return 0

    npm("claim", "--market", m, "--note", a.claim[:300])
    args = ["submit", "--market", m, "--note-file", str(note_path)]
    for link in a.link:
        args += ["--link", link]
    for f in files:
        args += ["--file", f]
    sub = parse_json(npm(*args))
    sid = sub.get("id")
    if not sid:
        log(f"ERROR submit returned no id {json.dumps(sub)[:300]}")
        print(f"AUTO_ABORT submit failed: {json.dumps(sub)[:300]}")
        return 2
    locks = load_locks()
    locks.setdefault(m, a.direction)
    LOCKS.write_text(json.dumps(locks, indent=1, sort_keys=True), encoding="utf-8")
    log(f"SUBMITTED id={sid} {summary}")
    print(f"AUTO_SUBMITTED id={sid} | {summary}")
    if a.wait:
        res = parse_json(npm("result", "--id", sid, "--wait"))
        mk = (res.get("markets") or [{}])[0]
        verdict = f"verdict={mk.get('verdict')} reward={(mk.get('bounty') or {}).get('amount')} zero={mk.get('zeroPayReason')}"
        log(f"RESULT id={sid} {verdict}")
        print(f"AUTO_RESULT id={sid} {verdict}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # noqa: BLE001
        print(f"AUTO_ABORT error {type(e).__name__}: {e}")
        try:
            log(f"ERROR {type(e).__name__}: {e}")
        except Exception:  # noqa: BLE001
            pass
        sys.exit(2)
