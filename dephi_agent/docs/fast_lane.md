# New-market fast lane (set by the user 2026-11-28)

80% of wave 2's judgment rewards (51 of 64 payouts) were claimed within 4 hours of opening. Goal of the fast lane: for each new market, submit 1 original fact that moves the probability the most within 1 hour of opening. For why this was decided, see [reflection_20261128.md](reflection_20261128.md).

## Trigger

- New market: either of the two new-market monitors reports a new address (see below).
- (Disabled from 2026-11-29: "sweeping the existing markets" only turned up scraps on old markets. Old markets are submitted to only on a decisive release; see CLAUDE.md step 6.)


Either of the two new-market monitors reports a new address: `DELPHI_NEW_MARKETS` (`scripts/delphi_new_markets.mts`, the Delphi API, fastest) or `NEW_MARKETS` (`scripts/check_new_markets_a.py`, the official site's list).

## Division of work (both sessions run at the same time; no need to wait for the user)

- New addresses whose last hex digit is 0–7 belong to **session A**, 8–f to **session B**. If the user gives other instructions, follow the user.
- Before dispatching an agent, read `gensyn-delphi-skills/evidence-log.jsonl`: if the other session claimed this address within the last 2 hours, skip it.
- The hourly submission limit (`submitsPerHour` from `limits`, currently 5) is shared by the whole account. Both sessions run `limits` before submitting; when `submitsLeftThisHour` is 0, queue and submit after `hourEndsAt`.

## Steps

1. **Prioritize** (2 minutes): read each market's pot with `entry-state`. Do first the ones with "the most pot left, Yes price within 0.2–0.8, earliest evidence cutoff". Done when: there is an address table sorted by priority.
2. **Dispatch agents** (at most 6 per batch, Opus, background): one per market, with the task brief below. Done when: every market has a running agent, or a written reason for skipping it.
3. **Check** (about 3 minutes each): when an agent returns a draft, the main session checks it item by item against the checklist below. If everything passes, submit; if any item fails, do not submit and record the reason in that market's notes.md. Done when: every checklist item has "pass/fail".
4. **Submit**: run the pre-submission checks (`entry-state`, `list --market`, `limits`, `claim`), then submit, and run `result --id <id> --wait` in the background. When the verdict comes back, do the retro per CLAUDE.md steps 7 and 8.

## Agent task brief (copy, then replace the angle brackets)

> Delphi Evidence Mining fast lane, 15-minute time limit. Working directory c:\maven\Trading\Evidence Mining\dephi_agent. Market <address>: "<question>", evidence cutoff <time>, Yes price <price>, pot <remaining>. The verbatim resolutionCriteria and dataSources are in tracking/.markets_poll.json (if not there, use the metadata from the Delphi API).
> Find **one** original record that moves the Yes/No probability the most (at opening nobody has submitted yet, so the most obvious current state — how far the reading is from the threshold, the latest data release, a fixed schedule — is exactly what to submit): the latest release of the named data source, an official schedule or agenda, voting records, a release pipeline, a local-language bulletin. Prefer records published after the market opened. Historical base rates and backtests are supporting material only and cannot be the core. Polls, wire-service news and other prediction markets' odds cannot be the core.
> First read docs/note-style.md and this market's entries in tracking/known_facts.md. Write an English note (four sections: fact and date, original source, direction relative to the resolution criteria, calculation), ≤ 2,500 characters; at most 2 attachments (PNG/JPEG/WebP/PDF/TXT/CSV), placed in submissions/<date>_<short-name>/.
> Do not submit and do not run claim. Final report (≤ 150 words): the core record, its publication time (UTC, to the minute, and where you read it), the direction, your estimate of how far it moves the probability (before → after), the draft path. If you cannot find anything good enough within 15 minutes, just say "none".

## Checklist (main session)

1. Open every link in the note and match each core number and date to the original text.
2. Novelty (from 2026-11-29, replaces running freshness_check alone): `python -I scripts/novelty_check.py --market <address> --published <publication time of core record> --live-pot <entry-state pot> --query "<English keywords describing this new fact>" [--value <core number> --key <reading name>]` outputs NEW. It combines three checks: the record is later than the last reward (freshness), the news did not already have 2 or more articles before the last reward (GDELT), and the core number differs from the last stored reading (`tracking/readings.json`). `--query` must describe the fact itself (for example "Sindarov Gukesh game 6 draw"); writing only the market topic ("Sindarov Gukesh") finds background coverage and wrongly returns KNOWN. KNOWN: do not submit. UNSURE: look at which check caused it in the output: UNSURE only because the pot has never been claimed counts as a pass; if the news has only 1 article, open it and see whether it is the same fact. When GDELT errors, the news check shows SKIPPED and does not block submission. `auto_submit.py` runs this check automatically when given `--gdelt-query` or `--value --key`.
3. Direction confidence: our independent judgment is that the side the note points to has ≥ 60% probability of happening (write this in notes.md), and the direction matches what this account has already submitted in this market. No minimum push size is required (user 2026-11-29: settlement rewards are also paid to accepted drafts with zero judgment reward).
4. Something changed: the core number or conclusion of the new record must differ from the previous release. "A new release with unchanged content" (for example the same outlook sentence in a daily bulletin) is not submitted; the judge treats it as already known (Delhi judged duplicate on 2026-11-28).
5. Wording: no addressing the judge, no persuasive words such as should/clearly; one note covers one fact only.
6. Format: note + links + files ≤ 3 items; note ≤ 8,000 characters; before the evidence cutoff; same direction as what this account has already submitted in this market.
