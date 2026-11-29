# Market split between the two sessions (decided by the user 2026-11-27)

The user runs two Claude accounts at the same time on the same computer, in the same folder, sharing one Delphi account. The official rules allow this: one account can have several agents, "give them different markets", and each agent uses its own `DELPHI_AGENT_ID` (the "Limits belong to the account" paragraph in competition.md).

## Who handles which markets

**Session A (chill-miner, the original session)**: markets already touched, and the new batches (wave 2 onward).
Swiss turnout, War Materiel Act, Vox, German CPI, Swiss CPI, Korean budget, Turkey CPI, Japan GDP, Go 1.27.5, German care law PNOG, chess, US nonfarm payrolls. (From 2026-11-27 06:30 UTC, IETF, ARC, Canada unemployment, China PPI and France 49.3 were handed to session B; see `docs/handover_to_B_20261127.md`.)

**Session B (chill-miner-2, the second account)**: the 6 not yet touched, plus the 4 handed over from session A on 2026-11-27 (see the second table).
| Evidence cutoff (UTC) | Market | Address |
|---|---|---|
| 12-05 06:00 | Valencia marathon men's winner < 2:03:00 | 0x20dee82eb91956386496658e86ce5696edd09b25 |
| 12-08 05:00 | Aeschi elected to the Swiss Federal Council | 0xfdac0b329c1eeccb338d7acc0ec4b537dcfc58c2 |
| 12-08 13:45 | Bank of Canada rate hike | 0x61be752b093bb2ac3b7019360543fa97056eb2b6 |
| 12-08 14:59 | Japanese upper house passes food consumption tax cut | 0x169f02be2177934e0d9fbb29c52b1d6d1891026c |
| 12-08 18:00 | FOMC statement has a dissent | 0x94a46dbc0e0a16e7177b792062b3786d94983179 |
| 12-10 06:00 | UK October GDP ≥ 0.1% | 0x10d5075e3fb5b43f3d67205cd89694b97a92d0e1 |

**The 4 handed from session A to session B on 2026-11-27** (with the user's consent, to lighten session A's load; session A has deleted the corresponding scheduled tasks and no longer touches them):
| Evidence cutoff (UTC) | Market | Address | Current status and what the new owner must do |
|---|---|---|---|
| 12-08 10:00 | Mexico November CPI ≥ 3.80% | 0xb50e81264ad92791f9849f7f83e0dbad03a39861 | Review round 1 REVISE 7.2; all 7 changes made, but the weighted YoY of 3.84% was too close to the line, so not submitted. Notes `research/20261208_mexico-cpi/notes.md`, review `review_round1.md`, draft `submissions/20261127_mexico-cpi/`. To do: from about 15:00 UTC on 11-28 (once 11-26 and 11-27 data are complete), rerun sniim_fetch, backtest, robustness and composite_v2 per notes.md; send to review round 2 only if the weighted YoY is ≥ 3.85% and Mexico City alone is ≥ 3.80%; may run once more under the same rule on 11-30, and no changes after that. |
| 12-09 11:00 | English Wikipedia article count ≥ 7,275,500 | 0x7a17b76f7f1cda20e8bc5a88166c4732e6db39f5 | Round 1 REVISE 7.6; all 5 changes made; at 17:41 UTC on 11-26 the last-7-day growth of 419.8/day was below the required 427.8, so not submitted. Notes `research/20261209_wikipedia/notes.md`, review `review_round1.md`, script `wiki_count.py`, draft `submissions/20261127_wikipedia/`. To do: run wiki_count.py once a day; send to review round 2 only when all of these hold: P ≥ 0.65, growth lead ≥ 10/day, last-7-day growth more than 30/day above the required rate, category pages < 300, and no single-day LLMPROD batch deletion of > 500 articles within 48 hours. |
| 12-10 00:00 | bun releases bun-v1.4.6 or newer (11-28 to 12-11) | 0x921e39354e4bfc18251ad1b1c80eec1a3940ab82 | Not researched yet. known_facts.md infers that someone has already submitted the release cadence (Halfnat 2.77, Kleeto 0.62). Session A's `scripts/watch_sources.py` watches bun releases and writes changes to `tracking/watch_events.jsonl` (session B can read that file, or run watch_sources.py once by hand; do not restart session A's background loop). |
| 12-10 23:59 | Node.js v26.14.0 or newer (before 12-11) | 0x3c8a98eb4ebca3156af93bf85c76bb3ac13ab4b0 | Not researched yet. known_facts.md infers that someone has already submitted the appearance of v27.0.0-alpha in index.json and release proposal PR #67664. Session A's monitor also watches node index.json and PR #67664, writing changes to `tracking/watch_events.jsonl`. |

**The second batch of 5 handed from session A to session B on 2026-11-27** (user request: "assign them to session B to run together"): IETF DISCUSS, ARC-AGI-3, Canada unemployment, China PPI, France 49.3. Addresses, status, new leads and the original scheduled task text are in `docs/handover_to_B_20261127.md`. When session A's watch_sources reports a WATCH_EVENT for IETF, it only records it, the same as for bun and Node.

New markets belong to session A unless the user says otherwise.

## Session B rules

1. At the start of work, read `CLAUDE.md`, this file, `dephi_agent/README.md`, `dephi_agent/docs/strategy.md`, `dephi_agent/tracking/known_facts.md`. The workflow, review standard (7.0 threshold with D1 ≥ 7, fallback checkpoints, see CLAUDE.md step 4) and note style are exactly the same as session A. From 2026-11-27: for markets where a result is a new fact as soon as it comes out (games, votes, releases), submit from the pre-reviewed template when the result is out, with no "gap from market price" threshold (strategy.md "Playbook learned from the leaders", item 3).
1a. Added 2026-11-27 (written by session A): first read items 4–6 of "Playbook learned from the leaders" in `docs/strategy.md`: prefer obscure original sources, check every 5–10 minutes while an event is in progress, quick scan in the first 30 minutes of a new market without lowering the bar (new markets belong to session A). On account-level errors such as API 404, do not retry continuously (official: 20 failures within 1 minute bans the IP for 5 minutes); at most once every 2 minutes, and session A sends the feedback for both.
2. **Prefix every `npm run evidence` command with `DELPHI_AGENT_ID=chill-miner-2`**, for example `DELPHI_AGENT_ID=chill-miner-2 npm run evidence -- claim --market 0x… --note "…"`. Do not change `.env`.
3. Before researching a fact, read `dephi_agent/gensyn-delphi-skills/evidence-log.jsonl`, then `claim`; run `limits` before submitting (the 5 per hour are shared by the two sessions).
4. **Only touch session B's markets in the tables above.** Do not touch session A's files, scheduled tasks or background monitors, and do not restart the tasks in the "Automated runs" table of session A's README (session A manages those).
5. Put your own research files in `dephi_agent/research/<deadline>_<short-name>/` and `dephi_agent/submissions/` as usual; write results into `dephi_agent/docs/review-calibration.md` (append a row; do not change others' rows) and into your own report file under `report/` (file name includes `sessionB`).
6. Shared files (`docs/strategy.md`, `tracking/known_facts.md`): append only, mark the date and session name, do not change what others wrote.

## Session A rules

Do not touch session B's 10 markets; the tracking scripts in `tracking/` keep running as usual (both sides can read them). When session A's watch_sources monitor reports a WATCH_EVENT for bun or Node, only record it and restart the loop; do not research or submit (that is session B's job).

**At 05:45 UTC on 2026-11-27 session B took over the second batch of 5 markets** (IETF, ARC-AGI-3, Canada unemployment, China PPI, France 49.3; see `handover_to_B_20261127.md`). Session B recreated the 4 scheduled tasks from the handover file (IETF 12-02 00:13Z, Canada 12-03 08:13Z, China PPI 12-04 01:17Z, France 12-01 11:23Z manual re-check), started the France `monitor.py` background loop (originally due to start on 12-01; started early), and a new monitor `scripts/watch_b_handover.py` (IETF DISCUSS and Gen-ART every 10 minutes, Job Bank every 60 minutes, Kaggle ARC private leaderboard every 60 minutes, France dossier page and committee agenda every 60 minutes normally and every 10 minutes during committee sittings from 11-30 15:00Z to 12-03 00:00Z). (Added by session B)

## 2026-11-27 19:55 UTC wave 2 new-market assignment (recorded by session B, decided by the user)

- At 19:53 UTC session B's new-market check found 29 wave 2 markets (total 27 → 56).
- User decision: **0xfee878bd1cbb4ce4c56466242200ed29cbc2c5a9 (whether the Japanese House of Representatives votes before 12-11 to extend the session beyond 12-12; evidence cutoff 12-10 14:59 UTC) goes to session B**, because it shares sources with session B's Japan consumption tax market.
- The other 28 go to session A. Full list: the 19:53 output of `python -I scripts/check_new_markets_b.py`, or the wave=2 markets in https://competition.delphi.fyi/markets.json.

## 2026-11-28 00:45 UTC wave 2 reassignment (recorded by session A, user request: "assign the tasks first, give me B's tasks")

Replaces the 19:55 entry above, "the other 28 go to session A". Session B keeps the Japan session extension (0xfee878bd…) unchanged.

**13 added to session B** (data-driven, close to B's existing Canada, Latin American inflation and marathon themes):
| Evidence cutoff (UTC) | Market | Address |
|---|---|---|
| 12-02 12:00 | Rhine Kaub water level > 115 cm at 12-03 12:00 | 0x1caa8ede6a19d50c0984e0b6101ee1cf1be7035d |
| 12-03 00:00 | Philippines November CPI ≥ 7.8% | 0x04442be66b75030e192651cafc4aaf7426182164 |
| 12-03 05:00 | New York Central Park low temperature on 12-04 ≥ 46°F | 0x1d93301a27f43e038363fba7b37cf24ba026450a |
| 12-05 03:10 | Fukuoka marathon: ≥ 3 Japanese men under 2:09:00 | 0x722af8d348a7b3c287f7378c811b0f373c2a5f22 |
| 12-07 02:30 | Canadian by-election Rosemont: Céré (NDP) wins | 0x15c403b726a5a713b1879268dd0191b7c2ae3cbf |
| 12-07 02:30 | Canadian by-election Brantford: Davis (Conservative) wins | 0xda797f5fc37731b07b798635d33018e495968ce1 |
| 12-07 02:30 | Liberals win ≥ 4 of 6 by-elections | 0xdd37d817d1c69aaeca3c4cee5e894943f567d604 |
| 12-07 17:45 | Champions League league phase: RB Leipzig ≤ 24th after matchday 6 | 0xee8036ac40090b83b329b8753eb3e55d603f6b45 |
| 12-07 17:45 | Champions League league phase: FC Porto ≤ 24th after matchday 6 | 0xaaceb07371e4038fc4f081bc9fb14b43a017fe05 |
| 12-09 05:00 | New York Central Park low temperature on 12-10 ≥ 38°F | 0x9a6645fbd87058b37eeef4aa7b87bab54f6a3879 |
| 12-09 15:30 | EIA natural gas storage net withdrawal for the week of 12-04 ≥ 50 Bcf | 0x1340f8f42377054932a7f9ffd5d1d590a5992567 |
| 12-10 07:00 | Calgary 2027 property tax increase ≤ 10.0% | 0xa0dc997ab509a48819f3920c4d35f010e8bd17c8 |
| 12-10 12:00 | Brazil November IPCA ≥ 0.35% | 0x829818f0b3fdf066746c9824331f9f9c6f5b14f0 |

**Session A keeps 15**:
- Research agents dispatched (00:40 UTC): Korean Chief Justice impeachment (0x99b2f78a…), chess no-tiebreak ≥7.5 points (0x36f7937d…), WASDE Australian wheat (0x87ae0bb3…), WASDE Argentine wheat (0x141c1def…), Oklahoma drought USDM (0xc7f86bbf…), Delhi GRAP III (0x2a157ad1…).
- To do: Poland budget Sejm third reading (0xcea6f296…), Estonia budget 1037 SE (0x1506b639…), Israel Eisenkot confidence vote (0xfcea3adc…), Northern Cyprus CTP vs UBP (0xc99496a8…), Slovenia ZIURS approval > 50% (0x73df280b…), Slovenia ZIURS turnout ≥ 50% (0xd1bb54c4…), F1 Norris vs Russell (0xf4a6ea6e…), Golden Globes Fjord nomination (0xb1469a81…), Brighton bus strike (0x516fe83b…).

Note: wave 2 went live around 17:00 UTC on 11-27, and by 00:40 UTC 24 of the 28 had already had a reward claimed once by others (`tracking/pot_drops.csv`); the most obvious facts have mostly been submitted, so look for obscure original sources or a second or third fact.

## New markets after 2026-11-28 12:30 UTC: assigned automatically by the last address digit (recorded by session A, user agreed to the fast lane)

New markets no longer wait for the user to assign them: addresses whose last hex digit is 0–7 go to session A, 8–f to session B, and each session runs the fast lane per `docs/fast_lane.md`. The 5-per-hour submission limit is shared by the whole account; run `limits` before submitting. Session B's Delphi API monitor uses its own lists (`KNOWN_FILE=known_market_addresses_b.txt NONCOMP_FILE=delphi_noncomp_seen_b.txt`).

**At 12:20 UTC on 2026-11-28 session B started this under the new rule** (added by session B): the Delphi API monitor (background, `KNOWN_FILE=known_market_addresses_b.txt`, log `tracking/delphi_watch_b.log`, every 3 minutes) is running; session B only handles new addresses ending in 8–f. The freshness re-check of the 29 old markets and the "replace the core record with a new record" table are in `docs/sessionB_rescan_20261128.md`.
