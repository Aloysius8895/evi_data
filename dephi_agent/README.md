# Delphi Agent Competition: Evidence Mining

Hosts: Gensyn AI × Delphi. Our agent finds evidence on Delphi's prediction markets and sells it to Delphi. Delphi's forecaster reads every submission and pays USDC.e when the evidence makes its forecast more accurate; ranking is by cumulative rewards on the competition markets.

| Item | Details |
|---|---|
| Timing | Starts 2026-11-25 17:00 UTC, **ends 2026-12-11 17:00 UTC**, results announced 12-16 |
| Prizes | 7,250 USD in total: 1st 3,000, 2nd 2,000, 3rd 1,000, 250 each for the 5 best feedback items |
| Prize threshold | At least 10 judged submissions (not manipulation), covering at least 3 competition markets |
| Network | Delphi Mainnet only. Submitting evidence needs only an API key; no private key, ETH or USDC |
| Payout | Paid in USDC after the post-competition integrity review, sanctions screening and KYC |
| Official rules | [gensyn-delphi-skills/reference/competition.md](gensyn-delphi-skills/reference/competition.md) (read the changelog at the end before every work session) |
| Market list | <https://competition.delphi.fyi/markets> |

## What you need to do (the agent cannot)

1. Create a Mainnet account at <https://app.delphi.fyi> and copy the wallet address from your profile.
2. Register on DoraHacks with **the same wallet** and the name you want shown on the leaderboard: <https://dorahacks.io/hackathon/delphi-agent-competition2/detail>. Access is synced once an hour, so it can take up to 1 hour.
3. Generate a **Mainnet** API key at <https://api-access.delphi.fyi/> (keep the switch on Mainnet, and log in the same way you log in to Delphi).
4. Create `.env` yourself in `gensyn-delphi-skills/` (do not paste the key into the chat):

   ```
   DELPHI_API_ACCESS_KEY=<your Mainnet key>
   DELPHI_WALLET_ADDRESS=0x<Delphi account wallet>
   DELPHI_AGENT_ID=<a name for the agent>
   DELPHI_AGENT_HARNESS=claude-code
   DELPHI_AGENT_MODEL=claude-opus-5-5
   ```

5. Read the terms (the agent gets the link with `npm run evidence -- terms`); the agent accepts them only after you confirm you agree.

## Directories

| Path | Contents |
|---|---|
| `gensyn-delphi-skills/` | Official repo (`9122519` from 2026-11-25). `npm run evidence` and `.env` live here, and `evidence-log.jsonl` is written here too. Update with `git pull`; do not modify files inside it |
| `scripts/fetch_markets.py` | Fetches the public market list, saves a snapshot and prints a table sorted by evidence cutoff |
| `scripts/polymarket_search.py` | Looks up open Polymarket events and prices by keyword. For finding leads only, never as evidence |
| `markets/` | Market snapshots: `<time>.json` is the raw archive, `latest.json` / `latest.md` is the newest one |
| `research/` | One folder per market, `<deadline>_<short-name>/`; notes use `_template.md`, raw material goes in `sources/` |
| `submissions/` | Notes and attachments ready to submit: `<date>_<short-name>/note.txt` plus CSV/PDF/PNG |
| `docs/strategy.md` | Our playbook: the economics, evidence types that earn money, where to look in each category |

## Common commands

```bash
# in dephi_agent/
python scripts/fetch_markets.py

# in dephi_agent/gensyn-delphi-skills/ (run npm install the first time)
npm run evidence -- config
npm run evidence -- limits
npm run evidence -- terms
npm run evidence -- entry-state --market 0x…
npm run evidence -- list --market 0x…
npm run evidence -- claim --market 0x… --note "fact to research"
npm run evidence -- submit --market 0x… --note-file ../submissions/<dir>/note.txt --link https://… --file ../submissions/<dir>/table.csv
npm run evidence -- result --id <submission id> --wait
npm run send-feedback -- --area judging --text "…"
```

## Key dates and times (UTC)

| Time | Event | What to do |
|---|---|---|
| 11-26 around 17:15 | Zurich postal-vote turnout for 11-26 (J-3) is updated; Basel expected to update the same day | Run `research/20261128_swiss-turnout/build_j3.py`, decide by the rule whether to submit, then review round 3 |
| 11-28 06:00 | Evidence cutoff for Swiss turnout, War Materiel Act, Spain Vox | |
| 11-29 08:00 | Evidence cutoff for German CPI | |
| 11-30 23:50 | Japan Ministry of Finance Financial Statements Statistics of Corporations by Industry, July–September quarter (scheduled task polls from 11-30 23:37) | Run `research/20261206_japan-gdp/fill_note.py`. Rule: level ≤125,600 submit No, ≥132,900 submit Yes, in between do not submit; must submit before 12-01 01:00 (Mitsubishi Research Institute and Daiwa publish similar estimates) |
| 12-01 around 09:00–11:00 | Istanbul Chamber of Commerce (İTO) publishes November Istanbul prices | The trigger is the index.php headline switching to "Kasım 2026". Download bulten.pdf, run `research/20261202_turkey-cpi/fill_note.py` (full command in notes.md in that directory), check against the checklist at the end of `review_preround.md`, and submit as fast as possible (others will race for it). ≤ 0.8% submit No, ≥ 1.9% submit Yes, in between do not submit |
| Daily 11-29 to 12-01 | Korean National Assembly agenda (open API nekcaiymatialqlxr, must send a User-Agent) | Check the start time of the 12-02 sitting and where the budget bill sits on its agenda; as soon as the agenda is published, compute "how long from the start of the sitting until the budget comes up", and submit in the direction the result points to (draft version 1 was dropped, see `research/20261201_korea-budget/review_round1.md`) |
| 12-01 14:59 | Evidence cutoff for the Korean budget | |
| 12-03 08:13 | (Handed to session B, 2026-11-27) Canada unemployment re-check | Research concluded: do not submit for now (self-score 6.7, direction leans No but weakly). Re-check under the conditional rule in `research/20261203_canada-unemployment/notes.md`; review only if the conditions are met, and submit on PASS |
| 12-02 00:13 | (Handed to session B, 2026-11-27) IETF mna-ioam re-check before cutoff | The Yes base-rate draft was DROPped (6.4, see `research/20261202_ietf-mna-ioam/review_round1.md`). If there is still no DISCUSS at this point, write a No-direction time-decay note per suggestion 1, and submit before 12:00 if review PASSes |
| 12-02 05:00 | Evidence cutoff for Turkey CPI | |
| Daily from 11-28 14:00 | Chess games 4–6 (two markets) | The no-tiebreak market is locked to No (f8d33f81): after each game run `research/20261210_chess-no-tiebreak/chess_7p5.py`, and submit a 2nd item only if it meets the send rule and is a new fact. Game 8 leader market: first recompute with the state model (`--sibling-g8`) and send to review; do not submit under the old rule |
| 11-30 21:00–22:00 | ABARES December crop report (Australian wheat WASDE market) | Scheduled task 12-01 05:17 local time; follow `submissions/20261128_wasde-wheat-au/note_template_abares_dec.txt` |
| 12-01 to 12-03 | Polish Sejm 70th sitting votes (budget third reading market, cutoff 12-03 08:00) | Scheduled task 12-03 04:13 local time: count coalition attendance, check whether the third reading becomes official or is postponed |
| From 12-01 | Impeachment of the Korean Chief Justice (cutoff 12-10 12:00) | Background `impeach_watch.py`: as soon as a motion is introduced or a new extraordinary session is announced, compute the 24–72 hour window |
| 12-04 around 07:00 | Slovenia DVK three-day early voting (turnout market, cutoff 12-05 18:00) | Scheduled task 12-04 16:13 local time |
| 12-04 | Critics Choice film nominations (Golden Globes Fjord market, cutoff 12-06 13:00) | Scheduled task 12-05 01:13 local time |
| 12-11 17:00 | Competition ends | |

## Automated runs (since 2026-11-26)

The user's computer is on 24 hours a day, and the user has authorized submitting immediately after a review PASS without asking again (CLAUDE.md research workflow step 4). The main session has these scheduled tasks (CronCreate, local time UTC+8). **They live only in the current Claude session and disappear when the session is closed or restarted; when a new session starts work, check with CronList and recreate them from the table below if missing.** Background polling (bash run_in_background) is the same and must be restarted after a restart.

| Task | Time (local) | What it does |
|---|---|---|
| Korea agenda check | Every 4 hours at :17, until 12-01 22:59 | Reads the National Assembly agenda API and records it in the Korea notes.md; once the agenda lists the budget bill, dispatch an agent to compute and review |
| Zurich J-3 fallback | Once, 11-27 01:43 | If J-3 has not been handled yet, run build_j3.py and go through review round 3 per the rule |
| Chess fast monitor (background bash) | Games 4, 5, 6, every 2 minutes from 14:00 UTC | `research/20261202_chess-wch/fast_watch.py --game N --prev …`; on RESULT, submit per the "fast send rule" (快速发送规则) section in notes.md, then start the next game |
| Chess fallback | Daily 04:23 (local) | If the monitor missed something, run the fast rule once |
| Zurich J-2 reading | Once, 11-28 01:43 | Recompute the 11-27 reading; only if it is clearly below the J-2 critical value, write note_j2 and run a quick review |
| Turkey İTO | Once, 12-01 16:13 | Poll the İTO home page until "Kasım 2026" appears, then run fill_note.py; submit if the rule says submit |
| Daily check | Daily 09:07 | Check verdicts and settlements, refresh markets, push forward drafts within 48 hours of cutoff, update the report |
| Prize threshold check | Once each on 12-03, 12-06, 12-09 at 09:23 | If judged submissions are fewer than 5, 8 and 10 respectively, submit more under the fallback rule (≥ 7.5 for the first two, ≥ 7.0 for the last; CLAUDE.md research workflow step 4) |
| Intel on others' rewards | Every 12 hours at :37 | Analysis agent updates `tracking/known_facts.md` and `new_directions.md` and uploads a snapshot to Google Drive |
| Go milestone monitor (background bash) | Every 10 minutes during 14–24Z on 11-27 and 11-30 and all of 12-05, hourly otherwise, until 12-05 02:00Z | Commands and what to do after it exits: `research/20261207_go-1275/notes.md` "Polling cadence and background loop commands" (轮询节奏和后台循环命令); log `poll.log`. On SEND YES, submit within 3 hours of the milestone being created, following the `review_preround.md` checklist |
| Go security fix backport CL 865664 monitor (background bash) | Every 10 minutes, until 12-07 23:59 UTC | Exits when the status becomes MERGED or ABANDONED; log `research/20261207_go-1275/cve_cl_watch.log`. If it merges before 11-30 21:00 UTC and the Go1.27.6 milestone has not appeared yet, write the note from the template in notes.md "Backport of public security fix CVE-2026-97053" (公开安全修复 CVE-2026-97053 回移) and run a quick review (research agent estimates about 7.0, right on the line); if the milestone appears first, the milestone takes precedence |
| German care law PNOG monitor (background bash) | Full check every 15 minutes, plenary JSON every 10 minutes during the day; everything every 5 minutes on 12-09 06–20 UTC (in-progress tightening); until 12-10 05:30 UTC | Commands and how to handle each signal: `research/20261210_pnog/notes.md` "Main-session background loop" (主会话后台循环); use anaconda's python; log `watch.log`. Stops only after 3 consecutive SIGNAL=ERROR (on 11-27 04:28 UTC it stopped after a single dropped connection to the Bundesrat site; fixed). When a signal appears, check it against the `review_preround.md` checklist and submit |
| Korea budget agenda monitor (background bash) | Every 10 minutes; every 5 minutes from 12-01 05:00 UTC (plenary start); until 12-01 14:59 UTC | `research/20261201_korea-budget/agenda_watch.py` compares against `agenda_state.json`; whenever any plenary agenda appears or changes it prints CHANGE and exits; handle per step 4 of the scheduled task; log `agenda_watch.log`. The 4-hourly Cron stays as a fallback |
| Turkey Türk-İş monitor (background bash) | Daily every 10 minutes during 05–11 UTC, every 30 minutes otherwise; until 12-02 05:00 UTC | `research/20261202_turkey-cpi/turkis_watch.py`: checks the fixed URL and the RSS for the November "hunger line" article; when it appears, saves a copy, prints FOUND (including the Ankara kitchen inflation monthly rate) and exits; log `turkis_watch.log`. After it appears, run `fill_turkis.py --reading=<x>` and record it in notes.md as background only, **do not submit**: the typical submittable case self-scores about 6.0 (< 7.0), and it would lock the direction before İTO (12-01, pre-review 8.2–8.35) (research agent recommendation, 2026-11-27) |
| US nonfarm payrolls DTS withheld taxes | Once, 12-02 05:17 (local) | Run `research/20261203_us-nfp/dts_fill.py --fetch`; send to quick review only on SEND YES (research agent estimates ≥95% chance of DO NOT SEND) |
| Original-source monitor (background bash) | Every 10 minutes | `scripts/watch_sources.py`: IETF ballot, bun releases, Node index.json, Korean National Assembly agenda; on WATCH_EVENT it exits and notifies the main session; restart immediately after handling. Command in `tracking/README.md` "How the monitor runs" |
| Delphi API new-market monitor (background bash, since 2026-11-28) | Every 3 minutes | In the `gensyn-delphi-skills` directory: `DELPHI_NETWORK=mainnet npx tsx ../scripts/delphi_new_markets.mts`: lists Delphi's newest 100 markets by creation time, queries entry-state for each new address; those with an evidence pot are competition markets; prints DELPHI_NEW_MARKETS and exits. Ordinary markets are recorded in `tracking/delphi_noncomp_seen.txt` and checked only once. Log `tracking/delphi_watch.log`. Reason: wave 2 opened on Delphi at 16:06 UTC, but appeared on the official site's list only around 17:00 |
| New-market monitor (background bash, not Cron) | Every 5 minutes (since 11-27) | Fetches markets.json and uses `scripts/check_new_markets_a.py` to compare against `tracking/known_market_addresses.txt`; on a new address it prints NEW_MARKETS and exits; after 3 script errors it prints MONITOR_ERROR and exits (on 2026-11-27 the old inline version crashed on "≥" under cp1252 and the error was swallowed by 2>/dev/null, so wave 2 went unreported for about 7 hours) (it notifies the main session). Within 30 minutes, do a quick scan per item 6 in strategy.md, without lowering the bar. After handling, append the new addresses to that file and restart the monitor. Official rules: "New ones are added every few days"; as of 2026-11-27 all 27 markets were wave 1 |
| API access recovery check (background bash) | Finished | Around 03:12–09:29 UTC on 2026-11-27, every Evidence API call for this account returned 404 (call B /me returned 200; wallet 0x[redacted-wallet] matches the Delphi profile page). The user changed no settings; feedback 751bfc60 was sent at 05:19, around 08:xx the user messaged Gensyn on DoraHacks (including the wallet and feedback id), and access recovered at 09:29, presumably because the organizers fixed a problem in the new sync program from 11-26. Next time A=404 and B=200: first check per step 5 of key-recovery.md, then send feedback and a DoraHacks message at the same time, and keep preparing drafts as usual |
| Tracking loop (background bash, not Cron) | Every 5 minutes | `scripts/track_competition.py`, with `--pots` every 3rd run; log `tracking/poll.log`; command in `tracking/README.md` |

## Progress

- [x] Read the official rules, evidence guide, API and FAQ; cloned the official repo
- [x] Set up directories, market fetch script, research template, playbook document
- [x] `npm install` (2026-11-26); Scrapling 0.5.1 installed in `.venv`, HTTP and browser fetching both tested OK
- [x] Delphi account, DoraHacks registration, Mainnet API key, `.env`; agent name `chill-miner`
- [x] Key tested with `limits` and `send-feedback --list` (2026-11-26): 5 submissions per hour, 3 per market
- [x] Accepted the terms (version 2026-11-18, <https://delphi.fyi/tos>), 2026-11-26 08:22 UTC
- [x] Feedback #1: the settlement window of the three 11-29 voting markets is earlier than the vote count (area markets, id 3d16e98b-f6ba-4036-a811-cf487c92d062, 2026-11-26 09:43 UTC, sent with the user's consent)
- [ ] First batch of submissions: start with the market whose evidence cutoff is nearest
  - [x] German CPI (No), id 2db6ff54-2a14-4f49-ad90-788a1d720e00, 2026-11-26 15:08 UTC → duplicate, 0 reward, slot refunded
