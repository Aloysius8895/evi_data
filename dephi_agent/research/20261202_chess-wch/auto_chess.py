"""Auto-submit loop for the Game-8-lead market (0x42fdc3fb..., direction locked No), user-approved 2026-11-29.

For each game from --game up to 6 (Game 7 starts after this market's 2026-12-02 13:00 UTC evidence cutoff):
  1. fast_watch.py waits for the result (Lichess relay + FIDE page) and writes sources/fide_game<N>_line.txt;
  2. fill_g8_note.py writes the note and CSV;
  3. sending rule: send No only if the state model's P(Sindarov strictly ahead after Game 8) <= 0.40
     (we need >= 60% confidence in No, CLAUDE.md step 6) and the FIDE result matches Lichess;
  4. ../../scripts/auto_submit.py re-checks lock, slots, hourly limit, tier, freshness and submits.
The no-tiebreak market is NOT auto-submitted: our No there has only ~35% confidence.

Usage (from this folder): python -I auto_chess.py --game 5 --prev D,D,D,D [--last 5]
Prints AUTO_* lines from auto_submit plus a per-game summary; exits after Game 6.
"""
import argparse
import re
import subprocess
import sys
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
MARKET = "0x42fdc3fb099766fd01289f215cd399146e1f224e"
LAST_GAME = 6
MAX_P_YES = 0.40


def run(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    return r.stdout, r.stderr


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--game", type=int, required=True)
    ap.add_argument("--prev", required=True)
    ap.add_argument("--last", type=int, default=LAST_GAME, help="stop after this game (run one game per call to get notified)")
    a = ap.parse_args()
    prev = a.prev
    for n in range(a.game, min(a.last, LAST_GAME) + 1):
        out, err = run([sys.executable, "-I", "fast_watch.py", "--game", str(n), "--prev", prev, "--interval", "30"], HERE)
        with open(HERE / "fast_watch.log", "a", encoding="utf-8") as f:
            f.write(err)
        m = re.search(r"RESULT game=(\d+) result=(\w) fide=(\w+) match=(\w+) finished=(\S+).*results=(\S+)", out)
        if not m:
            print(f"GAME {n} no RESULT line: {out[-500:]} {err[-500:]}", flush=True)
            return 2
        result, fide, match, finished, results = m.group(2), m.group(3), m.group(4), m.group(5), m.group(6)
        prev = results
        print(f"GAME {n} result={result} fide={fide} match={match} finished={finished}", flush=True)
        if match != "True" or finished in ("None", ""):
            print(f"GAME {n} not sent: FIDE confirmation or finish time missing", flush=True)
            continue
        out, err = run([sys.executable, "-I", "fill_g8_note.py", "--game", str(n)], HERE)
        pm = re.search(r"P\(Yes\) state ([\d.]+)", out)
        if not pm:
            print(f"GAME {n} fill failed: {out[-400:]} {err[-400:]}", flush=True)
            continue
        p_yes = float(pm.group(1))
        if p_yes > MAX_P_YES:
            print(f"GAME {n} not sent: state P(Yes) {p_yes} > {MAX_P_YES} (confidence in No below 60%)", flush=True)
            continue
        note = f"submissions/20261128_chess-g8/note_G{n}_No.txt"
        csv = f"submissions/20261128_chess-g8/title_match_state_model_G{n}.csv"
        out, err = run([sys.executable, "-I", "scripts/auto_submit.py", "--market", MARKET, "--direction", "No",
                        "--note-file", note, "--published", finished.replace(".000", ""),
                        "--link", "https://lichess.org/api/broadcast/qfkdt8mn.pgn", "--file", csv,
                        "--claim", f"Game {n} result {result}, score after {n} games; P(Sindarov ahead after G8) {p_yes}",
                        "--wait"], ROOT)
        print(out.strip() or err.strip()[-500:], flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
