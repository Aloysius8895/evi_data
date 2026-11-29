"""Fast watcher for one World Championship game (user approved 2026-11-27: send right after each game).

Polls the official FIDE broadcast as relayed on Lichess (public API, tour qfkdt8mn) every 2 minutes
from the game's start. When the game has a result it prints one line and exits:

  RESULT game=<N> result=<S|G|D> results=<comma list for games 1..N> url=<round url> at=<UTC>

The main session then checks the FIDE official game page, runs
  python -I chess_prob.py --results <list> --yes <price> [--locked ..] --fast --relay <url> --note --csv ...
and sends the note to a fast review.

Usage: python -I fast_watch.py --game 4 --prev D,D,D [--interval 120] [--once]
"""
import argparse
import datetime as dt
import re
import sys
import time
import urllib.request

TOUR = "https://lichess.org/api/broadcast/qfkdt8mn"
ROUNDS = {  # game -> (lichess round id, scheduled start UTC epoch seconds), from the tour JSON on 2026-11-27
    4: ("wIwJtPqz", 1795874400),
    5: ("ueVpeXxW", 1795960800),
    6: ("b0ACq4LF", 1796047200),
}
UA = {"User-Agent": "evidence-mining-agent/0.1"}


def lichess_result(pgn):
    """'S' (Sindarov won), 'G' (Gukesh won), 'D' (draw) or None (not finished) from a round PGN."""
    res = re.search(r'\[Result "([^"]+)"\]', pgn)
    white = re.search(r'\[White "([^"]+)"\]', pgn)
    if not (res and white):
        return None
    r = res.group(1)
    if r == "1/2-1/2":
        return "D"
    if r in ("1-0", "0-1"):
        s_white = "Sindarov" in white.group(1)
        return "S" if (r == "1-0") == s_white else "G"
    return None


LINE_RE = r'(Round {g} · ([^(]+) \(White\) v [^(]+ \(Black\) · ([^")\]]+))'


def fide_round_line(md, game):
    """The verbatim round-list text for `game` on the rendered official page, or None."""
    m = re.search(LINE_RE.format(g=game), md)
    return m.group(1).strip() if m else None


def finished_at(tour, round_id):
    """UTC finish time (ISO, Z) of a Lichess broadcast round from the tour JSON, or None."""
    for r in tour.get("rounds", []):
        if r.get("id") == round_id and r.get("finishedAt"):
            return dt.datetime.fromtimestamp(r["finishedAt"] / 1000, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return None


def fide_round_result(md, game):
    """Result of `game` from the round list on a rendered worldchampionship.fide.com page, or None."""
    m = re.search(LINE_RE.format(g=game), md)
    if not m:
        return None
    white, r = m.group(2), m.group(3).strip().replace("–", "-")
    if r == "½-½":
        return "D"
    if r in ("1-0", "0-1"):
        s_white = "Sindarov" in white
        return "S" if (r == "1-0") == s_white else "G"
    return None


SCRAPLING = r"C:\maven\Trading\Evidence Mining\dephi_agent\.venv\Scripts\scrapling.exe"


def fide_confirm(game, out_md):
    """Render the official game page with Scrapling (robots.txt allows all) and read the result."""
    import subprocess
    subprocess.run([SCRAPLING, "extract", "fetch", f"https://worldchampionship.fide.com/game{game}", out_md,
                    "--ai-targeted", "--network-idle"], capture_output=True, timeout=180)
    with open(out_md, encoding="utf-8") as f:
        return fide_round_result(f.read(), game)


def fast_decision(central, yes, locked):
    """(send, side): side is where the central model sits against the market; no minimum edge."""
    if central == yes:
        return False, None
    side = "Yes" if central > yes else "No"
    return (locked in (None, side)), side


def fetch(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read().decode("utf-8", "replace")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--game", type=int, required=True, choices=sorted(ROUNDS))
    ap.add_argument("--prev", required=True, help="results of games 1..N-1, e.g. D,D,D")
    ap.add_argument("--interval", type=int, default=120)
    ap.add_argument("--once", action="store_true")
    a = ap.parse_args()
    prev = [x.strip().upper() for x in a.prev.split(",") if x.strip()]
    assert len(prev) == a.game - 1 and all(x in "SGD" for x in prev), "--prev must list games 1..N-1"
    rid, start = ROUNDS[a.game]
    url = f"https://lichess.org/api/broadcast/round/{rid}.pgn"
    while True:
        now = time.time()
        if now < start and not a.once:
            time.sleep(min(start - now, 1800))
            continue
        try:
            r = lichess_result(fetch(url))
        except Exception as e:  # network hiccup: log and keep polling
            print(f"{dt.datetime.now(dt.timezone.utc):%FT%TZ} error {e}", file=sys.stderr, flush=True)
            r = None
        stamp = f"{dt.datetime.now(dt.timezone.utc):%FT%TZ}"
        if r:
            fide = None
            out_md = str(__import__("pathlib").Path(__file__).resolve().parent / "sources" / f"fide_game{a.game}_rendered.md")
            for _ in range(10):  # official page usually follows within minutes; give it up to ~10 tries
                try:
                    fide = fide_confirm(a.game, out_md)
                except Exception as e:
                    print(f"fide render error {e}", file=sys.stderr, flush=True)
                if fide or a.once:
                    break
                time.sleep(45)
            fin = None
            try:
                fin = finished_at(__import__("json").loads(fetch(TOUR)), rid)
            except Exception as e:
                print(f"tour json error {e}", file=sys.stderr, flush=True)
            line = None
            if fide:
                with open(out_md, encoding="utf-8") as f:
                    line = fide_round_line(f.read(), a.game)
                with open(out_md.replace("_rendered.md", "_line.txt"), "w", encoding="utf-8") as f:
                    f.write(f"{line}\nread {stamp}\nfinishedAt {fin}\n")
            print(f"RESULT game={a.game} result={r} fide={fide or 'pending'} match={fide == r} "
                  f"finished={fin} fide_read={stamp} results={','.join(prev + [r])} "
                  f"url=https://lichess.org/broadcast/fide-world-chess-championship-2026/game-{a.game}/{rid} at={stamp}",
                  flush=True)
            return
        print(f"{stamp} game {a.game} not finished", file=sys.stderr, flush=True)
        if a.once:
            return
        time.sleep(a.interval)


if __name__ == "__main__":
    main()
