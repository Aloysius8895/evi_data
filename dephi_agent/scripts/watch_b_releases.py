"""Session B: wait for a bun or Node.js release signal, then exit so the main session is notified.

Reads session A's tracking/watch_state.json (read-only). If that file is older than 30 minutes,
queries the public endpoints directly. Prints SIGNAL lines and exits 0 when any of these change:
  - bun latest release tag is no longer bun-v1.4.5
  - nodejs.org/dist/index.json has v26.14.0+ (has_v26_14_plus)
  - nodejs/node PR #67664 is merged or closed
Usage: python -I scripts/watch_b_releases.py [poll_seconds]
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, "..", "tracking", "watch_state.json")
UA = "evidence-research-watch/0.1"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def direct():
    rel = get("https://api.github.com/repos/oven-sh/bun/releases?per_page=3")
    idx = get("https://nodejs.org/dist/index.json")
    pr = get("https://api.github.com/repos/nodejs/node/pulls/67664")

    def ver(v):
        return tuple(int(x) for x in v.lstrip("v").split("-")[0].split("."))

    plus = [e for e in idx if not "-" in e["version"] and ver(e["version"]) >= (26, 14, 0)]
    return {
        "bun_latest": rel[0]["tag_name"] if rel else None,
        "node_plus": bool(plus),
        "node_first": idx[0]["version"] + " " + idx[0]["date"],
        "pr_state": pr["state"],
        "pr_merged": bool(pr.get("merged")),
        "src": "direct",
    }


def from_state():
    with open(STATE, encoding="utf-8") as f:
        s = json.load(f)
    t = datetime.strptime(s["bun_release"]["checked_at"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    if (datetime.now(timezone.utc) - t).total_seconds() > 1800:
        return None
    n = s["node_index"]["snapshot"]
    return {
        "bun_latest": s["bun_release"]["snapshot"]["latest"],
        "node_plus": n["index"]["has_v26_14_plus"],
        "node_first": next(iter(n["index"]["latest"].items())),
        "pr_state": n["pr_67664"]["state"],
        "pr_merged": n["pr_67664"]["merged"],
        "src": "watch_state",
    }


GH = r"C:\Users\User\tools\gh\bin\gh.exe"
PR_TITLE0 = "2026-11-30, Version 26.14.0 'Lithium' (LTS)"


def gh(path):
    import subprocess
    out = subprocess.run([GH, "api", path], capture_output=True, text=True, encoding="utf-8",
                         errors="replace", timeout=60)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip()[:200])
    return json.loads(out.stdout)


def early():
    """Signals session A's watcher does not see (authenticated gh, so no anonymous rate limit)."""
    sig = []
    refs = gh("repos/oven-sh/bun/git/matching-refs/heads/release/bun-v1.4.6")
    if refs:
        sig.append("BUN_RELEASE_BRANCH " + refs[0]["ref"])
    try:
        req = urllib.request.Request("https://bun.com/blog/bun-v1.4.6", headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=30) as r:
            if r.status == 200:
                sig.append("BUN_BLOG_1.4.6_200")
    except urllib.error.HTTPError:
        pass
    tags = gh("repos/nodejs/node/git/matching-refs/tags/v26.14")
    if tags:
        sig.append("NODE_TAG " + tags[0]["ref"])
    title = gh("repos/nodejs/node/pulls/67664")["title"]
    if title != PR_TITLE0:
        sig.append("NODE_PR_TITLE " + title)
    t2 = gh("repos/nodejs/node/pulls/67663")["title"]
    if not t2.startswith("2026-11-30"):
        sig.append("NODE_PR67663_TITLE " + t2)
    try:
        req = urllib.request.Request("https://nodejs.org/download/release/v26.14.0/", headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=30) as r:
            if r.status == 200:
                sig.append("NODE_DOWNLOAD_DIR_v26.14.0_200")
    except urllib.error.HTTPError:
        pass
    return sig


def main():
    poll = int(sys.argv[1]) if len(sys.argv) > 1 else 180
    while True:
        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        try:
            r = from_state() or direct()
            pre = early()
        except Exception as e:  # network or file hiccup: try again next round
            print(now, "ERROR", e, flush=True)
            time.sleep(poll)
            continue
        sig = list(pre)
        if r["bun_latest"] and r["bun_latest"] != "bun-v1.4.5":
            sig.append("BUN_RELEASE " + r["bun_latest"])
        if r["node_plus"]:
            sig.append("NODE_INDEX_v26.14+ " + str(r["node_first"]))
        if r["pr_merged"] or r["pr_state"] != "open":
            sig.append("NODE_PR_67664 state=%s merged=%s" % (r["pr_state"], r["pr_merged"]))
        if sig:
            for s in sig:
                print(now, "SIGNAL", s, "src=" + r["src"], flush=True)
            return
        time.sleep(poll)


if __name__ == "__main__":
    main()
