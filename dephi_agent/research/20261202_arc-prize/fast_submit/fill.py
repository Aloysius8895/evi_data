"""Fast-submit check for 0xa96dc716066329d666f3c50e6d8f71c701347296 (ARC-AGI-3 Kaggle final private leaderboard).

Kaggle's Terms of Service (kaggle.com/terms, section 4, item 3) forbid anything that "crawls, scrapes or spiders
any page ... through use of manual or automated means", and the leaderboard is a JavaScript page (curl gets a
5.6 KB shell; the API answers 401 without login). So this script never fetches kaggle.com. It works in 3 modes:

  python -I fill.py                     live poll of arcprize.org only (robots.txt "Allow: /"): prints NO SIGNAL,
                                        or CHECK KAGGLE NOW when arcprize.org shows 2026 results
  python -I fill.py --page FILE         FILE = the leaderboard text a person copied from a normal browser view of
                                        the Private tab (Ctrl+A, Ctrl+C, paste into a .txt). Decides and fills.
  python -I fill.py --rank1 "TEAM" --score1 X --rank2 "TEAM" --score2 Y
                                        same, with the two rows typed in by hand from the browser
  python -I fill.py --test [--target NAME]
                                        past example: the saved 2025 final private board (ARC Prize 2025);
                                        writes fast_submit/test_note_final*.txt, not submissions/
Optional: --seen 2026-12-02T09:15Z (when the person first saw the private standings; default: now).

Decisive condition: the final private leaderboard (not the public one) shows "Yi-Chia Chen @ Fields Model"
ranked 1st -> SEND YES; any other team ranked 1st -> SEND NO. The page counts as final only if it shows the
private-board line and "This leaderboard reflects the final standings", and no longer shows the banner
"The private leaderboard will become available after the results are verified".
Never submits. Prints the commands for the main session.
"""
import datetime as dt
import pathlib
import re
import sys
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
Z = dt.timezone.utc
MARKET = "0xa96dc716066329d666f3c50e6d8f71c701347296"
SHORT = "arc-prize"
TARGET = "Yi-Chia Chen @ Fields Model"
LB_URL = "https://www.kaggle.com/competitions/arc-prize-2026-arc-agi-3/leaderboard"
WIN_START, WIN_END = "2026-11-24T09:09:23.537Z", "2026-12-04T23:00:00.000Z"
CUTOFF = dt.datetime(2026, 12, 2, 18, 0, tzinfo=Z)
# Last read of the 2026 board with the banner still on it (saved copy in ../sources/).
BANNER_SEEN = ("2026-11-26 17:16", HERE.parent / "sources" / "kaggle_public_lb_20261126.md")
TEST_FILE = HERE.parent / "sources" / "kaggle_lb_2025_private_20261126.md"
TEST_URL = "https://www.kaggle.com/competitions/arc-prize-2025/leaderboard"
BANNER = "The private leaderboard will become available after the results are verified"
FINAL = "This leaderboard reflects the final standings"
PRIVATE = re.compile(r"The private leaderboard is calculated[^.\n]*\.")
CHANGE = re.compile(r"^(—|-|[▲▼△▽↑↓]\s*\d*|arrow\\?_drop\\?_(up|down)\d*|[+-]?\d+)$")
SCORE = re.compile(r"(-?\d+\.\d+)\s*$")
BANNED = re.compile(r"\b(judge|reviewer|forecaster|clearly|obviously|definitely|certainly|strongly|must|should|"
                    r"confirms?|proves?|guarantee\w*)\b", re.I)
UA = {"User-Agent": "evidence-mining-agent/0.1"}


def parse_board(text):
    """Return dict(final, banner, private_line, board_label, rows=[(rank, team, score)]) from copied page text."""
    lines = [l.strip() for l in text.splitlines()]
    lines = [l for l in lines if l]
    out = {"banner": BANNER in text, "final": FINAL in text, "rows": [],
           "private_line": (PRIVATE.search(text).group(0) if PRIVATE.search(text) else None),
           "board_label": next((l for l in lines if l in ("Prize Winners", "Prize Contenders", "Private Leaderboard")), "")}
    start = next((k for k, l in enumerate(lines) if "Team" in l and ("Score" in l or "Members" in l)), 0)
    i, want = start, 1
    while i < len(lines) and want <= 3:
        if "	" in lines[i]:                      # browser copy of a table row: "1<TAB>—<TAB>NVARC<TAB>24.03..."
            cells = [c.strip() for c in lines[i].split("	") if c.strip()]
            if cells and cells[0] == str(want):
                team = next((c for c in cells[1:] if not CHANGE.match(c) and not SCORE.fullmatch(c)), None)
                sc = next((c for c in cells[1:] if re.fullmatch(r"-?\d+\.\d+", c)), None)
                if team and sc:
                    out["rows"].append((want, " ".join(team.split()), sc))
                    want += 1
            i += 1
            continue
        item = lines[i][1:].strip() if lines[i].startswith("*") else (lines[i] if lines[i] == str(want) else None)
        rest = None
        if item == str(want):
            rest = ""
        elif item and item.startswith(str(want)) and not item[len(str(want))].isdigit():
            rest = item[len(str(want)):].strip()   # "* 1Yi-Chia Chen @ Fields Model" (team glued to rank)
        if rest is not None:
            j = i + 1
            if not rest:                           # "* 1" / change marker / team on the next lines
                while j < len(lines) and CHANGE.match(lines[j].replace("\\", "")):
                    j += 1
                rest, j = (lines[j], j + 1) if j < len(lines) else ("", j)
            score = None
            for k in range(j, min(j + 4, len(lines))):
                sc = SCORE.search(lines[k])
                if sc:
                    score = sc.group(1)
                    break
            if rest and score:
                out["rows"].append((want, " ".join(rest.split()), score))
                want += 1
        i += 1
    return out


def check_note(text, template):
    problems = []
    if len(text) > 2000:
        problems.append(f"{len(text)} chars > 2000")
    if re.search(r"\{[a-z_0-9]+\}", text):
        problems.append("unfilled placeholder")
    bad = sorted(set(m.group(0).lower() for m in BANNED.finditer(template)))
    if bad:
        problems.append("words to remove: " + ", ".join(bad))
    return problems


def commands(note_path, link, published, direction):
    sk = ROOT / "gensyn-delphi-skills"
    p = "DELPHI_AGENT_ID=chill-miner-2"
    return "\n".join([
        f'cd "{sk}"',
        f"{p} npm run evidence -- entry-state --market {MARKET}",
        f"{p} python -I ../scripts/freshness_check.py --market {MARKET} --published {published} --live-pot <judgementPotRemainingBaseUnits/1e6 from entry-state>",
        f"{p} npm run evidence -- list --market {MARKET}",
        f"{p} npm run evidence -- limits",
        f'{p} npm run evidence -- claim --market {MARKET} --note "Kaggle ARC-AGI-3 final private board rank 1 ({direction})"',
        f'{p} npm run evidence -- submit --market {MARKET} --note-file "{note_path}" --link "{link}"',
        f"{p} npm run evidence -- result --id <id from submit> --wait",
    ])


def arcprize_state():
    """One read each of 3 arcprize.org pages. Returns (signals, summary)."""
    sig, summ = [], []
    get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read().decode("utf-8", "replace")
    lb = get("https://arcprize.org/leaderboard")
    keys = re.findall(r'data-model-key="\[&quot;(ARC Prize \d{4})&quot;,&quot;([^&]*)&quot;', lb)
    y26 = [t for (y, t) in keys if y == "ARC Prize 2026"]
    summ.append(f"arcprize.org/leaderboard Kaggle entries {sorted(set(keys))}")
    if y26:
        sig.append(f"arcprize.org/leaderboard lists ARC Prize 2026 entries {y26}")
    comp = get("https://arcprize.org/competitions/2026")
    if "Results will be announced December 4, 2026" not in comp:
        sig.append("arcprize.org/competitions/2026 no longer says 'Results will be announced December 4, 2026'")
    summ.append("competitions/2026 still says results Dec 4" if not sig or "announced" not in sig[-1] else "")
    sm = get("https://arcprize.org/sitemap.xml")
    locs = re.findall(r"<loc>([^<]+)</loc>", sm)
    base_f = HERE / "arcprize_sitemap_baseline.txt"
    if not base_f.exists():
        base_f.write_text("\n".join(sorted(locs)) + "\n", encoding="utf-8")
    base = set(base_f.read_text(encoding="utf-8").split())
    new = [u for u in locs if u not in base]
    if new:
        sig.append(f"arcprize.org sitemap has new URLs {new[:5]}")
    summ.append(f"sitemap {len(locs)} URLs")
    return sig, "; ".join(s for s in summ if s)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    opt = lambda k: a[a.index(k) + 1] if k in a else None
    now = dt.datetime.now(Z).replace(microsecond=0)
    test = "--test" in a
    target = opt("--target") or TARGET
    if not test and now >= CUTOFF:
        print(f"NO SIGNAL evidence cutoff {CUTOFF:%Y-%m-%d %H:%M} UTC has passed")
        return 1

    if test:
        board, lb_url, comp_title = parse_board(TEST_FILE.read_text(encoding="utf-8")), TEST_URL, "ARC Prize 2025"
    elif opt("--page"):
        board, lb_url, comp_title = parse_board(pathlib.Path(opt("--page")).read_text(encoding="utf-8")), LB_URL, \
            "ARC Prize 2026 - ARC-AGI-3"
    elif opt("--rank1"):
        board = {"banner": False, "final": True, "private_line": "(typed by hand from the Private tab)",
                 "board_label": "(typed by hand)", "rows": [(1, opt("--rank1"), opt("--score1")),
                                                            (2, opt("--rank2"), opt("--score2"))]}
        lb_url, comp_title = LB_URL, "ARC Prize 2026 - ARC-AGI-3"
    else:
        try:
            sig, summ = arcprize_state()
        except Exception as e:  # noqa: BLE001
            print(f"NO SIGNAL arcprize.org read failed ({e}); open {LB_URL} (Private tab) in a browser by hand")
            return 2
        if sig:
            print(f"CHECK KAGGLE NOW: {' | '.join(sig)}. Open {LB_URL} Private tab in a browser, copy the page "
                  f"text to a .txt, then run: python -I fill.py --page <file>")
            return 3
        print(f"NO SIGNAL arcprize.org shows no 2026 result ({summ}); read {now:%Y-%m-%d %H:%M} UTC. "
              f"Kaggle board is checked by hand only (Kaggle terms).")
        return 1

    if board["banner"] or not board["final"] or not board["private_line"] or len(board["rows"]) < 2:
        print(f"NO SIGNAL board is not the final private board (banner={board['banner']}, final={board['final']}, "
              f"private_line={bool(board['private_line'])}, rows={board['rows'][:2]})")
        return 1
    (_, t1, s1), (_, t2, s2) = board["rows"][:2]
    yes = t1 == target
    direction = "Yes" if yes else "No"
    seen = opt("--seen")
    seen_dt = dt.datetime.fromisoformat(seen.replace("Z", "+00:00")) if seen else now
    if test:
        banner_sentence = "(test: no earlier banner reading for this board.)"
        timing = "(test: 2025 board; timing check not applicable.)"
    else:
        banner_sentence = (f"At {BANNER_SEEN[0]} UTC the same page showed the banner \"{BANNER}.\"")
        timing = (f"The page was read with these private standings at {seen_dt:%Y-%m-%dT%H:%M}Z, later than "
                  f"{BANNER_SEEN[0].replace(' ', 'T')}Z (banner still shown), {WIN_START} and earlier than {WIN_END}.")
    fill = dict(comp_title=comp_title, read_time=f"{seen_dt:%Y-%m-%d %H:%M}", team1=t1, score1=s1, team2=t2,
                score2=s2, banner_sentence=banner_sentence, lb_url=lb_url, private_line=board["private_line"].rstrip("."),
                final_line=FINAL, board_label=board["board_label"], target=target,
                match_phrase="is the named entry" if yes else "is not the named entry", direction=direction,
                gap=f"{float(s1) - float(s2):.2f}", timing_line=timing)
    template = (HERE / "note_template.txt").read_text(encoding="utf-8")
    note = template.format(**fill)
    problems = check_note(note, template)
    out = (HERE / ("test_note_final.txt" if target == TARGET else "test_note_final_yespath.txt")) if test else \
        (pathlib.Path(opt("--out")) if opt("--out") else ROOT / "submissions" / f"{now:%Y%m%d}_{SHORT}" / "note_final.txt")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(note, encoding="utf-8")
    if problems:
        print(f"NO SIGNAL note failed checks ({'; '.join(problems)}); draft at {out}")
        return 1
    print(f"SEND {direction.upper()}" + ("  [TEST MODE: past example, do not submit]" if test else ""))
    print(f"record time (UTC): first seen {seen_dt:%Y-%m-%dT%H:%M:%SZ} (Kaggle shows no publication time); read from "
          f"{lb_url} Private tab ({'saved 2025 copy ' + TEST_FILE.name if test else 'browser copy by hand'})")
    print(f"link: {lb_url}")
    print(f"note: {out} ({len(note)} chars)")
    print("direction lock: run `list --market` first; if this account already sent the other direction, do not send.")
    print(commands(out, lb_url, f"{seen_dt:%Y-%m-%dT%H:%M:%SZ}", direction))
    return 0


if __name__ == "__main__":
    sys.exit(main())
