"""Score-state model for the 2026 World Championship: per-game win/draw/loss of the higher-rated player
depends on the score state before the game (level / higher-rated ahead / lower-rated ahead).

Fitted on the 13 classical title matches 2000-2024 (160 games):
  sources/wch_2000_2012_classical_games.csv                     (this folder, built by build_history_2000_2012.py)
  ../20261202_chess-wch/sources/wch_2013_2024_classical_games.csv (sibling folder, read only)
Review that asked for it: review_preround.md sections 1 and 4 (independent games expect 1.91 level
finishes in these 13 matches, 6 happened; leads were levelled 14 times out of 19).

lead2 = 2 x (higher-rated points - lower-rated points). In 2026 the higher-rated player is Sindarov
(2782 v 2710), so lead2 here equals chess_7p5's lead2 (Sindarov minus Gukesh).
"""
import csv
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
SIBLING = HERE.parent / "20261202_chess-wch"
NEW_CSV = HERE / "sources" / "wch_2000_2012_classical_games.csv"
OLD_CSV = SIBLING / "sources" / "wch_2013_2024_classical_games.csv"
SCHEDULED = {"2000": 16, "2004": 14, "2006": 12, "2008": 12, "2010": 12, "2012": 12,
             "2013": 12, "2014": 12, "2016": 12, "2018": 12, "2021": 14, "2023": 14, "2024": 14}
STATES = ("level", "higher", "lower")
FITS = {"S13": {}, "S8_gap50": {"min_gap": 50}, "S12_drop2000": {"exclude": ("2000",)}}
CENTRE = "S13"
FIT_LABEL = {"S13": "13 matches 2000-2024", "S8_gap50": "8 matches with gap >= 50", "S12_drop2000": "12 matches without 2000"}


# ---------- data ----------
def history(min_gap=None, exclude=()):
    rows = []
    for path in (NEW_CSV, OLD_CSV):
        with path.open(encoding="utf-8") as fh:
            raw = list(csv.DictReader(fh))
        for r in raw:
            r = dict(r)
            r["game"], r["gap"], r["higher_score"] = int(r["game"]), int(r["gap"]), float(r["higher_score"])
            r.setdefault("note", "")
            r["note"] = r["note"] or ""
            rows.append(r)
    rows = [r for r in rows if r["match"] not in exclude and (min_gap is None or r["gap"] >= min_gap)]
    return sorted(rows, key=lambda r: (r["match"], r["game"]))


def by_match(rows=None):
    out = {}
    for r in rows if rows is not None else history():
        out.setdefault(r["match"], []).append(r)
    return {y: sorted(rs, key=lambda r: r["game"]) for y, rs in sorted(out.items())}


def _walk(rs):
    """Yield (row, lead2 before the game, lead2 after the game) through one match."""
    d = 0
    for r in rs:
        step = int(round(2 * (2 * r["higher_score"] - 1)))     # +2 win, 0 draw, -2 loss of the higher-rated player
        yield r, d, d + step
        d += step


def _state(lead2):
    return "level" if lead2 == 0 else ("higher" if lead2 > 0 else "lower")


# ---------- the record ----------
def match_table(rows=None):
    out = []
    for y, rs in by_match(rows).items():
        hi = sum(r["higher_score"] for r in rs)
        lo = len(rs) - hi
        out.append({"match": y, "scheduled": SCHEDULED[y], "played": len(rs), "higher": rs[0]["higher_rated"],
                    "lower": rs[0]["lower_rated"], "higher_elo": int(rs[0]["higher_elo"]), "lower_elo": int(rs[0]["lower_elo"]),
                    "gap": rs[0]["gap"], "higher_pts": hi, "lower_pts": lo,
                    "level": len(rs) == SCHEDULED[y] and hi == lo})
    return out


def catch_ups(rows=None):
    """Leads taken from a level score; levelled = the score was level again later in the classical games.
    Leads taken in the last game a match played (no game left to reply) are listed separately."""
    leads, last = [], []
    for y, rs in by_match(rows).items():
        seq = list(_walk(rs))
        for i, (r, before, after) in enumerate(seq):
            if before == 0 and after != 0:
                back = next((s[0]["game"] for s in seq[i + 1:] if s[2] == 0), None)
                item = {"match": y, "game": r["game"], "leader": r["higher_rated"] if after > 0 else r["lower_rated"],
                        "levelled_in_game": back}
                (last if i == len(seq) - 1 else leads).append(item)
    lv = sum(x["levelled_in_game"] is not None for x in leads)
    return {"leads": len(leads), "levelled": lv, "list": leads,
            "leads_incl_last_game": len(leads) + len(last), "levelled_incl_last_game": lv,
            "last_game_leads": [(x["match"], x["game"]) for x in last]}


def lead_games(rows=None):
    """Games played while one player led: who won them."""
    n = tw = lw = dr = 0
    for rs in by_match(rows).values():
        for r, before, after in _walk(rs):
            if before == 0:
                continue
            n += 1
            if after == before:
                dr += 1
            elif (after - before) * before < 0:
                tw += 1
            else:
                lw += 1
    return {"games": n, "trailer_wins": tw, "leader_wins": lw, "draws": dr}


def state_counts(rows):
    """(win, draw, loss) of the higher-rated player by the state before the game."""
    c = {s: [0, 0, 0] for s in STATES}
    for rs in by_match(rows).values():
        for r, before, _ in _walk(rs):
            c[_state(before)][{1.0: 0, 0.5: 1, 0.0: 2}[r["higher_score"]]] += 1
    return {s: tuple(v) for s, v in c.items()}


def freqs(counts):
    return {s: (w / (w + d + l), l / (w + d + l)) for s, (w, d, l) in counts.items()}


def fit(name):
    return freqs(state_counts(history(**FITS[name])))


# ---------- enumeration ----------
def distribution(lead2, n_games, f):
    dist = {lead2: 1.0}
    for _ in range(n_games):
        new = {}
        for k, p in dist.items():
            pw, pl = f[_state(k)]
            for dk, q in ((2, pw), (0, 1 - pw - pl), (-2, pl)):
                new[k + dk] = new.get(k + dk, 0.0) + p * q
        dist = new
    return dist


def p_ahead_level(lead2, n_games, f):
    """(P higher-rated strictly ahead, P level) after n_games more games."""
    d = distribution(lead2, n_games, f)
    return sum(p for k, p in d.items() if k > 0), d.get(0, 0.0)


def p_yes(lead2, n_games, f):
    """P(not level after the remaining n_games) = P(a player has 7.5 or more after Game 14 / match ends early).
    Games after a player has reached 7.5 cannot bring the score back to 7-7, so enumerating them is harmless."""
    return 1 - p_ahead_level(lead2, n_games, f)[1]


def variants(lead2, n_games):
    return {k: p_yes(lead2, n_games, fit(k)) for k in FITS}


# ---------- back-tests ----------
def p_at_least(ps, k):
    """Poisson-binomial P(at least k successes)."""
    dist = [1.0]
    for p in ps:
        new = [0.0] * (len(dist) + 1)
        for i, q in enumerate(dist):
            new[i] += q * (1 - p)
            new[i + 1] += q * p
        dist = new
    return sum(dist[k:])


def _independent_models():
    sys.path.insert(0, str(HERE))
    import chess_7p5  # noqa: E402  (imported lazily: chess_7p5 imports this module)
    return chess_7p5.variant_models(), chess_7p5.CENTRAL, chess_7p5.REFERENCE, chess_7p5.cp


def backtest_independent():
    """Pre-match P(level after the scheduled games) per match from the independent-game rates
    (gap >= 50: chess_7p5 model A, 2013-2024 gap 55-95 rates; gap < 50: equal-strength reference E)."""
    ms, a, e, cp = _independent_models()
    ps, lines = [], []
    for x in match_table():
        key = a if x["gap"] >= 50 else e
        p = cp.p_yes(0, list(range(1, x["scheduled"] + 1)), ms[key])[1]
        ps.append(p)
        lines.append((x["match"], x["scheduled"], x["gap"], key, p, x["level"]))
    obs = sum(x["level"] for x in match_table())
    return {"expected": sum(ps), "observed": obs, "p_at_least_observed": p_at_least(ps, obs), "lines": lines}


def backtest_state(name=CENTRE):
    f = fit(name)
    ps = [p_ahead_level(0, x["scheduled"], f)[1] for x in match_table()]
    obs = sum(x["level"] for x in match_table())
    return {"expected": sum(ps), "observed": obs, "p_at_least_observed": p_at_least(ps, obs)}
