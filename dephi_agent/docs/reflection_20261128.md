# Deep reflection: why 5 of 7 submissions were duplicates and 2 earned 0 (2026-11-28, session A)

User request 2026-11-28: "do a deep reflection based on this problem, and at the same time find ways to improve". Data from `tracking/summary.md` (11:59 UTC), `tracking/pot_drops.csv` (72 rewards), `docs/review-calibration.md` and `gensyn-delphi-skills/reference/evidence.md`.

## 1. Facts

| | Us (whole account) | Tictac (1st) | Halfnat (2nd) | Codex Evidence Check | kaori |
|---|---|---|---|---|---|
| Submissions | 7 | 45 | 64 | 74 | 98 |
| Accepted | 2 | 18 | 18 | 38 | 34 |
| Acceptance rate | 29% | 40% | 28% | 51% | 35% |
| Markets covered | 7 | 38 | 33 | 45 | 54 |
| Judgment reward | 0 | 10.92 | 7.37 | 2.09 | 1.97 |

- 72 rewards, median 0.62, mean 0.87; only 5 were ≥ 2 USDC. The first reward in each market was about the same as later ones (median 0.65 versus 0.59).
- Of wave 2's 64 rewards, 51 were claimed within 4 hours of opening.
- Our wave 1 submissions came about 2 days after opening, and our wave 2 submissions 9 hours after opening.
- Review scores did not match verdicts: 8.1 duplicate, 7.9 duplicate, 7.2 duplicate, 7.1 duplicate, 7.0 duplicate; 6.9 accepted (reward 0).

## 2. Root causes (ordered by impact)

1. **Too few, too slow.** The top entrants each have 30–100 submissions covering 30–50 markets, with acceptance rates similar to ours (28–51%). They accumulate rewards by "submitting one item per market as soon as it opens". Each of ours takes 30–60 minutes of research plus 5–15 minutes of review, and we also hit the 5-hour usage limit twice. By the time we submitted, the current state at opening, the base rates and the obvious calculations had all been submitted by others, so we were judged duplicate.
2. **Treating "has anyone published it" as "does the forecaster have it".** The official text says: the forecaster runs once with and once without our evidence, and the difference is the reward (evidence.md steps 1–3). Earlier accepted submissions also count as information the forecaster already has. So a "calculation nobody has published" is still a duplicate if its information content overlaps an earlier submission. Oklahoma and chess were both like this.
3. **The facts we picked moved too little.** Both accepted submissions were `below_minimum`: the Swiss reading was the same as last month, and the Japan item answered only half the question. The reward depends on how much the forecaster's probability moves, not on whether the fact is correct.
4. **Review scores have no predictive power.** The reviewer's D1 estimates "whether it exists elsewhere", but cannot see what others have submitted in this market, so it is systematically too high. Gating on the score means blocking speed with an inaccurate number.
5. **The process costs too much.** Each draft uses 2–3 agents on average (research, review, sometimes a second review), each 100k–250k tokens. The usage limits directly cap our output.

## 3. Trade-off between the two approaches

The official evidence.md says "racing for speed is a bad strategy" (once the same public source updates, everything after the first submission is a duplicate), but duplicates cost no points and refund the slot (at most 10 per 24 hours), while too low an acceptance rate drops the account to Restricted (1 attempt per market, lower daily reward cap). The top entrants, with acceptance rates of 28–51%, have not been downgraded.

So the sensible approach is: **for each new market, submit 1 fact that "moves the probability the most" as soon as possible after opening; after that, submit only "new records that appeared after the last reward"**. Volume has to go up, but each item must have pushing power, and the acceptance rate must stay above 30%.

## 4. Improvements (done, and pending the user's decision)

Done (2026-11-28):
- Delphi API new-market monitor (finds markets within minutes of opening), with an hourly heartbeat.
- Reviewer definition: D1 judged by information content; historical base rates and backtests treated as already known; D2 ≤ 6 expected to get zero reward.
- Research agents' task briefs look only for new records.

Pending the user's decision (see the numbered questions in the conversation):
1. New-market fast lane: submit 1 item per market within 15 minutes of opening.
2. Replace the reviewer's D1 score with a mechanical "freshness check": a record counts as new only if its publication time is later than the market's last reward.
3. Pre-reviewed templates (match results, data releases, votes) no longer get a reviewer dispatched for each item; the main session checks against the checklist and submits.
4. Daily output target and minimum acceptance rate (look at the tier in `limits`).
5. Which model to use for the fast lane and template checks.


## 2026-11-29 correction (official rules updated 11-27/11-28; locally git pulled to 219850b)
- The Restricted tier does not depend on acceptance rate; it depends on reward quality `standing.yield` (average reward quality of the last 20 judged submissions, in nats; below `yield.floor` the account is downgraded) and settled reputation `standing.reputation` (betting the wrong direction lowers it). The "keep the acceptance rate above 30%" above is void.
- Currently yield.value is 0.0029 and floor is 0 (rule disabled). The organizers say the threshold will change: once floor is set above our value (official example 0.01), submitting more zero-reward drafts will drop us to 1 attempt per market. `scripts/auto_submit.py` now has this gate.
- Final ranking is settled only around 12-12, after the last market settles, and settlement rewards count. The odds in markets.json are market prices, not the forecaster's probabilities.
