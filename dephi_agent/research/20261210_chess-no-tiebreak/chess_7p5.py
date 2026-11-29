"""P(either player has at least 7.5 points after Game 14) = 1 - P(7-7), 2026 FIDE World Championship.

Market 0x36f7937d5210adb8e04ebc01c2cb029be57d8f69, evidence cutoff 2026-12-10 14:00 UTC (= start of Game 13,
so Game 12 on 2026-12-08 is the last result that can be sent). Direction LOCKED No (review_preround.md):
this script can print "SEND No" or "DO NOT SEND", never a Yes send.

Central model (default, --model state): state_model.py, per-game win/draw/loss of the higher-rated player by
score state (level / higher-rated ahead / lower-rated ahead), fitted on the 13 classical title matches
2000-2024 (160 games); fits S13 (centre), S8_gap50 and S12_drop2000. Comparison line only: the independent-game
model imported from the sibling's chess_prob.py (variant A = 2013-2024 gap 55-95 rates); --model independent
prints its full table, without any send decision.

Usage (python -I, from this folder):
  python -I chess_7p5.py --lichess --yes-live --locked No          # state model + No send rule at the live price
  python -I chess_7p5.py --results D,D,D,G --yes 0.78 --locked No  # manual results and price
  add --fide-line-file FILE (from the sibling's fast_watch.py), --note-out FILE (template:
      submissions/20261128_chess-no-tiebreak/TEMPLATE_No_note.txt), --csv FILE (attachment),
      --history (record, catch-ups, back-tests), --sibling-g8 (P Sindarov strictly ahead after Game 8, both models).
"""
import argparse
import csv
import datetime as dt
import json
import pathlib
import random
import re
import sys
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]                      # dephi_agent/
SIBLING = HERE.parent / "20261202_chess-wch"
sys.path.insert(0, str(SIBLING))            # python -I drops the script dir; the model lives in the sibling folder
import chess_prob as cp  # noqa: E402
import fast_watch  # noqa: E402  (lichess_result: S/G/D from a relay PGN block)
sys.path.insert(0, str(HERE))
import state_model as sm  # noqa: E402

MARKET = "0x36f7937d5210adb8e04ebc01c2cb029be57d8f69"
CUTOFF = "2026-12-10 14:00 UTC"
MARKETS_URL = "https://competition.delphi.fyi/markets.json"   # public list, no key
GAMES = 14
TARGET2 = 15                                # 7.5 points, counted in half points
EDGE_NO = 0.10                              # review_preround.md 4.1: post-game price - state centre >= 0.10
SINDAROV_LEAD_MIN = 0.85                    # review_preround.md 2b: Sindarov-lead state only at price >= 0.85
LOCKED = "No"                               # review_preround.md 4.1: this market is locked to No; Yes is never sent
CENTRAL = "A_gap50_pooled"                  # independent-game model: comparison line only
REFERENCE = "E_equal_strength_ref"          # printed for context, not part of the send rule
# worldchampionship.fide.com/schedule, read 2026-11-28 00:31 UTC (sources/fide_schedule_20261128T0031Z.md);
# free days 27 Nov, 1 Dec, 5 Dec, 9 Dec; every game 15:00 CET = 14:00 UTC; tie-break 12 Dec
GAME_DATES = {1: "2026-11-24", 2: "2026-11-25", 3: "2026-11-26", 4: "2026-11-28", 5: "2026-11-29",
              6: "2026-11-30", 7: "2026-12-02", 8: "2026-12-03", 9: "2026-12-04", 10: "2026-12-06",
              11: "2026-12-07", 12: "2026-12-08", 13: "2026-12-10", 14: "2026-12-11"}
# classical games scheduled per match (Wikipedia match pages saved in the sibling's sources/):
# 2013-2018 were 12 games (6.5 wins), 2021-2024 were 14 games (7.5 wins)
SCHEDULED = {"2013": 12, "2014": 12, "2016": 12, "2018": 12, "2021": 14, "2023": 14, "2024": 14}
TEMPLATE = ROOT / "submissions" / "20261128_chess-no-tiebreak" / "TEMPLATE_No_note.txt"
LABEL = {"Yes": "Yes, no tiebreak needed", "No": "No, tiebreaks required"}
UA = {"User-Agent": "evidence-mining-agent/0.1"}
REG_LINE70 = ("The first player to 7½ points wins the match, and play stops the moment that score is reached "
              "— a match can therefore end before game fourteen.")
REG_LINE90 = "If the score is 7–7 after fourteen games, the title is decided the same day by tie-break games"
CRITERIA = "summed across all completed games up to and including Game 14"


# ---------- 2026 score ----------
def parse_results(text):
    res = [x.strip().upper() for x in text.split(",") if x.strip()]
    if not all(x in ("S", "G", "D") for x in res):
        raise ValueError("results: one letter per game, S (Sindarov won), G (Gukesh won) or D (draw)")
    return res


def state(results):
    """Score after the listed games. The match stops when a player reaches 7.5 (official regulations)."""
    s2 = g2 = 0
    for i, r in enumerate(results, 1):
        if i > GAMES or max(s2, g2) >= TARGET2:
            raise ValueError(f"game {i} listed after the match was over")
        s2 += {"S": 2, "D": 1, "G": 0}[r]
        g2 += {"S": 0, "D": 1, "G": 2}[r]
    played = len(results)
    decided = max(s2, g2) >= TARGET2
    return {"results": list(results), "played": played, "s": s2 / 2, "g": g2 / 2, "lead2": s2 - g2,
            "decided": decided, "remaining": [] if decided else list(range(played + 1, GAMES + 1))}


def results_from_lichess(pgn_text):
    """Consecutive finished games 1..N from the tour PGN of the Lichess relay (Round tags "N.1")."""
    found = {}
    for block in re.split(r"(?=\[Event )", pgn_text):
        rnd = re.search(r'\[Round "(\d+)', block)
        r = fast_watch.lichess_result(block)
        if rnd and r:
            found[int(rnd.group(1))] = r
    res = []
    for g in range(1, GAMES + 1):
        if g not in found:
            break
        res.append(found[g])
    return res


# ---------- model (all per-game logic comes from chess_prob) ----------
def variant_models():
    """The sibling's four per-game variants plus an equal-strength reference (same 84-game draw share)."""
    ms, info = cp.models(cp.history())
    half = (1 - info["draw_all"]) / 2
    ms = dict(ms)
    ms[REFERENCE] = {"W": (half, half), "B": (half, half)}
    return ms


def p_no_tiebreak(st, model):
    """P(a player has >= 7.5 after Game 14) = 1 - P(7-7 after 14 games)."""
    if st["decided"]:
        return 1.0
    if not st["remaining"]:
        return 0.0                          # 14 games played and nobody at 7.5 means 7-7
    return 1 - cp.p_yes(st["lead2"], st["remaining"], model)[1]


def p_early_finish(st, model):
    """P(a player reaches 7.5 in Game 13 or earlier, so Game 14 is never played)."""
    if st["decided"]:
        return 1.0 if st["played"] <= 13 else 0.0
    games = [g for g in st["remaining"] if g <= 13]
    if not games:
        return 0.0
    # after 13 games a player has >= 7.5 exactly when the lead is >= 2 half-point pairs (lead2 >= 4)
    up = cp.p_yes(st["lead2"] - 2, games, model)[0]
    ahead, level = cp.p_yes(st["lead2"] + 2, games, model)
    return up + (1 - ahead - level)


def variants(st):
    return {k: p_no_tiebreak(st, m) for k, m in variant_models().items()}


def dirichlet_interval(st, wdl, sims=4000, seed=1):
    """5%/50%/95% of P(no tiebreak) under parameter uncertainty on the central rates.
    Same prior and sampler as chess_prob.dirichlet_interval, applied to the 7-7 event."""
    if st["decided"] or not st["remaining"]:
        v = p_no_tiebreak(st, None)
        return v, v, v
    rnd = random.Random(seed)
    vals = []
    for _ in range(sims):
        g = [rnd.gammavariate(x + 1, 1) for x in wdl]
        s = sum(g)
        pw, pl = g[0] / s, g[2] / s
        vals.append(p_no_tiebreak(st, {"W": (pw, pl), "B": (pw, pl)}))
    vals.sort()
    return vals[int(0.05 * sims)], vals[int(0.5 * sims)], vals[int(0.95 * sims)]


# ---------- history: how often the classical games settled the match ----------
def _by_match(rows=None):
    rows = rows or cp.history()
    out = {}
    for r in rows:
        out.setdefault(r["match"], []).append(r)
    return {y: sorted(rs, key=lambda r: int(r["game"])) for y, rs in sorted(out.items())}


def base_rate(rows=None):
    """Per match: scheduled length, games played, final classical score, whether tiebreaks were needed."""
    matches = []
    for y, rs in _by_match(rows).items():
        hi = sum(r["higher_score"] for r in rs)
        lo = len(rs) - hi
        sched = SCHEDULED[y]
        tiebreak = len(rs) == sched and hi == lo
        assert tiebreak != (max(hi, lo) >= sched / 2 + 0.5), y   # either level after all games or someone hit the target
        matches.append({"match": y, "scheduled": sched, "played": len(rs), "higher": rs[0]["higher_rated"],
                        "lower": rs[0]["lower_rated"], "gap": rs[0]["gap"], "higher_pts": hi, "lower_pts": lo,
                        "tiebreak": tiebreak})
    big = [m for m in matches if m["gap"] >= 50]
    by_length = {n: (sum(not m["tiebreak"] for m in matches if m["scheduled"] == n),
                     sum(m["scheduled"] == n for m in matches)) for n in (12, 14)}
    return {"matches": matches, "n": len(matches), "tiebreak_years": [m["match"] for m in matches if m["tiebreak"]],
            "by_length": by_length, "gap50_n": len(big), "gap50_tiebreak_years": [m["match"] for m in big if m["tiebreak"]]}


def same_margin_after(n, margin2, rows=None):
    """Matches whose score after game n was higher-rated minus lower-rated = margin2 / 2 points."""
    tb = {m["match"]: m for m in base_rate(rows)["matches"]}
    out = []
    for y, rs in _by_match(rows).items():
        if len(rs) < n:
            continue
        hi = sum(r["higher_score"] for r in rs[:n])
        if int(round(2 * (hi - (n - hi)))) == margin2:
            out.append(tb[y])
    return out


def back_check():
    """Pre-match P(tiebreak) the pooled rates would have given each past match, against what happened."""
    ms = variant_models()
    lines, exp = [], 0.0
    for m in base_rate()["matches"]:
        games = list(range(1, m["scheduled"] + 1))
        key = CENTRAL if m["gap"] >= 50 else REFERENCE
        p = cp.p_yes(0, games, ms[key])[1]
        exp += p
        lines.append((m["match"], m["scheduled"], m["gap"], key, p, m["tiebreak"]))
    return lines, exp


# ---------- send rule (No only; see review_preround.md sections 4.1 and 5.4) ----------
def state_variants(st):
    """State-model P(Yes) for the three fits; 1.0 / 0.0 once the match is decided / 7-7 after 14."""
    if st["decided"]:
        return {k: 1.0 for k in sm.FITS}
    if not st["remaining"]:
        return {k: 0.0 for k in sm.FITS}
    return sm.variants(st["lead2"], len(st["remaining"]))


def decide_no(v, price, lead2):
    """(send, reasons). The only direction this script can send is No (direction locked, review_preround.md 4.1):
    post-game Yes price - state-model centre >= EDGE_NO, the price above all three fits, and, while Sindarov
    (the higher-rated player) leads, the price at least SINDAROV_LEAD_MIN (review 2b: below that the state scored 6.8)."""
    centre = v[sm.CENTRE]
    edge = price - centre
    top = max(v.values())
    checks = [(edge >= EDGE_NO - 1e-12, f"price {price:.3f} - centre {centre:.3f} = {edge:+.3f} (need >= {EDGE_NO:.2f})"),
              (price > top, f"price above all three fits (max {top:.3f})")]
    if lead2 > 0:
        checks.append((price >= SINDAROV_LEAD_MIN, f"Sindarov leads: price >= {SINDAROV_LEAD_MIN:.2f} (review 2b)"))
    ok = all(c for c, _ in checks)
    why = "; ".join(f"{'ok' if c else 'FAIL'}: {t}" for c, t in checks)
    if edge < 0:
        why += "; price below the centre: Yes is never sent on this market (direction locked No)"
    return ok, why


def verdict_line(ok):
    return f"SEND {LOCKED} (run submit with direction {LOCKED}; --locked {LOCKED})" if ok else "DO NOT SEND"

def live_yes():
    data = json.loads(urllib.request.urlopen(urllib.request.Request(MARKETS_URL, headers=UA), timeout=30).read())
    rows = data if isinstance(data, list) else data.get("markets", [])
    for m in rows:
        if str(m.get("address", "")).lower() == MARKET:
            return float(m["odds"]["yes"]), f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%dT%H:%M:%SZ}"
    raise SystemExit(f"market {MARKET} not found in {MARKETS_URL}")


# ---------- note and attachment (No note, review_preround.md section 4) ----------
def _score_sentence(st):
    s, g = f"{st['s']:g}", f"{st['g']:g}"
    if st["lead2"] > 0:
        return f"Sindarov leads Gukesh {s}-{g}"
    if st["lead2"] < 0:
        return f"Gukesh leads Sindarov {g}-{s}"
    return f"the score is level at {s}-{g}"


def facts(results):
    """Every number the No note and the attachment use, from the history CSVs and the 2026 score."""
    st = state(results)
    if not st["results"] or not st["remaining"]:
        raise ValueError("the note needs at least one finished game and at least one game left")
    rows = sm.history()
    mt = sm.match_table(rows)
    level = [x for x in mt if x["level"]]
    big = [x for x in mt if x["gap"] >= 50]
    cu, lg = sm.catch_ups(rows), sm.lead_games(rows)
    cnt = sm.state_counts(rows)
    v = state_variants(st)
    ind = variants(st)
    bt = sm.backtest_independent()
    return {"st": st, "rows": rows, "mt": mt, "cu": cu, "lg": lg, "cnt": cnt, "v": v, "ind": ind, "bt": bt,
            "level": level, "big": big, "bt_state": sm.backtest_state()}


def build_note(results, fide_line=None, fide_read=None, finished=None, template=None):
    """Fill TEMPLATE_No_note.txt for the score after the last listed game. Direction is always No."""
    F = facts(results)
    st, cnt, v = F["st"], F["cnt"], F["v"]
    played = st["played"]
    f = {
        "leads": F["cu"]["leads"], "levelled": F["cu"]["levelled"], "lead_games": F["lg"]["games"],
        "trail_w": F["lg"]["trailer_wins"], "lead_w": F["lg"]["leader_wins"],
        "n_level": len(F["level"]),
        "level_list": ", ".join(f"{x['match']} {x['higher_pts']:g}-{x['lower_pts']:g}" for x in F["level"]),
        "n_level_gap": sum(x["level"] for x in F["big"]), "n_gap": len(F["big"]),
        "level_gap_years": ", ".join(x["match"] for x in F["big"] if x["level"]),
        "played": played, "game_date": GAME_DATES[played], "score_sentence": _score_sentence(st),
        "next": st["remaining"][0], "tour_pgn": cp.TOUR_PGN, "finished": finished or "<FINISHED_UTC>",
        "fide_line": fide_line or "<FIDE_LINE>", "fide_read": fide_read or "<READ_UTC>",
        "n_games": len(F["rows"]),
        "lv_w": cnt["level"][0], "lv_d": cnt["level"][1], "lv_l": cnt["level"][2],
        "hi_w": cnt["higher"][0], "hi_d": cnt["higher"][1], "hi_l": cnt["higher"][2],
        "lo_w": cnt["lower"][0], "lo_d": cnt["lower"][1], "lo_l": cnt["lower"][2],
        "s_elo": cp.S_ELO, "g_elo": cp.G_ELO,
        "p_tie": f"{1 - v['S13']:.3f}", "p_tie_gap": f"{1 - v['S8_gap50']:.3f}", "p_tie_drop": f"{1 - v['S12_drop2000']:.3f}",
        "p_tie_ind": f"{1 - F['ind'][CENTRAL]:.3f}",
        "bt_exp": f"{F['bt']['expected']:.2f}", "bt_p": f"{F['bt']['p_at_least_observed']:.3f}",
    }
    text = pathlib.Path(template or TEMPLATE).read_text(encoding="utf-8")
    body = text.split("=====NOTE=====", 1)[1] if "=====NOTE=====" in text else text   # header above the marker is for us
    return body.strip().format(**f) + "\n"


def write_csv(path, results, fide_line=None, fide_read=None, finished=None):
    F = facts(results)
    st, v, ind = F["st"], F["v"], F["ind"]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["section", "item", "value", "unit", "source"])
        reg = "worldchampionship.fide.com/regulations, read 2026-11-28 00:31 UTC"
        w.writerow(["2026_rule", "scoring (regulations, Scoring)", REG_LINE70, "verbatim", reg])
        w.writerow(["2026_rule", "level score (regulations, If the match is level)", REG_LINE90, "verbatim", reg])
        w.writerow(["2026_rule", "resolution criteria, Clarifications", CRITERIA, "verbatim", "Delphi market 0x36f7937d resolution criteria"])
        w.writerow(["2026_rating", "Sindarov", cp.S_ELO, "FIDE Elo", cp.TOUR_PGN + " (WhiteElo/BlackElo)"])
        w.writerow(["2026_rating", "Gukesh", cp.G_ELO, "FIDE Elo", cp.TOUR_PGN + " (WhiteElo/BlackElo)"])
        last = st["played"]
        w.writerow(["2026_state", f"score after Game {last}", f"Sindarov {st['s']:g} - {st['g']:g} Gukesh", "points", "sum of the 2026_game rows"])
        w.writerow(["2026_state", "games left to Game 14", len(st["remaining"]), "games", "worldchampionship.fide.com/schedule"])
        w.writerow(["2026_source", f"worldchampionship.fide.com/game{last} round list", fide_line or "<FIDE_LINE>",
                    "verbatim", f"read {fide_read or '<READ_UTC>'}"])
        w.writerow(["2026_source", f"Game {last} finished", finished or "<FINISHED_UTC>", "UTC",
                    "Lichess broadcast round finishedAt (https://lichess.org/api/broadcast/qfkdt8mn)"])
        w.writerow(["2026_source", "PGN Date tag", "2026.11.11 on every game", "note",
                    "relay setting; actual start times are the tour JSON startsAt (14:00 UTC on game days)"])
        for g, r in enumerate(st["results"], 1):
            w.writerow(["2026_game", f"Game {g} (Sindarov {cp.colour(g)}, played {GAME_DATES[g]})",
                        {"S": "Sindarov won", "G": "Gukesh won", "D": "draw"}[r], "result",
                        f"{cp.TOUR_PGN} (Round {g}.1) and worldchampionship.fide.com/game{g}"])
        for k in sm.FITS:
            c = sm.state_counts(sm.history(**sm.FITS[k]))
            for s in sm.STATES:
                ww, dd, ll = c[s]
                w.writerow(["state_model", f"{k} ({sm.FIT_LABEL[k]}) state={s} higher-rated +W =D -L", f"+{ww} ={dd} -{ll}",
                            "games", "history rows below, state = score before the game"])
            w.writerow(["state_model", f"{k} P(7-7 after Game 14) from Sindarov {st['s']:g}-{st['g']:g}", f"{1 - v[k]:.4f}",
                        "prob", f"exact enumeration over Games {st['remaining'][0]}-14"])
            w.writerow(["state_model", f"{k} P(a player has 7.5 or more after Game 14)", f"{v[k]:.4f}", "prob", "1 - P(7-7)"])
        w.writerow(["state_model", "S13 back-test: expected level finishes in the 13 matches", f"{F['bt_state']['expected']:.2f}",
                    "matches", "in-sample; observed 6"])
        w.writerow(["independent_comparison", f"{CENTRAL} P(7-7 after Game 14) (2013-2024 gap 55-95 rates, +14 =40 -4 in 58)",
                    f"{1 - ind[CENTRAL]:.4f}", "prob", "games treated as independent; chess_prob.py model A"])
        w.writerow(["independent_comparison", f"{REFERENCE} P(7-7 after Game 14) (equal strength, 84-game draw share)",
                    f"{1 - ind[REFERENCE]:.4f}", "prob", "games treated as independent"])
        for y, sched, gap, key, p, lv in F["bt"]["lines"]:
            w.writerow(["independent_comparison", f"WCh {y} ({sched} games, gap {gap}) pre-match P(level) with {key}",
                        f"{p:.4f}", "prob", "observed: " + ("level" if lv else "not level")])
        w.writerow(["independent_comparison", "expected level finishes in the 13 matches", f"{F['bt']['expected']:.2f}", "matches",
                    f"observed {F['bt']['observed']}; P(>= {F['bt']['observed']}) = {F['bt']['p_at_least_observed']:.4f} (Poisson-binomial)"])
        cu, lg = F["cu"], F["lg"]
        w.writerow(["record", "leads taken from a level score with games still to play", cu["leads"], "leads",
                    f"levelled later: {cu['levelled']}; leads taken in a match's last game (excluded): "
                    + ", ".join(f"{a} G{b}" for a, b in cu["last_game_leads"])])
        for x in cu["list"]:
            w.writerow(["record", f"WCh {x['match']} G{x['game']} {x['leader']} takes the lead",
                        f"levelled in G{x['levelled_in_game']}" if x["levelled_in_game"] else "never levelled", "", "history rows below"])
        w.writerow(["record", "games played while one player led", lg["games"], "games",
                    f"trailing player won {lg['trailer_wins']}, leader won {lg['leader_wins']}, drawn {lg['draws']}"])
        for x in F["mt"]:
            w.writerow(["past_match", f"WCh {x['match']} {x['higher']}({x['higher_elo']}) v {x['lower']}({x['lower_elo']}), gap {x['gap']}, "
                        f"{x['scheduled']} scheduled, {x['played']} played",
                        f"{x['higher_pts']:g}-{x['lower_pts']:g}; " + ("level after the scheduled games" if x["level"] else "decided in classical games"),
                        "final classical score", "sum of the history rows for that match"])
        for r in F["rows"]:
            item = f"WCh {r['match']} G{r['game']} {r['higher_rated']}({r['higher_elo']}) {r['higher_colour']} vs {r['lower_rated']}({r['lower_elo']})"
            if r["note"]:
                item += f" [{r['note']}]"
            w.writerow(["history", item, f"{r['higher_score']:g}", "higher-rated score", r["source"]])


def print_history(st):
    br = base_rate()
    print("2013-2024 title matches (classical part):")
    for m in br["matches"]:
        print(f"  {m['match']}  {m['scheduled']} scheduled, {m['played']} played  {m['higher']} {m['higher_pts']:g}-{m['lower_pts']:g} "
              f"{m['lower']}  gap {m['gap']:>2}  {'TIEBREAK' if m['tiebreak'] else 'decided in classical'}")
    n, tb = br["n"], len(br["tiebreak_years"])
    print(f"  decided without tiebreaks: {n - tb} of {n} ({(n - tb) / n:.3f}); tiebreaks: {', '.join(br['tiebreak_years'])}")
    for k, (dec, tot) in br["by_length"].items():
        print(f"  {k}-game matches: {dec} of {tot} decided without tiebreaks")
    print(f"  gap >= 50 (55-95): {br['gap50_n'] - len(br['gap50_tiebreak_years'])} of {br['gap50_n']} decided without tiebreaks; "
          f"gap < 10: 0 of {n - br['gap50_n']}")
    if st["played"]:
        same = same_margin_after(st["played"], st["lead2"])
        print(f"  matches with higher-rated minus lower-rated = {st['lead2'] / 2:+g} after game {st['played']}: "
              f"{', '.join(m['match'] for m in same) or 'none'}; went to tiebreaks: "
              f"{', '.join(m['match'] for m in same if m['tiebreak']) or 'none'}")
    lines, exp = back_check()
    print("back-check: pre-match P(tiebreak) from the pooled per-game rates vs what happened")
    for y, sched, gap, key, p, tbk in lines:
        print(f"  {y}  {sched} games  gap {gap:>2}  {key:22s} P(tiebreak) {p:.3f}  actual {'tiebreak' if tbk else 'no'}")
    print(f"  expected tiebreaks {exp:.2f} of {len(lines)}, actual {tb}  (in-sample; independent games give fewer level finishes than happened)")


def print_record():
    rows = sm.history()
    print(f"13 title matches 2000-2024 ({len(rows)} classical games; 2006 G5 forfeit counted):")
    for x in sm.match_table(rows):
        print(f"  {x['match']}  {x['scheduled']:>2} scheduled, {x['played']:>2} played  {x['higher']} {x['higher_pts']:g}-{x['lower_pts']:g} "
              f"{x['lower']}  gap {x['gap']:>2}  {'LEVEL' if x['level'] else 'decided in classical'}")
    cu, lg = sm.catch_ups(rows), sm.lead_games(rows)
    print(f"  leads from level with games to play: {cu['leads']}, later levelled {cu['levelled']} "
          f"(incl. last-game leads {cu['leads_incl_last_game']}: {cu['last_game_leads']})")
    print(f"  games while one player led: {lg['games']}; trailing player won {lg['trailer_wins']}, leader {lg['leader_wins']}, drawn {lg['draws']}")
    for k in sm.FITS:
        c = sm.state_counts(sm.history(**sm.FITS[k]))
        print(f"  {k:13s} " + "  ".join(f"{s} +{a} ={b} -{d}" for s, (a, b, d) in c.items()))
    bi, bs = sm.backtest_independent(), sm.backtest_state()
    print(f"  back-test, expected level finishes: independent {bi['expected']:.2f} (P(>= {bi['observed']}) {bi['p_at_least_observed']:.4f}), "
          f"state S13 {bs['expected']:.2f} (in-sample), observed {bi['observed']}")


def print_sibling_g8(results):
    """P(Sindarov strictly ahead after Game 8): state fits vs chess_prob's independent variants (market 0x42fdc3fb)."""
    st = state(results)
    if st["played"] >= 8 or st["decided"]:
        print("sibling Game 8 market: Game 8 already played")
        return
    ms, _ = cp.models(cp.history())

    def line(lab, s):
        n = 8 - s["played"]
        stv = {k: sm.p_ahead_level(s["lead2"], n, sm.fit(k))[0] for k in sm.FITS}
        ind = {k: cp.p_yes(s["lead2"], list(range(s["played"] + 1, 9)), m)[0] for k, m in ms.items()}
        print(f"  {lab:24s} state S13 {stv['S13']:.3f} (fits {min(stv.values()):.3f}-{max(stv.values()):.3f})   "
              f"independent A {ind['A_gap50_pooled']:.3f} (A-D {min(ind.values()):.3f}-{max(ind.values()):.3f})")
    print("sibling market 0x42fdc3fb: P(Sindarov strictly ahead after Game 8)")
    line(f"now ({st['s']:g}-{st['g']:g})", st)
    nxt = st["played"] + 1
    if nxt <= 8:
        for lab, r in (("Sindarov wins", "S"), ("draw", "D"), ("Gukesh wins", "G")):
            line(f"after G{nxt} {lab}", state(results + [r]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--results", help="finished games in order, e.g. D,D,D,G")
    src.add_argument("--lichess", action="store_true", help=f"read finished games from {cp.TOUR_PGN}")
    price = ap.add_mutually_exclusive_group()
    price.add_argument("--yes", type=float, help="market Yes price, fetched AFTER the game ended")
    price.add_argument("--yes-live", action="store_true", help=f"fetch the Yes price now from {MARKETS_URL}")
    ap.add_argument("--locked", choices=[LOCKED], help="direction lock; this market is locked No (required to send)")
    ap.add_argument("--model", choices=["state", "independent"], default="state",
                    help="state (default, the send rule) or independent (comparison table only, never sends)")
    ap.add_argument("--note", action="store_true", help="print the filled No note")
    ap.add_argument("--note-out", help="write the filled No note as UTF-8")
    ap.add_argument("--template", help="note template (default: submissions/20261128_chess-no-tiebreak/TEMPLATE_No_note.txt)")
    ap.add_argument("--csv", help="write the attachment CSV")
    ap.add_argument("--history", action="store_true", help="print the 13-match record, catch-ups and back-tests")
    ap.add_argument("--sibling-g8", action="store_true", help="P(Sindarov strictly ahead after Game 8), both models")
    ap.add_argument("--fide-line-file", help="fide_gameN_line.txt written by the sibling's fast_watch.py (line, read, finishedAt)")
    ap.add_argument("--fide-line"); ap.add_argument("--fide-read"); ap.add_argument("--finished")
    ap.add_argument("--sims", type=int, default=4000, help="Dirichlet draws for --model independent")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    if a.fide_line_file:
        L = pathlib.Path(a.fide_line_file).read_text(encoding="utf-8").splitlines()
        a.fide_line = a.fide_line or L[0].strip()
        a.fide_read = a.fide_read or L[1].replace("read", "", 1).strip()
        fin = L[2].replace("finishedAt", "", 1).strip()
        a.finished = a.finished or (fin if fin != "None" else None)

    if a.lichess:
        txt = urllib.request.urlopen(urllib.request.Request(cp.TOUR_PGN, headers=UA), timeout=30).read().decode("utf-8", "replace")
        results, srcname = results_from_lichess(txt), cp.TOUR_PGN
    else:
        results, srcname = parse_results(a.results), "manual input"
    st = state(results)
    print(f"source: {srcname}")
    print(f"games finished: {st['played']}  results: {','.join(results) or '-'}  score Sindarov {st['s']:g} - {st['g']:g} Gukesh")
    if st["decided"]:
        print("MATCH DECIDED: a player has 7.5 or more. P(no tiebreak) = 1. DO NOT SEND (No is already wrong).")
        return
    if not st["remaining"]:
        print("7-7 after 14 games: tiebreaks. P(no tiebreak) = 0. Nothing to model.")
        return
    rem = st["remaining"]
    print(f"remaining: Games {rem[0]}-{GAMES} ({len(rem)} games)  Sindarov colours: {''.join(cp.colour(g) for g in rem)}")
    ind = variants(st)

    if a.model == "independent":
        ms = variant_models()
        _, info = cp.models(cp.history())
        lo, med, hi = dirichlet_interval(st, info["gap50"], sims=a.sims)
        print("INDEPENDENT-GAME MODEL (comparison only; it expects 1.91 level finishes in the 13 matches, 6 happened). No send decision.")
        for k, m in ms.items():
            print(f"  {k:22s} W/L per game S-white {m['W'][0]:.3f}/{m['W'][1]:.3f}  S-black {m['B'][0]:.3f}/{m['B'][1]:.3f}"
                  f"  -> P(7-7) {1 - ind[k]:.3f}  P(Yes) {ind[k]:.3f}")
        print(f"  A Dirichlet median {med:.3f}, 90% {lo:.3f}-{hi:.3f}")
        if a.history:
            print_history(st)
        return

    v = state_variants(st)
    print(f"STATE MODEL centre {sm.CENTRE}: P(7-7 after Game 14) {1 - v[sm.CENTRE]:.3f}  P(Yes: someone >= 7.5) {v[sm.CENTRE]:.3f}")
    for k in sm.FITS:
        print(f"  {k:13s} ({sm.FIT_LABEL[k]:24s}) P(7-7) {1 - v[k]:.3f}  P(Yes) {v[k]:.3f}")
    print(f"  comparison only, independent games: A {ind[CENTRAL]:.3f}, equal-strength E {ind[REFERENCE]:.3f}")
    print(f"P(match ends in Game 13 or earlier, independent A) = {p_early_finish(st, variant_models()[CENTRAL]):.3f}")
    nxt = rem[0]
    if nxt < GAMES:
        print(f"after Game {nxt} ({GAME_DATES[nxt]}, Sindarov {cp.colour(nxt)}):")
        for lab, r in (("Sindarov wins", "S"), ("draw", "D"), ("Gukesh wins", "G")):
            s2 = state(results + [r])
            vv = state_variants(s2)
            print(f"   {lab:14s} -> state P(Yes) {vv[sm.CENTRE]:.3f} (fits {min(vv.values()):.3f}-{max(vv.values()):.3f}); "
                  f"No needs price >= {max(vv[sm.CENTRE] + EDGE_NO, max(vv.values()) + 0.001, SINDAROV_LEAD_MIN if s2['lead2'] > 0 else 0):.3f}; "
                  f"independent A {variants(s2)[CENTRAL]:.3f}")

    yes = a.yes
    if a.yes_live:
        yes, at = live_yes()
        print(f"market Yes price {yes:.6f} fetched {at} from {MARKETS_URL}")
    if yes is not None:
        ok, why = decide_no(v, yes, st["lead2"])
        if a.locked != LOCKED:
            ok, why = False, why + "; FAIL: run with --locked No"
        print(why)
        print(verdict_line(ok))
        if ok and results[-1] == "D":
            print("CAUTION: last game was a draw; review 2b scored the level-after-draw state 7.0 (at the bar).")
    if a.history:
        print_record()
    if a.sibling_g8:
        print_sibling_g8(results)
    if a.csv:
        write_csv(a.csv, results, a.fide_line, a.fide_read, a.finished)
        print(f"attachment written: {a.csv}")
    if a.note or a.note_out:
        txt = build_note(results, a.fide_line, a.fide_read, a.finished, a.template)
        left = sorted(set(re.findall(r"<[A-Z_]+>", txt)))
        if a.note_out:
            pathlib.Path(a.note_out).write_text(txt, encoding="utf-8")
            print(f"note written: {a.note_out} ({len(txt)} chars)")
        if a.note:
            print("\n----- note draft -----\n" + txt)
        if left:
            print(f"PLACEHOLDERS LEFT: {', '.join(left)}  (fill before sending)")
        print(f"submit 3 items: note, link {cp.TOUR_PGN}, the --csv file")


if __name__ == "__main__":
    main()
