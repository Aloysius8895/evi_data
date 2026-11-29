"""Watch primary records that markets resolve on, and report the moment one changes.

Each run fetches every source once, turns the raw response into a small snapshot,
compares it with the previous snapshot in tracking/watch_state.json, appends changes to
tracking/watch_events.jsonl and prints one line per change:
  WATCH_EVENT <source> <description>
A source that fails to fetch or parse prints  WATCH_ERROR <source> <reason>  and keeps
its old snapshot. The first run for a source only records a baseline (WATCH_BASELINE).

Sources (what the market resolves on):
  ietf_ballot   Datatracker ballot positions on draft-ietf-mpls-mna-ioam (any DISCUSS)
  bun_release   oven-sh/bun GitHub releases (bun-v1.4.6+ published 2026-11-28..12-11)
  node_index    nodejs.org/dist/index.json (v26.14.0+ dated before 12-11) and release PR #67664
  korea_agenda  Korean National Assembly plenary agenda (open API nekcaiymatialqlxr)
Each run makes 2 GitHub API requests (unauthenticated limit: 60 per hour).

Usage (from dephi_agent/):  .venv/Scripts/python.exe -I scripts/watch_sources.py
Loop for the main session: tracking/README.md, "监视器怎么跑".
"""
import json
import re

# Datatracker desc wordings (survey of 6,872 events, 2025-03 to 2026-11):
#   "[Ballot Position Update] New position, Yes, has been recorded for NAME"
#   "[Ballot Position Update] Position for NAME has been changed to X from Y"
#   "Ballot comment and discuss text updated for NAME"
_AD_NAME = re.compile(r"(?:recorded for|Position for|updated for) (.+?)(?: has been|$)", re.M)


def _tid(uri):
    return uri.rstrip("/").split("/")[-1]


def parse_ietf_ballot(raw_text):
    """Datatracker ballotpositiondocevent list -> latest position per AD."""
    positions = {}
    for o in sorted(json.loads(raw_text)["objects"], key=lambda o: o["time"]):
        m = _AD_NAME.search(o["desc"])
        name = m.group(1).strip() if m else "person " + _tid(o["balloter"])
        positions[name] = {"pos": _tid(o["pos"]), "time": o["time"]}
    return {"positions": positions,
            "discuss": sorted(n for n, p in positions.items() if p["pos"] == "discuss")}


def parse_bun_release(raw_text):
    """GitHub releases list -> {tag: published_at} and the most recently published tag."""
    releases = {r["tag_name"]: r["published_at"] for r in json.loads(raw_text)}
    latest = max(releases, key=lambda t: releases[t] or "") if releases else None
    return {"latest": latest, "releases": releases}


_V26 = re.compile(r"^v26\.(\d+)\.(\d+)$")


def parse_node_index(raw_text):
    """nodejs.org/dist/index.json -> first 5 entries, newest v26.x, and whether v26.14.0+ exists."""
    rows = json.loads(raw_text)
    v26 = [((int(m.group(1)), int(m.group(2))), r) for r in rows if (m := _V26.match(r["version"]))]
    top = max(v26, key=lambda x: x[0]) if v26 else None
    return {"latest": {r["version"]: r["date"] for r in rows[:5]},
            "v26_latest": {"version": top[1]["version"], "date": top[1]["date"]} if top else None,
            "has_v26_14_plus": bool(top) and top[0] >= (14, 0)}


def parse_node_pr(raw_text):
    """GitHub pull request -> state, merged, title (the release proposal for 26.14.0)."""
    pr = json.loads(raw_text)
    return {"state": pr["state"], "merged": pr["merged"], "title": pr["title"]}


def parse_korea_agenda(raw_text):
    """National Assembly open API (nekcaiymatialqlxr) -> {TITLE: date, time, first 500 chars of CONTS}."""
    data = json.loads(raw_text)
    if "nekcaiymatialqlxr" not in data:
        result = data.get("RESULT", {})
        raise ValueError(f"API returned no rows: {result.get('CODE')} {result.get('MESSAGE')}")
    rows = data["nekcaiymatialqlxr"][1]["row"]
    return {r["TITLE"].strip(): {"date": r["MEETTING_DATE"], "time": r["MEETTING_TIME"],
                                 "conts": (r["CONTS"] or "")[:500]} for r in rows}


def diff(prev_snapshot, cur_snapshot):
    """Human-readable changes from prev to cur. No previous snapshot: baseline, no changes."""
    if not prev_snapshot:
        return []
    out = []
    _walk(prev_snapshot, cur_snapshot, "", out)
    return out


def _fmt(value):
    return json.dumps(value, ensure_ascii=False)


def _walk(a, b, path, out):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in b:
            p = f"{path}/{k}" if path else str(k)
            if k not in a:
                out.append(f"{p}: new {_fmt(b[k])}")
            else:
                _walk(a[k], b[k], p, out)
        for k in a:
            if k not in b:
                p = f"{path}/{k}" if path else str(k)
                out.append(f"{p}: gone (was {_fmt(a[k])})")
    elif a != b:
        out.append(f"{path}: {_fmt(a)} -> {_fmt(b)}")


# ---------------------------------------------------------------- I/O (not unit-tested)

import datetime as _dt  # noqa: E402
import pathlib  # noqa: E402
import sys  # noqa: E402
import urllib.request  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent          # dephi_agent/
OUT = ROOT / "tracking"
STATE = OUT / "watch_state.json"
EVENTS = OUT / "watch_events.jsonl"
UA = "evidence-mining-agent/0.1"

IETF_URL = ("https://datatracker.ietf.org/api/v1/doc/ballotpositiondocevent/"
            "?doc__name=draft-ietf-mpls-mna-ioam&limit=100&format=json")
BUN_URL = "https://api.github.com/repos/oven-sh/bun/releases?per_page=5"
NODE_INDEX_URL = "https://nodejs.org/dist/index.json"
NODE_PR_URL = "https://api.github.com/repos/nodejs/node/pulls/67664"
KOREA_URL = ("https://open.assembly.go.kr/portal/openapi/nekcaiymatialqlxr"
             "?Type=json&pIndex=1&pSize=5&UNIT_CD=100022")


def _get(url):
    headers = {"User-Agent": UA}
    if "api.github.com" in url:
        headers["Accept"] = "application/vnd.github+json"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as r:
        return r.read().decode("utf-8")


SOURCES = {
    "ietf_ballot": lambda: parse_ietf_ballot(_get(IETF_URL)),
    "bun_release": lambda: parse_bun_release(_get(BUN_URL)),
    "node_index": lambda: {"index": parse_node_index(_get(NODE_INDEX_URL)),
                           "pr_67664": parse_node_pr(_get(NODE_PR_URL))},
    "korea_agenda": lambda: parse_korea_agenda(_get(KOREA_URL)),
}


def _now():
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def run():
    sys.stdout.reconfigure(encoding="utf-8")
    OUT.mkdir(exist_ok=True)
    state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}
    now = _now()
    n_events = n_errors = 0
    for name, fetch in SOURCES.items():
        try:
            snap = fetch()
        except Exception as e:  # noqa: BLE001  one bad source must not stop the others
            print(f"WATCH_ERROR {name} {type(e).__name__}: {e}", flush=True)
            n_errors += 1
            continue
        prev = state.get(name, {}).get("snapshot")
        changes = diff(prev, snap)
        if not prev:
            print(f"WATCH_BASELINE {name}", flush=True)
        with EVENTS.open("a", encoding="utf-8") as f:
            for c in changes:
                f.write(json.dumps({"at": now, "source": name, "desc": c}, ensure_ascii=False) + "\n")
        for c in changes:
            print(f"WATCH_EVENT {name} {c}", flush=True)
        n_events += len(changes)
        entry = state.get(name, {})
        entry.update(checked_at=now, snapshot=snap)
        if changes:
            entry["changed_at"] = now
        state[name] = entry
    tmp = STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(STATE)
    print(f"{now} watch sources={len(SOURCES)} events={n_events} errors={n_errors}", flush=True)


if __name__ == "__main__":
    run()
