# FOMC 12-09 反对票

研究：2026-11-26 18:05–19:30 UTC，会话 B 研究 agent（chill-miner-2）。原始网页都存在 `sources/`，脚本在 `scripts/`，中间表 `dissent_table.csv`、`persistence.csv`、`persistence_classified.csv`。

## 市场信息（从 markets/latest.json 抄）

- 问题：Will the FOMC's Dec 9, 2026 policy statement list at least one dissenting vote?
- 地址：0x94a46dbc0e0a16e7177b792062b3786d94983179
- 类别 / tier：controls（Macro and rates）/ A
- 证据截止 (evidenceCutoffAt, UTC)：2026-12-08T18:00:00Z；closesAt 2026-12-09T18:00Z
- 当前 yes 赔率：0.361937（快照 20261126T1803Z）
- 判定奖池：18.648144 / 20（pots.csv 2026-11-26 18:09Z）。已被领走 1.351856：Monyet 2026-11-25T21:31:16Z（known_facts.md）
- 唯一裁决来源 (dataSources)：https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm 、https://www.federalreserve.gov/newsevents/pressreleases.htm
- 裁决标准原文：

> "Yes": Wins if the official FOMC policy statement released strictly after 2026-11-24T09:55:33.574Z and at or before 2026-12-10T02:00:00.000Z for the December 9, 2026 meeting explicitly records one or more dissenting votes — i.e., the statement's vote tally is not unanimous and names at least one member who voted against the monetary policy action.
> "No": Wins if the official FOMC policy statement released strictly after 2026-11-24T09:55:33.574Z and at or before 2026-12-10T02:00:00.000Z for the December 9, 2026 meeting records a unanimous vote with no dissenting members named.
> Clarifications: The source of record is the official Federal Reserve press release of the December 9, 2026 FOMC policy statement, as published on the Federal Reserve's newsevents/pressreleases page or the FOMC calendars page. The vote count and any named dissenters appearing in that statement are the basis for resolution.

注意：2026-06 起声明格式变了，只写 "approved ... by a 10 – 2 vote" 和反对者，不再列赞成者名单（`sources/statements/monetary20260617a.txt` 起）。反对者仍会点名，裁决不受影响。

## 提交前检查（本 agent 没有运行，按指令不跑 `npm run evidence`）

- [ ] entry-state
- [ ] list --market（我们账户在本市场还没有提交记录：`submissions/20261127_fomc-dissent/` 原为空）
- [ ] limits
- [ ] claim

## (a) 2026 年票委（12 人）

出处：10 月会议纪要 Committee Policy Actions 和 Attendance（https://www.federalreserve.gov/monetarypolicy/fomcminutes20261028.htm ，2026-11-18 14:00 ET 发布；`sources/minutes_oct2026.txt` 第 355–373 行）：

- 理事 7 人：Kevin Warsh（主席）、Philip N. Jefferson（副主席）、Michelle W. Bowman（监管副主席）、Michael S. Barr、Lisa D. Cook、Jerome H. Powell、Christopher J. Waller
- 储备银行 5 人：John C. Williams（纽约，委员会副主席）、Beth M. Hammack（克利夫兰）、Neel Kashkari（明尼阿波利斯）、Lorie K. Logan（达拉斯）、Anna Paulson（费城）
- 候补：Barkin、Daly、Goolsbee、Sushmita Shukla、Cheryl L. Venable
- 9 月 SEP 有 18 位参与者提交（`sources/sep_20260916.txt` 第 454 行 "Eighteen participants submitted information in conjunction with the September 15–16, 2026, meeting"）。

10 月 28 日投票："Voting for this action: Kevin Warsh, John C. Williams, Michael S. Barr, Michelle W. Bowman, Philip N. Jefferson, Neel Kashkari, Lorie K. Logan, Anna Paulson, Jerome H. Powell, and Christopher J. Waller. Voting against this action: Lisa D. Cook and Beth M. Hammack, who preferred to raise the target range ... by 1/4 percentage point"（纪要）。声明原文核对：https://www.federalreserve.gov/newsevents/pressreleases/monetary20261028a.htm（10–2，背景已核实）。

2026 年利率路径（声明）：1、3、4、6、7 月维持 3.5–3.75%；9-16 加息 25bp 至 3.75–4%（12–0）；10-28 维持（10–2）。

## (b) 每位票委最近一次表态

开市（2026-11-24 09:55 UTC）之后，**没有任何票委发表过货币政策讲话**。唯一一篇是 Bowman 2026-11-25 的预录视频（银行监管，全文没有利率内容；`sources/board_speeches/bowman20261125a.txt`）。美联储日程 11-26（感恩节）、11-27 没有理事活动（`sources/json_calendar.json`）。静默期按 FOMC 对外沟通规定从会议前第二个周六开始，即 2026-11-28（本次没在官网上另行核实规定原文）。储备银行网站上 5 位行长最近的讲话都在开市前（见下表）。所以"开市后讲话"这个方向（new_directions.md 第 15 条）**没有料**。

| 票委 | 最近讲话（日期，链接） | 原话 | 读法 |
|---|---|---|---|
| Waller | 2026-11-10 04:00 ET，https://www.federalreserve.gov/newsevents/speech/waller20261110a.htm | "even if, as I expect, the monthly rate of inflation improves in October, I am leaning toward supporting an increase in our policy rate of 25 basis points at the FOMC's December meeting." / "if the October CPI inflation data ... with core CPI inflation around 0.3 percent or even higher—then a stronger policy move may be needed. In that case, I believe a 50 basis point hike in the policy rate should be considered at the December meeting. Hiking only 25 basis points would put our credibility at risk, a risk I am not eager to take." | 至少 +25；条件满足时倾向 +50。BLS 10 月核心 CPI 环比 +0.3%（2026-11-10 08:30 ET，https://www.bls.gov/news.release/cpi.nr0.htm ，WebFetch 读取；curl 被 403）。条件已满足。Reuters 11-10 已报道（WebSearch），forecaster 应该有 |
| Cook | 2026-11-20，https://www.federalreserve.gov/newsevents/speech/cook20261120a.htm | "I dissented from that decision. I preferred to raise the target range another 1/4 percentage point." / "I am skeptical that September's single 1/4 point rate increase will be enough to change the path of inflation. The number and magnitude of future adjustments should be informed by observations of the economy's reaction to our policy actions." | 鹰派；没说 12 月要 +50 |
| Hammack | 2026-11-17，https://www.clevelandfed.org/collections/speeches/2026/sp-20261117-lessons-from-a-burning-river | 讲国债市场运作，没有利率立场 | 最近立场只有 10 月反对票 |
| Logan | 2026-11-10，https://www.dallasfed.org/news/speeches/logan/2026/lkl261110 | "It remains clear to me, given the current outlook, that the FOMC needs to implement at least two more 25-basis-point rate increases. The exact pace of increases could depend on the near-term economic and financial environment. It may be possible to move more rapidly this winter than the FOMC has moved so far this fall." | 鹰派，暗示可快于每次 25 |
| Kashkari | 2026-11-18 FinRegLab AI 座谈（只有视频页）；最近文字是 2026-07-31 "Statement on My FOMC Dissent"（https://www.minneapolisfed.org/article/2026/statement-on-my-fomc-dissent） | — | 7 月投反对（要加息），10 月投赞成 |
| Paulson | 2026-11-10 和 11-19，https://www.philadelphiafed.org/the-economy/monetary-policy/261110-81st-annual-field-meeting-capstone-speech | "Skipping a meeting is a matter of pace, not direction. There is likely more work to do. But I prefer to tighten gradually when conditions allow." / "For now, further gradual tightening seems appropriate." | 支持渐进加息 |
| Williams | 2026-11-23（开市前一天），https://www.newyorkfed.org/newsevents/speeches/2026/wil261123 | "There is still work to do to get that done." | 中性偏鹰，没给具体幅度 |
| Bowman | 2026-11-10，https://www.federalreserve.gov/newsevents/speech/bowman20261110a.htm | "the benefit of additional policy tightening has to be carefully weighed against its costs for interest-rate-sensitive sectors." / "Before our next meeting in December, we will receive the PCE inflation report for October and the employment report for November." | 最偏鸽；2024-09、2025-07 都投过反对票 |
| Jefferson | 2026-11-13，https://www.federalreserve.gov/newsevents/speech/jefferson20261113a.htm | "I see the trajectory of inflation as providing the more important signal for determining the appropriate stance of monetary policy." | 中性 |
| Barr | 2026-09-29，https://www.federalreserve.gov/newsevents/speech/barr20260929a.htm | "we need to recalibrate policy to get us in a better position" | 支持 9 月加息 |
| Warsh | 2026-11-16 开场白（AI 生产率，没有利率内容） | — | Reuters 说他不给利率路径指引 |
| Powell | 2026-05-31 后没有讲话 | — | — |

## (c) 10 月纪要和贴现率纪要

**10 月 27–28 日纪要**（2026-11-18 14:00 ET，开市前；`sources/minutes_oct2026.txt` 第 338–342 行）：
- "most participants expressed support for maintaining the target range"；"A few participants ... viewed the decision as a close call."
- "Some participants favored an increase of 25 basis points in the target range at this meeting"；"A few participants who favored an increase ... indicated that they could have supported no change ... provided that it was clearly understood by market participants that further tightening was likely."
- "almost all participants judged that ... further action to raise the target range ... broadly consistent with the September Summary of Economic Projections—would likely be appropriate"
- "A couple of participants noted that an increase of more than 25 basis points could warrant consideration at the next meeting if incoming inflation data were unfavorable."
- 公开市场操作室调查：中位数参与者预计 12 月加息一次，2027 年 3 月再加一次。

**贴现率纪要**（2026-11-24 14:00 EST = 19:00 UTC，开市后；https://www.federalreserve.gov/newsevents/pressreleases/monetary20261124a.htm ，PDF https://www.federalreserve.gov/newsevents/pressreleases/files/monetary20261124a1.pdf ，`sources/discount_minutes_20261124a1.txt`）：
- 10-19：Richmond、Atlanta、Kansas City、Dallas（10-08 投票）和 New York、Philadelphia、San Francisco（10-15）要求维持 4%；Boston、Cleveland、Chicago、St. Louis、Minneapolis（10-15）要求升到 4.25%。
- 10-28：Atlanta 维持（10-22）；Boston、Cleveland、Chicago、St. Louis、Minneapolis（10-15）加上 Richmond、Kansas City、Dallas（10-22）要求 4.25%，共 8 家。
- 票委所在银行：Cleveland、Minneapolis、Dallas 要求加息；New York、Philadelphia 维持。Kashkari 和 Logan 所在银行要求加息，但他们本人 10 月投了维持。
- 理事会投票：10-28 七位理事全部赞成维持 4%（Cook 也在内，这只是贴现率表决，和她 FOMC 的反对票不同）。

## 开市后出现的一手记录（哪些可能已被交过）

| 时间 UTC | 记录 | 内容 | 判断 |
|---|---|---|---|
| 11-24 19:00 | 贴现率纪要 | 见上 | known_facts 推断为 Monyet（把握中） |
| 11-25 12:25 | Bowman 讲话 | 银行监管，没有利率内容 | 无关 |
| 11-25 13:30 | BEA 10 月个人收入和支出（https://www.bea.gov/news/2026/personal-income-and-outlays-october-2026 ，`sources/data/bea_pio_oct2026.txt`） | PCE 物价环比 +0.3%，核心 +0.3%；同比 3.8%，核心 3.3%（纪要里员工估计 9 月核心是 3.1%） | 新闻广泛报道；可能就是 Monyet 那条 |
| 11-25 19:00 | 褐皮书（https://www.federalreserve.gov/monetarypolicy/beigebook202611-summary.htm ，`sources/rb/beigesum.txt`） | "Eight of the twelve Federal Reserve Districts reported growth in the slight to moderate range, while four Districts reported no change. Consumer spending was little changed"；物价 "increased moderately overall" | 离 Monyet 领奖（21:31）只差 2.5 小时，时间上最吻合 |

结论：Monyet 那条是贴现率纪要、PCE 和褐皮书中的一条，看不出是哪条。三条都是人人可见的新数据，**都不要再交**。

## (d) 历史基准率（脚本 `scripts/dissent_table.py`、`persistence.py`、`classify.py`；数据 = 64 份带投票的声明，其中 62 份是例会）

来源：https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm（2021–2026 的 48 份）、fomchistorical2019.htm 和 fomchistorical2020.htm（21 份，剔除 4 份没有投票的：2019-10-11、2020-03-23、2020-03-31、2020-08-27，2025-08-22 也是没有投票的框架声明）。原文在 `sources/statements/`。

- 2019–2026 共 62 次例会，19 次有反对票。
- 会议层面：N 有反对票时，N+1 也有反对票的是 9/18；N 一致时是 10/43。
- 12 月会议：2019–2025 七次里 2 次有反对票（2024-12 Hammack；2025-12 Miran、Goolsbee、Schmid）。
- 2026 年 7 次会议中 5 次有反对票；2025–2026 年 15 次中 10 次。
- **个人层面（按 N+1 的决定是否就是反对者要的动作分类）**：N 的反对者在 N+1 仍有投票权的有 28 例。
  - 委员会在 N+1 采纳了他要的利率动作：**0/11 再投反对票**（Bullard 2019-07、2019-10；George 和 Rosengren 2019-12；Bullard 2022-05；Bowman 2024-11；Waller 和 Bowman 2025-09；Hammack、Kashkari、Logan 2026-09）
  - 没采纳：**10/12 再投反对票**（George 和 Rosengren 2019-09、2019-10；Miran 五次；Schmid 2025-12；没再反对的是 George 2022-07、Waller 2026-03）
  - 非利率反对（前瞻指引、缩表、宽松倾向措辞）：0/5
  - 会议层面：N 的所有利率反对者都在 N+1 得到想要的动作，这样的 N+1 有 6 次，其中 2 次仍有反对票，都来自上一次没投反对的人（2019-07 George 和 Rosengren；2025-09 Miran）。
- **加息会议**：2019–2026 共 12 次（2022 年 7 次、2023 年 4 次、2026-09），10 次一致；2 次反对都是在争幅度（2022-03 Bullard 要 +50；2022-06 George 要 +50 而不是 +75）。

## 9 月 SEP 点阵图算术（`sources/sep_fomcprojtabl20260916.htm` 图 2，按单元格解析）

2026 年底中点：4.375% 有 4 人，4.125% 有 12 人，3.875% 有 2 人（共 18 人）。9 月加息后中点是 3.875%，10 月维持，12 月是 2026 年最后一次会议。所以 4 人的路径要 12 月 +50 才能达到，12 人对应 +25，2 人对应不动。12-4-2 这个分布在 9 月已被媒体报道（WebSearch：thestandard.com.hk、kitco 等，"16 of those officials expect to hike rates this year while two see rates holding steady"）。

## 候选事实

1. **个人层面基准率：反对者要的动作被采纳后 0/11 再反对；加息会议 10/12 一致**（方向 No，前提是 12 月加息 25bp）。
   - 出处：62 份例会声明（federalreserve.gov），算法和每一行都在 CSV 里。数据是开市前的，计算是我们自己做的。媒体搜索没找到同样的统计。
   - 新颖度 D1 自评 **6–7**：一手记录上做的计算，别处没见过；但输入是公开声明，forecaster 可能已经凭直觉想到"10 月的反对者满意了就不会再反对"。另外会议层面的口径（2/6）接近市场价 36%，对"至少一票"的增量信息有限。
   - 草稿：`submissions/20261127_fomc-dissent/note.txt` + `fomc_dissent_2019_2026.csv`。
2. **9 月 SEP：10 月维持之后，18 人中 4 人的年底路径要 12 月 +50，2 人要不动**（方向 Yes）。
   - 出处：https://www.federalreserve.gov/monetarypolicy/fomcprojtabl20260916.htm 图 2。
   - D1 自评 **5–6**：12-4-2 的分布 9 月已被报道，只多了一步算术；而且 SEP 就挂在裁决来源 fomccalendars 页面上。
3. **Waller 的 +50 条件已满足**（核心 CPI 环比 +0.3%，加上开市后的核心 PCE +0.3%）（方向 Yes）。
   - 出处：Waller 11-10 讲话、BLS 11-10、BEA 11-25。
   - D1 自评 **4–5**：Waller 的条件和 CPI 都在 11-10 被 Reuters 报道；PCE 是人人可见的新数据，可能已被交。
4. **褐皮书 11-25：4 个辖区没有增长，消费基本不变**（方向：给鸽派反对加息提供依据，偏 Yes，但很弱）。D1 **3**，可能就是 Monyet 那条。
5. 贴现率纪要（8 家银行要求加息）：已被领奖（推断），D1 **2**。

**方向冲突**：候选 1 偏 No，候选 2、3 偏 Yes。一个市场只押一个方向。按我的粗算：12 月加息 25bp 的概率约 85%，此时有反对票的概率约 35%（Waller 要 +50、鸽派要不动）；维持约 10%，此时约 95%；+50 约 5%，此时约 60%。合计 Yes 约 0.42，和市场的 0.36 差别不大。只有候选 1 有机会达到 D1 7，所以按指令只写了它的草稿（方向 No）。评审若给 D1 < 7，建议这个市场先不交，等下面的信号。

## 选定提交

草稿：`submissions/20261127_fomc-dissent/note.txt`（英文，2,284 字符）；附件 `submissions/20261127_fomc-dissent/fomc_dissent_2019_2026.csv`（A 段 28 例逐例分类，B 段 12 次加息会议，每行带两份声明的链接）。共 3 项：note + fomccalendars 链接 + CSV。

## 接下来的一手信号

| 时间（UTC） | 来源 URL | 看什么 | 指向 |
|---|---|---|---|
| 11-27 全天（静默期前最后一天） | https://www.federalreserve.gov/json/ne-speeches.json ；各行长讲话页：https://www.clevelandfed.org/collections/speeches 、https://www.dallasfed.org/news/speeches/logan 、https://www.minneapolisfed.org/people/neel-kashkari 、https://www.philadelphiafed.org/our-people/anna-paulson 、https://www.newyorkfed.org/newsevents/speeches | 有票委突然发讲话或声明，明说 12 月要 +50 / 要不动 / 支持 +25 | 说要 +50 或不动 → Yes；Waller 或 Logan 说"+25 就可以" → No |
| 11-28 – 12-10 | — | 静默期，不会有政策讲话 | — |
| 12-01 15:00 | Bowman 在众议院金融服务委员会作证（审慎监管机构监督）https://financialservices.house.gov/ ，书面证词会挂在 federalreserve.gov/newsevents/testimony.htm | 问答里是否被问到利率（静默期内通常不答） | 她表示对加息有保留 → Yes |
| 12-04 13:30 | BLS 11 月就业报告 https://www.bls.gov/news.release/empsit.nr0.htm（curl 被 403，用 WebFetch） | 非农、失业率。Bowman 点名要看这份 | 很强 → 鹰派要 +50 的压力↑（Yes）；很弱 → 鸽派反对加息（Yes）；中间 → +25 一致（No）。人人可见，抢不到 |
| 12-02、12-08 | BEA 日程只有县级 GDP 和 10 月贸易数据（https://www.bea.gov/news/schedule） | 影响小 | — |
| 12-09 19:00 | https://www.federalreserve.gov/newsevents/pressreleases.htm（json：https://www.federalreserve.gov/json/ne-press.json） | 声明里的 "by a X – Y vote" 和 "Voting against" | 裁决本身（证据截止 12-08 18:00，用不上） |
| 12-10 13:30 | BLS 11 月 CPI | 在会议之后，和本市场无关 | — |

另外：12 月会议的贴现率纪要要到 2027 年 1 月才发布，用不上。11 月下旬没有 FOMC 纪要。

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

## 来源清单（都在 `sources/`，读取时间 2026-11-26 18:07–19:20 UTC）

- federalreserve.gov：`monetarypolicy_fomccalendars.htm`、`fomchistorical2019.htm`、`fomchistorical2020.htm`、`statements/*.htm|txt`（64 份带投票的声明 + 5 份没有投票的）、`monetarypolicy_fomcminutes20261028.htm`（`minutes_oct2026.txt`）、`newsevents_pressreleases_monetary20261124a.htm` 和 `discount_minutes_20261124a1.pdf|txt`、`discount_minutes_20261013a1.pdf`、`sep_fomcprojtabl20260916.htm|pdf`、`json_ne-press.json`、`json_ne-speeches.json`、`json_calendar.json`、`board_speeches/*`（Bowman 11-25、11-10；Cook 11-20、9-30；Jefferson 11-19、11-13；Waller 11-10、9-03；Barr 9-29；Warsh 11-16）、`rb/beige.htm`、`rb/beigesum.htm`
- 储备银行：`rb/williams1123`、`rb/paulson1110`、`rb/paulson1119`、`rb/hammack1117`、`rb/logan1110`、`rb/logan1113`、`rb/logan_dissent0731`、`rb/kashkari_profile`
- BEA：`data/bea_pio_oct2026.htm|txt`、`data/pi1026.pdf|txt`、`data/bea_schedule.htm|txt`
- BLS（WebFetch，没存原件）：10 月 CPI 环比，总体 +0.4%，核心 +0.3%，2026-11-10 08:30 ET 发布；因为 2025 年 10 月停摆没有采集数据，这次没有同比。11 月就业报告 2026-12-04 08:30 ET。

## 主会话决定（会话 B，2026-11-26 18:35 UTC）

草稿 `submissions/20261127_fomc-dissent/note.txt`（基准率：反对者诉求被采纳后再反对 0/11）**不送评审、不交**：
- 核心数据是 2019–2026 年的 FOMC 声明，全部在开市前公开，按评审标准 D1 封顶 6；strategy.md "2026-11-26 晚的校准"：D1 封顶 6 的稿子 3 交 3 都判 duplicate。
- 会议层面的信号弱（反对者全部如愿后，下次仍有反对 2/6，接近市场 0.36），研究 agent 自估 P(Yes) ≈ 0.42，方向优势小。
- 保留草稿。只有出现开市后的新一手记录（11-27 票委讲话、12-01 Bowman 作证被问到利率）时才重新考虑，方向以新记录为准。

## 冷门一手来源扫描（会话B 2026-11-27）

扫描时间 2026-11-27 05:49–06:05 UTC（子 agent，没有跑 `npm run evidence`，没有提交）。robots.txt：federalreserve.gov 没有 robots.txt（返回 404 页面）；clevelandfed、dallasfed、minneapolisfed、philadelphiafed、newyorkfed、financialservices.house.gov 的 robots.txt 都不禁止下面用到的路径（Dallas 和 Minneapolis 只禁 `/api/`、搜索页等）；banking.senate.gov 连 robots.txt 都返回 403，没有再碰。原件存在 `sources/cold/`。

**票委名单（一手页面核实）**：https://www.federalreserve.gov/monetarypolicy/fomc.htm （curl 200，05:49:23 UTC）"2026 Committee Members"：Warsh（主席）、Williams（纽约，副主席）、Barr、Bowman、Cook、Hammack（克利夫兰）、Jefferson、Kashkari（明尼阿波利斯）、Logan（达拉斯）、Paulson（费城）、Powell、Waller；候补 Barkin、Daly、Goolsbee、Shukla（纽约第一副行长）、Venable（亚特兰大临时行长）。和 10 月纪要一致。

**静默期（一手规定核实）**：https://www.federalreserve.gov/monetarypolicy/files/FOMC_ExtCommunicationParticipants.pdf （200，05:52:09 UTC；2026-01-27 重新确认）第 7 条："The blackout period will begin at 12:00 a.m. Eastern Time the second Saturday before a meeting and end at 11:59 p.m. Eastern Time the day after a meeting." 会议 12-08（周二）开始 → 静默期 **2026-11-28 00:00 ET = 05:00 UTC** 开始，到 12-10 23:59 ET。规定里没有国会作证的例外条款。

**开市后有没有新的票委讲话**（05:49 UTC）：`json/ne-speeches.json` 最新一条仍是 Bowman 11-25（银行监管）；`json/calendar.json` 11-26 之后只有 Bowman 12-01 作证；克利夫兰（最新 Hammack 11-17）、达拉斯（Logan 11-13）、明尼阿波利斯（Kashkari 11-18 视频，文章最新 7-31）、费城（Paulson 11-19）、纽约（Williams 11-23）都没有新稿；四家储备银行 sitemap 的 lastmod 也没有 11-24 以后的行长页面。Waller 11-17（支付）和 11-20（大学生比赛开场白）全文没有利率立场，只有一句 "On December 8, my 18 FOMC colleagues and I will each present our view"。

| 来源网址 | curl 结果和时间（UTC） | 能给出什么事实、对准哪条裁决标准 | 为什么别人大概没读过 | 何时有数据（"进行中"时段） | 监视建议 | 预计 D1 |
|---|---|---|---|---|---|---|
| 费城联储 PIES 2026 Q4 https://www.philadelphiafed.org/surveys-and-data/regional-economic-analysis/pies-2026-q4 ；PDF https://www.philadelphiafed.org/-/media/FRBP/Assets/Surveys-And-Data/PIES/2026/piesQ426.pdf | HTML 200 text/html 05:52:13；PDF 200 application/pdf 05:54:05。纯 HTML，不用 JS | 11-25 发布（开市后），调查 11-09–11-19。企业 10 年通胀预期中位数 3.0→**3.5**（此前连续三季 3.0）；预期人均薪酬 3.4→**4.3**（"highest level in three years"）；过去一年自身售价 2.4→3.4。票委 Paulson 11-10 讲话原话："I would want to act more quickly if inflation expectations drift up, if wage pressures build, or if underlying inflation moves higher. Right now, that's not what I'm seeing. Long-term expectations are well anchored, and wage pressures have been limited." → 她点名的三个"加快"条件里两个在她自己辖区的调查里出现。对准"声明点名至少一位反对者"：票委想要的节奏和委员会的决定不同，才会有反对票 → 偏 **Yes** | 地区性企业调查，季度发布，不是头条数据；11-27 05:5x WebSearch 只搜到 Q3（8-26）版本，搜不到 Q4，说明还没被转载；把它和 Paulson 的条件句连起来需要读两份文件 | 已出（一次性）。下一期 2027-02-24 | 不用监视。已写草稿 `submissions/20261127_fomc-dissent/note_cold.txt` + `piesQ426.pdf`，**没送评审、没交** | **7**（开市后、冷门、有连接）；但 D2 影响力存疑：Paulson 一贯是"渐进"派，10 月贴现率纪要里费城联储要求维持 4%（见上文 (c)），一家地区调查（均值 8.9% 说明样本噪声大）很难把她推到反对票 |
| 美联储作证 JSON https://www.federalreserve.gov/json/ne-testimony.json ；预期文稿地址 https://www.federalreserve.gov/newsevents/testimony/bowman20261201a.htm ；众议院听证页 https://financialservices.house.gov/calendar/eventsingle.aspx?EventID=411254 | JSON 200 05:49:22（最新一条仍是 7-14 Warsh）；文稿 404 05:52:16（还没挂）；听证页 200 05:52:48，只有标题 "Oversight of Prudential Regulators"、12-01 10:00 ET、直播链接，没有证人和文件 | 12-01 Bowman（票委，最偏鸽，2024-09、2025-07 投过反对）书面证词。若证词或问答提到利率、通胀、"additional policy tightening" 的保留 → 偏 Yes；若明说支持委员会路径 → 偏 No | 监管听证，财经媒体只报监管内容；书面证词全文少有人读到利率段 | **进行中 12-01 15:00–约 18:30 UTC**（书面证词通常 10:00 ET 前后挂出） | 12-01 13:00–19:00 UTC 每 10 分钟查 `ne-testimony.json` 是否出现 `"d": "12/1/2026` 条目，出现后取 `l` 字段页面，搜 "monetary policy"、"policy rate"、"basis points"、"tightening"、"inflation"；同时每 30 分钟查听证页是否出现 `.pdf` 证人文件链接。问答只有直播（JS/视频，判定程序打不开；官方逐字稿要几个月后上 govinfo），不当来源 | 证词里有利率内容：7–8；没有（大概率，静默期内而且是监管听证）：0 |
| 美联储讲话 JSON https://www.federalreserve.gov/json/ne-speeches.json + 5 家票委储备银行讲话页（https://www.clevelandfed.org/collections/speeches 、https://www.dallasfed.org/news/speeches/logan 、https://www.minneapolisfed.org/people/neel-kashkari 、https://www.philadelphiafed.org/the-economy/speeches-anna-paulson 、https://www.newyorkfed.org/newsevents/speeches ） | 全部 200（05:49–05:50） | 静默期前最后一天（11-27 ET）若有票委讲话、"Statement on…"、文章 → 直接给出 12 月偏好 | 感恩节次日几乎没人盯 | **进行中 11-27 全天到 11-28 05:00 UTC**；之后静默期内不会有政策内容 | 到 11-28 05:00 UTC 为止每 30 分钟：JSON 第一条的 `d` 是否晚于 `11/25/2026 7:25:00 AM`；储备银行页第一条日期是否晚于上面记录的日期。信号文字："December"、"basis points"、"50"、"pause"、"dissent"。之后停 | 有政策内容：8；目前没有 |
| 储备银行 sitemap（lastmod）https://www.clevelandfed.org/sitemap.xml 、https://www.philadelphiafed.org/sitemap.xml 、https://www.minneapolisfed.org/sitemap.xml | 200 application/xml（05:50:45–49） | 不是事实本身，是发现新页面的工具：按 lastmod 找开市后新挂的行长页面或本行调查 | — | 同上 | 可以替代逐页轮询：每 30 分钟筛 lastmod ≥ 当天、URL 含 speeches / hammack / kashkari / paulson / statement | — |

### 查过、放弃的来源

- **贴现率会议纪要**：发布规律（`json/ne-press.json`）是覆盖到下一次 FOMC 的会议，约 4 周后发；10-19/10-28 那批 11-24 已发（推断被 Monyet 领走），下一批（11 月和 12-09 的会议）按 2025-12-10 那批 2026-01-06 才发的先例，要到 2027 年 1 月。截止前没有新的。
- **理事会投票记录** https://www.federalreserve.gov/aboutthefed/boardvotes.htm （200）：只有银行申请、监管规则投票，没有货币政策内容。
- **Board meetings 页**：`aboutthefed/boardmeetings.htm` 404；理事会公开会议议程与利率无关。
- **达拉斯联储截尾均值 PCE** https://www.dallasfed.org/research/pce 、**纽约联储 MCT** https://www.newyorkfed.org/research/policy/mct ：curl 200 但数值靠 JS 渲染，纯文本里没有数字，判定程序读不到；而且是 11-25 PCE 的派生数，算"已在市场上的数据的新算法"。
- **克利夫兰联储通胀临近预测** https://www.clevelandfed.org/indicators-and-data/inflation-nowcasting ：sitemap lastmod 11-10；页面靠 JS；投资者普遍看；对"有没有反对票"只是间接。
- **克利夫兰联储 CEO 通胀预期调查**（press release 2026-11-16）：开市前，不算冷门新事实。
- **费城联储 NBOS 11 月**（11-24，`sources/cold/nbos-2026-11.htm`）：开市后、冷门，但只有扩散指数（prices paid 上升、wage and benefit costs 高位），不如 PIES 能直接对上 Paulson 的条件句；而且和 PIES 是同一个"费城企业价格压力"的事实，一个市场不该拆成两条。
- **众议院 12-02 听证** "The Future of Financial Services"（EventID 411250）：页面没有证人，看不出有美联储官员。
- **参议院银行委员会**：robots.txt 返回 403，按规矩不抓。
- **docs.house.gov 委员会文件库**：要 JS（返回 "JavaScript is required"），判定程序打不开。
- **Waller 11-17、11-20 讲话**：开市前，且没有利率立场。

### 结论

- 现在唯一够冷、又在开市后出现的事实是 PIES Q4 + Paulson 条件句（草稿 `note_cold.txt`，方向 Yes）。D1 预计 7，但 D2 弱，P(Yes) 改动估计 < 0.05。是否送评审由主会话决定；注意之前的基准率草稿方向是 No（没交，方向未锁定）。
- 剩下的就是 11-27 当天（静默期前）和 12-01 Bowman 书面证词两个窗口。

## 2026-11-27 06:10 UTC 冷门稿评审：DROP 6.0（会话 B）

- 草稿 `submissions/20261127_fomc-dissent/note_cold.txt`（费城联储 PIES 2026 Q4 + Paulson 11-10 "加快"条件，偏 Yes）。评审 D1 7 / D2 3 / D3 7.5 / D4 5 / D5 7.5，加权 6.0，duplicate 约 20%。
- 卡在 D2：地区企业调查 → 票委想更快 → 和委员会决定不同，隔两步推断；Paulson 2026 年 7 次会议全投赞成；市场已预期 12 月加 25bp，她"加快"最自然是支持加息，不是反对。PIES 10 年中位数按 0.5 跳，2025 Q4 曾是 4.0 后回落；密歇根和 SPF 预期没同步上行。G1 有一处小错（"collected mostly after her remarks" 无出处）。
- 不交，留作备用（如改，按评审 7 条修改）。不锁方向：继续等 11-28 05:00Z 静默期前的讲话、12-01 Bowman 书面证词（watch_b_handover.py 盯 Fed JSON）。
- 评审独立估计 Yes 约 45%（主要来自 Waller 的加 50bp 条件，和这条证据无关）——之后找事实可从 Waller 的条件入手：他列的条件对应的一手数据在开市后有没有新读数。

- 会话B 2026-11-28 00:30 UTC（静默期 11-28 开始前最后检查）：ne-speeches.json（200，81,794 字节）最新仍是 Bowman 11-25（银行监管）；克利夫兰、达拉斯、明尼阿波利斯、费城、纽约五家讲话页都没有 11-24～11-28 日期的新稿。11-26、11-27 没有任何票委谈利率 → 开市后讲话这个方向确定没料，不写稿。

- 2026-11-28 22:30 UTC 扫描（subagent）：ne-speeches.json 最新仍 Bowman 11-25，ne-press.json 最新 11-25 监管门槛，ne-testimony.json 无 12-01 条目；克利夫兰、达拉斯、明尼阿波利斯、费城、纽约讲话页无 11-26～11-29 日期。静默期前无新票委言论，无可交记录，不写稿。

## 2026-11-29 coverage (session B agent)

- P(Yes) ≈ 0.50，**SKIP**，不写稿。
- 情景粗算：加 25bp（约 75%）时 Waller（11-10 "Hiking only 25 basis points would put our credibility at risk"，核心 CPI +0.3 条件已满足）、Logan、Cook 要更多，Bowman 偏鸽，至少一票反对约 0.55–0.65；加 50（约 15%）约 0.5；不动（约 10%）约 0.95。另一面：2019–2026 加息会议 10/12 一致，反对者诉求被采纳后 0/11 再反对。两边抵消，落在 0.45–0.6，到不了 60% 也到不了 40%。之前研究 agent 0.42、评审 0.45。
- 静默期 11-28 05:00 UTC 已开始；剩下唯一窗口是 12-01 Bowman 书面证词（监管听证）和 12-04 非农。
