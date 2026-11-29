"""News radar: new GDELT articles for each watched market (user approved 2026-11-29).

For each entry {market, label, query} in tracking/radar_keywords.json, ask GDELT for articles seen in the last
--minutes (default 20), skip URLs already in tracking/.radar_seen.json, and print one line per new article:
  RADAR <market> <label> <seendate> <domain> <title> <url>
A failed lookup prints RADAR_ERROR <market> <label> <reason> and the pass goes on. Each pass ends with
RADAR_DONE entries=<n> new=<n> errors=<n>. Requests share gdelt.py's limiter (one per 6 s across processes),
so a pass over 12 entries takes about 75 s.

Usage (from dephi_agent/):
  python -I scripts/news_radar.py --once                 one pass
  python -I scripts/news_radar.py [--interval 15]        loop until 2026-12-11 17:00 UTC
Exit: 0 ok, 2 error.
"""
import argparse
import datetime as dt
import json
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import gdelt  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
KEYWORDS = ROOT / "tracking" / "radar_keywords.json"
SEEN = ROOT / "tracking" / ".radar_seen.json"
KEEP_DAYS = 14
STOP_AT = "2026-12-11T17:00:00Z"


def _now():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_keywords(path=KEYWORDS):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def _load_seen(path, now):
    path = pathlib.Path(path)
    seen = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    cut = (dt.datetime.strptime(now, "%Y-%m-%dT%H:%M:%SZ") - dt.timedelta(days=KEEP_DAYS)).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {u: t for u, t in seen.items() if t >= cut}


def run_pass(entries, seen_path=SEEN, recent=gdelt.recent, minutes=20, now=None):
    """One pass over all entries -> (RADAR lines, RADAR_ERROR lines). Saves seen URLs after each entry."""
    now = now or _now()
    seen = _load_seen(seen_path, now)
    lines, errors = [], []
    for e in entries:
        try:
            arts = recent(e["query"], minutes)
        except gdelt.GdeltError as err:
            errors.append(f"RADAR_ERROR {e['market']} {e['label']} {err}")
            if "429" in str(err):  # rate-limited: stop this pass instead of hammering (2026-11-29)
                errors.append("RADAR_ERROR pass stopped early after a 429")
                break
            continue
        for x in sorted(arts, key=lambda x: x.get("seendate", "")):
            url = x.get("url", "")
            if not url or url in seen:
                continue
            seen[url] = now
            title = " ".join(x.get("title", "").split())
            lines.append(f"RADAR {e['market']} {e['label']} {gdelt.iso(x['seendate'])} {x.get('domain', '')} {title} {url}")
        pathlib.Path(seen_path).write_text(json.dumps(seen, indent=0, sort_keys=True), encoding="utf-8")
    return lines, errors


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true", help="run one pass and exit")
    ap.add_argument("--minutes", type=int, default=20, help="GDELT look-back per query")
    ap.add_argument("--interval", type=float, default=15, help="minutes between passes when looping")
    a = ap.parse_args()
    entries = load_keywords()
    while True:
        lines, errors = run_pass(entries, minutes=a.minutes)
        for line in lines + errors:
            print(line, flush=True)
        print(f"RADAR_DONE {_now()} entries={len(entries)} new={len(lines)} errors={len(errors)}", flush=True)
        if a.once or _now() >= STOP_AT:
            return 0
        time.sleep(a.interval * 60)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # noqa: BLE001
        print(f"ERROR {type(e).__name__}: {e}")
        sys.exit(2)
