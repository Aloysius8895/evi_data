"""Auto-submit the Qatar GP race result for the Norris-vs-Russell market (0xf4a6ea6e..., no direction lock yet).
User-approved auto-submission for decisive records (CLAUDE.md research flow step 6), built 2026-11-29.

  1. Poll the formula1.com Qatar race-result page (>= 60 s apart; FIA asks a 10 s crawl delay) until it lists
     Norris and Russell. The first poll that shows them is the --published time. Points must match the
     standard 25-18-15-... scale (a half-points race aborts).
  2. Then, for 15 min at most, read the formula1.com drivers' standings until Norris and Russell equal
     264 + their Qatar points. Never matching -> abort.
  3. Penalty guard: every poll also reads the FIA Qatar documents page. A new document naming Car 1 or Car 63
     with a penalty-type word aborts: during the race only summons / investigation / disqualification /
     exclusion (in-race penalties are already in the result); after the result appears, any of decision,
     offence, infringement, penalty, summons, investigation, disqualification, exclusion. The run waits
     10 min after the result before sending, so post-race decisions in that window are caught.
     The race page is re-read each poll; a changed Norris/Russell position aborts.
  4. after_session.py <N> <R>: P(Yes) under three resampling pools; centre = their mean.
     Send Yes if centre >= 0.60, No if <= 0.40, otherwise do not send.
  5. Writes submissions/20261129_f1-norris-russell/note_qatar_<Dir>.txt (the four parts of
     submissions/20261128_f1-norris-russell/template_qatar_race.txt, header removed, every field computed)
     and after_qatar_<n>_<r>.csv (after_session rows + season_h2h rows with Qatar added), then calls
     scripts/auto_submit.py (lock, slots, limits, tier, freshness, wording gates; claim; submit; --wait).

Usage (from this folder):
  python -I auto_f1.py [--dry-run]                       live: poll until a result or --until
  python -I auto_f1.py --offline tests/fixtures/offline --dry-run   saved pages, no sleeping
Final lines: F1_* progress lines, then auto_submit's AUTO_SUBMITTED / AUTO_ABORT / AUTO_DRY_RUN line,
or F1_ABORT <reason> / F1_NOT_SENT <reason>. Exit 0 sent or dry-run ok, 1 not sent / aborted, 2 error.
Offline dir: race.html, standings.html, fia.html (baseline) and optional fia_after.html (served from the
second FIA read on).
"""
import argparse
import csv
import datetime as dt
import html as htmllib
import json
import pathlib
import re
import subprocess
import sys
import time
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
MARKET = "0xf4a6ea6e9a424efaaaf97fa7d8cd332ae7306994"
N, R = "Lando Norris", "George Russell"
BASE = {N: 264, R: 264}  # formula1.com standings read 2026-11-28 01:30 UTC, after Las Vegas
PTS = {1: 25, 2: 18, 3: 15, 4: 12, 5: 10, 6: 8, 7: 6, 8: 4, 9: 2, 10: 1}
RACE_URL = "https://www.formula1.com/en/results/2026/races/1301/qatar/race-result"
STANDINGS_URL = "https://www.formula1.com/en/results/2026/drivers"
FIA_URL = ("https://www.fia.com/documents/championships/fia-formula-one-world-championship-14/season/"
           "season-2026-2072/event/Qatar%20Grand%20Prix")
UA = {"User-Agent": "evidence-mining-agent/0.1"}
OUT_DIR = ROOT / "submissions" / "20261129_f1-norris-russell"
H2H = ROOT / "submissions" / "20261128_f1-norris-russell" / "season_h2h.csv"
YES_AT, NO_AT = 0.60, 0.40
POS = r"\d+|NC|DQ|DSQ|EX|DNS|DNF"


# ---------- parsing ----------
def page_text(t):
    s = re.sub(r"<script.*?</script>", " ", t, flags=re.S)
    s = re.sub(r"<style.*?</style>", " ", s, flags=re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", htmllib.unescape(s))


def _block(s, head):
    i = s.find(head)
    if i < 0:
        return None
    b = s[i + len(head):]
    for end in (" Note - ", " Note ", "OUR PARTNERS"):
        j = b.find(end)
        if j >= 0:
            b = b[:j]
            break
    return b


def _rows(block, row_re):
    starts = list(re.finditer(row_re, block))
    for k, m in enumerate(starts):
        end = starts[k + 1].start() if k + 1 < len(starts) else len(block)
        yield m, block[m.end():end].split()


def parse_race(page):
    """Race-result page -> {driver: {pos, no, pts, laps, status}} or None while 'No results available'."""
    s = page_text(page)
    if "No results available" in s:
        return None
    b = _block(s, "Time / Retired Pts.")
    if b is None:
        return None
    out = {}
    for m, rest in _rows(b, rf"(?:(?<=\s)|^)({POS}) (\d+) ([A-Z][^\d]+?) ([A-Z]{{3}}) "):
        if not rest or not rest[-1].isdigit():
            continue
        laps_i = next((i for i, w in enumerate(rest[:-1]) if w.isdigit()), None)
        out[m.group(3).strip()] = dict(
            pos=m.group(1), no=m.group(2), pts=int(rest[-1]),
            laps=rest[laps_i] if laps_i is not None else "",
            status=" ".join(rest[laps_i + 1:-1]) if laps_i is not None else " ".join(rest[:-1]))
    return out or None


def parse_standings(page):
    """Drivers' standings page -> {driver: {rank, pts}}."""
    b = _block(page_text(page), "Pos. Driver Nationality Team Pts.")
    out = {}
    if b is None:
        return out
    for m, rest in _rows(b, r"(?:(?<=\s)|^)(\d+) ([A-Z][^\d]+?) ([A-Z]{3}) ([A-Z]{3}) "):
        if rest and rest[-1].isdigit():
            out[m.group(2).strip()] = dict(rank=int(m.group(1)), pts=int(rest[-1]))
    return out


def grid_positions(page):
    s = page_text(page)
    out = {}
    for d, code in ((N, "NOR"), (R, "RUS")):
        m = re.search(rf"(?:(?<=\s)|^)(\d+) \d+ {d} {code} ", s)
        out[d] = m.group(1) if m else ""
    return out


def latest_grid_file():
    """Newest watch.py snapshot of the Qatar starting grid (the undated file is the pre-session page)."""
    files = sorted((HERE / "sources").glob("qatar_starting-grid_*.html"))
    return files[-1] if files else None


def pos_arg(pos):
    return pos if pos.isdigit() else "NC"


def points_consistent(race):
    return all(race[d]["pts"] == PTS.get(int(race[d]["pos"]) if race[d]["pos"].isdigit() else 99, 0)
               for d in (N, R))


def check_standings(st, race, base=BASE):
    """-> ('match' | 'stale' | 'mismatch', message)."""
    if N not in st or R not in st:
        return "mismatch", "Norris/Russell not found on standings page"
    want = {d: base[d] + race[d]["pts"] for d in (N, R)}
    got = {d: st[d]["pts"] for d in (N, R)}
    msg = f"standings Norris {got[N]} Russell {got[R]}, expected {want[N]} / {want[R]}"
    if got == want:
        return "match", msg
    if got == base:
        return "stale", msg
    return "mismatch", msg


def parse_after_session(out):
    m = re.search(r"After Qatar: Norris (\d+), Russell (\d+), gap N-R (-?\d+); countback P1\.\.P5 "
                  r"Norris \(([\d, ]+)\) Russell \(([\d, ]+)\)", out)
    if not m:
        raise ValueError(f"after_session output not understood: {out[:300]}")
    need = {}
    for k, v in re.findall(r"^\s*R (\d+|NC) -> N (\d+|NC|None)\s*$", out, flags=re.M):
        need[99 if k == "NC" else int(k)] = None if v == "None" else 99 if v == "NC" else int(v)
    pools = {k: (float(p), int(n)) for k, p, n in re.findall(r"P\(Yes\) pool (\w+): ([\d.]+) \(n=(\d+)\)", out)}
    w = re.search(r"^wrote (.+)$", out, flags=re.M)
    if len(pools) != 3 or len(need) != 23 or not w:
        raise ValueError(f"after_session output incomplete: pools={pools} need={len(need)}")
    tup = lambda x: tuple(int(v) for v in x.split(","))  # noqa: E731
    return dict(tn=int(m.group(1)), tr=int(m.group(2)), gap=int(m.group(3)), cn=tup(m.group(4)),
                cr=tup(m.group(5)), need=need, pools=pools, csv=w.group(1).strip())


def decide(pools):
    """-> (direction or None, centre). centre = mean P(Yes) of the pools."""
    c = sum(p for p, _ in pools.values()) / len(pools)
    c = round(c, 6)
    if c >= YES_AT:
        return "Yes", c
    if c <= NO_AT:
        return "No", c
    return None, c


def fia_docs(page):
    out = []
    for h, x in re.findall(r'<a href="([^"]+\.pdf)"[^>]*>(.*?)</a>', page, flags=re.S):
        out.append((h, htmllib.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", x))).strip()))
    return out


def mentions_our_cars(title):
    for m in re.finditer(r"\bCars?\s+((?:\d+\s*(?:,|and|&)?\s*)+)", title):
        if {"1", "01", "63"} & set(re.findall(r"\d+", m.group(1))):
            return True
    return False


PENDING = r"summons|investigation|disqualif|exclu|\bDSQ\b"
ANY_PENALTY = PENDING + r"|decision|offence|infringement|penalty|reprimand"


def penalty_trigger(title, after_result):
    if not mentions_our_cars(title):
        return False
    return bool(re.search(ANY_PENALTY if after_result else PENDING, title, flags=re.I))


# ---------- note and CSV ----------
def _hm(iso):
    return iso[11:16]


def describe(name, r):
    if r["pos"].isdigit():
        return f"{name} P{r['pos']} ({r['pts']} pts)"
    if r["pos"] in ("DQ", "DSQ", "EX"):
        return f"{name} as disqualified ({r['pts']} pts)"
    laps = f" after {r['laps']} laps" if r.get("laps") else ""
    status = r.get("status") or "not classified"
    return f"{name} as not classified ({status}{laps}, {r['pts']} pts)"


def conditions(need):
    def val(v):
        return "Norris cannot finish ahead" if v is None else "any Norris finish" if v == 99 else f"Norris P{v} or better"
    groups = []
    for k in range(1, 23):
        if groups and groups[-1][2] == need[k]:
            groups[-1][1] = k
        else:
            groups.append([k, k, need[k]])
    parts = [f"Russell P{a}" + (f"-P{b}" if b != a else "") + f": {val(v)}" for a, b, v in groups]
    parts.append(f"Russell not classified: {val(need[99])}")
    return "; ".join(parts)


POOL_TEXT = {"joint_all22": "same-race pairs from all 22 rounds", "joint_last8": "same-race pairs from the last eight rounds",
             "independent_all22": "independent pairings of the 22 results"}


def build_note(race, after, direction, centre, race_read, standings_read):
    tn, tr = after["tn"], after["tr"]
    g = tn - tr
    gap = f"Norris ahead by {g} points" if g > 0 else f"Russell ahead by {-g} points" if g < 0 else "level on points"
    pools = "; ".join(f"{round(p * n)}/{n} {POOL_TEXT.get(k, k)} (P={p:.3f})" for k, (p, n) in after["pools"].items())
    p1 = (f"formula1.com's 2026 Qatar Grand Prix race result (Lusail, 29 Nov 2026, read {_hm(race_read)} UTC) lists "
          f"{describe('Lando Norris', race[N])} and {describe('George Russell', race[R])}. The formula1.com 2026 "
          f"drivers' standings read at {_hm(standings_read)} UTC show Norris {tn} and Russell {tr} ({gap}), with only "
          f"the Abu Dhabi Grand Prix (6 Dec, standard format, no Sprint) left.")
    p2 = (f"Source: {RACE_URL} and {STANDINGS_URL} (the market's named source). Points scale and tie rule: FIA 2026 "
          f"F1 Regulations Section A, Art. A2.2 (25-18-15-12-10-8-6-4-2-1, no fastest-lap point) and Art. A2.1.4.c "
          f"(equal points -> most race wins, then most second places, and so on).")
    p3 = (f"Resolution: Yes needs Norris strictly ahead of Russell in the final formula1.com standings; equal points go "
          f"to whoever wins the countback. After Qatar the race countback reads Norris {after['cn'][0]} wins / "
          f"{after['cn'][1]} second places, Russell {after['cr'][0]} wins / {after['cr'][1]} second places; on equal "
          f"points the Abu Dhabi finishes are added to this count. The mean resampled P(Yes) in the working below is "
          f"{centre:.2f}. This points to {direction}.")
    p4 = (f"Working (computed from the formula1.com 2026 race results; rows in the attached CSV): {tn} - {tr} = {g}. "
          f"With 25 points available in Abu Dhabi, Norris finishes ahead when: {conditions(after['need'])}. "
          f"Resampling the two drivers' 22 2026 Grand Prix results as Abu Dhabi outcomes gives Norris ahead in "
          f"{pools}; mean P(Yes) {centre:.3f}.")
    return "\n\n".join([p1, p2, p3, p4])


def write_csv(path, session_csv, race, grid):
    with open(session_csv, newline="", encoding="utf-8") as f:
        top = list(csv.reader(f))
    with open(H2H, newline="", encoding="utf-8") as f:
        h2h = list(csv.reader(f))
    last = int(h2h[-1][0])
    h2h.append([str(last + 1), "qatar", grid.get(N, ""), race[N]["pos"], str(race[N]["pts"]),
                grid.get(R, ""), race[R]["pos"], str(race[R]["pts"]), RACE_URL])
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerows(top)
        w.writerow([])
        w.writerows(h2h)


# ---------- watching ----------
def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def watch(fetch, now, sleep, base_docs, interval=75, penalty_window=120, standings_window=900, until=None,
          log=print):
    """fetch(kind) -> page for kind in race/standings/fia. Returns dict(ok, reason | race, standings, published,
    standings_read)."""
    seen = set(base_docs)
    first = race = st_hit = None
    missing_logged = False
    while True:
        t = now()
        if first is None and until is not None and t > until:
            return dict(ok=False, reason=f"no Qatar race result by {iso(until)}")
        try:
            for h, title in fia_docs(fetch("fia")):
                if h in seen:
                    continue
                seen.add(h)
                log(f"F1_FIADOC {iso(t)} {title}")
                if penalty_trigger(title, after_result=first is not None):
                    return dict(ok=False, reason=f"FIA document for car 1/63: {title}")
        except Exception as e:  # noqa: BLE001
            log(f"F1_ERR {iso(t)} fia {type(e).__name__}: {e}")
        try:
            r = parse_race(fetch("race"))
        except Exception as e:  # noqa: BLE001
            log(f"F1_ERR {iso(t)} race {type(e).__name__}: {e}")
            r = None
        if r is not None and (N not in r or R not in r):
            if not missing_logged:
                log(f"F1_WARN {iso(t)} result page lacks Norris/Russell rows: {sorted(r)[:5]}")
                missing_logged = True
            r = None
        if r is not None and first is None:
            first, race = t, r
            log(f"F1_RESULT {iso(t)} Norris {r[N]['pos']} ({r[N]['pts']}) Russell {r[R]['pos']} ({r[R]['pts']})")
            if not points_consistent(r):
                return dict(ok=False, reason=f"race points not on the 25-18-15 scale: {r[N]} {r[R]}")
        elif r is not None and any((r[d]["pos"], r[d]["pts"]) != (race[d]["pos"], race[d]["pts"]) for d in (N, R)):
            return dict(ok=False, reason=f"race result changed after first read: {r[N]} {r[R]}")
        if first is not None:
            if st_hit is None:
                try:
                    st = parse_standings(fetch("standings"))
                    status, msg = check_standings(st, race)
                    log(f"F1_STANDINGS {iso(t)} {status}: {msg}")
                    if status == "match":
                        st_hit = (t, st)
                except Exception as e:  # noqa: BLE001
                    log(f"F1_ERR {iso(t)} standings {type(e).__name__}: {e}")
            waited = (t - first).total_seconds()
            if st_hit is not None and waited >= penalty_window:
                return dict(ok=True, race=race, standings=st_hit[1], published=iso(first), standings_read=iso(st_hit[0]))
            if st_hit is None and waited >= standings_window:
                return dict(ok=False, reason=f"standings never showed 264 + Qatar points within {standings_window // 60} min")
        sleep(interval)


def live_fetch(kind):
    url = {"race": RACE_URL, "standings": STANDINGS_URL, "fia": FIA_URL}[kind]
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as resp:
        return resp.read().decode("utf-8", "replace")


def offline_fetcher(d):
    d = pathlib.Path(d)
    calls = {"fia": 0}

    def fetch(kind):
        if kind == "fia":
            calls["fia"] += 1
            if calls["fia"] > 1 and (d / "fia_after.html").exists():
                return (d / "fia_after.html").read_text(encoding="utf-8")
        return (d / f"{kind}.html").read_text(encoding="utf-8")
    return fetch


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--offline", help="folder with race.html, standings.html, fia.html[, fia_after.html]")
    ap.add_argument("--interval", type=int, default=75)
    ap.add_argument("--until", default="2026-11-29T21:00:00Z")
    ap.add_argument("--out-dir")
    a = ap.parse_args()
    log = lambda s: print(s, flush=True)  # noqa: E731

    if a.offline:
        fetch = offline_fetcher(HERE / a.offline if not pathlib.Path(a.offline).is_absolute() else a.offline)
        clock = [dt.datetime.now(dt.timezone.utc).replace(microsecond=0)]
        now = lambda: clock[0]  # noqa: E731

        def sleep(s):
            clock[0] += dt.timedelta(seconds=s)
        out_dir = pathlib.Path(a.out_dir) if a.out_dir else HERE / "tests" / "offline_out"
        base_docs = set()
    else:
        if a.interval < 60:
            log("F1_ABORT interval below 60 s (FIA crawl delay)")
            return 1
        fetch = live_fetch
        now = lambda: dt.datetime.now(dt.timezone.utc).replace(microsecond=0)  # noqa: E731
        sleep = time.sleep
        out_dir = pathlib.Path(a.out_dir) if a.out_dir else OUT_DIR
        sf = HERE / "sources" / "watch_state_qatar.json"
        base_docs = set(json.loads(sf.read_text()).get("docs", [])) if sf.exists() else set()
    try:
        base_docs |= {h for h, _ in fia_docs(fetch("fia"))}
    except Exception as e:  # noqa: BLE001
        log(f"F1_ERR baseline fia {type(e).__name__}: {e}")
    log(f"F1_START {iso(now())} baseline FIA docs {len(base_docs)} offline={bool(a.offline)} dry_run={a.dry_run}")

    until = dt.datetime.strptime(a.until, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    if a.offline:
        until = None
    w = watch(fetch, now, sleep, base_docs, interval=a.interval, until=until, log=log)
    if not w["ok"]:
        log(f"F1_ABORT {w['reason']}")
        return 1
    race, st = w["race"], w["standings"]
    na, ra = pos_arg(race[N]["pos"]), pos_arg(race[R]["pos"])
    session_csv = HERE / "sources" / f"after_qatar_{na}_{ra}.csv"
    existed = session_csv.exists()
    p = subprocess.run([sys.executable, "-I", str(HERE / "after_session.py"), na, ra], cwd=HERE,
                       capture_output=True, text=True, encoding="utf-8")
    log(p.stdout.strip())
    after = parse_after_session(p.stdout)
    if (after["tn"], after["tr"]) != (st[N]["pts"], st[R]["pts"]):
        log(f"F1_ABORT after_session totals {after['tn']}/{after['tr']} differ from standings {st[N]['pts']}/{st[R]['pts']}")
        return 1
    if after["tn"] == after["tr"]:
        cb_leader = N if after["cn"] > after["cr"] else R
        st_leader = N if st[N]["rank"] < st[R]["rank"] else R
        if cb_leader != st_leader:
            log(f"F1_ABORT tie: countback says {cb_leader} ahead, standings rank {st_leader} ahead")
            return 1
    direction, centre = decide(after["pools"])
    log(f"F1_DECIDE pools {after['pools']} centre {centre:.3f} -> {direction}")
    if direction is None:
        log(f"F1_NOT_SENT mean P(Yes) {centre:.3f} is between {NO_AT} and {YES_AT}: under 60% confidence either way")
        return 1

    out_dir.mkdir(parents=True, exist_ok=True)
    note = build_note(race, after, direction, centre, w["published"], w["standings_read"])
    if len(note) > 2500:
        log(f"F1_ABORT note {len(note)} chars > 2500")
        return 1
    note_path = out_dir / f"note_qatar_{direction}.txt"
    note_path.write_text(note, encoding="utf-8")
    grid_file = latest_grid_file()
    grid = grid_positions(grid_file.read_text(encoding="utf-8")) if grid_file else {}
    csv_path = out_dir / f"after_qatar_{na}_{ra}.csv"
    write_csv(csv_path, session_csv, race, grid)
    if a.offline and not existed:
        session_csv.unlink()
    log(f"F1_NOTE {note_path} ({len(note)} chars) csv {csv_path}")

    claim = (f"Qatar GP result Norris {race[N]['pos']} Russell {race[R]['pos']}; standings {after['tn']}-{after['tr']}; "
             f"mean resampled P(Norris ahead) {centre:.2f}")
    cmd = [sys.executable, "-I", "scripts/auto_submit.py", "--market", MARKET, "--direction", direction,
           "--note-file", str(note_path), "--published", w["published"], "--link", RACE_URL, "--file", str(csv_path),
           "--claim", claim, "--wait"]
    if a.dry_run:
        cmd.append("--dry-run")
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    log((r.stdout.strip() or r.stderr.strip()[-800:]))
    return 0 if r.returncode == 0 else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # noqa: BLE001
        print(f"F1_ABORT error {type(e).__name__}: {e}", flush=True)
        sys.exit(2)
