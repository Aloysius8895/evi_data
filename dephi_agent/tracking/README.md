# Records of others' rewards (tracking/)

User request 2026-11-26: keep watch on what others submitted successfully, record it, and avoid it; then build on it to find directions others will not think of.

The organizers never publish submission contents. All we can get is: who, when, whether it was accepted, how much it earned, and how much of each market's judgment pot is left. So what is recorded here is "who earned how much in which market and when"; the content has to be inferred.

## Files

| File | Written by | Contents |
|---|---|---|
| `summary.md` | Script, overwritten on every run | How much of each market's pot has been claimed, top 20 of the leaderboard |
| `pots.csv` | Script, appended every 15 minutes | Judgment pot balance of each open market |
| `pot_drops.csv` | Script | Markets whose pot dropped between two queries, the amount, and entrants rewarded the same amount (candidates) |
| `rewards.csv` | Script | Entrants whose cumulative rewards rose between two fetches, and by how much |
| `series_rewards.csv` | Script, overwritten each run | Exact time and amount of each reward for the top entrants, from the curves on the official site |
| `feed_events.jsonl` | Script | The official site's latest verdict feed (each entry: who, when, label, reward) |
| `known_facts.md` | Analysis agent | **Inferred facts that others have already submitted and been rewarded for.** Read before research and review, and avoid them |
| `new_directions.md` | Analysis agent | Directions others probably have not thought of, building on the facts they were rewarded for |
| `github_intel.md` | GitHub intel agent | Actual submissions (notes, verdicts, rewards) other entrants left in public repos, organized by market. Writing style summarized in `docs/note-style.md` |
| `state.json`, `poll.log` | Script | State from the previous run, run log |
| `watch_state.json` | Monitor `scripts/watch_sources.py`, overwritten each run | For each of the 4 original sources: the previous snapshot (`snapshot`), last check time `checked_at`, last change time `changed_at`. A source whose fetch failed keeps its old snapshot |
| `watch_events.jsonl` | Monitor, appended | One change per entry: `at` (UTC), `source`, `desc` (human-readable description of the change) |
| `watch.log` | Background loop, appended | Full output of every monitor run, including `WATCH_ERROR` |

Script: `scripts/track_competition.py` (tests in `scripts/tests/`, run with `.venv/Scripts/python.exe -I -m unittest discover -s scripts/tests`). The main session runs it in a background loop every 5 minutes, with `--pots` every 3rd run. After a session restart this loop must be restarted (Bash `run_in_background`, in dephi_agent/):

```bash
i=0; while [ "$(date -u +%Y%m%d%H)" \< "2026121117" ]; do if [ $((i % 3)) -eq 0 ]; then .venv/Scripts/python.exe -I scripts/track_competition.py --pots >> tracking/poll.log 2>&1 || echo "$(date -u +%H:%M) ERROR pots" >> tracking/poll.log; else .venv/Scripts/python.exe -I scripts/track_competition.py >> tracking/poll.log 2>&1 || echo "$(date -u +%H:%M) ERROR site" >> tracking/poll.log; fi; i=$((i+1)); sleep 300; done; echo TRACKER_STOPPED
```

## How the monitor runs

Purpose: wake the main session as soon as an original record changes, so evidence can be submitted within minutes (strategy.md "Playbook learned from the leaders", item 1). Each run of `scripts/watch_sources.py` fetches each of the 4 sources once and compares with the previous snapshot in `watch_state.json`:

| Source | What it fetches | What the market depends on |
|---|---|---|
| `ietf_ballot` | Ballot positions for draft-ietf-mpls-mna-ioam on Datatracker | Whether any AD has entered a DISCUSS (`discuss` in the snapshot lists who currently holds a DISCUSS) |
| `bun_release` | Tags and publication times of the latest 5 GitHub releases of oven-sh/bun | Whether bun-v1.4.6 or newer is released between 2026-11-28 and 12-11 |
| `node_index` | The first 5 versions in nodejs.org/dist/index.json, the latest 26.x, `has_v26_14_plus`; state, merged and title of release proposal PR #67664 | v26.14.0 or newer with a release date before 12-11 |
| `korea_agenda` | Dates, start times and the first 500 characters of the agenda of the last 5 plenary sittings from the National Assembly open API | Whether the 2027 budget bill passes a plenary vote before 12-02 23:59 KST; check the start time of the 12-02 sitting and where the budget bill sits on its agenda (evidence cutoff 12-01 14:59 UTC, see `research/20261201_korea-budget/`) |

Output (one item per line): `WATCH_EVENT <source> <description>` is a change; `WATCH_ERROR <source> <reason>` is a fetch or parse failure (other sources are unaffected and the old snapshot is kept); `WATCH_BASELINE <source>` is the first baseline (not a change). The last line is a summary. Each run uses 2 GitHub requests; unauthenticated, the limit is 60 per hour, shared with other unauthenticated curl calls on the same machine.

The main session starts this background loop (Bash `run_in_background`, in dephi_agent/). It runs every 10 minutes and logs all output to `watch.log`; on a `WATCH_EVENT` it prints those lines and ends, which notifies the main session; it stops by itself at 2026-12-11 17:00 UTC and prints `WATCH_STOPPED`:

```bash
found=0; while [ $found -eq 0 ] && [ "$(date -u +%Y%m%d%H%M)" \< "202612111700" ]; do out=$(.venv/Scripts/python.exe -I scripts/watch_sources.py 2>&1); echo "$out" >> tracking/watch.log; if echo "$out" | grep -q "^WATCH_EVENT"; then echo "$out" | grep "^WATCH_EVENT"; found=1; else sleep 600; fi; done; [ $found -eq 1 ] || echo WATCH_STOPPED
```

After a notification: first look at the latest lines of `watch_events.jsonl`, check them against the pre-review checklist in that market's research notes, then decide whether to submit; after handling, **restart the loop immediately** (the state has been updated, so the same change will not be reported again). Also restart it after a session restart. `WATCH_ERROR` does not wake the main session, so look at `watch.log` from time to time. For a single manual check: `.venv/Scripts/python.exe -I scripts/watch_sources.py`. Tests in `scripts/tests/test_watch_sources.py`.

## News radar

Purpose: know as soon as a market we watch appears in the news, so we can judge whether a fact is already common knowledge (the main reason for duplicate verdicts), and spot new developments along the way. `scripts/news_radar.py` reads `radar_keywords.json` (each entry has `market`, `label`, `query`; to add a market, add a line), queries GDELT for news from the last 20 minutes for each entry, skips URLs already seen in `.radar_seen.json` (kept for 14 days), and prints one line per new article: `RADAR <market address> <label> <seendate> <domain> <title> <url>`; a failed query prints `RADAR_ERROR` without affecting the other entries; the last line of each round is `RADAR_DONE`.

GDELT allows 1 request every 5 seconds and returns 429 beyond that. All GDELT calls (the radar, `novelty_check.py`, `scripts/gdelt.py`) share the `.gdelt_last_request` timestamp, which guarantees ≥ 20 seconds between requests across processes (changed 2026-11-29: 6 seconds still got 429, and repeated retries extend the block); on a 429 it waits 60 seconds and retries once, and if that fails it reports an error and the radar stops for that round. One round of 13 keywords takes about 4–5 minutes; the radar runs one round per hour.

Run one round by hand: `.venv/Scripts/python.exe -I scripts/news_radar.py --once`. The main session starts a background loop (Bash `run_in_background`, in dephi_agent/), one round every 15 minutes, output logged to `radar.log`; when there are `RADAR ` lines it prints them and ends, waking the main session; it stops by itself at 12-11 17:00 UTC:

```bash
found=0; while [ $found -eq 0 ] && [ "$(date -u +%Y%m%d%H%M)" \< "202612111700" ]; do out=$(.venv/Scripts/python.exe -I scripts/news_radar.py --once 2>&1); echo "$out" >> tracking/radar.log; if echo "$out" | grep -q "^RADAR "; then echo "$out" | grep "^RADAR "; found=1; else sleep 900; fi; done; [ $found -eq 1 ] || echo RADAR_STOPPED
```

After a notification: open the article and see whether it reports the fact we are preparing to submit; if so, the forecaster probably already has that fact, so move on to the next one. Restart the loop immediately after handling. To check a single item: `.venv/Scripts/python.exe -I scripts/gdelt.py first-seen "<keywords>" --since 2026-11-20T00:00:00Z`. Tests in `scripts/tests/test_gdelt.py`, `test_novelty_check.py`, `test_news_radar.py`.

Google Drive (the user authorized writing directly, no need to ask): the folder the user gave, https://drive.google.com/drive/folders/[redacted-drive-folder] , could not be opened by the account connected on 2026-11-26 (different account or not shared). Until it is available, upload to "Delphi 比赛追踪" ("Delphi competition tracking"; id `[redacted-drive-folder]`), newly created in the connected account. The Drive tool can only create files, not change their content, so each sync uploads a timestamped snapshot: summaries with `contentMimeType: text/markdown` (converted to a Google Doc), CSV with `text/csv` (converted to a spreadsheet).
