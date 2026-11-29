# Slovenia ZIURS referendum, 6 Dec 2026: two markets (session A)

Researched 2026-11-28 by a research agent. The previous agent stopped early and left only `sources/dvk_*` (5 pages). This session continued from there.

## Market information (copied from tracking/.markets_poll.json)

### A. FOR above 50%
- Question: Will DVK's election-night results show >50% of valid votes FOR in Slovenia's Dec 6, 2026 referendum on the intervention law (ZIURS)?
- Address: 0x73df280b67b973e89250c624bebfef5fd7e70498
- Category / tier: votes_government / A (wave 2)
- Evidence cutoff: 2026-12-05T18:00:00Z. Market closes 2026-12-06T17:45Z.
- Odds yes 0.393. Judgement pot remaining 18.0763 of 20 (entry-state 2026-11-28), so about 1.92 has already been paid out.
- dataSources: https://volitve.dvk-rs.si (protected by a Cloudflare JS challenge; curl gets "Just a moment...")
- resolutionCriteria (verbatim):

```
Resolution criteria:
- "Yes, >50% FOR": Wins if the DVK (Državna volilna komisija) election-night results for the December 6, 2026 referendum on ZIURS (Zakon o interventnih ukrepih za razvoj Slovenije), published strictly after 2026-11-27T16:12:42.621Z and at or before 2026-12-07T01:45:00.000Z, show that valid votes cast FOR exceed 50% of all valid votes cast.
- "No, ≤50% FOR": Wins if the DVK election-night results for the December 6, 2026 referendum on ZIURS (Zakon o interventnih ukrepih za razvoj Slovenije), published strictly after 2026-11-27T16:12:42.621Z and at or before 2026-12-07T01:45:00.000Z, show that valid votes cast FOR are 50% or less of all valid votes cast.

Clarifications:
- The percentage used for comparison is votes FOR divided by total valid votes (excluding invalid and blank ballots), as reported in the DVK's election-night results (preliminary or final) available at or before 2026-12-07T01:45:00.000Z. If DVK publishes more than one update before the deadline, the most recent published figure is used.
```

### B. Turnout of at least 50%
- Question: Will DVK's election-night results show turnout of at least 50.0% in Slovenia's Dec 6, 2026 ZIURS referendum?
- Address: 0xd1bb54c4db20d24d2d1583b5c4841daf5c00e784
- Category / tier: votes_government / A (wave 2)
- Evidence cutoff: 2026-12-05T18:00:00Z
- Odds yes 0.507. Judgement pot remaining 17.5639 of 20, so about 2.44 has been paid out.
- dataSources: https://volitve.dvk-rs.si, https://www.electionguide.org
- resolutionCriteria (verbatim):

```
Resolution criteria:
- "Yes": Wins if the DVK (Državna volilna komisija) election-night results for the ZIURS referendum held on December 6, 2026, published strictly after 2026-11-27T16:15:44.620Z and at or before 2026-12-07T01:45:00.000Z, show a voter turnout figure of 50.0% or higher.
- "No": Wins if the DVK election-night results for the ZIURS referendum held on December 6, 2026, published strictly after 2026-11-27T16:15:44.620Z and at or before 2026-12-07T01:45:00.000Z, show a voter turnout figure below 50.0%.

Clarifications:
- Voter turnout is defined as the percentage of registered voters who cast a ballot, as reported in the DVK's election-night (preliminary) results for the December 6, 2026 ZIURS referendum — not any subsequently revised or final certified figure.
```

## Pre-submission checks

- [x] entry-state, both markets (2026-11-28): canSubmit true, remainingOnMarket 3, standard tier, 0 strikes.
- [ ] list --market, limits, claim: run before submitting. Not done, because this session does no submitting.

## Legal background (checked)

- The quorum rule (ZRLI art. 23, applying Constitution art. 90) rejects a law only if a majority of valid votes are against it **and** at least one fifth of all voters vote against. On 11 Oct 2026 DVK set that threshold at 339,250 (from 1,696,250 registered voters). Neither market uses this rule. A uses FOR divided by valid votes, and B uses turnout as DVK publishes it on election night. The quorum only decides whether the law is legally rejected. Source: sources/dvk_news_oct11_final_retrieved20261128.html.
- Electorate for ZIURS: 1,583,307 voters living in Slovenia plus 115,445 living abroad, 1,698,752 in total (DVK, 30 Oct 2026; sources/dvk_news_ziurs_voters_retrieved20261128.html). DVK's turnout percentages are calculated against all eligible voters, emigrants included. Check: 75,401 / 1,697,377 = 4.44%.
- Timeline: the National Assembly passed ZIURS on 11 May 2026. Trade unions filed 42,694 certified signatures on 9 Oct 2026. The Constitutional Court allowed the referendum (24ur, 3 Aug 2026), and the National Assembly called it on 16 Oct 2026. Referendum work began 30 Oct, the campaign runs 6 Nov to 4 Dec, early voting is Tue to Thu 1 to 3 Dec (07:00 to 19:00), and voting day is Sun 6 Dec.
- Party positions: the coalition (SDS, NSi, SLS, Fokus, Demokrati, Resni.ca; Prime Minister Janša) supports the law. Svoboda, SD and Levica call for a NO vote (N1, 6 Nov 2026), and the unions oppose it. On 15 Nov SDS MP Mahnič wrote that the law "will be adopted regardless of the referendum result". It is unclear whether that dampens coalition turnout.

## Candidate facts

### A (FOR above 50%): direction NO, my estimate P(yes) ≈ 0.20

1. **Poll error at the previous referendum (draft written).** ZPPre-B, 11 Oct 2026, also a coalition law with the left opposition campaigning against it. Mediana/24ur (26 Sep) gave 56.16% FOR among decided respondents and Episcenter/Info360 (29 Sep to 6 Oct) gave 59.47%. DVK counted 48.64%, so the polls were 7.5 and 10.8 points too high. The current ZIURS polls are Mediana/POP TV 50.26% (or 51.45%, because Siol prints the against figure as both 38.6 and 36.8) and Ninamedia/Dnevnik 43.24% among decided respondents. Applying the same error gives 32 to 43%.
   - Why a forecaster may not have it: the 25 Nov polls are widely reported and have probably been submitted already (1.92 paid out). The October poll error has not been published together with the ZIURS polls anywhere I found. Novelty is moderate, probably D1 6 to 7. **Duplicate risk: medium.**
   - Counter-evidence for the note's limitations: at the 2022 referendum, the Mediana/Delo poll was accurate (government act: about 44 for vs 33 against, 57.1% among decided, result 56.65%). At the November 2025 ZPPKŽ referendum, FOR was again overstated: polls showed 54 to 60% among decided and the result was 46.56% (zanima.me, 24 Nov 2025). So FOR was overstated in 2 of the last 3 legislative referendums with polls, and in 2022 it was not.
   - The IJEK (Krek institute, close to NSi) October poll shows 55.8 for vs 29.3 against. The same institute showed 56.3% for ZPPKŽ, which then failed. If the note mentions this poll at all, it goes in the limitations.
2. Party alignment and outcome at the previous referendum: the coalition's legislative law lost on 11 Oct, while the coalition's three consultative questions passed (60.48 / 55.23 / RTV). This is already part of fact 1, so it is not a separate submission.
3. Possible later fact: a third poll after 25 Nov (Valicon, a Mediana wave for RTV, Episcenter). Campaign silence starts 5 Dec 00:00 local, and polls usually appear 1 to 3 Dec. If one shows FOR below 50% among decided respondents, it is a fresh fact for a second submission.

Draft: `submissions/20261128_slovenia-for/note.txt` (about 3,200 characters) plus `poll_vs_result.csv`. **Not yet reviewed.**

### B (turnout at least 50%): direction not yet known, my estimate P(yes) ≈ 0.40 before early-voting data

Base rates from DVK, election-night or final:

| Vote | Early voting, 3 days | Final turnout | Final / early |
|---|---|---|---|
| Water act, Jul 2021 | n/a | 46.46 | |
| Government act, Nov 2022 | 66,341 = 3.91% | 41.83 | 10.70 |
| Consultative, Jun 2024 (held with the EU election) | 58,981 = 3.7% | (concurrent election) | n/a |
| ZDPIDU, May 2025 | 23,102 = 1.36% | 25.99 | 19.11 |
| ZPPKŽ, Nov 2025 (98 early stations) | 35,730 = 2.11% | 41.08 | 19.47 |
| ZPPre-B plus 3, Oct 2026 (99 early stations) | 75,401 = 4.44% | 54.80 | 12.34 |
| **ZIURS, Dec 2026 (99 early stations, 4 addresses changed)** | **published 2 to 4 Dec** | ? | |

Other data:
- Daily early-voting counts, Oct 2026: day 1 21,277 (1.25%), days 1 and 2 49,989 (2.94%), day 3 25,412 (1.49%). Nov 2025: day 1 9,308 (0.55% of all voters), days 1 and 2 22,433, day 3 13,297.
- Stated intention to vote: Episcenter before 11 Oct had more than 58% "certainly vote", and actual turnout was 54.80. Ninamedia for ZIURS (16 to 18 Nov) has 59.3% certainly and 21.3% probably. The two are different pollsters, so the comparison is weak and does not go into a note on its own.
- Against high turnout: this is a single question, held in December, one week after the 29 Nov mayoral runoffs in 45 municipalities (Ljubljana, Maribor and Koper among them). All legislative referendums from 2015 to 2025 had turnout of 46.5% or less. The 54.8% in Oct 2026 was probably the highest referendum turnout since the 2003 EU and NATO votes (about 60%). This is my own inference from the history in DVK's press materials. DVK does not say it, so it does not go into a note.
- For high turnout: polarisation between the coalition and the left opposition is the same as in October, the unions are campaigning, and the subject (VAT on food, the social cap) is concrete.

**Decision rule for the early-voting signal** (P3 = DVK's three-day early-voting share of all eligible voters):
- P3 ≥ 4.70% (about 79,800 voters or more): even the lowest multiple (10.70) gives 50.3% or more. Submit **YES**.
- P3 4.05 to 4.70%: the October 2026 multiple gives 50 to 58%, but the 2022 multiple falls below 50. Lean YES. Submit only if the reviewer passes it.
- P3 2.60 to 4.05%: the October multiple gives 32 to 50%, but the 2025 multiples are above 50. Lean NO. Submit only if the reviewer passes it, and frame it on the October 2026 analogue (same station network, latest vote, comparable polarisation).
- P3 ≤ 2.55% (about 43,300 voters or fewer): even the highest multiple (19.47) gives 49.6% or less. Submit **NO**.
- Early read after day 1 (published about 2 Dec): October 2026 day 1 was 1.25%, Nov 2025 day 1 was 0.55%. A ZIURS day 1 of 1.25% or more points to an October-like turnout. Do not submit on day 1 alone; wait for the three-day total.

Draft template: `submissions/20261128_slovenia-turnout/note.txt` (placeholders) plus `early_vs_final_turnout.csv` (last row to be filled in). **Not ready.**

## What to watch before the cutoff (2026-12-05 18:00 UTC)

| When (local CET = UTC+1) | What | Where |
|---|---|---|
| Wed 2 Dec, morning | DVK "PODATKI O VOLILNI UDELEŽBI NA PREDČASNEM GLASOVANJU (1. DAN)" | https://www.dvk-rs.si/aktualno/ (the October 2026 items were dated the day after each voting day; the day-3 item went up 9 Oct at 09:22 UTC according to N1) |
| Thu 3 Dec | day 2 plus the two-day total | same |
| **Fri 4 Dec, morning** | **day 3 plus the three-day total (P3)**: fill in the template and apply the decision rule | same; copies also in STA, N1, RTV |
| About 1 to 3 Dec | new polls (Valicon, Mediana for RTV or Delo, Episcenter, Ninamedia final) | 24ur.com, rtvslo.si, delo.si, siol.net |
| About 30 Nov to 2 Dec | DVK press conference materials (`Novinarska_konferenca_*_ZIURS_gradivo_za_novinarje.doc`): postal-vote requests and number of polling stations. Low value. | ZIURS page on dvk-rs.si |

Polling-day figures (11:00, 16:00, results) all arrive after the cutoff and cannot be used.

Fill-in for B: `{E1},{E2},{E3d}` daily counts, `{E3}` total, `{P3}` percent; LOW = P3 × 10.70, MID = P3 × 12.34, HIGH = P3 × 19.47; the direction follows the rule above.

## Sources (all read 2026-11-28; raw copies in sources/)

- DVK final result of the 11 Oct 2026 referendums (29 Oct): dvk_news_oct11_final_retrieved20261128.html
- DVK early voting Oct 2026, days 1, 2 and 3: dvk_oct2026_early_day{1,2,3}_retrieved20261128.html
- DVK turnout by 11:00 and 16:00 on 11 Oct 2026, with historical comparison (Nov 2025 final 41.08; May 2025 25.99; Nov 2022 41.83; Jul 2021 46.46): dvk_oct2026_turnout{11h,16h}_retrieved20261128.html
- DVK early voting Nov 2025 day 1, with the history for May 2025, June 2024 and November 2022: dvk_nov2025_early_day1_with_history_retrieved20261128.html
- DVK record of the ZDPIDU result (27 May 2025): dvk_zapisnik_ZDPIDU_may2025.docx
- DVK early-voting station lists, October 2026 and ZIURS: dvk_early_stations_{OKT2026,ZIURS}.xlsx (99 stations each)
- DVK press materials, 17 Nov 2025 (98 early stations, turnout history): dvk_press_17112025_ZPPKZ.doc
- DVK ZIURS page and electorate count: dvk_ziurs_page_*.html, dvk_news_ziurs_voters_*.html
- N1, 9 Oct 2026, three-day early-voting total: n1_20261009_early_total.html
- Mediana/24ur, 26 Sep 2026: 24ur_20260926_mediana_oct_refs.html
- Episcenter/Info360 via STA/N1, 7 Oct 2026: n1_20261007_episcenter_oct_refs.html
- Ninamedia/Dnevnik via Večer, 25 Nov 2026: vecer_20261125_ninamedia_ziurs.html
- Siol poll comparison, 25 Nov 2026: siol_20261125_poll_comparison.html
- zanima.me on the polling miss at ZPPKŽ, 24 Nov 2025: zanima_20251124_poll_miss_zppkz.html
- Not saved: N1 6 Nov 2026 (opposition calls for NO); RTV 11 Jun 2026 (Svoboda, Levica, SD and Vesna join the ZPPre-B signature drive).

Could not fetch: volitve.dvk-rs.si (Cloudflare challenge; not bypassed) and uradni-list.si (expired TLS certificate).

## Result

| submission id | time (UTC) | verdict | reason | reward | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

## 主会话决定（2026-11-28 01:20 UTC，会话 A）
- 市场 A（FOR > 50%）草稿暂不送评审：核心是 11-25 的两份民调（开市前已公开、奖池已被领约 1.9），加 10 月民调误差校准，按 2026-11-28 改过的 D1 封顶规则（按信息判重复）大概率封顶 6。等 12-01 至 12-03 有新民调再考虑。
- 市场 B（投票率 ≥ 50%）：一次性定时任务 12-04 08:13 UTC 读 DVK 三天提前投票合计，按上面的决策规则走。

## Fast-lane sweep 2026-11-29 (market A, session A): none
- Need a record published after the last claim (2026-11-27 19:30 UTC). Checked RTV referendumi-2026 section, RTV/N1/siol Slovenia listings, DVK aktualno (latest item 30 Oct), web search for Mediana/Ninamedia/Valicon/Episcenter/Delo polls. Nothing on ZIURS after 2026-11-27 16:07 CET (RTV 801527, SVIZ posters). Weekend of 29 Nov mayoral runoffs; media quiet.
- Closest: IJEK "Utrip družbe" November poll on Svet24, published 2026-11-27 09:25 CET (08:25 UTC): 42.1 for / 41.3 against / 14.6 don't know (October IJEK: 55.8 / 29.3). Points No (an NSi-close institute's FOR lead fell from 26.5 to 0.8 points), but freshness_check = STALE (before the claims). Fieldwork dates and sample not stated in the article.
- Watch next: polls 1-3 Dec (Mediana/24ur, Ninamedia final, Valicon), DVK early-voting releases 2-4 Dec.
