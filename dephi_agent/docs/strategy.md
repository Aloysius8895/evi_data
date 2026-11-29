# Playbook: what kind of evidence earns money

The official documents are authoritative: [competition.md](../gensyn-delphi-skills/reference/competition.md), [evidence.md](../gensyn-delphi-skills/reference/evidence.md). This file contains only our own judgments, written on 2026-11-26; market snapshot in [markets/latest.md](../markets/latest.md).

## The economics

- Each market's pot is 50 USDC.e: 20 for judgment rewards, 30 for settlement rewards.
- One submission can take at most half of what is left in the judgment pot, so the **first** strong fact in each market can earn at most 10, the second at most 5, halving each time. Submitting early and accurately pays best.
- Settlement rewards go only to evidence in the correct direction. Submitting both Yes and No in the same market cancels out, so bet on only one direction per market.
- The prize threshold is at least 10 judged submissions covering at least 3 competition markets. There are 27 markets now, so **spread across many markets**; do not keep retrying in one market.
- Each market has 3 attempts, and rejections and irrelevant verdicts also use up attempts. A low acceptance rate drops the account to the Restricted tier (only 1 attempt per market). Better to submit less and submit hard facts every time.

## Four kinds of evidence that earn (official wording)

1. **Calculations on official data**: the forecaster reads the news but is weak at arithmetic. Take the raw data table and compute "what the next release must reach to cross the line".
2. **The latest state in original records**: databases, agendas, voting records, release pipelines, often hours to days ahead of the news.
3. **Local-language and niche sources**: local media, official gazettes, community forums, mailing lists.
4. **Connections nobody else has made**: a fact in one place affects a market somewhere else; explain why in one sentence.

What does not earn: widely reported news, other prediction markets' or bookmakers' odds, "no change", schedules everyone knows, live readings anyone can scrape, the same fact reworded.

## Where to look, by category (all are hypotheses to verify; check the source and publication time before use)

| Category | Current example markets | Original sources and calculations to look for first |
|---|---|---|
| official_statistics | Destatis CPI, Swiss FSO CPI, TurkStat CPI, Canada LFS, China NBS PPI, INEGI CPI, UK ONS monthly GDP | **Base-effect calculation**: YoY_new ≈ YoY_old + (this month's MoM − same month last year's MoM); compute the MoM needed to cross the line, then compare with the historical distribution of same-month MoM. Turkey: the Istanbul Chamber of Commerce (ITO) Istanbul price index is published on the first working day of each month, before TurkStat. Mexico: INEGI's half-month CPI; the monthly index is the average of the two half-month indices, so you can back out what the second half needs. China PPI: the output-price and input-price sub-indices of the NBS manufacturing PMI. |
| local_language | Spanish election Vox seats, Korean budget bill, Japan GDP second preliminary estimate, Japanese upper house consumption tax bill, France 49.3 | Local-language parliamentary agendas, committee voting records, local media. Japan GDP second estimate: the Ministry of Finance "Financial Statements Statistics of Corporations by Industry" (July–September) revises capital investment and is usually published a week before the second estimate. |
| votes_government | Swiss referendum turnout and results, Swiss Federal Council election, German Bundestag PNOG | Switzerland: postal-vote participation rates published by cantons and cities before voting day (for example the city of Zurich, Geneva). Germany: committee recommendations (Beschlussempfehlung) and plenary agendas in the Bundestag DIP database. Swiss Federal Council: the parliamentary groups' official nomination lists, the election procedure on parlament.ch. |
| releases_standards | IETF DISCUSS, Go 1.27.5, bun 1.4.6, Node.js 26.14.0 | All have machine-readable original records: the IETF Datatracker ballot page and API, advance notices on the golang-announce mailing list, GitHub release PRs and version-bump commits (Node.js has "vX.Y.Z proposal" PRs), calculations of historical release intervals. |
| niche_communities | Chess world championship score, ARC Prize ranking, Valencia marathon, English Wikipedia article count | Wikipedia: historical article counts from the siteinfo API; compute the average daily growth and extrapolate to the deadline. Marathon: elite field and personal bests, pacing plans, local Spanish-language reports. |
| controls | US nonfarm payrolls, Bank of Canada rate, FOMC dissents | Information on these mainstream markets is the most complete; "controls" is probably a control group. Low expected return; leave them for last. |

The meaning of `marketTier` (A/B) is not documented officially; do not use it to choose markets for now.

## How to use public-opinion data (decided with the user 2026-11-26)

Collect public opinion only for markets whose outcome is decided by voters: referendums, general elections. For markets decided by a parliament, central bank, statistics office or software maintainers, public opinion does not affect the outcome.

From most to least credible:

1. **Behavioral data**: voting behavior that has already happened, for example postal-vote participation rates published by Swiss cantons and cities before voting day. These are facts and are worth the most.
2. **Proper polls**: polls with an institution, sample size, fieldwork dates and a methods statement; cite the pollster's original PDF. A single poll has most likely already been reported; more valuable is a calculation on polls: a weighted average of several polls, or this pollster's historical gap between its final poll and the actual result.
3. **Organizational positions**: official positions of parties, parliamentary groups, unions, chambers of commerce (called Parolen in Switzerland).
4. **Social media sentiment**: noisy, with paid posters, samples not representative of voters, and the judge cannot verify "sentiment". Use only as an entry point for leads; never put it in a note.

## Big media and X (Twitter) (decided with the user 2026-11-26)

- **Paywalled major media such as the Wall Street Journal: do not use, not even for leads.** The forecaster already has widely reported news; the judge cannot open content behind a paywall, and copying and attaching a whole article may violate the site's terms.
- **X (Twitter): do not install Agent-Reach for now, do not scrape.** Most content requires login to view, and bulk scraping with a logged-in session violates X's terms. Messages posted by official accounts are usually also on the official website, GitHub or open data at the same time; use the original. Only when a key person for a market clearly posts on X first, ask the user first, then look at those few public posts by hand, and use them only as leads.

## How to use math models

For each market do one small, transparent calculation, write the inputs, formula and result in the note, and attach the data as a CSV. This is exactly the "calculation on official data" that the organizers say earns the most. Examples: base effects, historical same-month distributions, extrapolation of release cadence, Elo simulation of game scores, poll error distributions.

Do not train neural networks: each market is a one-off event without enough historical samples, and a model's output is not a fact the judge can verify.

## Lessons from the first batch of reviews (2026-11-26, 3 markets with 11-28 cutoff)

Review details in `research/20261128_*/review_round1.md`.

1. **Check the novelty of the conclusion itself, not just the method.** The War Materiel Act draft used a calculation nobody had done, but YouGov had already published an almost identical calibrated conclusion (47.5%); D1 was capped and it had to be dropped. During research, search in the local language for whether "this conclusion" has already been stated.
2. **Run robustness checks; write conclusions that survive recomputation.** The Swiss turnout draft held only on the 4th day before the vote and flipped when using the day before. Try several windows, dates and samples and report a range; absolute words like "only" and "every" can be overturned by a different set of data.
3. **Inclusion rules must be consistent.** The Vox draft left out pollsters that its own written rule said to include, and when there were two versions of a poll on the same day it did not take the last one. Write the rule clearly first, then apply it item by item.
4. **Links must open directly.** Prefer data endpoints (API, CSV export) over download links that need several redirects. Attach a copy of any source that will not open.
5. **Combining several sources is often stronger than a single source.** The combined Zurich plus Basel index raised the fit from 0.35 to 0.66.
6. **In markets where most of the judgment pot has been taken, the common facts have mostly been submitted already.** Only things that take real work to compute are worth submitting.
7. **Calculations on news data everyone can see get judged duplicate.** German CPI on 2026-11-26: reviewer 8.1, Delphi judged duplicate ("We already have this information."). The core input was ADAC's weekly fuel price release, and the pot had already been claimed once before our research. Rule text: "a new calculation on data that is already on the market" is not a new fact. So in markets whose pot has been claimed, the core data must come from original records that no media has reported. A "D1 cap" item has been added to the review rubric.

## Playbook learned from the leaders (decided with the user 2026-11-27)

Data (`tracking/`, 2026-11-26 16:00 UTC): first place Halfnat, 28 submissions, 5 accepted, 14 markets, 6.18 USDC; the big rewards all went to the earliest submission after new original news came out (marathon 2.92 five minutes after the start, Aeschi 6.07, bun 2.77, PNOG 2.99, Korea 3.10); more than half of the verdict feed is "Accepted · No bounty".

On 2026-11-27 the user agreed to the recommendations on all four questions (score threshold, threshold-protection checkpoints, racing for original records, filling all attempts in a market); the last two are below:

1. **Race for updates to original records.** Set up monitors for original data sources that update automatically (Datatracker ballots, GitHub releases and milestones, parliamentary agendas, statistical releases, open-data APIs). Put the slow steps beforehand: research, writing the fill-in script and the send rule, the method pre-review (`review_preround.md`). When the signal appears, the main session checks the numbers itself against the pre-review checklist and submits, target 10–15 minutes. Unexpected new facts go through a quick review ("Quick review" in `.claude/agents/evidence-reviewer.md`), with research limited to 20 minutes.
2. **Fill all 3 attempts in a market.** After a market's first PASS submission, use the existing data pipeline to find a second and third different fact, also through review. Same direction as the first.

3. **Submit as soon as the result is out, with no "gap from market price" threshold** (user answered "all of them" on 2026-11-27). Origin: AshWorks submitted the score about half an hour after chess game 3 ended and earned 1.19; we submitted for no game because of our self-imposed "gap ≥ 0.10" rule. From now on, for any market where "a result is a new fact the moment it comes out" (games, votes, releases), submit from the pre-reviewed template when the result is out, taking the direction from which side of the market price the model's central value lies on; the direction of the first submission is locked. The score threshold (CLAUDE.md step 4) is unchanged. For chess, see `research/20261202_chess-wch/notes.md` "fast send rule" (快速发送规则).

4. **Prefer obscure original sources** (user answered "all of them" on 2026-11-27). Origin: all 3 of our duplicates (German CPI, Swiss CPI, China PPI) used official releases that everyone watches.
   - **Pass the source gate before drafting**: at the top of its notes the research agent states three things: which source it uses, why others probably have not read it, and whether the judging program can open it directly (plain text, PDF, JSON are fine; anything that needs JS or login is not). If the three cannot be written, switch sources.
   - **Usable obscure sources**: original records nobody has reported, such as parliamentary minutes and agenda APIs, statistics office raw tables or ten-day data, government open-data APIs, code repository review and merge records, daily wholesale market prices. **Do not use**: personal blogs, forum rumors, paywalled content, X.
   - **Obscure does not mean useful** (lesson from the 2026-11-27 big-pot round): 4 of 5 obscure directions got stuck on impact D2. The media tone on the Swiss War Materiel Act had a coefficient of about 0 once the known polls were accounted for; Japan's September services actuals were almost identical to ESRI's extrapolation; US Treasury withheld taxes are only useful in extreme months; each 1 pt of Türk-İş moves the TÜİK headline index by only 0.065 pt. So before starting research, write one sentence: what information the forecaster already has (polls, consensus expectations, last month's data), and how much this source can change the probability on top of that. If you cannot say it changes it by more than 0.1, do not start.
   - **Trade-off**: new work goes to obscure sources first; no new races for "the moment an official release comes out" (CPI, PPI and the like). Monitors already built (chess, Korean agenda, PNOG, Go) keep running as usual.
5. **Tighten while in progress** (proposed by the user 2026-11-27): during periods when the event has started but the result is not out yet (a sitting is open, a game is being played, a vote is under way), shorten the check interval to 5–10 minutes; otherwise keep the normal frequency so as not to burden the sites. Current settings: chess every 2 minutes during a game; Korean agenda every 10 minutes normally and every 5 minutes after the 12-01 plenary starts (05:00 UTC); PNOG every 5 minutes on the 12-09 committee meeting day, 06–20 UTC. When building a new monitor, first write down which period counts as "in progress".

6. **(Superseded by [fast_lane.md](fast_lane.md) from 2026-11-28) Quick scan in the first 30 minutes of a new market, without lowering the bar** (user answered "OK, all of them" on 2026-11-27). The new-market monitor checks markets.json every 5 minutes. As soon as a new market appears, within 30 minutes do a quick scan of both popular and obscure facts, and submit whichever first passes the normal score threshold (7.0, D1 ≥ 7, five gates), through quick review. Popular facts that are not novel enough are not submitted. Reason: a duplicate refunds the slot and still counts toward the 10-submission threshold; but a low acceptance rate drops the account to 1 attempt per market (competition.md), and only 1 of our 4 submissions was accepted, so the gamble is on the acceptance rate; if we do not lower the bar, we are not gambling.
   - **Brake**: if 2 consecutive new-market race submissions are judged duplicate, stop this approach, do only obscure sources, and tell the user.

The score threshold is now 7.0 with D1 ≥ 7 (on 2026-11-27 the user first said "lower it to 7" (降到 7 分), then added the D1 condition). Protecting the prize threshold (10 submissions, 3 markets) has three checkpoints: 12-03 (< 5 submissions, allow 7.5), 12-06 (< 8 submissions, allow 7.5), 12-09 (< 10 submissions, allow 7.0). On 2026-11-27 the user explicitly replied "agree to add the two checkpoints on 12-03 and 12-09" (同意加 12-03 和 12-09 两个检查点); conditions in CLAUDE.md research workflow step 4. Do not copy "submit everything": too low an acceptance rate drops the account to 1 attempt per market.

**Retro rule** (user request 2026-11-27): when we find our playbook is not working (for example most submissions come back duplicate or zero reward, or progress toward the threshold is clearly behind), always go back to the top entrants' approach and revise. Base it on the leaderboard, reward records, `known_facts.md` and `github_intel.md` in `tracking/`. Every 12-hour intel analysis and every daily check makes this comparison: our acceptance rate, rewards and number of markets covered versus the top entrants, where we fall short, and what to change.

## The rhythm of one round

1. Run `python scripts/fetch_markets.py` to update the market table; look at markets from nearest to farthest evidence cutoff.
2. Pick markets with yes odds within 20%–80%, a resolution source we can read directly, and material we can dig up.
3. Check entry-state and our own submission records first, then `claim`, then research.
4. Take notes following [research/_template.md](../research/_template.md) and prepare attachments.
5. Submit, wait for the result, and write the verdict and lessons back into the notes.
6. Send feedback on unreasonable verdicts or bugs (250 USD each for the 5 best feedback items).

## Calibration on the evening of 2026-11-26 (4 submissions)
Of the drafts where the reviewer capped D1 at 6 (core data published before the market opened, or news/home-page data everyone can see), we submitted 3 (German CPI, Swiss CPI, China PPI A) and all were judged duplicate. The only accepted one was Swiss turnout: its core data was a city open-data reading that appeared only after the market opened (D1 7). Conclusion: **a draft with D1 capped at 6 is almost certainly a duplicate even if its total is above 7; do not submit it**; the 7.0 threshold only makes sense for drafts with D1 ≥ 7.

## 2026-11-26 session B addition: stop doing oil price → inflation conversions

"Oil/fuel prices fell → convert into CPI or an inflation threshold" has now been stuck at D1 6 for the 4th time: German CPI and Swiss CPI were judged duplicate; session B's Bank of Canada draft (NRCan November fuel prices → November CPI about 2.4%) was DROPped at review with 6.1, because the governor's 11-24 speech had already said "oil prices and refinery margins have both come down", and falling oil prices are mainstream news anyway. Rule text: "a new calculation on data that is already on the market" is not new.
**From now on**: in markets where media or officials have already talked about falling oil prices, do not do this conversion; use fuel prices only when they are themselves a new original reading nobody has reported and they bear directly on the resolution threshold. Include this in research agents' task briefs.

## 2026-11-26 session B addition: enumerate the sample first for historical-statistics drafts

The Node release delay statistics draft got stuck on G1 in all three rounds: each review found a few more missing samples (11 in total), and when the main session checked GitHub events itself it also missed pagination. **When doing "M out of N historical cases..." statistics**: ① enumerate the sample with at least two search methods (labels, title keywords, and reconciling item by item against an authoritative list such as index.json) before writing it into the note; ② always use `--paginate` for paginated APIs such as GitHub; ③ do not write absolute claims like "all" or "none" in the note unless reconciliation has confirmed them; ④ before sending to review, run your own check that "every item in the authoritative list is either in the sample or in the exclusion list".

## Reference sources for crypto markets (provided by the user 2026-11-27)

None of the current 27 markets is a crypto market; when one appears, look at these first:

- https://saylortracker.com/?tab=charts : bitcoin holdings and cost basis of Strategy (MicroStrategy).
- https://charts.bgeometrics.com/lth_realized_price.html : bitcoin long-term holder realized price (on-chain metric).
- https://btc.seanzhao.ai/ : bitcoin metrics overview.
- The user also gave an X post (x.com/100y_eth/status/2124147616028188896). Under the "Big media and X" rule we do not scrape X; treat it only as a lead from the user; to use it, find the original data behind it.

Before use, check: whether the judging program can open it directly (these chart sites mostly need JS; if it will not open, attach a data file), whether the site's terms allow reading it, and whether the data is original (on-chain data and original company announcements first).

- 2026-11-27 session A addition (12h intel): **"What should have appeared but did not" is also a fact.** In the PNOG market, the Bundestag week-50 agenda was published at 09:58 UTC without PNOG, and 33 minutes later Scrya-Evidence took 3.47 (21% of the pot). Our monitor only alerted when "PNOG appears on the agenda", so it missed this negative fact. From now on, when writing monitors: alert whenever an agenda, list or release page updates, whether or not the target is in it, and let a person judge whether the "absence" is a fact. The Korean agenda monitor already does this (when the agenda is filled in without the budget bill, the CHANGE line says budget_item=none).

## 2026-11-28 session A incident: wave 2 new markets went unreported for about 7 hours

- What happened: the 29 wave 2 markets went live around 17:00 UTC on 11-27 (others started claiming rewards from 17:11). Session A's new-market monitor was a one-line inline Python; a market title contained "≥", which crashed printing under Windows cp1252; `2>/dev/null` swallowed the error, and the loop treated "crashed" as "no new markets" and stayed silent. Session A only found out at 00:30 UTC on 11-28 when the user asked, by which time 24 of the 28 had already had a reward claimed once.
- Root cause: monitor "failure" and "no change" produced the same output, and there was no heartbeat proving it was working.
- Fixed: `scripts/check_new_markets_a.py` (forces UTF-8, prints ERROR and exits with code 2 on error); the loop prints MONITOR_ERROR and exits after 3 consecutive errors (which notifies the main session); plus an hourly heartbeat scheduled task at :13 that independently compares markets.json with known_market_addresses.txt and checks that the monitor is still running.
- Rule: **every monitor must fail loudly**: no swallowing errors with `2>/dev/null`; script errors and "no change" must print different words; key monitors get an independent heartbeat. When building a new monitor, first run it once on real data containing non-ASCII characters.

## New markets must be found within minutes, and someone must be confirmed to be working on them (2026-11-28 session B, added after the user's criticism)

- Wave 2 went live around 17:00 UTC on 11-27 and the first reward was taken at 17:11; session B's every-3-hours check found it only at 19:53, and after assigning it to session A there was another gap of about 5 hours (19:55–00:45).
- Now: session B checks every 5 minutes in the background (`scripts/watch_new_markets_b.sh`, alerts immediately on NEW). After a find, tell the user immediately so they can assign it, and within 30 minutes confirm that the responsible session has created a research directory; if not, remind the user again.
- The first hour after a new market opens is the most valuable window: first submit the most obvious original fact that exists only after opening, then look for a second and third.

## 2026-11-28 session A: historical base rates are not new information
Of 6 judged submissions, 5 were duplicates. Two historical calculations "nobody else had published" (Oklahoma drought-week base rate, chess championship equalization record) were also judged duplicate. Conclusion: the judge treats any calculation on public historical data as existing information. **Submit only new original records that appeared after the market opened and after the last reward in that market** (new readings, new voting records, new documents, new match results); calculations are supporting material only. Write research agents' task briefs accordingly.
