"""Download the IETF Datatracker API records used by analyze.py, one JSON file per endpoint.

Usage:  python -I fetch_api.py [--tag retrieved20261126] [--since 2025-03-01]
Writes: sources/api_<tag>/<name>.json  (all pages merged: {"fetched_utc", "query", "objects": [...]})

Endpoints (all public, no login):
  positions   /api/v1/doc/ballotpositiondocevent/?time__gte=<since>      every ballot position event
  telechat    /api/v1/doc/telechatdocevent/?time__gte=<since-60d>         every agenda scheduling event
  ballots     /api/v1/doc/ballotdocevent/?time__gte=<since-120d>          created/closed ballot events
  telechatdates /api/v1/iesg/telechatdate/                                 telechat calendar
One request per second, User-Agent "evidence-mining-agent/0.1".
"""
import datetime as dt
import json
import os
import sys
import time
import urllib.request

BASE = "https://datatracker.ietf.org"
UA = "evidence-mining-agent/0.1"
HERE = os.path.dirname(os.path.abspath(__file__))


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:  # noqa: BLE001
            print(f"  retry {attempt + 1} after error: {e}", file=sys.stderr)
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"failed: {url}")


def fetch_all(path, page=500):
    url = f"{BASE}{path}{'&' if '?' in path else '?'}format=json&limit={page}"
    out, n = [], 0
    while url:
        d = get(url)
        out.extend(d["objects"])
        n += 1
        nxt = d["meta"].get("next")
        print(f"  page {n}: {len(out)}/{d['meta']['total_count']}", file=sys.stderr)
        url = f"{BASE}{nxt}" if nxt else None
        time.sleep(1)
    return out


def main():
    args = sys.argv[1:]
    tag = args[args.index("--tag") + 1] if "--tag" in args else "retrieved" + dt.datetime.utcnow().strftime("%Y%m%d")
    since = args[args.index("--since") + 1] if "--since" in args else "2025-03-01"
    s = dt.date.fromisoformat(since)
    early = (s - dt.timedelta(days=60)).isoformat()
    earlier = (s - dt.timedelta(days=120)).isoformat()
    outdir = os.path.join(HERE, "sources", f"api_{tag}")
    os.makedirs(outdir, exist_ok=True)
    jobs = {
        "positions": f"/api/v1/doc/ballotpositiondocevent/?time__gte={since}",
        "telechat": f"/api/v1/doc/telechatdocevent/?time__gte={early}",
        "ballots": f"/api/v1/doc/ballotdocevent/?time__gte={earlier}",
        "telechatdates": "/api/v1/iesg/telechatdate/?",
    }
    only = [a for a in args if a in jobs]
    for name, path in jobs.items():
        if only and name not in only:
            continue
        print(f"{name}: {path}", file=sys.stderr)
        t0 = dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        objs = fetch_all(path)
        with open(os.path.join(outdir, f"{name}.json"), "w", encoding="utf-8") as f:
            json.dump({"fetched_utc": t0, "query": BASE + path, "objects": objs}, f, ensure_ascii=False)
        print(f"  saved {len(objs)} objects", file=sys.stderr)


if __name__ == "__main__":
    main()
