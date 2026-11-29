"""GDELT DOC 2.0 news search (free, no key): when did a fact first reach the news?

Library:
  first_seen(query, start_utc, end_utc) -> (earliest seendate "2026-11-28T12:00:00Z" or None, count, sample)
      sample: up to 5 (seendate, domain, title, url), earliest first. count is capped at 250 (one call).
  recent(query, minutes) -> list of article dicts (url, title, seendate, domain, sourcecountry, language)
CLI (from dephi_agent/):
  python -I scripts/gdelt.py first-seen "<query>" --since 2026-11-20T00:00:00Z [--until 2026-11-29T00:00:00Z]
  python -I scripts/gdelt.py recent "<query>" [--minutes 20]
Exit: 0 ok, 2 error.

GDELT allows one request per 5 seconds (else HTTP 429 with a text body). Every request from any process on
this machine goes through tracking/.gdelt_last_request: wait until >= 6 s after the last one. On 429, retry
after 15 s, 30 s, 60 s, then raise GdeltError. A non-JSON body is an error; {} or "" means no articles.
Coverage: about the last 3 months.
"""
import argparse
import datetime as dt
import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
STAMP = ROOT / "tracking" / ".gdelt_last_request"
API = "https://api.gdeltproject.org/api/v2/doc/doc"
UA = "evidence-mining-agent/0.1"
MIN_GAP = 20.0  # 2026-11-29: 6 s still got 429s; be gentle
BACKOFF = (60,)  # one retry only, so a block is not prolonged by hammering
LOCK_STALE = 120


class GdeltError(Exception):
    pass


def iso(seendate):
    """'20261128T120000Z' -> '2026-11-28T12:00:00Z'."""
    s = seendate.strip()
    return f"{s[0:4]}-{s[4:6]}-{s[6:8]}T{s[9:11]}:{s[11:13]}:{s[13:15]}Z"


def compact(iso_utc):
    """'2026-11-28T12:00:00Z' -> '20261128120000'."""
    return iso_utc.replace("-", "").replace(":", "").replace("T", "").rstrip("Z")[:14]


def http_get(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


def _lock(lock, sleep):
    while True:
        try:
            os.mkdir(lock)
            return
        except FileExistsError:
            try:
                if time.time() - os.path.getmtime(lock) > LOCK_STALE:
                    os.rmdir(lock)
                    continue
            except OSError:
                pass
            sleep(0.5)


def _wait_turn(stamp, clock, sleep):
    """Cross-process limiter: sleep until MIN_GAP after the last recorded request, then record this one."""
    stamp = pathlib.Path(stamp)
    lock = stamp.parent / (stamp.name + ".lock")
    _lock(lock, sleep)
    try:
        try:
            last = float(stamp.read_text().strip())
        except (OSError, ValueError):
            last = 0.0
        wait = MIN_GAP - (clock() - last)
        if wait > 0:
            sleep(wait)
        stamp.write_text(f"{clock():.3f}")
    finally:
        try:
            os.rmdir(lock)
        except OSError:
            pass


def _rate_limited(status, body):
    return status == 429 or "limit requests to one every" in body[:300].lower()


def fetch(params, get=None, clock=time.time, sleep=time.sleep, stamp=STAMP):
    """One GDELT DOC call -> list of article dicts."""
    get = get or http_get
    url = API + "?" + urllib.parse.urlencode(params)
    for attempt in range(len(BACKOFF) + 1):
        _wait_turn(stamp, clock, sleep)
        status, body = get(url)
        if not _rate_limited(status, body):
            break
        if attempt == len(BACKOFF):
            raise GdeltError(f"HTTP 429 rate-limited {len(BACKOFF) + 1} times, giving up: {body.strip()[:120]}")
        sleep(BACKOFF[attempt])
    if status != 200:
        raise GdeltError(f"HTTP {status}: {body.strip()[:200]}")
    text = body.strip()
    if not text:
        return []
    try:
        data = json.loads(text)
    except ValueError:
        raise GdeltError(f"non-JSON reply: {text[:200]}") from None
    if not isinstance(data, dict):
        raise GdeltError(f"unexpected reply: {text[:200]}")
    return list(data.get("articles") or [])


def _base(query):
    return {"query": query, "mode": "ArtList", "format": "json", "maxrecords": "250", "sort": "DateAsc"}


def first_seen(query, start_utc, end_utc, **kw):
    p = _base(query)
    p["startdatetime"], p["enddatetime"] = compact(start_utc), compact(end_utc)
    arts = sorted(fetch(p, **kw), key=lambda a: a.get("seendate", ""))
    sample = [(iso(a["seendate"]), a.get("domain", ""), a.get("title", ""), a.get("url", "")) for a in arts[:5]]
    return (sample[0][0] if sample else None), len(arts), sample


def recent(query, minutes, **kw):
    p = _base(query)
    p["timespan"] = f"{int(minutes)}min"
    return fetch(p, **kw)


def _now_iso():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("first-seen")
    f.add_argument("query")
    f.add_argument("--since", required=True)
    f.add_argument("--until")
    r = sub.add_parser("recent")
    r.add_argument("query")
    r.add_argument("--minutes", type=int, default=20)
    a = ap.parse_args()
    if a.cmd == "first-seen":
        until = a.until or _now_iso()
        first, count, sample = first_seen(a.query, a.since, until)
        top = f" | {sample[0][1]} \"{sample[0][2][:100]}\" {sample[0][3]}" if sample else ""
        print(f"FIRST_SEEN {first or 'none'} count={count}{'+' if count >= 250 else ''} query={a.query!r} "
              f"window={a.since}..{until}{top}")
    else:
        arts = recent(a.query, a.minutes)
        for x in arts:
            print(f"{iso(x['seendate'])} {x.get('domain', '')} {' '.join(x.get('title', '').split())} {x.get('url', '')}")
        print(f"RECENT count={len(arts)} query={a.query!r} minutes={a.minutes}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # noqa: BLE001
        print(f"ERROR {type(e).__name__}: {e}")
        sys.exit(2)
