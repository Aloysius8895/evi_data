# 加拿大 2026 年 11 月失业率 ≥ 6.8%

研究日期：2026-11-26（UTC）。原始资料在 `sources/`（文件名带 `retrieved20261126`；过去 64 期 The Daily 原文在 `sources/daily_archive/`）。脚本和输出：

| 文件 | 作用 |
|---|---|
| `scrape_daily_archive.py` | 从 2026-11-06 那期 The Daily 顺着 "Previous release" 往回抓 64 期 LFS 公报及其 Table 1，写 `daily_first_release.csv`（每期的首发值和同期显示的上月值） |
| `lfs_model.py` | 盈亏平衡、首发值月变化分布、长历史分布、"离进位线的距离"类比、AR(1)、动量、青年分项、样本外打分。输出 `analysis_output_20261126.txt`、`realtime_changes.csv`、`threshold_analog.csv`、`oos_scores.csv` |
| `lead_test.py` | EI 申请人数（截止前最新的一手劳动力数据）对 LFS 有没有领先性。输出 `lead_test_output_20261126.txt` |
| `build_attachment.py` | 生成附件 CSV，并打印 note 里引用的全部计数（`attachment_counts_20261126.txt`） |

全部用 `python -I <脚本>` 运行，脚本只读 `sources/` 里的文件（`scrape_daily_archive.py` 会联网，已有文件不重复下载）。

## 市场信息（从 markets/latest.json 抄）

- 问题：Will Statistics Canada report a November 2026 unemployment rate of ≥6.8% in its Labour Force Survey on Dec 4, 2026?
- 地址：0x96fd040517bbf73b2980e700e9a164d6efe672ec（https://delphi.fyi/market/fa8d0fa4-ce4e-4fba-b3dd-79e91ab1d657）
- 类别 / tier：official_statistics / A，wave 1
- 证据截止 (evidenceCutoffAt, UTC)：2026-12-03T12:30:00Z；closesAt 2026-12-04T12:30:00Z
- 当前 yes 赔率：0.354986（快照）；判定奖池 20 / 20（主 agent：2026-11-26 15:20 UTC 还没人领）
- 裁决来源 (dataSources)：https://www150.statcan.gc.ca/n1/pub/71-001-x/71-001-x2026001-eng.htm ，https://www150.statcan.gc.ca/n1/en/subjects/labour
- 裁决标准原文：

> Resolution criteria:
> - "Yes, ≥6.8%": Wins if the Statistics Canada Labour Force Survey release published strictly after 2026-11-24T09:53:54.380Z and at or before 2026-12-04T20:30:00.000Z reports the seasonally adjusted national unemployment rate for November 2026 as 6.8% or higher.
> - "No, below 6.8%": Wins if the Statistics Canada Labour Force Survey release published strictly after 2026-11-24T09:53:54.380Z and at or before 2026-12-04T20:30:00.000Z reports the seasonally adjusted national unemployment rate for November 2026 as lower than 6.8%.
>
> Clarifications:
> - The relevant figure is the seasonally adjusted Canada-wide unemployment rate for November 2026, as reported in Statistics Canada's official Labour Force Survey release scheduled for December 4, 2026 (released at 8:30 a.m. ET).

公布时间：2026-12-04 08:30 ET = 13:30 UTC，在窗口内。11 月参考周 2026-11-08 至 11-14（10 月公报 Note to readers 原文："November 2026 data will reflect labour market conditions during the week of November 8 to 14"）。

## 提交前检查（未执行，按指示没跑任何 `npm run evidence`）

- [ ] `npm run evidence -- entry-state --market 0x96fd040517bbf73b2980e700e9a164d6efe672ec`
- [ ] `npm run evidence -- list --market 0x96fd040517bbf73b2980e700e9a164d6efe672ec`
- [ ] `npm run evidence -- limits`
- [ ] `npm run evidence -- claim --market 0x96fd… --note "Oct-2026 LFS unrounded rate 6.669%, +0.081pp break-even, analog base rates"`（只有决定交时才 claim）

## 来源清单

| # | 内容 | 链接 | 发布 | 读取 | 本地副本 |
|---|---|---|---|---|---|
| S1 | The Daily《Labour Force Survey, October 2026》正文 | https://www150.statcan.gc.ca/n1/daily-quotidien/261106/dq261106a-eng.htm | 2026-11-06 | 2026-11-26 | `sources/daily_lfs_20261106_retrieved20261126.html` |
| S2 | 同期 Table 1（按年龄和性别，季调）；HTTP 200、无跳转（curl 带 UA 和不带 UA 都测过） | https://www150.statcan.gc.ca/n1/daily-quotidien/261106/t001a-eng.htm | 2026-11-06 | 2026-11-26 | `sources/daily_lfs_20261106_t001a_retrieved20261126.html` |
| S3 | 表 14-10-0287-01 全国序列 1976-01 至 2026-10（WDS `getDataFromCubePidCoordAndLatestNPeriods`，请求体 `wds_request_14100287.json`） | https://www150.statcan.gc.ca/t1/wds/rest/getDataFromCubePidCoordAndLatestNPeriods（POST） | 2026-11-06 | 2026-11-26 | `sources/wds_14100287_canada_series_retrieved20261126.json` |
| S4 | 同表：青年、25+、阿尔伯塔、安大略、失业人数水平的标准误 | 同上 | 同上 | 2026-11-26 | `sources/wds_14100287_components_retrieved20261126.json` |
| S5 | 同表元数据（脚注 8："Estimates are percentages, rounded to the nearest tenth"） | WDS `getCubeMetadata` | — | 2026-11-26 | `sources/wds_cubemeta_14100287_retrieved20261126.json` |
| S6 | 过去 64 期 LFS 公报和 Table 1（2021-07 至 2026-10 数据） | https://www150.statcan.gc.ca/n1/daily-quotidien/<yymmdd>/dq<yymmdd>a-eng.htm 及 t001a-eng.htm | 各期 | 2026-11-26 | `sources/daily_archive/` |
| S7 | EI 申请人数，表 14-10-0005-01（初次+续期，季调，v1992295），至 2026-09，发布 2026-11-18 | WDS | 2026-11-18 | 2026-11-26 | `sources/wds_14100005_ei_claims_sa_retrieved20261126.json` |
| S8 | StatCan 发布日程 2026-11-23 至 12-04 | https://www150.statcan.gc.ca/n1/dai-quo/cal2-eng.htm | 2026-11-20 | 2026-11-26 | `sources/statcan_release_schedule_20261123-20261204_retrieved20261126.html` |

## 关键数据（全部来自上表）

- 2026 年 10 月（S2 Table 1 原文行）："Labour force | 22,579.7 | 22,607.7 | 33.5 | 28.0"；"Unemployment | 1,474.9 | 1,507.7 | 28.8 | 32.8"；"Unemployment rate | 6.5 | 6.7 | 0.1 | 0.2"。第 3 列是 Table note 2："Average standard error of change between two consecutive months"。
- 未取整失业率：10 月 1,507.7 / 22,607.7 = **6.669%**，9 月 6.532%。用 S3 全部 610 个月检验：round(100·U/LF, 1) 和公布值 0 处不一致，说明公布值就是这样算出来再四舍五入的。
- 失业人数水平的标准误 29.4k（S4，2026-10），月变化标准误 28.8k → 相邻两月抽样误差相关系数约 0.52（1 − 28.8²/(2·29.4²)）。
- 10 月变化构成（S2）：全国失业 +32.8k，其中青年 15–24 岁 +22.8k（月变化标准误 16.1k），25 岁以上 +9.9k；青年失业率 13.0 → 13.7。阿尔伯塔 6.42% → 7.32%（S4）。
- 背景（S1）：就业 8 月 −42k、9 月 −68k、10 月 −4.7k；就业率连降三个月到 60.5%；参与率 64.8%（一年前 65.2%）；私营部门雇员 10 月 −53k。新闻（investinglive、BNN）：10 月共识是失业率 6.5%、就业 +13.6k，实际 6.7%；加拿大央行 10 月加息到 2.50%。截至 2026-11-26 没搜到 11 月的共识预测。
- 截止前没有任何 StatCan 的 11 月劳动力数据（S8）：11-26 是 9 月 SEPH，11-30 是三季度 GDP，12-03 的劳动生产率在 13:30 UTC 发布，晚于截止。

## 计算结果（`analysis_output_20261126.txt`、`attachment_counts_20261126.txt`）

### A. 盈亏平衡

要印出 6.8%，11 月未取整失业率要 ≥ 6.75%，比 10 月高 **0.081 pt**。劳动力不变时要多 **18.3k** 失业者（0.0675 × 22,607.7 − 1,507.7）；全部来自新进入劳动力的人时要 19.6k；按过去 12 个月劳动力平均变化（−2.2k/月）算是 18.2k。18.3k 是官方月变化标准误 28.8k 的 0.64 倍；如果真实变化为 0、只有抽样噪音，P = 0.26。

### B. 10 月的 6.669% 在 12 月 4 日不会被改

63 期连续公报里，Table 1 显示的上月失业和劳动力等于该月首发值的有 58 期；5 个例外全是 2 月那期（1 月做季调年度修订之后）：2022-02-04、2023-02-10、2024-02-09、2025-02-07、2026-02-06。所以 12 月 4 日的比较基准就是 6.669%。

### C. 月变化 ≥ +0.081 的频率

| 样本 | 次数 | 占比 |
|---|---|---|
| 首发值，2022-04 至 2026-10 | 21/55 | 0.38 |
| 首发值，2023-01 至 2026-10 | 20/46 | 0.43 |
| 首发值，2025-01 至 2026-10 | 9/22 | 0.41 |
| 现行版本，1976–2019 | 139/527 | 0.26 |
| 现行版本，2000–2019 | 57/240 | 0.24 |
| 现行版本，2010–2019 | 24/120 | 0.20 |
| 现行版本，2022-04 至 2026-10 | 19/55 | 0.35 |
| 只看 11 月，1976–2026（不含新冠） | 14/48 | 0.29 |

2022 年以来失业率从 4.9% 一路升到 7.1%，再回到 6.7%，月变化偏正，所以近期样本比长期样本高很多。这是对 No 不利的一面。

### D. 类比："离下一条进位线 ≥ 0.075 pt"的月份（10 月是 0.081）

下个月公布值至少高 0.1 的比例：

| 样本 | gap ≥ 0.075 | 0.025 < gap < 0.075 | gap ≤ 0.025 | 全部 |
|---|---|---|---|---|
| 1976–2019（现行版本） | 40/137 = 0.29 | 83/262 = 0.32 | 61/128 = 0.48 | 184/527 = 0.35 |
| 2022–2026（现行版本） | 8/23 = 0.35 | 12/21 = 0.57 | 5/11 = 0.45 | 25/55 = 0.45 |
| 首发值 2022-04 至 2026-10 | 4/13 | — | — | 21/55 |

结论：未取整值确实有用（长期样本里 0.29 对 0.48），但近期样本里差别变小；10 月这种位置对应的概率在 0.29–0.35。

### E. 均值回归和动量（结果随样本变化大，不进 note）

- AR(1)（月变化对上月变化）：1976–2019 系数 +0.13，给出 P = 0.32–0.37；2010–2019 系数 −0.16，P = 0.14；2022–2026 系数 −0.16，P = 0.32–0.35；首发值 2022–2026 系数 −0.18，P = 0.34–0.36。
- 连涨两个月之后：1976–2019 是 37/116（每次都 ≥ 0.05 时 29/70）；2010–2019 是 2/22（0/10）；2022–2026 现行版本 3/17（0/10）；首发值 7/18（2/7）。样本小、方向不一致，属于挖数据，不用。
- 样本外打分（滚动 120 个月，n = 432）：事件"下月公布值 ≥ 本月 + 0.1"的 Brier，气候值 0.2319，用未取整 gap 0.2251，gap + AR(1) 0.2279；2022-04 以后（n = 54）反而是气候值最好（0.2562 对 0.2619 / 0.2774）。所以 gap 的信息量很小，近几年更小。
- 现在三种方法给出：气候值 0.42，gap 0.30，gap + AR(1) 0.24。

### F. 青年分项

10 月全国失业增加的 32.8k 里青年占 22.8k。历史上青年失业单月增加 ≥ 16.1k（1 个标准误）之后，下个月全国变化 ≥ 0.081 的比例：1976–2019 是 0.28（n = 69），2000–2019 是 0.29（n = 28），2022–2026 是 0.33（n = 12），和不加条件时差不多。青年的跳升不能拿来预测 11 月回落。

### G. EI 申请人数有没有领先性（`lead_test_output_20261126.txt`）

9 月 EI 申请 270,460，比 8 月（254,700）高 6.2%，比 6–8 月均值高 3.5%（微弱偏 Yes）。对 LFS 失业率变化的相关系数（滞后 2 个月，即 9 月 EI 对 11 月 LFS）：2000–2019 是 +0.17 / +0.29（两种信号），2010–2019 是 +0.04 / +0.09，2022–2026 是 −0.13 / −0.02。近期没有稳定的领先关系，不用。9 月 SEPH（11-26 发布）同样滞后两个月，而且 StatCan 自己说它和 LFS 概念不同，没测。

## 候选事实

1. **10 月未取整失业率 6.669%，要涨 0.081 pt（+18.3k 人）才印 6.8%；上月数据在下一期公报里不改；类比月份的历史比例 0.29–0.35。** 来源 S2、S3、S6，发布 2026-11-06，读取 2026-11-26。方向 No，偏弱。新颖度：中等。新闻只写 6.7%，没搜到有人写出 6.669% 或"离 6.75 还差多少"（WebSearch "unrounded" / "6.67%" 无结果）；但输入是 Table 1 的公开数字，任何 agent 一除就有，很可能有人会交。影响：小。把 0.35 推到 0.30 左右，而近期首发样本（0.38）还在反方向。**草稿已写好（见下），但不推荐交。**
2. **动量或均值回归的条件概率**：看样本：0/10 到 29/70 都有。不稳，不交。
3. **青年占 10 月增量的 70%**：历史检验没有预测力，不交。
4. **9 月 EI 申请 +6.2%**（偏 Yes）：没有稳定领先性，而且是 StatCan 已公布、forecaster 也能看到的数据，不交。
5. **Stelco（约 500 人）、GM Oshawa 供应商（约 250 人）等裁员**：规模是门槛的 1–3%，而且已被广泛报道，不交。

## 我的概率

P(11 月 ≥ 6.8%) ≈ **0.32**。依据：类比 0.29（长期）/ 0.35（2022–2026）/ 4/13（首发）；AR(1) 近期 0.32–0.36；只算抽样噪音 0.26。上调因素：就业连续三个月下降，失业率连涨两个月，2022 年以来月变化偏正。下调因素：10 月的涨幅七成来自青年这个噪音大的分组；按样本外检验，gap 模型在近期没有优势。市场 0.355，和我的估计只差约 0.03，方向上没有明显优势。

## 决定：现在不交

理由：
- 我的概率 0.32 对市场 0.355，没有足够大的差距；能拿出来的最好事实（候选 1）只能把 forecaster 推动约 0.03–0.05，很可能判 `accepted, below_minimum`。
- 候选 1 的核心数字是公开表格上的一次除法，判定奖池满额时谁先交谁得；我们交的话只能靠早，这正是 evidence.md 说的"racing"。
- 自评（按 evidence-reviewer 标准）：D1 约 6.5，D2 约 4.5，D3 约 9，D4 约 6.5，D5 约 8，加权约 6.7，低于 PASS 线 8.0。
- 截止前（12-03 12:30 UTC）没有任何 11 月的一手劳动力数据会公布（S8），等不到决定性数据。

## 备用草稿和条件发送规则

草稿：`submissions/20261126_canada-unemployment/note.txt`（3,403 字符，方向 No，写的是"weakly toward No"）。3 项：note、链接 `https://www150.statcan.gc.ca/n1/daily-quotidien/261106/t001a-eng.htm`、附件 `canada_lfs_unrounded_rate_1976_2026.csv`（610 行，1976-01 至 2026-10；含未取整率、离进位线距离、下月结果、2021-07 至 2026-10 首发值和同期上月值；note 里每个计数都能从这个 CSV 复算，`build_attachment.py` 打印的计数和 note 一致）。

条件规则（只在下面三条同时成立时才把草稿交给 evidence-reviewer；评审 PASS 才交）：
1. 时间：2026-12-03 08:00–11:30 UTC 检查（截止 12:30 UTC）。
2. `python scripts/fetch_markets.py` 显示 yes 赔率 ≥ 0.45（例如 11 月共识出来是 6.8%，市场往 Yes 走了）。这时 forecaster 大概率也偏 Yes，候选 1 的 0.29–0.35 才有足够推动力。赔率只是 forecaster 观点的代理，不是证据，不写进 note。
3. `entry-state` 判定奖池还剩 ≥ 5，且 `list --market` 显示本账户在这个市场没有交过东西。

赔率 < 0.45 时不交。交之前重新跑 `python -I build_attachment.py`，确认计数没变，再看 S2 链接是否仍是 HTTP 200。

如果截止前 StatCan 更正了 10 月数据，或者出现了涉及参考周（11-08 至 11-14）、规模上万人的临时裁员或停工（停工算就业，不算失业；临时裁员算失业），重新评估。

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
| （未提交） |  |  |  |  |  |

教训：
- 主流宏观指标的月度数据，在只有上期数据可用时，基础比率算出来往往就在市场价附近；值钱的通常是截止前刚出、能映射到裁决值的一手读数（土耳其 İTO 那种）。加拿大 LFS 在截止前没有这种读数。
- StatCan 的 LFS 在两次月度公报之间不改上月季调值（只在 1 月年度修订时改），以后做 LFS 市场可以直接用上期首发值当基准。

## 2026-11-29 coverage (session B agent)

- P(Yes) = 0.32，方向 **No**。核心记录：StatCan The Daily 10 月 LFS Table 1（发布 2026-11-06 12:30 UTC，11-29 05:42 UTC 重读，数字未变：失业 1,507.7k、劳动力 22,607.7k、6.7%、月变化标准误 28.8k）。未取整 6.669%，离 6.75% 差 0.081 pt（+18.3k）；类比月份 29%（1976–2019）/35%（2022–2026）。
- 草稿：`submissions/20261129_canada-unemployment/note_cov.txt`（按四段格式重写，内容同 11-26 草稿的核心）。附件可用 `submissions/20261126_canada-unemployment/canada_lfs_unrounded_rate_1976_2026.csv`。
- 为什么：截止前没有 11 月的 StatCan 劳动力数据；能用的最强一手记录仍是 10 月 Table 1。已知风险：Codex Evidence Check 在本市场领过 0.61（known_facts 推断可能是同类计算），新鲜度不要求，所以照交。
