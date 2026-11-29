"""Builds sources/wch_2013_2024_classical_games.csv from the Wikipedia results tables
(transcribed by hand from the saved wikitext in sources/; permalinks below)."""
import csv, pathlib
REV = {2013: 1388088911, 2014: 1377112266, 2016: 1377798885, 2018: 1387844439,
       2021: 1388037197, 2023: 1387977308, 2024: 1386007941}
# year: (higher-rated, rating, lower-rated, rating, colours of higher-rated G1.., scores of higher-rated G1..)
H = 0.5
M = {
 2013: ("Carlsen", 2870, "Anand", 2775, "WBWBWBBWBW", [H,H,H,H,1,1,H,H,1,H]),
 2014: ("Carlsen", 2863, "Anand", 2792, "BWBWBWWBWBW", [H,1,0,H,H,1,H,H,H,H,1]),
 2016: ("Carlsen", 2853, "Karjakin", 2772, "WBWBWBBWBWBW", [H,H,H,H,H,H,H,0,H,1,H,H]),
 2018: ("Carlsen", 2835, "Caruana", 2832, "BWBWBWWBWBWB", [H]*12),
 2021: ("Carlsen", 2856, "Nepomniachtchi", 2782, "BWBWBWBWBWB", [H,H,H,H,H,1,H,1,1,H,1]),
 2023: ("Nepomniachtchi", 2795, "Ding", 2788, "WBWBWBWBWBWBWB", [H,1,H,0,1,0,1,H,H,H,H,0,H,H]),
 2024: ("Gukesh", 2783, "Ding", 2728, "WBWBWBWBWBWBWB", [0,H,1,H,H,H,H,H,H,H,1,0,H,1]),
}
out = pathlib.Path(__file__).parent / "sources" / "wch_2013_2024_classical_games.csv"
with out.open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["match", "game", "higher_rated", "higher_elo", "lower_rated", "lower_elo", "gap",
                "higher_colour", "higher_score", "white_result", "source"])
    for y, (hi, he, lo, le, cols, sc) in M.items():
        assert len(cols) == len(sc), y
        for g, (c, s) in enumerate(zip(cols, sc), 1):
            wr = "1/2" if s == H else ("1-0" if (s == 1) == (c == "W") else "0-1")
            w.writerow([y, g, hi, he, lo, le, he - le, c, s, wr,
                        f"https://en.wikipedia.org/w/index.php?title=World_Chess_Championship_{y}&oldid={REV[y]} (Results table)"])
print(out)
