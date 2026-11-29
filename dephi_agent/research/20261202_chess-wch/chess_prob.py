"""P(Sindarov strictly ahead of Gukesh after Game 8), 2026 FIDE World Championship.

Market 0x42fdc3fb099766fd01289f215cd399146e1f224e, evidence cutoff 2026-12-02 13:00 UTC.

Usage (python -I):
  python -I chess_prob.py --results D,D            # manual: one letter per finished game, S/G/D
  python -I chess_prob.py --fetch                  # read results from the official FIDE PGN zip
  python -I chess_prob.py --pgn-zip sources/x.zip  # same, from a saved copy
  add --yes 0.63 for the sending rule, --locked No|Yes once a direction has been submitted,
  add --note to print the filled note draft.

Colours: Sindarov has White in odd games, Gukesh in even games (official site game list).
Ratings: Sindarov 2782, Gukesh 2710 (WhiteElo/BlackElo in the official PGN).
History: sources/wch_2013_2024_classical_games.csv (84 classical games, 7 title matches).
"""
import argparse, csv, io, math, pathlib, random, re, sys, urllib.request, zipfile

HERE = pathlib.Path(__file__).parent
HIST = HERE / "sources" / "wch_2013_2024_classical_games.csv"
PGN_URL = "https://pgnfiles.fide.com/geneva2026/fwcm2026.zip"
TOUR_PGN = "https://lichess.org/api/broadcast/qfkdt8mn.pgn"  # official FIDE feed relayed by Lichess; the link we submit
GAME_DATES = {1: "2026-11-24", 2: "2026-11-25", 3: "2026-11-26", 4: "2026-11-28", 5: "2026-11-29", 6: "2026-11-30"}
PREROUND_EDGE = 0.08  # review_preround.md: first (direction-locking) send needs |A - post-game price| >= 0.08
S_ELO, G_ELO = 2782, 2710
LAST_GAME = 8
EDGE_MIN = 0.10          # central model must differ from the market by this much
CUTOFF = "2026-12-02 13:00 UTC"


def colour(game):  # Sindarov's colour
    return "W" if game % 2 == 1 else "B"


# ---------- 2026 results ----------
def parse_pgn_zip(data):
    """Return {game: 'S'|'G'|'D'} for finished games in the official zip."""
    out = {}
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for name in z.namelist():
            if not name.endswith(".pgn"):
                continue
            txt = z.read(name).decode("utf-8", "replace")
            for block in re.split(r"(?=\[Event )", txt):
                rnd = re.search(r'\[Round "(\d+)', block)
                res = re.search(r'\[Result "([^"]+)"', block)
                wh = re.search(r'\[White "([^"]+)"', block)
                if not (rnd and res and wh):
                    continue
                g, r = int(rnd.group(1)), res.group(1)
                if r == "1/2-1/2":
                    out[g] = "D"
                elif r in ("1-0", "0-1"):
                    white_won = r == "1-0"
                    s_white = "Sindarov" in wh.group(1)
                    out[g] = "S" if white_won == s_white else "G"
    return out


def get_results(a):
    if a.results is not None:
        res = [x.strip().upper() for x in a.results.split(",") if x.strip()]
        assert all(x in "SGD" for x in res), "use S, G or D"
        return res, "manual input"
    if a.fetch:
        req = urllib.request.Request(PGN_URL, headers={"User-Agent": "Mozilla/5.0 (research script)"})
        data = urllib.request.urlopen(req, timeout=30).read()
        src = PGN_URL
    else:
        data = pathlib.Path(a.pgn_zip).read_bytes()
        src = a.pgn_zip
    d = parse_pgn_zip(data)
    res = []
    for g in range(1, LAST_GAME + 1):  # consecutive finished games only
        if g not in d:
            break
        res.append(d[g])
    return res, src


# ---------- per-game models (probabilities for Sindarov, the higher-rated player) ----------
def history():
    rows = list(csv.DictReader(HIST.open(encoding="utf-8")))
    for r in rows:
        r["gap"] = int(r["gap"]); r["higher_score"] = float(r["higher_score"])
    return rows


def counts(rows):
    w = sum(r["higher_score"] == 1 for r in rows)
    l = sum(r["higher_score"] == 0 for r in rows)
    return w, len(rows) - w - l, l


def models(rows):
    big = [r for r in rows if r["gap"] >= 50]
    m = {}
    w, d, l = counts(big); n = w + d + l
    m["A_gap50_pooled"] = {"W": (w / n, l / n), "B": (w / n, l / n)}
    cw = counts([r for r in big if r["higher_colour"] == "W"]); cb = counts([r for r in big if r["higher_colour"] == "B"])
    m["B_gap50_by_colour"] = {"W": (cw[0] / sum(cw), cw[2] / sum(cw)), "B": (cb[0] / sum(cb), cb[2] / sum(cb))}
    w2, d2, l2 = counts(rows); n2 = w2 + d2 + l2
    m["C_all7_pooled"] = {"W": (w2 / n2, l2 / n2), "B": (w2 / n2, l2 / n2)}
    # D: Elo expectation for a 72-point gap, draw share fixed at the 84-game rate
    e = 1 / (1 + 10 ** (-(S_ELO - G_ELO) / 400))
    dr = d2 / n2
    pw, pl = (1 - dr) / 2 + (e - 0.5), (1 - dr) / 2 - (e - 0.5)
    m["D_elo_fixed_draws"] = {"W": (pw, pl), "B": (pw, pl)}
    return m, {"gap50": (w, d, l), "all": (w2, d2, l2), "elo_e": e, "draw_all": dr,
               "gap50_mean_gap": sum(r["gap"] for r in big) / len(big), "n_big": len(big)}


def p_yes(lead2, games, model):
    """lead2 = 2*(Sindarov - Gukesh). Returns (P strictly ahead, P tied) after LAST_GAME."""
    dist = {lead2: 1.0}
    for g in games:
        pw, pl = model[colour(g)]
        pd = 1 - pw - pl
        new = {}
        for k, p in dist.items():
            for dk, q in ((2, pw), (0, pd), (-2, pl)):
                new[k + dk] = new.get(k + dk, 0) + p * q
        dist = new
    return sum(p for k, p in dist.items() if k > 0), dist.get(0, 0.0)


def dirichlet_interval(lead2, games, wdl, sims=20000, seed=1):
    rnd = random.Random(seed)
    vals = []
    for _ in range(sims):
        g = [rnd.gammavariate(x + 1, 1) for x in wdl]
        s = sum(g)
        pw, pl = g[0] / s, g[2] / s
        vals.append(p_yes(lead2, games, {"W": (pw, pl), "B": (pw, pl)})[0])
    vals.sort()
    return vals[int(0.05 * sims)], vals[int(0.5 * sims)], vals[int(0.95 * sims)]


def main():
    ap = argparse.ArgumentParser()
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--results"); src.add_argument("--fetch", action="store_true"); src.add_argument("--pgn-zip")
    ap.add_argument("--yes", type=float, help="current market Yes price")
    ap.add_argument("--locked", choices=["Yes", "No"], help="direction already submitted on this market")
    ap.add_argument("--note", action="store_true")
    ap.add_argument("--csv", help="write the attachment CSV (model table + 2026 games + 84 history rows)")
    ap.add_argument("--fast", action="store_true",
                    help="send rule approved 2026-11-27: right after a game, no minimum edge (fast_watch.fast_decision)")
    ap.add_argument("--relay", help="Lichess round URL of the official FIDE broadcast, cited in the note")
    ap.add_argument("--fide-line", help='verbatim official round line, e.g. "Round 4 · Gukesh D (White) v ... · 0–1"')
    ap.add_argument("--fide-read", help="UTC time the official game page was read")
    ap.add_argument("--finished", help="Lichess round finishedAt (UTC)")
    ap.add_argument("--note-out", help="write the note as UTF-8 to this file (stdout on Windows is cp1252)")
    ap.add_argument("--fide-line-file", help="sources/fide_gameN_line.txt written by fast_watch.py (line, read, finishedAt)")
    a = ap.parse_args()
    if a.fide_line_file:  # UTF-8 file avoids Windows argv mangling of the official page's "·" and "–"
        L = pathlib.Path(a.fide_line_file).read_text(encoding="utf-8").splitlines()
        a.fide_line = a.fide_line or L[0].strip()
        a.fide_read = a.fide_read or L[1].replace("read", "", 1).strip()
        fin = L[2].replace("finishedAt", "", 1).strip()
        a.finished = a.finished or (fin if fin != "None" else None)

    res, srcname = get_results(a)
    played = len(res)
    s_pts = sum(1 if x == "S" else 0.5 if x == "D" else 0 for x in res)
    g_pts = played - s_pts
    lead2 = int(round(2 * (s_pts - g_pts)))
    remaining = list(range(played + 1, LAST_GAME + 1))
    rows = history()
    ms, info = models(rows)

    print(f"source: {srcname}")
    print(f"games finished: {played}  results: {','.join(res) or '-'}  score Sindarov {s_pts:g} - {g_pts:g} Gukesh")
    print(f"remaining to Game 8: {remaining}  Sindarov colours: {''.join(colour(g) for g in remaining)}")
    out = {}
    for k, m in ms.items():
        y, t = p_yes(lead2, remaining, m)
        out[k] = y
        print(f"  {k:20s} W/L per game S-white {m['W'][0]:.3f}/{m['W'][1]:.3f}  S-black {m['B'][0]:.3f}/{m['B'][1]:.3f}"
              f"  -> P(Yes) {y:.3f}  P(tie) {t:.3f}")
    lo, med, hi = dirichlet_interval(lead2, remaining, info["gap50"])
    print(f"  A with parameter uncertainty (Dirichlet, uniform prior): median {med:.3f}, 90% {lo:.3f}-{hi:.3f}")
    central = out["A_gap50_pooled"]
    rng = (min(out.values()), max(out.values()))
    print(f"CENTRAL P(Yes) = {central:.3f}; model range {rng[0]:.3f}-{rng[1]:.3f}")

    # lookup table for the next game
    if remaining:
        nxt = remaining[0]
        print(f"after Game {nxt} (Sindarov {colour(nxt)}):")
        for lab, dk in (("Sindarov wins", 2), ("draw", 0), ("Gukesh wins", -2)):
            y, _ = p_yes(lead2 + dk, remaining[1:], ms["A_gap50_pooled"])
            print(f"   {lab:14s} -> P(Yes) {y:.3f}")

    if a.yes is not None:
        edge = central - a.yes
        side = "Yes" if edge > 0 else "No"
        all_same = all((v - a.yes) * edge > 0 for v in out.values())
        ok = abs(edge) >= EDGE_MIN and all_same and (a.locked in (None, side))
        print(f"market Yes {a.yes:.3f}; edge {edge:+.3f}; all four models on the {side} side: {all_same}")
        if a.fast:
            sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # -I drops the script dir
            from fast_watch import fast_decision
            ok, side = fast_decision(central, a.yes, a.locked)
            same = all((v - a.yes) * edge > 0 for v in list(out.values()) + [med])
            pre_ok = abs(edge) >= PREROUND_EDGE and same
            print(f"PREROUND CHECK {'PASS' if pre_ok else 'FAIL'}: |edge| {abs(edge):.3f} (need >= {PREROUND_EDGE}), "
                  f"four variants + Dirichlet median on one side: {same}"
                  + ("" if pre_ok else "  -> review_preround.md scores this state below the 7.0 bar; do not send"))
            print("SEND" if ok else "DO NOT SEND", f"direction {side} (fast rule: no minimum edge)" if ok else
                  f"(fast rule: direction {side} conflicts with locked {a.locked} or no edge)")
        else:
            print("SEND" if ok else "DO NOT SEND", f"direction {side}" if ok else
                  f"(need |edge| >= {EDGE_MIN}, all models same side, and direction = locked {a.locked})")

    if a.csv:
        write_csv(a.csv, res, srcname, lead2, remaining, ms, out, info, (lo, med, hi), rows, a)
        print(f"attachment written: {a.csv}")

    if a.note or a.note_out:
        txt = note(res, s_pts, g_pts, remaining, ms, out, info, central, rng, lo, hi, a,
                   p_yes(lead2, remaining, ms["A_gap50_pooled"])[1], rows)
        if a.note_out:
            pathlib.Path(a.note_out).write_text(txt, encoding="utf-8")
            print(f"note written: {a.note_out} ({len(txt)} chars)")
        if a.note:
            print("\n----- note draft -----\n" + txt.encode("ascii", "replace").decode())


def write_csv(path, res, srcname, lead2, remaining, ms, out, info, iv, rows, a=None):
    cols = ["section", "item", "value", "unit", "source"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        relay = a is not None and a.relay
        for g, r in enumerate(res, 1):
            src = PGN_URL
            if relay and g == len(res):
                src = (f"{TOUR_PGN} (Round {g}.1) and worldchampionship.fide.com/game{g}, read {a.fide_read or '<READ_UTC>'}; "
                       f"official PGN zip not yet updated for this game")
            w.writerow(["2026_game", f"Game {g} (Sindarov {colour(g)}, played {GAME_DATES.get(g, '?')})",
                        {"S": "Sindarov won", "G": "Gukesh won", "D": "draw"}[r], "result", src])
        if relay:
            w.writerow(["2026_source", f"worldchampionship.fide.com/game{len(res)} round list", a.fide_line or "<FIDE_LINE>",
                        "verbatim", f"read {a.fide_read or '<READ_UTC>'}"])
            w.writerow(["2026_source", f"Game {len(res)} finished", a.finished or "<FINISHED_UTC>", "UTC",
                        "Lichess broadcast round finishedAt (https://lichess.org/api/broadcast/qfkdt8mn)"])
            w.writerow(["2026_source", "PGN Date tag", "2026.11.11 on every game", "note",
                        "relay setting; actual start times are the tour JSON startsAt (14:00 UTC on game days)"])
        w.writerow(["2026_rating", "Sindarov", S_ELO, "FIDE Elo", PGN_URL + " (WhiteElo/BlackElo)"])
        w.writerow(["2026_rating", "Gukesh", G_ELO, "FIDE Elo", PGN_URL + " (WhiteElo/BlackElo)"])
        w.writerow(["2026_state", "Sindarov minus Gukesh", lead2 / 2, "points", "computed from 2026_game rows"])
        w.writerow(["2026_state", "games left to Game 8", len(remaining), "games", "worldchampionship.fide.com game list"])
        for k, m in ms.items():
            w.writerow(["model", f"{k} per-game win/loss S white", f"{m['W'][0]:.4f}/{m['W'][1]:.4f}", "prob", "computed from history rows"])
            w.writerow(["model", f"{k} per-game win/loss S black", f"{m['B'][0]:.4f}/{m['B'][1]:.4f}", "prob", "computed from history rows"])
            w.writerow(["model", f"{k} P(Sindarov strictly ahead after Game 8)", f"{out[k]:.4f}", "prob",
                        "exact enumeration over remaining games"])
        w.writerow(["model", "A Dirichlet 5%/50%/95%", "/".join(f"{x:.4f}" for x in iv), "prob", "20,000 draws, seed 1"])
        for r in rows:
            item = f"WCh {r['match']} G{r['game']} {r['higher_rated']}({r['higher_elo']}) {r['higher_colour']} vs {r['lower_rated']}({r['lower_elo']})"
            w.writerow(["history", item, r["higher_score"], "higher-rated score", r["source"]])


def note(res, s, g, remaining, ms, out, info, central, rng, lo, hi, a=None, tie=None, rows=None):
    if a is not None and a.relay:
        return note_relay(res, s, g, remaining, ms, out, info, central, rng, lo, hi, a, tie, rows)
    return note_zip(res, s, g, remaining, ms, out, info, central, rng, lo, hi)


def note_relay(res, s, g, remaining, ms, out, info, central, rng, lo, hi, a, tie, rows):
    """Template revised per review_preround.md: the historical base rate leads, the score is an input."""
    played = len(res)
    w, d, l = info["gap50"]; n = w + d + l
    w2, d2, l2 = info["all"]; n2 = w2 + d2 + l2
    years = ", ".join(sorted({r["match"] for r in rows if r["gap"] >= 50}))
    whites = [x for x in remaining if colour(x) == "W"]
    wtxt = " and ".join(f"Game {x}" for x in whites) if whites else "none"
    gd = GAME_DATES.get(played, "?")
    return f"""In the five World Championship matches since 2013 in which the higher-rated player led by 55-95 Elo points ({years}), the higher-rated player scored +{w} ={d} -{l} in {n} classical games (per game: win {w/n:.3f}, draw {d/n:.3f}, loss {l/n:.3f}). Sindarov leads Gukesh by 72 (2782 v 2710, official broadcast PGN). From the score after Game {played} (played {gd}; Sindarov {s:g} - {g:g} Gukesh) with Games {remaining[0]}-8 left (Sindarov White in {wtxt}), these rates give P(Sindarov strictly ahead after Game 8) = {central:.3f} and P(level after Game 8) = {tie:.3f}; four variants give {rng[0]:.3f}-{rng[1]:.3f}.

Source: official FIDE broadcast feed relayed by Lichess, {TOUR_PGN} (Round, White, Black, Result, WhiteElo, BlackElo for every game; its Date tag reads 2026.11.11 on every game, a relay setting; the tour JSON gives the Game {played} start as {gd} 14:00 UTC and finish {a.finished or '<FINISHED_UTC>'}). worldchampionship.fide.com/game{played} shows "{a.fide_line or '<FIDE_LINE>'}" (read {a.fide_read or '<READ_UTC>'}). Earlier games are also in the official PGN, pgnfiles.fide.com/geneva2026/fwcm2026.zip. History: results tables of the 2013, 2014, 2016, 2018, 2021, 2023 and 2024 World Championship matches (Wikipedia permalink per row in the attached CSV, 84 classical games).

Relevance: the market resolves Yes only if Sindarov's Games 1-8 total is strictly greater than Gukesh's; a level score resolves No.

Working: per-game rates taken from the 58 games above (game-weighted mean gap {info['gap50_mean_gap']:.0f}; Sindarov-Gukesh gap 72), applied to each remaining game and enumerated exactly from the current score, give {central:.3f}. Variants: colour-split rates {out['B_gap50_by_colour']:.3f}; all 7 matches (+{w2} ={d2} -{l2} in {n2}) {out['C_all7_pooled']:.3f}; Elo expectation {info['elo_e']:.3f} with the 84-game draw share {info['draw_all']:.3f}: {out['D_elo_fixed_draws']:.3f}. Parameter uncertainty on the 58-game rates (Dirichlet, uniform prior, 20,000 draws) gives a 90% interval {lo:.2f}-{hi:.2f}. Game rows, the official-page line and the per-variant table are in the attached CSV."""


def note_zip(res, s, g, remaining, ms, out, info, central, rng, lo, hi):
    played = len(res)
    last = {"S": "Sindarov won", "G": "Gukesh won", "D": "drawn"}[res[-1]] if res else "none"
    w, d, l = info["gap50"]; n = w + d + l
    w2, d2, l2 = info["all"]; n2 = w2 + d2 + l2
    gw = len(remaining)
    nw = sum(colour(x) == "W" for x in remaining)
    if relay:
        lead = (f"The official FIDE broadcast of Game {played} (worldchampionship.fide.com/game{played}; live relay "
                f"{relay.replace('https://', '')}, read <READ_UTC>) shows Game {played} {last}; earlier games per the "
                f"official FIDE PGN (pgnfiles.fide.com/geneva2026/fwcm2026.zip)")
    else:
        lead = (f"The official FIDE PGN for the 2026 World Championship "
                f"(pgnfiles.fide.com/geneva2026/fwcm2026.zip, read <READ_UTC>) shows Game {played} {last}")
    return f"""{lead}; after {played} games the score is Sindarov {s:g} - {g:g} Gukesh. With Games {remaining[0]}-8 left ({gw} games, Sindarov White in {nw}), a per-game model fitted on classical title-match games gives P(Sindarov strictly ahead after Game 8) = {central:.2f} (range {rng[0]:.2f}-{rng[1]:.2f} across four variants); P(level after Game 8) is the main No path.

Source: FIDE official PGN (WhiteElo 2782 Sindarov, BlackElo 2710 Gukesh; Sindarov White in odd games per worldchampionship.fide.com game list). History: results tables of the 2013, 2014, 2016, 2018, 2021, 2023 and 2024 World Championship matches (Wikipedia permalinks per row in the attached CSV, 84 classical games).

Relevance: the market resolves Yes only if Sindarov's Games 1-8 total is strictly greater than Gukesh's; a level score resolves No.

Working: in the five matches since 2013 with a rating gap of 55-95 points (mean {info['gap50_mean_gap']:.0f}; Sindarov-Gukesh gap is 72), the higher-rated player scored +{w} ={d} -{l} in {n} classical games: win {w/n:.3f}, loss {l/n:.3f} per game. Applying these to the remaining games from the current score gives {central:.3f}. Variants: colour-split rates {out['B_gap50_by_colour']:.3f}; all 7 matches (+{w2} ={d2} -{l2}) {out['C_all7_pooled']:.3f}; Elo expectation {info['elo_e']:.3f} with the 84-game draw share {info['draw_all']:.3f}: {out['D_elo_fixed_draws']:.3f}. Parameter uncertainty on the 58-game rates (Dirichlet) gives a 90% interval {lo:.2f}-{hi:.2f}. Game rows and the per-variant table are in the attached CSV."""


if __name__ == "__main__":
    main()
