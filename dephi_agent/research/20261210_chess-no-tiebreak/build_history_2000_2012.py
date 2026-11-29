"""Builds sources/wch_2000_2012_classical_games.csv: game-by-game classical results of the 2000, 2004, 2006,
2008, 2010 and 2012 World Championship title matches, same columns as the sibling's
research/20261202_chess-wch/sources/wch_2013_2024_classical_games.csv plus a `note` column.

Transcribed by hand from the Wikipedia results tables at the permalinks below (wikitext saved 2026-11-28 in
sources/wikipedia_wch<year>_oldid<rev>.wikitext with action=raw), then checked cell by cell against the saved
wikitext by parse_table() (run this file; it asserts). Colour = the cell background in the results table
(black background = that player had Black). Ratings = the Rating column of the same table.

Run: python -I build_history_2000_2012.py
"""
import csv
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / "sources"
OUT = SRC / "wch_2000_2012_classical_games.csv"
TITLE = {2000: "Classical_World_Chess_Championship_2000", 2004: "Classical_World_Chess_Championship_2004",
         2006: "World_Chess_Championship_2006", 2008: "World_Chess_Championship_2008",
         2010: "World_Chess_Championship_2010", 2012: "World_Chess_Championship_2012"}
REV = {2000: 1375751632, 2004: 1366797932, 2006: 1387671962, 2008: 1375750905, 2010: 1376789432, 2012: 1387809059}
# table caption, scheduled classical games (Wikipedia text: 2000 "best-of-16-games", 2004 "fourteen-game match",
# 2006 "If, after 12 games, the score was tied", 2008 "best of 12 games", 2010 "ended once either player scored 6½",
# 2012 "By the end of the twelve games")
CAPTION = {2000: "Classical World Chess Championship Match 2000", 2004: "Classical World Chess Championship Match 2004",
           2006: "World Chess Championship 2006", 2008: "World Chess Championship Match 2008",
           2010: "World Chess Championship Match 2010", 2012: "World Chess Championship Match 2012"}
SCHEDULED = {2000: 16, 2004: 14, 2006: 12, 2008: 12, 2010: 12, 2012: 12}
H = 0.5
# year: (higher-rated, rating, lower-rated, rating, colours of the higher-rated player G1.., his scores G1..)
M = {
    2000: ("Kasparov", 2849, "Kramnik", 2772, "WBWBWBWBWBWBWBW", [H, 0, H, H, H, H, H, H, H, 0, H, H, H, H, H]),
    2004: ("Kramnik", 2770, "Leko", 2741, "BWBWBWBWBWBWBW", [1, H, H, H, 0, H, H, 0, H, H, H, H, H, 1]),
    2006: ("Topalov", 2813, "Kramnik", 2743, "BWBWBWWBWBWB", [0, 0, H, H, 1, H, H, 1, 1, 0, H, H]),
    2008: ("Anand", 2783, "Kramnik", 2772, "BWBWBWWBWBW", [H, H, 1, H, 1, 1, H, H, H, 0, H]),
    2010: ("Topalov", 2805, "Anand", 2787, "WBWBWBBWBWBW", [1, 0, H, 0, H, H, H, 1, H, H, H, 0]),
    2012: ("Anand", 2791, "Gelfand", 2727, "WBWBWBBWBWBW", [H, H, H, H, H, H, 0, 1, H, H, H, H]),
}
NOTES = {(2006, 5): "forfeit: Kramnik (White) refused to play; Topalov awarded the win (marked * in the table)",
         (2004, 14): "match level 7-7; defending champion Kramnik kept the title, no tiebreak games in the regulations"}
COLS = ["match", "game", "higher_rated", "higher_elo", "lower_rated", "lower_elo", "gap", "higher_colour",
        "higher_score", "white_result", "source", "note"]


def wikitext(year):
    return (SRC / f"wikipedia_wch{year}_oldid{REV[year]}.wikitext").read_text(encoding="utf-8")


def permalink(year):
    return f"https://en.wikipedia.org/w/index.php?title={TITLE[year]}&oldid={REV[year]} (Results table)"


def parse_table(text, caption, player, n_games):
    """(rating, colours, scores) of `player` in the results table with this caption; first n_games game cells."""
    m = re.search(r"\{\|[^\n]*\n\|\+\s*" + re.escape(caption) + r"\s*\n(.*?)\n\|\}", text, re.S)
    if not m:
        raise ValueError(f"table {caption!r} not found")
    for row in m.group(1).split("\n|-")[1:]:
        if f"[[{player}" not in row.split("||")[0] and f"'''[[{player}" not in row.split("||")[0]:
            if not re.search(r"\[\[[^\]|]*" + re.escape(player) + r"[\]|]", row.split("||")[0]):
                continue
        body = row.strip().lstrip("|").split("\n", 1)
        if len(body) < 2:
            continue
        head, games = body
        rating = int(re.search(r"(\d{4})", head.split("||")[-1]).group(1))
        cells = [c for c in re.split(r"\|\||\n\|", "\n" + games.strip()) if c.strip()]
        cols, scores = [], []
        for c in cells[:n_games]:
            black = "background:black" in c
            val = c.split("|")[-1].replace("'''", "").replace("*", "").strip()
            scores.append({"½": H, "1": 1, "0": 0}[val])
            cols.append("B" if black else "W")
        return rating, "".join(cols), scores
    raise ValueError(f"{player} not in table {caption!r}")


def check(year):
    hi, he, lo, le, cols, sc = M[year]
    rating, c2, s2 = parse_table(wikitext(year), CAPTION[year], hi, len(sc))
    assert (rating, c2, s2) == (he, cols, sc), (year, rating, c2, s2)
    rating_lo, c3, s3 = parse_table(wikitext(year), CAPTION[year], lo, len(sc))
    assert rating_lo == le, (year, rating_lo)
    assert all(a != b for a, b in zip(cols, c3)), (year, "colours must alternate between the two rows")
    assert all(a + b == 1 for a, b in zip(sc, s3)), (year, "scores must add to 1 per game")


def rows():
    out = []
    for y, (hi, he, lo, le, cols, sc) in M.items():
        assert len(cols) == len(sc) <= SCHEDULED[y], y
        for g, (c, s) in enumerate(zip(cols, sc), 1):
            wr = "1/2" if s == H else ("1-0" if (s == 1) == (c == "W") else "0-1")
            out.append([y, g, hi, he, lo, le, he - le, c, s, wr, permalink(y), NOTES.get((y, g), "")])
    return out


def main():
    for y in M:
        check(y)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(COLS)
        w.writerows(rows())
    print(OUT)


if __name__ == "__main__":
    main()
