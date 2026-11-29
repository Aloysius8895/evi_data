# Golden Globes 2027: "Fjord" in Best Motion Picture - Drama

Research by a session A subagent, 2026-11-28, about 01:00 to 01:45 UTC. Not submitted.

## Source check (strategy.md item 4)

- **Source**: the Golden Globes' own nominee database (goldenglobes.com `/film/<slug>/` pages plus the nomination and film sitemaps). It is the resolution source's own site. robots.txt allows everything (`Disallow:` empty).
- **Why others probably haven't read it**: pundits quote "Palme winners do well at the Globes" from memory. Nobody seems to have published the rate split by voting body (0/10 at the 79th-80th, 8/18 at the 81st-83rd) or the 4/5 rate for Cannes top-prize dramas.
- **Can the judge open it?** Yes. The film pages are server-rendered HTML and the sitemaps are XML (no JS, no login).
- **What forecasters already have, and how much this moves it**: they know it won the Palme, the Gotham Best Feature snub (it was ineligible as a non-US production), the 5 EFA nominations, and the divided reviews. The base rate (about 71-80% for Drama) is well above the 0.46 yes price, so it could move the market by 0.1 or more. The weak point is novelty: it is a calculation on public data.

## Market information (copied from tracking/.markets_poll.json)

- Question: Will "Fjord" be nominated for Best Motion Picture - Drama at the Golden Globes Dec 7, 2026 nominations announcement, per goldenglobes.com?
- Address: 0xb1469a81604d3ba252d641f30559745e021426df
- Category / tier: niche_communities / B, wave 2
- Evidence cutoff: 2026-12-06T13:00:00Z; closes 2026-12-07T12:00:00Z
- Yes odds: 0.456 (poll snapshot)
- dataSources: https://goldenglobes.com , https://goldenglobes.com/nominations/
- resolutionCriteria (verbatim):

> Resolution criteria:
> - "Yes": Wins if the film "Fjord" appears on the official list of nominees for Best Motion Picture – Drama at the 84th Annual Golden Globes, as published on goldenglobes.com strictly after 2026-11-27T16:17:03.434Z and at or before 2026-12-07T20:00:00.000Z.
> - "No": Wins if the official 84th Annual Golden Globes nominations are published on goldenglobes.com strictly after 2026-11-27T16:17:03.434Z and at or before 2026-12-07T20:00:00.000Z, and "Fjord" does not appear among the nominees for Best Motion Picture – Drama.
>
> Clarifications:
> - The nominations are scheduled to be announced on December 7, 2026 at 5:00 a.m. PST (13:00 UTC); if the announcement is delayed beyond 2026-12-07T20:00:00.000Z or is not published on goldenglobes.com within the window, neither condition above is satisfied.

## Pre-submission checks

- [x] entry-state (2026-11-28 ~00:50 UTC): canSubmit true, remainingOnMarket 3, judgementPotRemaining 20000000 (nothing paid out yet), strikes 0
- [ ] list --market (main session)
- [ ] limits (main session)
- [ ] claim (main session; I did not claim)

## What "Fjord" is

- Directed by Cristian Mungiu. Stars Sebastian Stan and Renate Reinsve. A Romanian-Norwegian family drama set in a Norwegian village. Neon distributes it in the US.
- Won the Palme d'Or and the FIPRESCI prize (Cannes, May 2026).
- North American release 2026-10-09 (TheWrap, 2026-06-24). That puts it inside the 84th qualifying year, Jan 1 - Dec 31, 2026.
- Language: a significant amount of English, plus Norwegian, Romanian and Swedish. It is eligible for the Oscars' international feature award (Awards Radar 2026-07-01, citing Variety), and Romania selected it as its Oscar entry (Screen Daily, Sept 2026).
- Metacritic: 78, from 45 critic reviews (page read 2026-11-28). Reviews called it "divisive" (The Playlist, AP).
- Gotham Awards nominations (Oct 27): left out of Best Feature because the rules require a US production. Whether it was nominated for International Feature is **unconfirmed** (the search summary said it wasn't; the Gotham website hasn't been checked).
- European Film Awards nominations (Nov 14-16): 5 (Film, Director, Screenwriter, Actor Stan, Actress Reinsve). Third most, behind Fatherland (11) and La Bola Negra (10).

## 84th rules (sources/gg84_rules_2026-08-03.pdf / .txt)

- Qualifying year: Jan 1 - Dec 31, 2026, with a 7-day run in one of 7 US metro areas.
- Non-English Language category: more than 50% of the dialogue in a language other than English. The Eligibility Committee decides the split.
- Item iv: films entered for Non-English Language "may also be submitted in other motion picture categories (including Best Motion Picture – Drama, ...)".
- The studio picks the categories when it enters (drama vs musical/comedy). Submission deadline was 2026-10-30. Submission lists are **not public**.
- Nomination ballot: "up to (i) six nominees" per motion picture category, so 6 Drama slots.

## Candidate facts

1. **(Drafted) Cannes top prize to Globes Best Picture backtest, from goldenglobes.com.** Points to Yes.
   - Palme winners at the 81st-83rd: 3/3 got Best Picture nominations (Anatomy D, Anora M/C, It Was Just an Accident D).
   - Palme or Grand Prix dramas at the 81st-83rd: 4/5 got Drama nominations (All We Imagine as Light did not). Laplace estimate 71%.
   - Break between voting bodies: Non-English nominees who also got a Best Picture nomination: 79th 0/5, 80th 0/5, 81st 3/6, 82nd 1/6, 83rd 4/6.
   - Data: `submissions/20261128_golden-globes-fjord/cannes_top_prize_vs_globes_best_picture.csv`. Raw pages: `sources/gg_film/`, `sources/gg_film2/`, `sources/nom_urls.txt` (8,838 nomination URLs), `sources/film_urls.txt` (2,745), `sources/gg_nominations.html` (83rd list).
   - Novelty risk: the reviewer may cap D1 at 6 as "a new calculation on data already on the market".
2. **Critics Choice nominations, Fri 2026-12-04** (Awards Radar citing a CCA press release). This is the last major precursor before the cutoff. A new primary fact either way. Template below.
3. **NYFCC and NBR winners** (early December; NBR announced Dec 3 in 2025). Usually only Best Film / International Film matter. Watch them.

Not used: prediction-market odds and pundit predictions. Metacritic 78 does not separate the hits from the misses (All We Imagine as Light missed with very high reviews), so it was not used.

## My estimate

- Base rate 71-80%. Adjusted down for the divided reviews, the unknown 2026 Drama field, and Neon possibly splitting its push across several films: **about 0.60 Yes** (market 0.46). Direction Yes.

## Watch before the cutoff (2026-12-06 13:00 UTC)

| Event | Time | URL | Use |
|---|---|---|---|
| Gotham Awards ceremony | 2026-11-30 (evening ET) | https://thegotham.org/ | Fjord isn't nominated, so it's only background |
| Critics Choice film nominations | 2026-12-04 (usually morning PT) | https://www.criticschoice.com/ | The most important one: Best Picture (10 slots) |
| NBR winners | early Dec, date TBA (2025: Dec 3) | https://nationalboardofreview.org/ | Top 10 / International film lists |
| NYFCC winners | early Dec, date TBA | https://www.nyfcc.com/ | Best Film / International Film |

Fill-in templates (second or third fact; must be a new fact, same direction Yes, or abstain if the facts point to No):

```
1) Fact: On 2026-12-04 the Critics Choice Association announced its film nominations; "Fjord" is [IS / IS NOT] among the [N] Best Picture nominees ([list]). It received [k] nominations in total ([categories]).
2) Source: Critics Choice Association, published 2026-12-04 [time UTC], read [time]. <URL of the official release>
3) Relevance: Golden Globes Drama nominations are published 2026-12-07. Of the 6 Drama nominees at the 83rd Globes, [x] were Critics Choice Best Picture nominees the same season (backtest table attached). That points toward [Yes/No].
4) Working: 81st-83rd: Drama nominees who were CCA Best Picture nominees = [a]/18; CCA Best Picture nominees classed as drama that missed the Globes Drama list = [b]/[c]. Rows in the attached CSV.
```
(Before sending, build the CCA 29th-31st Best Picture vs Globes Drama table from criticschoice.com and goldenglobes.com. Not done yet: the CCA archive pages weren't read in this session.)

```
1) Fact: The National Board of Review / New York Film Critics Circle announced its 2026 awards on 2026-12-0[x]; "Fjord" [won X / is on the Top 10 Films list / is on the Top International Films list / is absent].
2) Source: <official URL>, published [date time], read [time].
3) Relevance: ...
4) Working: ...
```

## Drafted submission

- Note: `submissions/20261128_golden-globes-fjord/note.txt` (about 5,000 characters)
- Attachment: `submissions/20261128_golden-globes-fjord/cannes_top_prize_vs_globes_best_picture.csv` (13 rows, one source URL per row)
- Not yet reviewed (evidence-reviewer has not been run).

## Results

| Submission id | Time (UTC) | verdict | reason | reward | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

## 评审第 1 轮（2026-11-28 01:15 UTC，evidence-reviewer，Opus）：DROP，6.0（D1 6, D2 5, D3 7, D4 5, D5 7）
- G1 有 4 处错：Grand Prix 那句（Stars at Noon 零提名）、8,838 应为 8,784、2,745 应为 2,680、规则日期是 "Last Updated July 30, 2026"。
- DROP 理由：在人人知道的提名名单上算基准率，样本 3–5 部；和 Fjord 自身弱信号冲突。
- 反证：Gotham 2026 零提名（International Feature 10 部里没有它）；口碑分化（NPR 10-09 "remarkably divisive"，FOX19 "fails to make an impact"）；首周末约 12.8 万美元、4 家影院。评审独立判断 Yes 约 48%。
- 替代：Critics Choice 12-04 提名（一手新闻稿）、NBR、NYFCC；事先做 CCA 29th–31st Best Picture 对金球 Drama 的命中表。一次性定时任务 12-04 17:13 UTC 检查。
