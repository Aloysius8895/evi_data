"""UCL 2026/27 league phase: Monte Carlo of the remaining matchdays up to MD6.

Re-run after any new information (Elo update, a match result):
    python -I ucl_md6_sim.py --fetch            # fetch UEFA API + ClubElo now, save under sources/
    python -I ucl_md6_sim.py                    # use the newest saved files in sources/
    python -I ucl_md6_sim.py --hfa 40 --n 200000
Options --elo-adj "RB Leipzig=-25,Porto=-15" shift ratings (e.g. for injuries).
--history runs the empirical check on 2024/25 and 2025/26 (needs scratch files m2025.json, m2026.json
or --fetch-history).

Ranking rule for the table after MD6 (UEFA.com explainer 2026-11-25, matchdays 1-7):
points, goal difference, goals scored, away goals scored, wins, away wins; teams still level share
the rank (rank = 1 + number of teams strictly ahead).
"""
import argparse, csv, glob, json, math, os, random, re, sys, urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "sources")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
SEASON = "2027"
TARGETS = ["Leipzig", "Porto"]
CUT = 24
UPTO_MD = 6

# UEFA internationalName -> ClubElo name
ELO_NAME = {
    "Real Madrid": "Real Madrid", "Paris": "Paris SG", "Como": "Como", "Barcelona": "Barcelona",
    "Liverpool": "Liverpool", "Real Betis": "Betis", "Arsenal": "Arsenal", "Man City": "Man City",
    "Sporting CP": "Sporting", "B. Dortmund": "Dortmund", "Aston Villa": "Aston Villa",
    "Inter": "Internazionale", "Club Brugge": "Brugge", "Galatasaray": "Galatasaray",
    "Bayern München": "Bayern München", "Fenerbahçe": "Fenerbahçe", "Stuttgart": "Stuttgart",
    "Atleti": "Atlético", "Man Utd": "Man United", "Bodø/Glimt": "Bodø/Glimt", "LASK": "LASK",
    "Porto": "Porto", "Leipzig": "RB Leipzig", "Villarreal": "Villarreal", "Roma": "Roma",
    "Shakhtar": "Shakhtar", "Viking": "Viking", "Napoli": "Napoli", "Lille": "Lille", "PSV": "PSV",
    "AEK Athens": "AEK", "Feyenoord": "Feyenoord", "Sabah": "Sabah FK", "Lens": "Lens",
    "Slavia Praha": "Slavia Praha", "S. Bratislava": "Slovan",
}


def stamp():
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%MZ")


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.read()


def fetch_all():
    os.makedirs(SRC, exist_ok=True)
    t = stamp()
    out = {}
    for key, url, ext in [
        ("standings", f"https://standings.uefa.com/v1/standings?competitionId=1&seasonYear={SEASON}", "json"),
        ("matches", f"https://match.uefa.com/v5/matches?competitionId=1&seasonYear={SEASON}&phase=TOURNAMENT&order=ASC&offset=0&limit=200", "json"),
        ("clubelo", "https://clubelo.com/", "html"),
    ]:
        data = get(url)
        name = {"standings": "uefa_standings_api", "matches": "uefa_matches_api", "clubelo": "clubelo_home"}[key]
        p = os.path.join(SRC, f"{name}_{t}.{ext}")
        open(p, "wb").write(data)
        out[key] = p
        print("saved", p, len(data))
    return out


def newest(prefix):
    fs = sorted(glob.glob(os.path.join(SRC, prefix + "_*")))
    if not fs:
        sys.exit(f"ERROR no file {prefix}_* in {SRC}; run with --fetch")
    return fs[-1]


def parse_clubelo(path):
    h = open(path, encoding="utf-8").read()
    created = re.search(r"Page created on ([0-9\- :]+)", h)
    t = re.sub(r"<script.*?</script>", "", h, flags=re.S)
    t = re.sub(r"<[^>]+>", "|", t)
    t = re.sub(r"\|+\s*", "|", t)
    body = t[t.find("Page created on"):]
    d = {}
    for m in re.finditer(r"\|([^|]{2,4})\|([^|]+)\|(\d{3,4})(p?)\|", body):
        d.setdefault(m.group(2), int(m.group(3)))
    return d, (created.group(1) if created else "?")


def load_matches(path):
    ms = json.load(open(path, encoding="utf-8"))
    out = []
    for y in ms:
        sc = (y.get("score") or {}).get("regular")
        out.append({
            "md": int(y["matchday"]["name"].replace("MD", "")),
            "kick": y["kickOffTime"]["dateTime"],
            "home": y["homeTeam"]["internationalName"],
            "away": y["awayTeam"]["internationalName"],
            "status": y["status"],
            "hg": sc["home"] if (sc and y["status"] == "FINISHED") else None,
            "ag": sc["away"] if (sc and y["status"] == "FINISHED") else None,
            "full_time_at": y.get("fullTimeAt"),
        })
    return out


def blank():
    return {"pts": 0, "gf": 0, "ga": 0, "agf": 0, "w": 0, "aw": 0, "p": 0}


def add(tab, h, a, hg, ag):
    H, A = tab[h], tab[a]
    H["gf"] += hg; H["ga"] += ag; A["gf"] += ag; A["ga"] += hg; A["agf"] += ag
    H["p"] += 1; A["p"] += 1
    if hg > ag:
        H["pts"] += 3; H["w"] += 1
    elif hg < ag:
        A["pts"] += 3; A["w"] += 1; A["aw"] += 1
    else:
        H["pts"] += 1; A["pts"] += 1


def key(s):
    return (s["pts"], s["gf"] - s["ga"], s["gf"], s["agf"], s["w"], s["aw"])


def ranks(tab):
    keys = {t: key(s) for t, s in tab.items()}
    srt = sorted(keys.values(), reverse=True)
    # rank = 1 + number strictly ahead (shared rank on full tie)
    first = {}
    for i, k in enumerate(srt):
        first.setdefault(k, i + 1)
    return {t: first[k] for t, k in keys.items()}


def poisson_pmf(lam, kmax=10):
    p = [math.exp(-lam)]
    for k in range(1, kmax + 1):
        p.append(p[-1] * lam / k)
    s = sum(p)
    return [x / s for x in p]


def score_dist(we, total):
    """Find home/away Poisson means with lh+la=total whose expected score share P(H)+P(D)/2 = we."""
    lo, hi = -total + 0.02, total - 0.02
    for _ in range(60):
        s = (lo + hi) / 2
        lh, la = (total + s) / 2, (total - s) / 2
        ph, pa = poisson_pmf(lh), poisson_pmf(la)
        pw = sum(ph[i] * pa[j] for i in range(11) for j in range(11) if i > j)
        pd = sum(ph[i] * pa[i] for i in range(11))
        if pw + pd / 2 < we:
            lo = s
        else:
            hi = s
    return lh, la


def win_exp(eh, ea, hfa):
    return 1 / (1 + 10 ** (-(eh - ea + hfa) / 400))


def simulate(matches, elo, hfa, total, n, seed, upto=UPTO_MD, fixed=None):
    rng = random.Random(seed)
    base = defaultdict(blank)
    todo = []
    for m in matches:
        if m["md"] > upto:
            continue
        if m["hg"] is not None:
            add(base, m["home"], m["away"], m["hg"], m["ag"])
        else:
            we = win_exp(elo[m["home"]], elo[m["away"]], hfa)
            lh, la = score_dist(we, total)
            todo.append((m, lh, la))
    teams = sorted(base)
    res = {t: Counter() for t in teams}
    cond = {t: defaultdict(Counter) for t in TARGETS}
    p24 = Counter()
    mprob = []
    for m, lh, la in todo:
        ph, pa = poisson_pmf(lh), poisson_pmf(la)
        pw = sum(ph[i] * pa[j] for i in range(11) for j in range(11) if i > j)
        pd = sum(ph[i] * pa[i] for i in range(11))
        mprob.append((m, lh, la, pw, pd, 1 - pw - pd))

    def pois(lam):
        L, k, p = math.exp(-lam), 0, 1.0
        while True:
            p *= rng.random()
            if p <= L:
                return k
            k += 1

    for _ in range(n):
        tab = {t: dict(base[t]) for t in teams}
        own = {}
        for m, lh, la in todo:
            if fixed and (m["home"], m["away"]) in fixed:
                hg, ag = fixed[(m["home"], m["away"])]
            else:
                hg, ag = pois(lh), pois(la)
            add(tab, m["home"], m["away"], hg, ag)
            for t in TARGETS:
                if t in (m["home"], m["away"]):
                    mine, theirs = (hg, ag) if t == m["home"] else (ag, hg)
                    own[t] = "W" if mine > theirs else ("D" if mine == theirs else "L")
        r = ranks(tab)
        for t in teams:
            res[t][r[t]] += 1
        for t in TARGETS:
            cond[t][own.get(t, "-")][r[t] <= CUT] += 1
        k24 = sorted(tab.values(), key=key, reverse=True)[CUT - 1]["pts"]
        p24[k24] += 1
    return base, res, cond, p24, mprob


def history(paths):
    """Empirical check on finished seasons: 24th-place points after MD6 and fate of teams on 6 pts after MD5."""
    rows = []
    for season, path in paths:
        ms = load_matches(path)
        for upto in (5, 6):
            tab = defaultdict(blank)
            for m in ms:
                if m["md"] <= upto and m["hg"] is not None:
                    add(tab, m["home"], m["away"], m["hg"], m["ag"])
            if upto == 5:
                t5 = {t: dict(s) for t, s in tab.items()}
                r5 = ranks(tab)
            else:
                t6 = tab
                r6 = ranks(tab)
        srt = sorted(t6.values(), key=key, reverse=True)
        print(f"{season}: after MD6 24th place = {srt[23]['pts']} pts, 25th = {srt[24]['pts']} pts; "
              f"after MD5 24th = {sorted(t5.values(), key=key, reverse=True)[23]['pts']} pts")
        for t in sorted(t5, key=lambda x: r5[x]):
            if t5[t]["pts"] in (5, 6, 7):
                d = t6[t]["pts"] - t5[t]["pts"]
                res = {3: "W", 1: "D", 0: "L"}[d]
                rows.append((season, t, t5[t]["pts"], r5[t], res, t6[t]["pts"], r6[t]))
                print(f"   {t:18s} MD5 {t5[t]['pts']}pts rank {r5[t]:2d} -> MD6 {res} {t6[t]['pts']}pts rank {r6[t]:2d}")
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--hfa", type=float, default=65.0)
    ap.add_argument("--total", type=float, default=None, help="mean goals per match; default = league-phase average so far")
    ap.add_argument("--n", type=int, default=100000)
    ap.add_argument("--seed", type=int, default=20261128)
    ap.add_argument("--elo-adj", default="")
    ap.add_argument("--history", action="store_true")
    ap.add_argument("--hist-files", default="")
    ap.add_argument("--csv", default=os.path.join(HERE, "sim_md6_output.csv"))
    a = ap.parse_args()

    if a.fetch:
        p = fetch_all()
        mp, ep, sp = p["matches"], p["clubelo"], p["standings"]
    else:
        mp, ep, sp = newest("uefa_matches_api"), newest("clubelo_home"), newest("uefa_standings_api")
    print("matches:", os.path.basename(mp), "| elo:", os.path.basename(ep), "| standings:", os.path.basename(sp))
    matches = load_matches(mp)
    ce, created = parse_clubelo(ep)
    print("ClubElo page created", created)
    elo = {}
    for u, c in ELO_NAME.items():
        if c not in ce:
            sys.exit(f"ERROR ClubElo name missing: {c}")
        elo[u] = ce[c]
    for part in filter(None, a.elo_adj.split(",")):
        k, v = part.split("=")
        k = {v2: u for u, v2 in ELO_NAME.items()}.get(k.strip(), k.strip())
        elo[k] += float(v)
        print("elo adj", k, v, "->", elo[k])

    # check computed table against UEFA standings API
    st = json.load(open(sp, encoding="utf-8"))[0]["items"]
    base = defaultdict(blank)
    fin = [m for m in matches if m["hg"] is not None]
    for m in fin:
        add(base, m["home"], m["away"], m["hg"], m["ag"])
    bad = 0
    for it in st:
        n = it["team"]["internationalName"]
        s = base[n]
        if (s["pts"], s["gf"], s["ga"], s["agf"], s["w"]) != (it["points"], it["goalsFor"], it["goalsAgainst"], it["goalsForAway"], it["won"]):
            bad += 1
            print("MISMATCH", n, s, it["points"], it["goalsFor"], it["goalsAgainst"])
    r = ranks(base)
    for it in st:
        if r[it["team"]["internationalName"]] != it["rank"]:
            print("RANK DIFF", it["team"]["internationalName"], r[it["team"]["internationalName"]], it["rank"])
    print(f"finished matches {len(fin)}; table check mismatches: {bad}")
    total = a.total or sum(m["hg"] + m["ag"] for m in fin) / len(fin)
    print(f"goals per match used: {total:.3f}; HFA {a.hfa}; n {a.n}")

    base, res, cond, p24, mprob = simulate(matches, elo, a.hfa, total, a.n, a.seed)
    print("\nRemaining matches to MD6 (model probabilities):")
    for m, lh, la, pw, pd, pl in mprob:
        print(f"  MD{m['md']} {m['kick']} {m['home']} ({elo[m['home']]}) v {m['away']} ({elo[m['away']]}): "
              f"H {pw:.3f} D {pd:.3f} A {pl:.3f}  xG {lh:.2f}-{la:.2f}")
    print("\nP(rank <= 24 after MD6):")
    rows = []
    for t in sorted(res, key=lambda x: -sum(v for k, v in res[x].items() if k <= CUT)):
        p = sum(v for k, v in res[t].items() if k <= CUT) / a.n
        b = base[t]
        rows.append({"team": t, "elo": elo[t], "pts_after_md5": b["pts"], "gd": b["gf"] - b["ga"], "gf": b["gf"],
                     "p_top24_after_md6": round(p, 4), "p_top8_after_md6": round(sum(v for k, v in res[t].items() if k <= 8) / a.n, 4)})
        mark = " <==" if t in TARGETS else ""
        print(f"  {t:18s} elo {elo[t]} pts {b['pts']:2d} GD {b['gf']-b['ga']:+3d}  P(top24) {p:.3f}{mark}")
    for t in TARGETS:
        print(f"\n{t}: P(top24 | own MD6 result)")
        for k in "WDL":
            c = cond[t][k]
            tot = sum(c.values())
            if tot:
                print(f"   {k}: share of sims {tot/a.n:.3f}, P(top24) {c[True]/tot:.3f}")
    print("\nPoints of the 24th-placed team after MD6:", {k: round(v / a.n, 3) for k, v in sorted(p24.items())})
    with open(a.csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    print("wrote", a.csv)

    if a.history:
        hf = a.hist_files.split(",") if a.hist_files else []
        history([(os.path.basename(p), p) for p in hf])


if __name__ == "__main__":
    main()
