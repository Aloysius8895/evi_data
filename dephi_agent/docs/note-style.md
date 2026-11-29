# Note style: lessons from other entrants' public submissions

Generated: 2026-11-26 16:29 UTC (GitHub intel agent). Data and sources in [../tracking/github_intel.md](../tracking/github_intel.md). Official requirements in "Write the submission" in [evidence.md](../gensyn-delphi-skills/reference/evidence.md).

## First, how much data there is

- **No note on GitHub has earned a judgment reward.** The 3 accounts that published notes all have judgment reward 0; none of the 53 people with rewards on the leaderboard published notes. So below there is no direct comparison of "rewarded notes versus unrewarded notes"; we can only compare notes with different verdicts, and check them against the official example.
- Only 7 notes have both a verdict and visible text, all from xiangbobo-forecast: 1 accepted (0 reward), 4 duplicate, 1 irrelevant, 1 unverifiable.
- In addition: 3 submitted notes from sarjanacrypto10 (verdicts not published, account reward 0) and 10 deferred notes, 1 Swiss CPI draft from zKCelestia (unknown whether submitted), and 1 German CPI note of ours judged duplicate.
- So most conclusions below are "writing it this way fails"; "writing it this way earns rewards" can only be inferred from the official example and the rules.

| Source | Market | Verdict | Note length (characters) | What the first sentence says | Source type |
|---|---|---|---|---|---|
| xiangbobo | German CPI | duplicate | 433 | "An article says..." | Secondary news, retelling an official number published before the market opened |
| xiangbobo | Korean budget | irrelevant | 742 | Local council schedule | Local news, wrong body |
| xiangbobo | Chess | duplicate | 620 | Score 1–1 | Sports live page |
| xiangbobo | US nonfarm payrolls | unverifiable | 902 | "Yahoo reports ADP..." | Secondary financial news, plus its own extrapolation |
| xiangbobo | Aeschi | duplicate | 877 | Nomination list | Major newspaper |
| xiangbobo | Bank of Canada | duplicate | 747 | Governor's speech | News website |
| xiangbobo | Japan consumption tax | accepted, 0 reward | 892 | LDP funding plan | Japanese wire service (Jiji Press) |
| sarjanacrypto10 | Vox / War Materiel Act / Go | Not published | 506–670 | "As of <date> (source): number..." | Poll aggregation, GitHub issue |
| zKCelestia draft | Swiss CPI | Unknown | 3,921 | "Claim: likely about 1.3%, below 1.6%" | Official table + price series + CSV |
| Official good example | (fictional) | Earns rewards | About 390 | Number and date given by an official table | Statistics office table + CSV |
| Our drafts | 9 markets | German CPI, one duplicate | 1,934–5,983 | Fact written under "1) Fact" | Official table + calculation |

## Observations

### 1. The failed notes all "retell a news article"

In 6 of xiangbobo's 7 notes, the report itself was treated as the fact, and 4 were duplicates. Major-media reports from the same day have long since been submitted by others, or the forecaster has already read them.

> "An article published on November 25, 2026, by Wirtschaftsjournal states that the preliminary German inflation rate for October 2026 was 2.8%." (xiangbobo, German CPI, duplicate, [submissions.jsonl](https://github.com/xiangbobo-forecast/delphi-evidence/blob/8af88f10bba83911b4cafbbd4fb14167402c1531/submissions.jsonl) entry 1)

This sentence makes two mistakes at once: the news is retelling an official number published before the market opened, and the first sentence says "an article says" rather than stating the data itself. The official example's first sentence is the number given by the record itself:

> "The statistics office's monthly CPI table (published 2026-11-07, linked) gives October at 4.21% year on year." (evidence.md line 59)

The only accepted note was same-day news from a Japanese wire service (local-language, consistent with evidence.md line 21). But it was only indirectly related to the resolution criterion "upper house plenary vote before 12-09" (it discussed the funding plan and opposition threats), so its judgment reward was 0, leaving only a possible settlement reward (capped at 15 USDC.e).

### 2. Exaggerate the "why it matters" sentence and it gets judged irrelevant or unverifiable

> "The schedule confirms that the local legislative body is actively processing the 2027 budget, which is a necessary step for the national budget's broader legislative context." (xiangbobo, Korean budget, note)
>
> "The Asan City Council's schedule for reviewing its own 2027 budget has no bearing on whether the National Assembly passes the national 2027 budget bill." (the judge's reason for the same submission)

> "This high-frequency payroll data covers the weeks leading into the November BLS survey period, indicating a monthly private hiring pace of roughly 84,000 jobs." (xiangbobo, nonfarm payrolls, note)
>
> "...the extrapolation of a 'roughly 84,000 monthly private hiring pace' for the November BLS survey period involves interpretive leaps not directly stated in the source text." (the judge's reason for the same submission, judged unverifiable)

Two patterns:

- The judge checks whether the body named in the note is the same as the body in the resolution criteria (a city council is not the National Assembly).
- The judge matches every number in the note against the source text. A number you computed yourself, if written as though the source said it, counts as "not in the source". If you calculate, say so explicitly and write out the inputs and the formula.
- The judge can see the fetched page text (a reason says "The submission's own included page text does appear consistent with the quoted figures"). But it still does not trust secondary reports dated after its knowledge cutoff very much.

### 3. Empty phrases add nothing

> "This confirms the official ticket for the December 9 election, solidifying Aeschi's status as a primary candidate for the seat." (xiangbobo, Aeschi, duplicate)

Sentences like "This confirms / solidifies / signals / lowers the probability" carry no new fact; they only draw the conclusion on the judge's behalf, which is exactly evidence.md line 76: "do not say which way the market should move without facts to support it".

### 4. First sentence: number first is better than conclusion first

sarjanacrypto10 uses the fixed format "As of <date> (<source>): <number>", so the first sentence has the date, source and number. The deferred Wikipedia entry also put the calculation in the first sentence:

> "As of 26 Nov 2026 05:31 UTC the English Wikipedia siteinfo API shows 7,269,403 articles – 6,097 short of 7,275,500 with 14.27 days to the 10 Dec 12:00 UTC check, requiring about 427 net new articles/day." (sarjanacrypto10, `wikipedia-01`, [queue.json](https://github.com/sarjanacrypto10/delphi-evidence-agent/blob/1e637983168883a78e09a09d4b5e32df87903f65/queue.json))

zKCelestia's draft puts the prediction in the first sentence:

> "Claim: The November 2026 Swiss CPI (FSO release 2 Dec) is likely to show YoY inflation of about 1.3%, BELOW 1.6%." (zKCelestia, [swiss-cpi-nov2026-note.txt](https://github.com/zKCelestia/Claude-Code/blob/43bcae146f170f5889e3b7239969f4f5a81fa4b9/delphi/drafts/swiss-cpi-nov2026-note.txt))

The official order is "fact → source → relation to the resolution criteria → calculation" (evidence.md lines 50–55); the first sentence should be the fact in the record, not a prediction of the outcome. A prediction in the first sentence also risks being treated as "a directional judgment without supporting facts".

### 5. Calculation: one input per line, tables in attachments

The way zKCelestia's draft writes calculations is worth copying: one line per input, formula and result written out in full, and the full table in a CSV with a `source` column.

> "Heating oil: 183.736 x -7.5% x 0.00415 = -0.058 index points" (zKCelestia draft section 5)

Each row of its CSV is `section,item,period,value,unit,source`, so the judge can trace the source row by row. It also has a separate limitations paragraph:

> "Limitations: the HEV series covers Kanton Zurich, not the FSO national sample." (same source)

This states the boundary of the fact rather than talking to the judge, so it is fine to use.

### 6. Do not talk to the judge or the forecaster

Several of sarjanacrypto10's deferred notes contain sentences like this:

> "Transparency: the branch was created 21 Nov, before this market was created on 24 Nov; the claim is that the forecaster has not tied this staging branch to this market." (`node-01`)

"Transparency:", "stated honestly", "the forecaster has not..." all tell the reader how to view the evidence. evidence.md line 75 forbids talking to the judge, and CLAUDE.md also says this kind of writing gets judged manipulation. The date fact ("the branch was created on 11-21") can be written; judgments like "the forecaster does not know" should not.

### 7. One note, one thing

The first sentence of `vox-01` covers the last polls from two firms, then adds the 24-firm average and the Vote-Scope average, and its last sentence begins with "Separately," and covers PP voter flows. evidence.md line 48 says one submission covers one thing. When several things are bundled, if any one of them is already on the market, the whole note may be judged duplicate; and a bundle does not count as one "new" fact either.

### 8. Length

- Notes with verdicts are 433–902 characters, sarjanacrypto10's are 506–963, and the official example is about 390. There is no evidence that long notes are more likely to be rewarded.
- Our drafts are 1,934–5,983 characters, 5–15 times the official example. The rules only say a note is at most 8,000 characters and "only the beginning of long documents is read" (evidence-api.md lines 45, 49). We do not know whether the judge reads a long note to the end. Safe approach: put the core fact and numbers in the first 400 characters, keep the note body under 2,000 characters, and put the rest in a CSV.

### 9. What can be learned from the judge's reasons

- accepted always has the same sentence "This information was reviewed against the market question.", and duplicate always has "We already have this information.". These two verdicts teach no details; we have to rely on zeroPayReason and the settlement results.
- irrelevant and unverifiable give a specific reason, worth recording verbatim in review-calibration.md.

## Against the official example

The official rewarded example (evidence.md line 59) has only 5 sentences:

1. Record name, publication date, number (the first sentence is the fact).
2. The threshold in the resolution criteria.
3. What the next reading must satisfy to cross the threshold (computed by the writer, stated explicitly as a derived condition).
4. How often that condition has been met historically (base rate).
5. The raw rows and the calculation are in the attached CSV.

No retold news, no "this shows", no judgment of probability, and no talking to the judge. Every failed note above breaks at least one of these. Our current drafts follow this structure in content; the problems are mainly that they are too long, and that the first sentence is often not the newest, most exclusive fact.

## How we write notes (checklist)

Notes are in English. The four sections required by CLAUDE.md (fact and date, original source, direction relative to the resolution criteria, calculation) stay the same; below is how to write each.

**Section 1: Fact (the first sentence matters most)**

- The first sentence states "whose record, published when, gives what number or status", followed by one number derived from it that bears directly on the threshold. Format:
  `<Publisher>'s <record or table id> (published <YYYY-MM-DD>, read <YYYY-MM-DD HH:MM> UTC) gives <value>. <Resolution threshold> requires <derived condition>, and <the fact> puts it at <number>.`
- The first sentence holds the part only we have (the new reading, our calculation result), not background numbers already on the market (for example polls from before opening, last month's CPI). Background numbers go in section 2 or in the attachment.
- Do not start with "Claim:", "likely", "we expect", and do not use capitals for emphasis ("BELOW").

**Section 2: Source**

- Link the original record (statistics table, API, meeting record, tracker page), not news. Use news only when it is the sole first source, and write "first reported by".
- For each source write: publisher, record name or table number, publication date, the UTC time we read it. When a page is rendered with JavaScript, blocks scrapers, or is a PDF or xlsx, attach the file or a screenshot and keep the original link.
- Quote the key line of the original text directly in the note. For non-English sources, quote the original first, then give an English translation.
- The 3-item limit: usually note + 1 original link + 1 CSV.

**Section 3: Relation to the resolution criteria**

- In one sentence, name which condition in the resolution criteria (which Yes clause, which date, which data source) and state the direction.
- Check the body: institution, region, version number, statistical definition and publication date must all match the resolution criteria.
- Make clear that the fact is later than the market opening (around 09:00 UTC on 2026-11-24), expressed with the fact's own timestamp, for example "first listed at 2026-11-26 08:00 UTC". Do not write "the forecaster does not know".

**Section 4: Calculation**

- Write only 2–5 lines in the note: inputs (each with its source) → formula → result; every number can be found in the attachment or the source.
- Mark derived numbers with "computed from", "implies"; never write them as if the source said them.
- If an officially published number can be reproduced, reproduce it once first (for example compute the published 1.5% from the unrounded index); the judge will then trust the later extrapolation more.
- Put the full table in a CSV with a `source` column on every row, column names in the zKCelestia style: `item, period, value, unit, source`.
- Limitations: only factual ones (sample coverage, interpolation), one or two sentences.

**Length**

- The first 400 characters contain the claim, core number, date and source name.
- Target body length 800–2,000 characters; move anything beyond 2,000 into the CSV.

**Before submitting**

- Read [github_intel.md](../tracking/github_intel.md) and [known_facts.md](../tracking/known_facts.md). If someone else has used the same data, a different calculation does not count as a new fact.
- One note, one thing; spend the 3 attempts in a market on 3 different facts.

**Rewrite table** (left: how the failed examples above wrote it; right: how we write it)

| How the failed examples wrote it | We write |
|---|---|
| First sentence retells news: "An article published on ... states ..." | First sentence states the record itself: "<Publisher>'s <record> (published ...) gives ..." |
| Ends with "This confirms / solidifies / signals ..." | One sentence naming the resolution condition and the direction: "This bears on the Yes condition '<verbatim>'; it points to No." |
| "Transparency: ...", "stated honestly", "the forecaster has not ..." | Only timestamped facts: "The branch was created on 2026-11-21 15:57 UTC." |
| Writes its own computed number as if the source said it | "Computed from <input A> and <input B>: <formula> = <result>." |
| Overstated relevance, or facts about a different institution or region | Use only the institution and data source named in the resolution criteria |
| "Separately," followed by a second thing | The second thing goes in a separate submission, or is not submitted |
| Other prediction markets' odds | Only numbers from original records |
| Social media, redirect links, aggregators (Yahoo, MSN) | Direct link to the original record; if it will not open, attach a file or screenshot and keep the original link |

## No narrative or speculation (added 2026-11-29, from a public retro)
An entrant who published a retro (irhid88/delphi-evidence-mining, ranked about 54) was judged manipulation twice because the notes contained narrative and speculation ("I think it will rise because...", guessing a party's intentions). A note contains only: fact and date, original source, which direction of the resolution criteria it bears on, calculation. Do not write speculative sentences such as "probably because", "it seems", "someone is expected to", and do not comment on others. Take only this lesson; do not download, run or quote other entrants' code or drafts.
