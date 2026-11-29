# ARC Prize 2026 ARC-AGI-3：Yi-Chia Chen @ Fields Model 私有榜第一？

研究时间：2026-11-26 17:10–17:35 UTC（本机时区 UTC+8，文件名日期按北京时间 11-27）。做法：engineering/research（一手来源、逐条引用）。

## 市场信息（从 markets/latest.json 抄）

- 问题：Will "Yi-Chia Chen @ Fields Model" rank 1st on the ARC-AGI-3 Kaggle final private leaderboard (ARC Prize 2026), announced Dec 4, 2026?
- 地址：0xa96dc716066329d666f3c50e6d8f71c701347296
- 类别 / tier：niche_communities / B
- 证据截止：2026-12-02T18:00:00Z；关闭 2026-12-03T18:00:00Z
- yes 赔率：0.478648（快照）；判定奖池剩 17.822963 / 20（tracking/summary.md；已领 2.177037：Erine 0.939777、JadedOne 0.700951、newtd 0.536309，内容不明）
- dataSources：https://www.kaggle.com/competitions/arc-prize-2026-arc-agi-3/leaderboard ；https://arcprize.org/competitions/2026
- 裁决标准原文：

```
Resolution criteria:
- "Yes": Wins if the ARC Prize 2026 final private leaderboard for the ARC-AGI-3 Kaggle competition, published strictly after 2026-11-24T09:09:23.537Z and at or before 2026-12-04T23:00:00.000Z, shows the team entry named "Yi-Chia Chen @ Fields Model" ranked 1st.
- "No": Wins if the ARC Prize 2026 final private leaderboard for the ARC-AGI-3 Kaggle competition, published strictly after 2026-11-24T09:09:23.537Z and at or before 2026-12-04T23:00:00.000Z, shows any team other than "Yi-Chia Chen @ Fields Model" ranked 1st.

Clarifications:
- The final private leaderboard is the definitive ranking used to determine winners per competition rules; the public leaderboard is not used for settlement. If a team is disqualified after initially ranking 1st, the next eligible team at rank 1 is used.

Corrected Nov 26, 2026: the end of the settlement window was moved from 2026-12-04T02:00:00.000Z to 2026-12-04T23:00:00.000Z so that it covers the time the official result is published. The on-chain metadata keeps the original text.
```

## 提交前检查（主会话做；本 agent 未运行 npm run evidence）

- [ ] `npm run evidence -- entry-state --market 0xa96dc716066329d666f3c50e6d8f71c701347296`
- [ ] `npm run evidence -- list --market 0xa96dc716066329d666f3c50e6d8f71c701347296`
- [ ] `npm run evidence -- limits`
- [ ] `npm run evidence -- claim --market 0xa96dc716066329d666f3c50e6d8f71c701347296 --note "Yi-Chia Chen tech report: repeat runs of both selected ARC-AGI-3 finals (74.55 / 75.32 means, min 71.07 > Tufa 70.24)"`

## 一手事实（全部已亲自读原文；副本在 sources/）

### A. Kaggle 比赛页面（2026-11-26 17:16–17:24 UTC，Scrapling 普通 fetch，未登录）

- 公开榜（`sources/kaggle_public_lb_20261126.md`）：横幅 "The competition has ended. The private leaderboard will become available after the results are verified." 以及 "This leaderboard is calculated with approximately 50% of the test data. The final results will be based on the other 50%, so the final standings may be different." 列表标题 "Prize Contenders"，共 4,926 队。

| 名次 | 队伍 | 公开分 | 提交次数 | 最后提交 |
|---|---|---|---|---|
| 1 | Yi-Chia Chen @ Fields Model | 75.56 | 50 | 24d |
| 2 | Tufa Labs | 70.24 | 180 | 24d |
| 3 | NVARC3 | 60.95 | 81 | 24d |
| 4 | xz | 58.59 | 16 | 25d |
| 5 | Team Turducken | 56.02 | 218 | 24d |

  第 1 和第 2 差 5.32；第 3 落后 14.61，基本只剩两队之争。

- Data 页（`sources/kaggle_data_20261126.md`）："Competition evaluation uses a separate, private set of 110 games that your agent has never seen. Half of these are used for the Public Leaderboard score, and the other half for the Private Leaderboard score." → 公开榜 55 局，私有榜另 55 局。
- Overview（`sources/kaggle_overview_20261126.md`）：时间表 10-26 报名和合队截止，**11-02 最终提交截止**，**12-04 公布获奖者**。"In line with the spirit of the competition, participants eligible for a prize will be removed from the competition if they do not open source their solutions."
- Rules（`sources/kaggle_rules_20261126.md`）：
  - "b. You may select up to two (2) Final Submissions for judging."
  - §7 Determining Winners："The potential winner(s) are determined solely by the leaderboard ranking on the Private Leaderboard, subject to compliance with these Rules." "In the event a potential winner is disqualified for any reason, the Submission that received the next highest score rank will be chosen as the potential winner."
  - §8e："A disqualified Participant may be removed from the Competition leaderboard, at Kaggle's sole discretion."
  - 获奖许可：CC-BY 4.0；"Submissions are required to have open source system, open source model, and open source weights/parameters"（OSI 清单），但 "In the event that input data or pretrained models with an incompatible license are used ... you do not need to grant an open source license"。
  - **排名和领奖资格**：私有榜是排名本身；领奖要合规。开源不合格时规则写的是 "removed from the competition"，Kaggle "may" 从榜上移除。裁决标准说被取消资格就顺延。所以"没开源"会通过移除或顺延影响本市场，但本队已开源（见 C）。
- arcprize.org/competitions/2026（dataSource）："Participants must open source their solutions before receiving official private evaluation scores."；"Results will be announced December 4, 2026."；papers due 11-08。arcprize.org/competitions/2026/arc-agi-3："All code and methods must be open sourced to be eligible for prizes."

### B. 历届公开榜 → 私有榜（Kaggle 页面，2026-11-26 读）

- 2025（ARC-AGI-2，`sources/kaggle_lb_2025_private_20261126.md`）："The private leaderboard is calculated with approximately 50% of the test data."；最终私有榜 1 NVARC 24.03、2 the ARChitects 16.53、3 MindsAI & Tufa Labs 12.64，三队名次变化列都是 "—"（与公开榜名次相同）；第 4 名 Lonnie "arrow_drop_up339"。公开榜第一 = 私有榜第一（1/1）。NVARC 公开分 27.64 出自搜索摘要（NVIDIA 开发者博客），未亲自核对，不进 note。
- 2024（`sources/kaggle_lb_2024_final_20261126.md`）："The private leaderboard is calculated over the same rows as the public leaderboard in this competition."（无公开/私有切分，不能算翻转率）。最终榜 1 the ARChitects 53.50。ARC Prize 2024 技术报告（arXiv 2412.04604v2 §2.1）："MindsAI achieved the highest score of 55.5% on the private evaluation set during the competition ... but chose not to open source their solution, and was therefore ineligible for a prize."；Kaggle 最终榜上没有 MindsAI。→ 先例：最高分队伍因不开源不在最终榜第一。
- 结论：可用样本只有 2025 一届，"公开榜第一 → 私有榜第一" 1/1；2024 是开源资格先例。样本太小，只作背景。

### C. 这支队伍有没有开源 / write-up

- GitHub `ycchen-tw/ARC-Forge-2026`（gh api）：created 2026-11-09T21:50:57Z，MIT-0；README："code for the final submissions (ARC-AGI-2 and ARC-AGI-3)"，列出两个 ARC-AGI-3 最终提交 57678190（kernel arc-code-hs110-click @362591255）、57846476（arc-code-hs110-v14tk5an-cards-swv8 @364285204），notebook 都在 Kaggle 公开账号 threerabbits 下。镜像 `fieldsmodelorg/ARC-Forge` created 2026-11-09T08:28:36Z。训练数据 HF `ycchen/arc-2026-training-data`。
- 许可风险：权重是 Qwen3.8-Flash-Next 衍生，README 写 "distributed under the Qwen Community License 1.0"。规则对"许可不兼容的预训练模型"有例外条款，Tufa Labs 等也用 Qwen 系列。判断：取消资格风险低（约 3–5%），但不是零。
- 技术报告 paper.pdf（`sources/ycchen_paper.pdf`，文本 `sources/ycchen_paper_text.txt`）：作者 Yi Chia CHEN, Simon Frieder，2026-11-09 22:39:15Z 提交。
- Kaggle 讨论 742935（`sources/kaggle_discussion_742935_20261126.md`）：Yi-Chia Chen（"1st in this Competition"）9 月说 "I've decided not to open-source my solution for the second milestone"——只影响 Milestone 2 奖金，最终提交已在 11-09 开源。帖里也说 Tufa 不开源 Milestone 2；Tufa 的最终 notebook `jeroencottaar/tufa-labs-arc3-final-solution` 已公开（cyberzzhhss 博客 11-10 引用，未亲自打开 Kaggle notebook）。
- Milestone #1（arcprize.org/blog/arc-prize-2026-milestone-1，07-06）：1 Tufa Labs "The Duck"、2 Reki、3 Md Boktiar Mahbub Murad；没提 Yi-Chia。Milestone #2 结果 arcprize.org/blog 上没有文章（11-26 查）。

### D. 选定事实：技术报告里的重复运行（Table 2，PDF 第 6 页）

| 提交 | 公开分 | 运行次数 | 均值（范围） |
|---|---|---|---|
| 57678190 Base v35 | 75.56 | 3 | 74.55（71.07–77.01） |
| 57846476 Toolkit + late RL v40 | 75.44 | 2 | 75.32（75.20–75.44） |

- 原文（第 5 页）："Each submission of a notebook version runs the whole system again on the hidden tasks, so resubmitting an identical version gives a repeat measurement. We submitted each selected version two to five times, including identical late resubmissions after the deadline, which we use only as repeat measurements."
- 第 10 页 §3.6："two identical configurations scored 78.6 and 79.4 across 25 games; the paired per-game differences had a standard deviation of 19.2 points."
- 第 59 页："the 75.56 run is one of three (mean 74.55)."
- 计算：
  - v35 第三次 = 3×74.55 − 71.07 − 77.01 = 75.57 ≈ 75.56 → 选中的 75.56 是三次里的**中位数**，不是最高的一次（没有"挑最好一次"的偏差）。样本标准差 3.10。
  - 5 次运行最低 71.07 > Tufa 公开分 70.24（Tufa 是 180 次提交里的最好一次，反而有向上的挑选偏差）。
  - 均值减 Tufa：4.31、5.08；公开差 5.32。
  - 同系统两次运行的每局差 SD 19.2 → 55 局一半的标准误 19.2/√55 = 2.59；5.32/2.59 = 2.05。
- 新颖度：网上搜 "74.55"/"71.07" + ARC-AGI-3 无结果；GitHub 代码搜索只有该 repo。别人的 3 笔领奖内容不明，最可能是公开榜名次或开源 repo 本身。本条的核心数字（重复运行）只在 85 页 PDF 的表里。风险：如果之前领奖的人交的就是这份 paper，会判 duplicate。
- 方向：Yes。

## 我的概率

- 私有榜差距的变化主要来自 55 局切分。用 19.2 作每局差 SD（不同系统之间可能更大，取 19.2–30）：gap 变化 SD = SD×√(2/55) = 3.7–5.7；公开差 5.32 → z ≈ 0.9–1.45 → 82%–93% 不翻转。再考虑：两队各取两次选中提交中私有分较高者（大致抵消）；Tufa 180 次提交的挑选偏差（利于 Yes）；取消资格风险 3–5%。
- **我的概率：Yes ≈ 80%**（市场 0.48）。

## 选定提交

- note：`submissions/20261127_arc-prize/note.txt`（约 2,200 字符）
- 链接：https://github.com/ycchen-tw/ARC-Forge-2026（或直接 blob/main/paper.pdf）
- 附件：`submissions/20261127_arc-prize/arc_agi3_repeat_runs_excerpts.txt`（论文和 Kaggle 页面原文摘录 + 计算）
- 合计 3 项：note + 1 链接 + 1 文件。

## 备选事实（第 2、3 条，方向同为 Yes）

1. 2025 先例：Kaggle 2025 私有榜前三名次变化都是 "—"，公开第一 NVARC 仍为私有第一（只有一届样本，偏弱；判定可能当成 base rate）。
2. 开源合规：repo 11-09 已公开 MIT-0 代码、notebook 和训练数据，对应裁决标准"取消资格顺延"那句（可能就是已被领走的那条，duplicate 风险高）。

## 截止前的新信号和发送规则

- Kaggle 横幅说私有榜"after the results are verified"才出现；arcprize.org 写 12-04 公布。两者都晚于证据截止（12-02 18:00 UTC）的可能性大。
- 监视脚本：`research/20261202_arc-prize/watch_private_lb.sh`（一次普通页面抓取，建议每小时最多一次，不提交）。
- 发送规则：如果 12-02 18:00 UTC 前输出 WATCH_EVENT（横幅消失、出现私有榜），主会话亲手打开 Kaggle 页面核对第一名队名和分数，再按精简评审交一条 "Kaggle private leaderboard published at <时间>: rank 1 <队名> <分数>"；队名是 Yi-Chia 就和本条方向一致；不是 Yi-Chia 时：已交过本条 Yes 就不能交 No（一个市场只押一个方向），不交并记录；还没交本条，就放弃本条，改交这条 No。
- 另外留意 arcprize.org/blog 是否出现 Milestone 2 或最终结果文章。

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

## 冷门一手来源扫描（会话B 2026-11-27）

扫描时间 2026-11-27 05:36–05:45 UTC，全部用 `curl -A "evidence-mining-agent/0.1"` 或 `gh api` 亲手请求，先查过 robots.txt（arcprize.org、tufalabs.ai、fieldsmodel.org、huggingface.co 都是 `Allow: /`；kaggle.com/robots.txt 返回 404）。没有跑 `npm run evidence`，没有提交。副本在 scratchpad `cold2/arc/`（会被清理）。

**结论：现在没有能交的冷门事实。** 11-24 开市以后，下面所有来源都没有新内容。私有榜的结果只会从下面几处提前漏出来，配监视即可。

| 来源网址 | curl 结果和时间 | 能给出什么事实、对准哪条裁决标准 | 为什么别人大概没读过 | 何时有数据（"进行中"时段） | 监视建议 | 预计 D1 |
|---|---|---|---|---|---|---|
| 参赛队自己的网站：https://tufalabs.ai/sitemap.xml （news 条目带 lastmod）、https://tufalabs.ai/news/ ；https://fieldsmodel.org/sitemap.xml 、https://fieldsmodel.org/announcements | 4 个都 200，纯 HTML/XML（05:42–05:43 UTC）。tufalabs 最新 news lastmod 2026-10-26；fieldsmodel announcements 没有 ARC 内容 | 某队自称"私有榜第一 / 获奖"或公布私有分 → 直接对准"final private leaderboard shows … ranked 1st"（是排名的预告，不是最终榜本身，note 要写清楚） | 赛会规则写 "Participants must open source their solutions before receiving official private evaluation scores"（arcprize.org/competitions/2026），说明队伍可能比 12-04 更早拿到私有分。先例：Tufa Labs 自己的 "Tufa Labs Wins ARC-AGI-3 Milestone 1"（https://tufalabs.ai/news/arc-agi-3-milestone-1/ ，published 2026-07-02T16:00+02:00）比 arcprize.org 的 Milestone 1 博文（sitemap lastmod 2026-07-06）早 4 天。forecaster 看的是 Kaggle 和 arcprize.org，不看队伍官网 | 12-01 到 12-02 18:00 UTC 是"进行中"（核实期尾声、获奖通知可能发出） | 轮询两个 sitemap.xml，出现新 `<loc>`（含 arc / prize / 2026 / winner）或 lastmod 变化算信号；平时每 2 小时，12-01 00:00 UTC 起每 30 分钟 | 8（如果在截止前出现） |
| GitHub 仓库提交：`gh api repos/ycchen-tw/ARC-Forge-2026/commits`、`repos/fieldsmodelorg/ARC-Forge/commits`、`repos/Tufalabs/arc-prize-2026/commits` | 200（05:37–05:41 UTC）。最后提交分别是 11-11、11-09、11-12，都在开市前；三个仓库 issues 都是 0 条 | README 改动写入私有分、名次、"1st place"；或者有人开 issue 质疑许可 / 可复现性（对准"disqualified … next eligible team"那句） | 只在仓库提交历史里，没有新闻会报 | 同上 | 每 2 小时比对最新 commit sha，12-01 起每 30 分钟；新提交里出现 private / rank / place / winner / disqualif 算信号 | 7–8 |
| https://arcprize.org/leaderboard （服务器渲染 HTML，条目在 `data-model-key="[&quot;ARC Prize 2025&quot;,&quot;NVARC&quot;…]"` 里） | 200，05:38 UTC；缓存 Date 2026-11-24 16:17 GMT。现在只有 ARC Prize 2024 ARChitects、Icecuber 和 ARC Prize 2025 NVARC 三条 Kaggle 条目，没有 2026 | 出现 `ARC Prize 2026` 的条目就是官方对 2026 获奖方案的核实结果（队名、分数） | forecaster 盯的是 Kaggle 榜；这个页面是模型榜，Kaggle 队伍藏在几百行里 | 预计和 12-04 公布同时，截止前出现的机会小 | 每 2 小时 grep `ARC Prize 2026`，12-01 起每 30 分钟 | 8–9（如果截止前出现） |
| https://arcprize.org/sitemap.xml （72 个 URL，博文带 lastmod） | 200，05:36 UTC。整站 lastmod 2026-11-24T15:56Z（构建时间）；最新博文 `blog/astra` 2026-09-03；没有 Milestone 2 或 2026 结果文章 | 新博文（例如 arc-prize-2026-results）或 competitions/2026 页"Results will be announced December 4, 2026"这句消失 | 比直接看博客首页更早看到 URL；但 2025 年结果博文 lastmod 2025-12-05，正好是官方公布日，提前漏的可能低 | 同上 | 每 2 小时对比 `<loc>` 集合，12-01 起每 30 分钟；新增 blog URL 算信号 | 8–9（如果截止前出现），否则无 |

### 查过、放弃的来源

- Kaggle 榜、讨论区、writeups 页面：curl 只拿到 5.6 KB 的 JS 外壳（标题 "ARC Prize 2026 - ARC-AGI-3 | Kaggle"），判定程序读不到；Kaggle API `/api/v1/competitions/...` 不登录返回 401 `{"code":401,"message":"Unauthenticated"}`（05:37 UTC）。不当证据来源，只作内部信号（已有 watch_private_lb.sh，不重复）。
- arcprize GitHub 组织：最近提交是 arc-agi-benchmarking 11-19 的依赖升级、arc-agi-3-benchmarking 11-12，ARC-AGI-Community-Leaderboard 11-12，都和 Kaggle 比赛结果无关。
- Hugging Face：ycchen、arcprize、tufalabs 名下 11-24 后没有更新。`ycchen/arc-2026-training-data` 返回 307 跳到 `fieldsmodelorg/arc-2026-training-data`（只是搬家，不是下架，不构成开源问题）。
- arXiv API（abs:ARC-AGI-3，按提交时间倒序）：最新 2026-11-12，开市后没有新论文。
- arcprize.org/events：没有列 2026 年 12 月的活动。
- GitHub 仓库搜索 `arc-agi-3 pushed:>=2026-11-24`：都是社区小项目（公开 25 局的 harness），和前两名无关。

## 2026-11-29 coverage (session B agent)

- P(Yes) ≈ 0.75（沿用 11-26 的估计和评审的 78%），**SKIP**：主会话规定本市场只用 arcprize.org 和 ARC Prize 官方文章、不碰 Kaggle。
- 05:43 UTC 读 arcprize.org（fast_submit/fill.py + competitions/2026、competitions/2026/arc-agi-3、sitemap）：只有 "ARC Prize 2026 has finished ... Results will be announced December 4, 2026."；leaderboard 没有 2026 条目；sitemap 72 个 URL，无新文章。这些页面不含任何名次或分数，写不出有方向的 note。
- 有方向的一手记录只在 Kaggle 公开榜（不能用）和队伍 GitHub 仓库的 paper.pdf（第 107、137 行写 "ranked ... first (ARC-AGI-3) on the public leaderboards"，但没有和第二名的差距）。如果主会话允许以队伍 GitHub 仓库为来源，可以写一条 Yes（核心：paper Table 2 的 5 次重跑 71.07–77.01），但对手分数仍要来自 Kaggle。
