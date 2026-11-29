"""Fill the Game-8-lead market's No note after a game (market 0x42fdc3fb..., direction locked No 2026-11-28).

Reads results from the Lichess relay through ../20261210_chess-no-tiebreak/chess_7p5.py --sibling-g8 and the FIDE line
file written by fast_watch.py, then writes submissions/20261128_chess-g8/note_G<N>_No.txt and copies the state CSV.
Lead = the new game's result (the new record); the model is the working.

Usage (from this folder): python -I fill_g8_note.py --game 5
Then submit: note + https://lichess.org/api/broadcast/qfkdt8mn.pgn + the CSV it names. Submit THIS market first,
then the no-tiebreak one (2026-11-28 retro: the score market is raced within minutes).
"""
import argparse
import pathlib
import re
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
NT = HERE.parent / "20261210_chess-no-tiebreak"
OUT = HERE.parent.parent / "submissions" / "20261128_chess-g8"
GAME_DATES = {5: "2026-11-29", 6: "2026-11-30", 7: "2026-12-02", 8: "2026-12-03"}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--game", type=int, required=True)
    a = ap.parse_args()
    n = a.game
    fide = (HERE / "sources" / f"fide_game{n}_line.txt").read_text(encoding="utf-8").splitlines()
    line, read = fide[0].strip(), fide[1].replace("read", "").strip()
    finished = fide[2].replace("finishedAt", "").strip()
    csv_out = NT.parent.parent / "submissions" / "20261128_chess-no-tiebreak" / f"no_tiebreak_state_G{n}.csv"
    r = subprocess.run([sys.executable, "-I", "chess_7p5.py", "--lichess", "--sibling-g8", "--csv", str(csv_out)],
                       cwd=NT, capture_output=True, text=True, encoding="utf-8")
    o = r.stdout
    score = re.search(r"score Sindarov ([\d.]+) - ([\d.]+) Gukesh", o)
    now = re.search(r"now \(.*?\)\s+state S13 ([\d.]+) \(fits ([\d.]+)-([\d.]+)\)\s+independent A ([\d.]+)", o)
    res = re.search(r"results: ([SGD,]+)", o)
    if not (score and now and res):
        raise SystemExit("could not parse chess_7p5.py output:\n" + o[-2000:] + r.stderr[-1000:])
    s, g = score.group(1), score.group(2)
    p, lo, hi, ind = now.groups()
    last = res.group(1).split(",")[-1]
    word = {"D": "ended in a draw", "S": "was won by Sindarov", "G": "was won by Gukesh"}[last]
    left = 8 - n
    if float(s) > float(g):
        need = f"Sindarov leads {s}-{g}; with {left} game(s) left he stays strictly ahead unless Gukesh wins more of them"
    elif float(s) < float(g):
        need = f"Gukesh leads {g}-{s}; with {left} game(s) left Sindarov must win more of them than Gukesh by at least two to be strictly ahead" if float(g) - float(s) >= 1 else ""
    else:
        need = f"the score is level at {s}-{g}, so with {left} game(s) left Sindarov must win one more game than Gukesh in them to be strictly ahead after Game 8"
    note = f"""Game {n} of the 2026 FIDE World Championship {word} (finished {finished}). After {n} games {need}.

Source: official FIDE broadcast feed relayed by Lichess, https://lichess.org/api/broadcast/qfkdt8mn.pgn (Round, Result, WhiteElo, BlackElo for every game; results so far {res.group(1)}); worldchampionship.fide.com/game{n} shows "{line}" (read {read}). History: results tables of the 13 classical title matches 2000-2024 (160 games), Wikipedia permalink per row in the attached CSV.

Relevance: the market resolves Yes only if Sindarov's cumulative score is "strictly greater" than Gukesh's after Game 8; a level score after Game 8 resolves No. It points toward No.

Working: per-game win/draw/loss of the higher-rated player by score state, from the 160 title-match games (level +13 =65 -8; higher-rated ahead +8 =22 -9; lower-rated ahead +7 =26 -2), applied to the remaining games up to Game 8 with Sindarov as the higher-rated player (2782 v 2710) and enumerated exactly, give P(Sindarov strictly ahead after Game 8) = {p} (two alternative fits: {lo}-{hi}). Treating games as independent with the 2013-2024 rates for gaps of 55-95 gives {ind}; that assumption expects 1.91 level finishes across the 13 matches against 6 observed. Game rows and state counts are in the attached CSV.
"""
    OUT.mkdir(parents=True, exist_ok=True)
    note_path = OUT / f"note_G{n}_No.txt"
    note_path.write_text(note, encoding="utf-8")
    csv_dst = OUT / f"title_match_state_model_G{n}.csv"
    shutil.copy(csv_out, csv_dst)
    print(f"note {note_path} ({len(note)} chars)\ncsv {csv_dst}\nP(Yes) state {p} fits {lo}-{hi} independent {ind}")


if __name__ == "__main__":
    main()
