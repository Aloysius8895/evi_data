"""Track what other entrants get rewarded for in the Delphi Evidence Mining competition.

The competition never shows submission content. What is public:
- competition.delphi.fyi homepage: the latest 50 judgments (who, when, label, bounty),
  the leaderboard (totals per entrant) and value-over-time series (each step = a reward).
- GET /v1/markets/{m}/entry-state (our API key): judgment pot left on each market.
A drop in a market's pot, matched to a reward step of the same size, says who was paid
on which market and when. What the fact was is then inferred from what was public then.

Usage (from dephi_agent/):
  .venv/Scripts/python.exe -I scripts/track_competition.py            # site only
  .venv/Scripts/python.exe -I scripts/track_competition.py --pots     # site + pots
Outputs go to dephi_agent/tracking/ (see tracking/README.md).
"""
import json
import re

_PUSH = re.compile(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)', re.S)
_DECODER = json.JSONDecoder()


def _payload(html):
    """Join the React server payload strings embedded in the page."""
    return "".join(json.loads('"' + chunk + '"') for chunk in _PUSH.findall(html))


def _value_at(txt, idx):
    return _DECODER.raw_decode(txt, idx)[0]


def parse_site(html):
    """Return {"feed": [...], "leaderboard": [...], "series": [...]} from the homepage HTML."""
    txt = _payload(html)

    judged = txt.find('"kind":"judged"')
    feed = _value_at(txt, txt.rfind('[{"id":', 0, judged)) if judged >= 0 else []

    lb_start = txt.find('[{"rank":1,')
    leaderboard = _value_at(txt, lb_start) if lb_start >= 0 else []

    s_start = txt.find('"series":')
    series = _value_at(txt, s_start + len('"series":')) if s_start >= 0 else []
    for line in series:
        for point in line.get("points", []):
            if isinstance(point.get("timestamp"), str) and point["timestamp"].startswith("$D"):
                point["timestamp"] = point["timestamp"][2:]

    return {"feed": feed, "leaderboard": leaderboard, "series": series}


def _units(usdc):
    return int(round(float(usdc) * 1_000_000))


def reward_events(series):
    """Split each entrant's cumulative value series into rewards (amount in USDC.e base units)."""
    events = []
    for line in series:
        previous = 0
        for point in sorted(line.get("points", []), key=lambda p: p["timestamp"]):
            value = _units(point["value"])
            if value != previous:
                events.append({"wallet": line.get("id"), "name": line.get("label"),
                               "at": point["timestamp"], "amount": value - previous})
            previous = value
    return sorted(events, key=lambda e: e["at"])


def leaderboard_deltas(prev_rows, cur_rows):
    """Entrants whose judgment-reward total rose between two leaderboard snapshots."""
    before = {r["wallet"]: int(r["judgementBounties"]) for r in prev_rows}
    gains = []
    for row in cur_rows:
        diff = int(row["judgementBounties"]) - before.get(row["wallet"], 0)
        if diff > 0:
            gains.append({"wallet": row["wallet"], "name": row["name"], "amount": diff})
    return gains


def pot_drops(prev_pots, cur_pots):
    """Markets whose judgment pot (base units) fell between two polls."""
    return [{"market": m, "amount": prev_pots[m] - cur_pots[m]}
            for m in cur_pots if m in prev_pots and cur_pots[m] < prev_pots[m]]


def match_rewards(drops, gains):
    """For each pot drop, name the entrants whose gain in the same window has the same size."""
    return [{"market": d["market"], "amount": d["amount"],
             "candidates": [g["name"] for g in gains if g["amount"] == d["amount"]]}
            for d in drops]


# ---------------------------------------------------------------- I/O (not unit-tested)

import argparse  # noqa: E402
import csv  # noqa: E402
import datetime as _dt  # noqa: E402
import pathlib  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402
import urllib.request  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent          # dephi_agent/
OUT = ROOT / "tracking"
SKILLS = ROOT / "gensyn-delphi-skills"
UA = {"User-Agent": "evidence-mining-agent/0.1"}
POT_FULL = 20_000_000


def _get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read().decode("utf-8")


def _now():
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _append_csv(path, header, rows):
    new = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(header)
        w.writerows(rows)


def _open_markets():
    data = json.loads(_get("https://competition.delphi.fyi/markets.json"))
    markets = data["markets"] if isinstance(data, dict) else data
    now = _now()
    keep = {}
    for m in markets:
        addr = (m.get("address") or m.get("marketAddress") or "").lower()
        cutoff = m.get("evidenceCutoffAt") or ""
        if addr and cutoff > now:
            keep[addr] = {"question": m.get("question", ""), "cutoff": cutoff}
    return keep


def _entry_state_pot(market):
    npm = shutil.which("npm") or "npm"
    out = subprocess.run([npm, "run", "-s", "evidence", "--", "entry-state", "--market", market],
                         cwd=SKILLS, capture_output=True, text=True, timeout=120).stdout
    match = re.search(r'"judgementPotRemainingBaseUnits":\s*"(\d+)"', out)
    return int(match.group(1)) if match else None


def _usdc(units):
    return f"{units / 1_000_000:.6f}"


def run(with_pots):
    OUT.mkdir(exist_ok=True)
    state_path = OUT / "state.json"
    state = json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else {}
    now = _now()
    since = state.get("polled_at", "")

    site = parse_site(_get("https://competition.delphi.fyi/"))

    seen = set(state.get("feed_ids", []))
    fresh = [e for e in reversed(site["feed"]) if e["id"] not in seen]
    with (OUT / "feed_events.jsonl").open("a", encoding="utf-8") as f:
        for e in fresh:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
    state["feed_ids"] = ([e["id"] for e in site["feed"]] + list(seen))[:1000]

    rows = site["leaderboard"]
    gains = leaderboard_deltas(state.get("leaderboard", []), rows) if "leaderboard" in state else []
    by_wallet = {r["wallet"]: r for r in rows}
    _append_csv(OUT / "rewards.csv",
                ["window_start", "window_end", "name", "wallet", "amount_usdc",
                 "total_usdc", "submissions", "accepted", "markets", "agents"],
                [[since, now, g["name"], g["wallet"], _usdc(g["amount"]),
                  _usdc(int(by_wallet[g["wallet"]]["judgementBounties"])),
                  by_wallet[g["wallet"]]["submissions"], by_wallet[g["wallet"]]["accepted"],
                  by_wallet[g["wallet"]]["markets"],
                  "; ".join(f'{a.get("agentId")}/{a.get("model")}' for a in by_wallet[g["wallet"]].get("agents", []))]
                 for g in gains])
    state["leaderboard"] = [{"wallet": r["wallet"], "name": r["name"],
                             "judgementBounties": r["judgementBounties"]} for r in rows]

    with (OUT / "series_rewards.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["at", "name", "wallet", "amount_usdc"])
        w.writerows([e["at"], e["name"], e["wallet"], _usdc(e["amount"])]
                    for e in reward_events(site["series"]))

    matches = []
    if with_pots:
        markets = _open_markets()
        pots = {m: p for m in markets if (p := _entry_state_pot(m)) is not None}
        _append_csv(OUT / "pots.csv", ["polled_at", "market", "pot_usdc", "question"],
                    [[now, m, _usdc(p), markets[m]["question"]] for m, p in pots.items()])
        pot_gains = leaderboard_deltas(state.get("leaderboard_at_pots", []), rows) \
            if "leaderboard_at_pots" in state else []
        matches = match_rewards(pot_drops(state.get("pots", {}), pots), pot_gains)
        _append_csv(OUT / "pot_drops.csv",
                    ["window_start", "window_end", "market", "amount_usdc", "candidates", "question"],
                    [[state.get("pots_at", ""), now, x["market"], _usdc(x["amount"]),
                      "; ".join(x["candidates"]), markets.get(x["market"], {}).get("question", "")]
                     for x in matches])
        state.update(pots=pots, pots_at=now, markets=markets,
                     leaderboard_at_pots=state["leaderboard"])

    state["polled_at"] = now
    state_path.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
    _write_summary(state, rows, now)
    print(f"{now} feed+{len(fresh)} gains={len(gains)} pot_drops={len(matches)}")


def _write_summary(state, rows, now):
    lines = [f"# 比赛追踪摘要（自动生成，{now}）", "",
             "数据来源：competition.delphi.fyi 首页（排行榜、最新 50 条判定）和 entry-state（各市场判定奖池）。"
             "提交内容官方从不公开；这里只有谁、何时、拿了多少、奖池在哪个市场减少。推断的事实写在 known_facts.md。", ""]
    pots, markets = state.get("pots", {}), state.get("markets", {})
    if pots:
        lines += [f"## 各市场判定奖池（{state.get('pots_at')}）", "",
                  "| 证据截止 | 已被领走 | 剩余 | 问题 | 地址 |", "|---|---|---|---|---|"]
        for m in sorted(pots, key=lambda k: markets.get(k, {}).get("cutoff", "")):
            info = markets.get(m, {})
            lines.append(f"| {info.get('cutoff', '')[:16]} | {_usdc(POT_FULL - pots[m])} | {_usdc(pots[m])} "
                         f"| {info.get('question', '')} | `{m}` |")
        lines.append("")
    lines += ["## 排行榜前 20", "", "| 名次 | 名字 | 判定奖励 | 提交 | 被接受 | 市场数 | agent/模型 |",
              "|---|---|---|---|---|---|---|"]
    for r in rows[:20]:
        agents = "; ".join(f'{a.get("agentId")}/{a.get("model")}' for a in r.get("agents", []))
        lines.append(f"| {r['rank']} | {r['name']} | {_usdc(int(r['judgementBounties']))} | {r['submissions']} "
                     f"| {r['accepted']} | {r['markets']} | {agents} |")
    lines += ["", "逐次奖励见 rewards.csv（排行榜两次抓取之间的增量）、pot_drops.csv（奖池减少和金额相同的领奖人）、"
              "series_rewards.csv（前几名的精确领奖时间）。"]
    (OUT / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pots", action="store_true", help="also poll entry-state for every open market")
    run(parser.parse_args().pots)
