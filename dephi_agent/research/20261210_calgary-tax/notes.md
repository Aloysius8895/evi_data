# 卡尔加里 2027 物业税增幅 ≤ 10.0%（会话 B）

研究 agent（chill-miner-2 派出），2026-11-28 01:40–02:10 UTC。原始资料在 `sources/`，文件名带 UTC 读取时间。

## 市场信息（抄自 market.json）

- 问题：Will Calgary City Council approve a 2027 municipal property tax revenue increase from existing properties of ≤10.0% by Dec 11, 2026 07:00 UTC, per the City's budget release?
- 地址：0xa0dc997ab509a48819f3920c4d35f010e8bd17c8
- 类别 / tier：cities_local / B，wave 2
- 证据截止 (evidenceCutoffAt, UTC)：2026-12-10T07:00:00Z；关闭 2026-12-11T07:00:00Z（= 12-11 00:00 MST）
- 当前 yes 赔率：0.358
- dataSources：calgary.ca/our-finances/2027-budget.html、CBC Calgary、Global News Calgary、pub-calgary.escribemeetings.com
- 裁决标准原文：

> "Yes": Wins if Calgary City Council formally approves a 2027 municipal property tax revenue increase from existing properties of 10.0% or less, as confirmed by the City of Calgary's official budget release, strictly after 2026-11-27T16:41:17.164Z and at or before 2026-12-11T07:00:00.000Z.
> "No": Wins if, by 2026-12-11T07:00:00.000Z, Calgary City Council has not approved a 2027 municipal property tax revenue increase from existing properties within the window, or has approved an increase greater than 10.0%, as confirmed by the City of Calgary's official budget release.
> Clarifications: "Municipal property tax revenue increase from existing properties" refers to the percentage change in total municipal property tax revenue attributable to existing (not newly added) properties for 2027, as stated in the City of Calgary's approved 2027–2030 Budget. The proposed figure entering deliberations is 15%; council may amend it before the final vote.

口径要点：看的是**全市整体**（所有物业类型合计）、**来自现有物业**的市政物业税收入增幅，以 12 月批准的预算为准。不是"典型住宅"的税单涨幅（典型住宅受估值下降、非住宅→住宅 0.25% 税负转移影响，会不同），也不是来年 4 月税率条例里的最终数（2026 年那次 12 月批 1.6%、4 月条例变 1.2%，4 月的变化在窗口外）。

## 奖池情况（tracking/pots.csv、pot_drops.csv）

- 17:11 UTC 开市时 20.00；已被领 2 笔：**oneupped 1.284049**（18:05–18:22 UTC）和**未知 1.096875**（19:47–20:04 UTC）。剩 17.619076（截至 01:50 UTC）。
- 两笔都只占奖池约 6%，说明是 forecaster 大致已有的东西。推断（把握低）：15% 提案本身和逐年 15/10/7.7/6、Tyers 要 0% 方案、Farkas"起点不是终点"、7 月 8-7 投票、去年 3.6→1.6 的先例、约 69 条修正案。**这些都别再交。**

## 来源关（strategy.md 第 4 条）

| 来源 | 为什么别人大概没读 | 判定程序能否打开 |
|---|---|---|
| eScribe 日程 API（`MeetingsCalendarView.aspx/GetCalendarMeetings`，POST JSON） | 要自己构造 POST；列出每天会议新挂的文件标题（Summary of Proceedings、修正案、行政答复） | 能（JSON，curl 直接 200） |
| eScribe 会议 HTML（Meeting.aspx） | 冷门 | 能（200） |
| eScribe PDF（FileStream.ashx：每日 Summary of Proceedings、预算书、修正案） | 最冷门、最有价值 | **不能**：Cloudflare 浏览器验证，curl/WebFetch/普通 headless Chromium 都 403（见下"条款问题"） |
| data.calgary.ca 数据集 nnnm-9sfh（2027–2030 Budget） | 很少人看；批准后 budget_status 可能改 | 能（Socrata API） |
| LiveWire Calgary（本地独立媒体，robots 允许） | 比 Global 细，每日复盘 | 能 |
| CBC | robots.txt 禁 `Anthropic-ai`、`Claude-Web` | **不抓**（遵守规则） |

### 条款问题（要主会话/用户定）

- calgary.ca 的 Terms of Use（https://www.calgary.ca/info-requests/terms-of-use.html ，01:57 UTC 读）原文："No derivative use of the Site or its contents or any use of data mining, robots, or similar data-gathering and extraction tools is permitted."，并限非商业个人使用。本次只单页读取了几页（2027-budget、ward-1 votes、条款页），**之后别对 calgary.ca 做脚本化轮询**，要看就人工或低频单页读。
- eScribe（pub-calgary.escribemeetings.com）robots.txt 只禁 PetalBot；但 PDF 有 Cloudflare 验证。按 CLAUDE.md"反爬功能只用在条款允许抓取的站点"，City 条款不允许 robots，所以**我没用 Scrapling 的 solve-cloudflare / stealth 去绕**。日程 API 和会议 HTML 是直接 200 的，低频读取问题较小，但严格说也是 City 内容，频率要克制（建议 ≥ 15 分钟一次，只在开会时段）。
- 结果：每日 Summary of Proceedings（Day 2–5 已挂：379217、379255、379294、379297）和预算书 PDF（377372）**我没读到**。

## 任务 1：提案和时间表

- 提案：2027 年"现有物业市政物业税收入"+15%（calgary.ca 2027-budget 页 01:43 UTC 读，页面写 "The proposed budget requires a 15 per cent increase in municipal property tax revenue from existing properties in 2027"；City 新闻稿 2026-11-10 同）。后三年 10%、7.7%、6%（Global News 2026-11-10、11-23）。典型住宅（估值 2026 $706,000 → 2027 $688,000）市政税 $229 → $266/月（+$37），加水和垃圾 +$16，合计 +$53/月。
- 规模：2027 运营预算约 60 亿加元，四年资本 210 亿（新资本 130 亿）。物业税（含 levies）占运营收入 49%。
- **1 个百分点 ≈ 2,800 万加元**："Calgary's budget supplies the yardstick: every $28 million in spending equals one per cent on the property tax."（Haultain Research 2026-11-21，引用预算书；预算书 PDF 我没能核对原文，用前要人工核）。旁证：2026 年 $50M 投资收入把 3.6% 压到约 1.6%（≈ $25M/pp，2026 基数）；Tyers 2026 年的 0% 修正案要 $41M 把 1.64% 压到 0（≈ $25M/pp）。
- 时间表（eScribe 日程 API，01:50 UTC 读，副本 `sources/escribe_calendar_Nov-Dec_20261128T0150Z.json`）：
  - 预算议题挂在 **Regular Meeting of Council 2026-11-10**（Id 92e1e45e-2fd7-4165-b332-06c1ea477848），item 9.3.1 "2027-2030 Budget – Investing for the future, C2026-0802"，会议时段写到 **2026-12-31 23:55**（占位，意味着可以拖到年底）。
  - Day 1 = 11-10（提交预算）；Day 2–6 = 11-23 至 11-27（公众听证，260+ 人报名）；Day 2–5 Summary of Proceedings 已挂，**Day 6（11-27）01:50 UTC 时还没挂**。
  - **下一段：Regular Meeting of Council 2026-11-30 09:30 – 2026-12-04 23:55 MST**（Id 9b336bb6-dd8f-4c3a-8151-b546c166f5dd），还没有议程和文件。
  - 同期日历上还有 Community Development Committee 12-01（只挂了一份 Meeting Notice 379238，可能是改期/取消通知，没法读）、Infrastructure and Planning Committee 12-02–03（已挂议程）、Executive Committee 12-07、Intergovernmental Affairs 12-11。
  - 流程（LiveWire 11-23）：听证结束 → 两轮向行政部门提问（每人每轮 5 分钟）→ 修正案辩论（当时 69 条，Global 11-23 说"nearly 70"）→ 最终表决。
- 先例时长：2025 年同一届议会 11-24 开听证、12-01（第 6 天）开始辩修正案、12-03/04 表决（8 天）。今年 11-30 那周开始辩修正案，**最可能 12-02 至 12-04 表决**，窗口内。"窗口内没批"这条 No 路径概率约 5%（拖过 12-10 MST 晚的情形）。

## 任务 2：开市后（2026-11-27 16:41 UTC 之后）的会议记录

- 11-27（Day 6，周五）：听证继续；LiveWire 11-27 23:35 UTC：下午因一位妥瑞症发言者暂停 1 小时以上（和税率无关）。当天新挂的只有 8 份公众发言材料（379356–379368 等）。
- 11-30 会议：无议程、无文件（01:50 UTC）。
- City newsroom RSS（02:00 UTC 读）：11-23 以后没有预算相关新闻稿。
- Global News Calgary RSS：开市后无新的预算报道（最近一篇是 11-27 01:13 UTC 的 Foothills Fieldhouse，开市前）。
- 结论：**开市后到现在还没有新的、和数字有关的一手记录。** 真正的新事实会在 11-30 起出现。

## 任务 3：历史和议会构成

详表 `history_proposed_vs_approved.csv`。

| 年 | 提案 | 批准 | 变化 | 终表决 | 主要手段 |
|---|---|---|---|---|---|
| 2024 调整（2023-11-22） | 7.8% | 7.8% | ≈0（"Nearly every amendment was defeated"） | 9-6 | 无 |
| 2025 调整（2024-11-22） | 3.6% | 3.6% | 0 | 9-6 | 储备金付新项目，不动税率 |
| 2026 调整（2025-12-03/04，Farkas 新议会第一次） | 3.6% | 1.6%（Global 1.64%） | **−2.0 pp（−55%）** | 12-3 | $50M 投资收入；取消 1% 税负转移；Tyers 0% 修正案（$41M）5-10 否决 |
| 2027（本次） | 15.0% | ? | 需 ≤ −5.0 pp | ? | ? |

- 2022 年四年预算（2022-11-25 通过 10-5）的提案和批准数没核实。
- 议会：2025-10 选举后"almost entirely new council"（Clark 原话，LiveWire 2026-09-02），市长 Jeromy Farkas，14 名议员。
- **7 月 28 日闭门会后 8-7 投票**让行政部门按 15/12.5/9/6 做预算（LiveWire 2026-09-02；Haultain 2026-11-21 说 Farkas 不在 7 票反对者里）。未经约束的部门需求合计 20.2%（泄露文件）。
- 立场（都在开市前公开）：
  - Farkas：11-10 "starting point, not the final word"；11-23 "about a four to five per cent tax increase that's required to be able to keep the lights on"；"some level of property tax increase will be required"；早先说"committed ... to bring a lower tax increase overall between the city and the province as was delivered last year"（CTV，搜索摘要，未读原文）。2025 年他公开定过"减半"目标并做到。
  - 想压低的：Tyers（W1，要 0% 方案）、McLean（W13，"this is why we're looking at double-digit tax hikes"）、Chabot（W10，"above what's been typical, but below the actual need"）、Johnston（W14，"we as a council prioritize it to get it down to five per cent, to get it down to three per cent"）、Jamieson、Wyness（2025 年投反对）。
  - 偏投资的：Atkinson（W7，副市长，说 0% "irresponsible and reckless"）、Clark（W9，"not kick the can"，但也在提加钱修正案）、Dhaliwal、Pantazopoulos。
  - 加钱的修正案也在路上：Westside 康乐中心扩建、Inglewood 泳池延寿（Clark，$0.2–1M）、警察运营 +19%/资本 +73% 的请求。

## 任务 4：过线要多少钱

- 门槛：15.0% → 10.0%，要减 5.0 pp。按 $28M/pp：**约 $140M 的 2027 年税收需求**（削支出、用投资收入或储备金、推迟项目都算，只要批准预算里的"现有物业税收入增幅"降下来）。
- 对照：2026 年全部手段合计约 $50M（2 pp）。要过线，规模得是去年的约 2.8 倍。
- 一次性手段（投资收入、储备金）只降 2027，会把缺口推到 2028（2028 已提 10%）；四年预算里议会能看到这一点，可能限制用一次性钱的意愿。
- 粗估路径：再用一次 ~$50M 投资收入（−1.8 pp → 13.2%），还要 ~$90M 实打实的削减/推迟才到 10%。
- 反向：每加 $2.8M 的新支出修正案抬 0.1 pp。

## 任务 5：候选事实、方向、概率

当前**没有** D1 ≥ 7 的事实。现有能写的都是开市前的数据（D1 封顶 6）：

| # | 事实 | 时间 | 方向 | D1 估计 | 备注 |
|---|---|---|---|---|---|
| 1 | $28M/pp → 过线需 ~$140M，是 2026 年 $50M 的 2.8 倍 | 输入全在开市前 | No | 6 | 开市前数据上的计算；Haultain 11-21 已公开 yardstick |
| 2 | 历次调整的"提案 → 批准"变化：0、0、−2.0 pp，从没减过 5 pp | 开市前 | No | 5–6 | 基准率，很可能已被领（1.10 那笔？） |
| 3 | eScribe 日程：11-30 至 12-04 排了会，预算议题占位到 12-31 | 日程 API 01:50 UTC 读；创建时间不明 | 时间路径（弱 No） | 5 | "人人都知道的日程"，影响小 |
| 4 | Day 6 Summary of Proceedings（11-27） | 未挂 | ? | 7 | 读不到（Cloudflare） |
| 5 | 11-30 起：行政部门对"0% 方案"的答复、修正案列表、中途累计税率（"council has whittled to X%"）、投资收入/储备金动议表决 | 将出现 | 视结果 | 7–8 | **主要机会**，赛跑型 |
| 6 | 终表决结果 | 预计 12-02 至 12-04 | 决定性 | 8+ | 最先交的拿钱 |

**方向和概率**：P(Yes) ≈ **0.33**（区间 0.25–0.45），和市场 0.358 差不多，略偏 No。
- 偏 No：需要 ~$140M，规模是去年的 2.8 倍；7 月 8-7 多数（含市长）亲自定了 15% 的框；历次调整最多只减 2 pp；警察、交通、基建赤字（$55B）压力；加钱修正案同时在提；一次性钱只会把缺口推到 2028。
- 偏 Yes：市长说"起点不是终点"、"4–5% 才是维持运转"，去年定"减半"就做到了（−55%）；Johnston 等把 15% 说成"unconstrained"、要"prioritize it down"；"个位数"是很自然的政治落点（9.x%）；听证 260+ 人主要讲负担。
- 没有决定性信息之前不提交。**先不押方向**，等 11-30 起的第一批表决结果再锁定。

## 任务 6：草稿

**没写**。没有 D1 ≥ 7 且能明显改概率的事实。

## 任务 7：监视方案

时区：卡尔加里 MST = UTC−7。议会通常 09:30 MST（16:30 UTC）开会，常开到 21:30 MST（04:30 UTC 次日）以后。

| 什么 | URL | 什么时候 | 怎么读 |
|---|---|---|---|
| eScribe 日程 API（新文件标题） | POST `https://pub-calgary.escribemeetings.com/MeetingsCalendarView.aspx/GetCalendarMeetings`，body `{"calendarStartDate":"2026-11-27","calendarEndDate":"2026-12-12"}`，Content-Type application/json | 11-30 起每天 16:00–06:00 UTC，每 15 分钟一次；其余时段 1 小时一次 | 盯 Id 9b336bb6（11-30 会）和 92e1e45e（预算主议题）的 `MeetingDocumentLink` 新标题："Day N Summary of Proceedings"、"Amendment"、"Administration Response"、"Revised"、"Minutes"。标题本身就是带时间的事实；正文 PDF 读不到 |
| 11-30 会议议程 | https://pub-calgary.escribemeetings.com/Meeting.aspx?Id=9b336bb6-dd8f-4c3a-8151-b546c166f5dd&Agenda=Agenda&lang=English | 同上 | 议程一出就看有没有修正案清单 |
| 预算主议题（会后纪要） | https://pub-calgary.escribemeetings.com/Meeting.aspx?Id=92e1e45e-2fd7-4165-b332-06c1ea477848&Agenda=PostMinutes&lang=English | 表决后 | 纪要 HTML 里有逐条表决（"Vote"、"Vote Result"） |
| 直播 | https://video.isilive.ca/calgary/live.html （Calgary.ca/WatchLive） | 开会时 | 人工看，主持人宣布"the tax rate now stands at X%"时记下时间 |
| LiveWire RSS | https://livewirecalgary.com/feed/ | 每 15–30 分钟 | 每日 recap、"whittled to X%" |
| Global News Calgary RSS | https://globalnews.ca/calgary/feed/ | 每 15–30 分钟 | 同上（Global 是 dataSource，forecaster 也会读，赛跑） |
| City newsroom RSS | https://newsroom.calgary.ca/feed/ （robots crawl-delay 5） | 表决当天 | "Council approves 2027–2030 Budget" 新闻稿 = 裁决里的"official budget release" |
| calgary.ca 2027-budget 页 | https://www.calgary.ca/our-finances/2027-budget.html | 表决后人工看一次（条款不许脚本轮询） | 第 8 步"Council approves"状态、"15 per cent"那句是否改成批准数 |
| Open Data | https://data.calgary.ca/api/views/nnnm-9sfh.json 的 `rowsUpdatedAt`（现为 1794324377 ≈ 11-10） | 每小时 | 批准后可能更新 budget_status（可能在截止后才改） |

读数怎么判：
- **指向 Yes**：议会通过大额投资收入/储备金动议（> $50M）；"全面削减 X%"类动议通过；行政部门给出可行的削减清单且被采纳；中途累计税率 ≤ 11% 且后面只剩小额加钱修正案。
- **指向 No**：Tyers 类大幅削减修正案被否；累计税率在辩论过半时仍 ≥ 12%；加钱修正案（Westside、警察、交通）通过；市长公开接受两位数。
- **按 $28M/pp 换算**：每条通过的修正案金额 ÷ 28 = pp，记一个累计账，交的时候第一句写"截至 <时间> 已通过修正案合计 $X M，按预算书 $28M/pp 把 15.0% 降到 Y%"（前提是能核对预算书原文）。

## 提交前检查

- [ ] entry-state / list / limits / claim：主会话做（本 agent 不跑 `npm run evidence`）。

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

## 扫描 2026-11-28 22:20 UTC（chill-miner-2 子 agent）

- 要找 11-27 20:04 UTC（最后一次领奖）之后的一手记录。eScribe 日程 API 读 1 次：11-27（Day 6）只有 8 份公众发言材料，**Day 6 Summary of Proceedings 仍没挂**；11-30 会议还没有议程和文件。City newsroom RSS：11-27 以后没有预算新闻稿。LiveWire RSS：最新的预算稿是 11-27 23:35 UTC 的妥瑞症发言者那篇，和税率无关。Global RSS：11-28 02:59 UTC 同一件事，也和税率无关。WebSearch 也没有修正案或表决的报道。
- 结论：**没有新记录，不写草稿。** P(Yes) 仍约 0.33，没有一方到 60%。
- 快交工具包放在 `fast_submit/`（fill.py 不联网，由人工读到官方新闻稿后把数字作为参数传进去）。`--test` 用 2026 年的新闻稿（1.6%）跑：SEND YES，1,622 字符。

## 2026-11-29 coverage (session B agent)

- P(Yes) = 0.35，方向 **No**。核心记录：calgary.ca 2027 Budget 页（11-29 05:45 UTC 单次人工读取）仍写 "The proposed budget requires a 15 per cent increase ..."；City Newsroom 2026 预算新闻稿（2025-12-03 17:34 MST = 12-04 00:34 UTC，11-29 05:46 UTC 读，robots 允许、crawl-delay 5）："reduced from the proposed 3.6 per cent to 1.6 per cent"，即本届议会上次只减 2.0 pt；到 10.0% 要减 5.0 pt，是上次的 2.5 倍。
- 草稿：`submissions/20261129_calgary-tax/note_cov.txt`。没碰 eScribe（Cloudflare）。
- 为什么：议会 11-30 起才辩修正案；在出现中途累计税率之前，最强的一手记录就是提案 15% 和本届议会上次的减幅。风险：市长说 4–5% 才是"维持运转"、去年减了 55%，个位数是自然的政治落点；所以 P(Yes) 取 0.35 而不是更低。11-30 起若出现大额投资收入或削减动议通过，方向可能被推翻，交之前主会话看一眼新闻室 RSS。
