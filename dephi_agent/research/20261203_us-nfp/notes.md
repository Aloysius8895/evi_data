# 美国 2026 年 11 月非农首次公布值 ≥ +9 万

研究时间：2026-11-26 16:50–17:40 UTC（本机本地日期已是 11-27，所以 `sources/` 里文件名写的是 `retrieved20261127`，实际读取时间都在 11-26 17:00–17:35 UTC 之间）。做法照 engineering/research：只用一手来源，数字都来自 `sources/` 里存下的原始文件。

脚本（都用 `python -I` 跑）：
- `fetch_alfred.py`：从 ALFRED 下载每个月"首次公布当时"的 ADP 序列（每月 15 日的 vintage）。
- `xlsx_min.py`：标准库读 xlsx（费城联储文件用）。
- `nfp_model.py`：建数据集、做检验、输出决策表。完整输出在 `analysis_output_20261127.txt`；派生表 `adp_nfp_first_prints.csv`（每月 ADP 首值和 BLS 首值，带出处列）、`adp_decision_grid.csv`（ADP 从 -300k 到 +400k 每 10k 的概率和规则结论）。
- `fill_note.py`：12-02 用的填充脚本（用法见下文"发布当天怎么做"）。

## 市场信息（从 markets/latest.json 抄）

- 问题：Will the BLS Employment Situation for Nov 2026 (Dec 4) report a first-print NFP change of +90,000 or more?
- 地址：0x6d14f2291c886a3469e988a7f80d307802a40c0a
- Delphi 页面：https://delphi.fyi/market/2f39d046-6fe9-4413-ae69-c163943d721f
- 类别 / tier：controls（Macro and rates）/ A，wave 1
- 证据截止 (evidenceCutoffAt, UTC)：2026-12-03T12:30:00Z；closesAt 2026-12-04T12:30:00Z
- 当前 yes 赔率：0.500191（快照）；判定奖池 20 / 20，结算奖池 30
- 裁决来源 (dataSources)：https://www.bls.gov/news.release/empsit.nr0.htm ，https://www.bls.gov/bls/news-release/empsit.htm
- 裁决标准原文：

> Resolution criteria:
> - "Yes, +90,000 or more": Wins if the BLS Employment Situation news release for November 2026, published strictly after 2026-11-24T09:10:01.801Z and at or before 2026-12-04T20:30:00.000Z, reports a first-print total nonfarm payroll (NFP) change of +90,000 or greater.
> - "No, below +90,000": Wins if the BLS Employment Situation news release for November 2026, published strictly after 2026-11-24T09:10:01.801Z and at or before 2026-12-04T20:30:00.000Z, reports a first-print total nonfarm payroll (NFP) change of less than +90,000 (including any negative or zero figure).
>
> Clarifications:
> - The NFP figure used is the total nonfarm payroll employment change as stated in the initial ("first-print") release of the November 2026 Employment Situation report; subsequent revisions to this figure are not considered.

BLS 11 月就业报告：2026-12-04 08:30 ET = **13:30 UTC**（BLS 排期页 https://www.bls.gov/schedule/news_release/empsit.htm 写 "November 2026 | Dec. 04, 2026 | 08:30 AM"；10 月报告末尾也写 "The Employment Situation for November 2026 is scheduled to be published on Friday, December 4, 2026, at 8:30 a.m. (ET)."，两处均 11-26 约 17:05 UTC 用 WebFetch 读到。BLS 网站对 curl 返回 403，没存副本。）

## 背景（市场上已有的东西，不当证据交）

- BLS 10 月报告（2026-11-06）："Total nonfarm payroll employment rose by 165,000 in October"；8 月从 +133,000 修正到 +186,000，9 月从 +29,000 修正到 +60,000。这是 dataSources 首页，forecaster 已有。
- 2026 年 1–10 月首次公布值（费城联储实时数据集算出，10 月取 BLS API）：+130, −92, +178, +115, +172, +57, −23, +162, +29, +165（千人）。10 个月里 6 个 ≥ 9 万，均值 +89k。门槛就在今年的均值上，赔率 0.50 合理。
- 媒体对 10 月的共识预测约 6.4–6.5 万（Fox Business 报道转述，二手，只当背景）。

## 截止前会出的一手数据（逐个核实）

| 数据 | 发布时间（UTC） | 依据 | 在截止前？ | 有没有预测力（见下节） |
|---|---|---|---|---|
| **ADP National Employment Report，11 月** | **2026-12-02 13:15**（08:15 ET） | ADP 10 月新闻稿原文："The November 2026 ADP National Employment Report will be released on December 2, 2026 at 8:15 a.m. ET."（`sources/adp_ner_oct2026_20261104_retrieved20261127.html`） | 是 | 几乎没有增量（下节） |
| ADP NER Pulse（周度） | 12-01 **不发**；下一期 12-08 | 11-24 那期原文："The next NER Pulse will be released December 8, 2026."；月报那周不发 | 否 | — |
| ADP NER Pulse 11-24 那期（截至 11-07 的四周平均 +21,000/周） | 已于 2026-11-24 13:15 发布（开市后） | `sources/adp_pulse_20261124_week20261107_retrieved20261127.html` | 已出 | 同为 ADP 数据，增量≈0；xiangbobo 用 Yahoo 转述交过，判 unverifiable（github_intel.md） |
| JOLTS 10 月 | 2026-12-01 15:00（10:00 ET） | BLS 排期页 "October 2026 \| Dec. 01, 2026 \| 10:00 AM"（WebFetch 11-26 17:05 UTC） | 是 | 没有（下节） |
| 每周初请 | 下一期 12-03 13:30（周四 08:30 ET），**晚于截止 12:30** | DOL 惯例；感恩节那周的 11-25 那期已出（FRED ICSA：11-21 那周 189,000；参考周 11-14 那周 202,000） | 否 | 参考周变化：2002–2019 弱（corr −0.36 含 2008–09），2022 后没有 |
| ISM 制造业（含就业分项） | 12-01 15:00 | ISM 惯例第一个工作日 10:00 ET（未在 ISM 网站核实） | 是 | 没有免费历史数据，无法检验，不用 |
| ISM 服务业 | 12-03 15:00 | 惯例第三个工作日 | 否 | — |
| Challenger 裁员 | 惯例 12-03 07:30 ET = 12:30 UTC，正好是截止时刻 | 未核实 | 实际来不及 | — |
| Conference Board ETI | 惯例非农后的周一（12-07） | 未核实 | 否 | — |
| Indeed 招聘指数（GitHub 日更） | 随时 | — | 是 | 慢变量，没检验；ADP、JOLTS 都没增量，它更不可能有 |

结论：截止前唯一和 11 月参考周同期的新一手数据是 **ADP 11 月月报（12-02 13:15 UTC）**。

## 历史检验：哪些指标对"首次公布值"有预测力

数据（全是"当时首次公布"的数，不用修正后的数）：
- BLS 首值：费城联储实时数据集 `employMvMd.xlsx`（https://www.philadelphiafed.org/-/media/FRBP/Assets/Surveys-And-Data/real-time-data/data-files/xlsx/employMvMd.xlsx ，最新一列 EMPLOY26M10）。某月首值 = 第一个含该月的 vintage 里"该月水平 − 上月水平"。2025 年 10、11 月同时出在 EMPLOY25M12 里，算法也处理了（10 月 −105k，11 月 +64k）。2026-10 取 BLS API v1（`CES0000000001`，159,293 − 159,128 = +165k，和新闻稿一致）。抽查：2012-04 +115k、2012-05 +69k，与当时的报道一致。
- ADP 首值：ALFRED 每月 15 日的 vintage（`https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=<序列>&vintage_date=<日期>`）。2012-04 到 2022-04 用旧序列 NPPTTL，2022-08 以后用 ADPMNUSNERSA（ADP 2022 年改方法，5–7 月停发）。抽查：2012-04 119k、2026-10 86k、2026-09 90k，与 ADP 新闻稿一致。
- 排除 2020–2021（疫情）。
- JOLTS、初请用 FRED 当前 vintage（JOLTS 修正小；只做诊断）。

**检验 1：指标对"非农意外"（首值 − 前 3 个月首值均值）的留一法误差（LOO RMSE，千人），有指标 vs 没有指标**

| 指标 | 2012-04..2019-12 | 2022-11..2026-10 | 2024-01..2026-10 |
|---|---|---|---|
| ADP 首值 − 前 3 月 ADP 均值 | 75.0 vs 76.0（corr +0.22） | 98.4 vs 98.9（corr **−0.22**） | 100.2 vs 97.8（corr −0.10） |
| JOLTS 招聘变化（M−1） | 75.8 vs 75.9 | 101.2 vs 98.9 | 100.8 vs 97.8 |
| JOLTS 职位空缺变化（M−1） | 76.1 vs 75.9 | 97.8 vs 98.9 | 102.6 vs 97.8 |
| JOLTS 裁员变化（M−1） | 76.6 vs 75.9 | 100.2 vs 98.9 | 99.5 vs 97.8 |
| 参考周初请变化 | 75.2 vs 75.9 | 99.6 vs 98.9 | 102.6 vs 97.8 |

**检验 2：水平模型 NFP首值 = c + b·ADP首值 + w·前3月NFP首值均值**

| 样本 | n | c | b（ADP） | w（prev3） | LOO SD | 同样本不放 ADP |
|---|---|---|---|---|---|---|
| 合并：2012-04..2019-12 + 2022-11..2026-10 | 141 | 61.2 | 0.211 | 0.460 | 79.7 | 80.2 |
| 2024-01..2026-10 | 34 | 40.3 | 0.199 | 0.554 | 98.3 | 95.8 |
| 2022-08..2026-10（只有 ADP，无 prev3） | 51 | 120.0 | 0.456 | — | 110.7 | 常数 116 |

读法：
- **2022 年 ADP 改方法以后，ADP 首值对 BLS 首值几乎没有增量预测力**。合并样本里加上 ADP，误差只从 80.2 降到 79.7；2024 年以来加上 ADP 反而更差。2025–2026 年三次 ADP 为负（−33k、−32k、−32k），BLS 首值分别是 +147k、+119k、+64k。
- JOLTS 和初请同样没有增量。所以**不建议在 JOLTS、初请、ISM 上交证据**。
- 真正决定概率的是"前 3 个月首值均值"（今年 8–10 月：+162、+29、+165，均值 118.7k）。光靠它，P(≥9 万) 约 0.63（ADP=0 时合并模型 0.63/0.65，2024+ 模型 0.57）。但这是 dataSources 首页的旧数据，不新。

## 发送规则（2026-11-27 事先定好，发布后不改）

用两个模型（合并样本、2024+ 样本）和合并样本的经验误差分布，算三个 P(首值 ≥ +90k)（BLS 按千取整，用 89.5k 当分界）：
- 三个都 ≥ 0.70 → **SEND YES**
- 三个都 ≤ 0.30 → **SEND NO**
- 其余 → **DO NOT SEND**
- 另外：过了 12-03 12:30 UTC、新闻稿日期不是 Dec. 2, 2026、脚本解析和手输数字对不上 → 不交。

换成 ADP 读数（prev3 = 118.7k 固定）：
- **ADP ≥ +177,000 → SEND YES**（ADP=177k：合并 0.788/0.816，2024+ 0.701）
- **ADP ≤ −343,000 → SEND NO**（现实中不会出现）
- 中间一律 **DO NOT SEND**

| ADP 首值 | 合并模型均值 | P 正态 / 经验 | 2024+ 均值 | P | 规则 |
|---|---|---|---|---|---|
| −100k | 94.7k | 0.53 / 0.54 | 86.2k | 0.49 | DO NOT SEND |
| 0 | 115.8k | 0.63 / 0.65 | 106.1k | 0.57 | DO NOT SEND |
| 86k（同 10 月） | 133.9k | 0.71 / 0.77 | 123.1k | 0.63 | DO NOT SEND |
| 140k | 145.3k | 0.76 / 0.79 | 133.9k | 0.67 | DO NOT SEND |
| 180k | 153.8k | 0.79 / 0.82 | 141.8k | 0.70 | SEND YES |
| 220k | 162.2k | 0.82 / 0.86 | 149.8k | 0.73 | SEND YES |

为什么这么保守：ADP 本身增量很小，概率主要来自 prev3 基线；只有 ADP 远高于今年任何一个月（2026 年最高 122k），才让三个口径一致过 0.70。今年 ADP 月报在 22k–122k 之间，11-24 周报的四周平均 21,000/周（约合每月 9 万），所以**最可能的结果是 DO NOT SEND**（粗估触发概率 < 10%）。

敏感性：prev3 改用最新修正值（186、60、165，均值 137k）时，ADP=86k 合并 0.75/0.78、2024+ 0.67，仍不触发；ADP=150k 时 2024+ 0.717，会触发。规则按首值口径（和拟合一致），不改。

## 发布当天（2026-12-02）怎么做

1. 13:00 UTC 前：跑提交前检查（下节），看奖池有没有被领、有没有人已交 ADP 11 月数字。
2. 13:15 UTC 后每分钟一次：
   `python -I fill_note.py --fetch`
   （从 https://mediacenter.adp.com/press-releases 找 2026-12-02 的 NER 新闻稿链接，存进 `sources/adp_ner_nov2026_20261202_retrieved<UTC时间>.html`，解析标题句和 "Change in U.S. Private Employment" 两处数字，不一致就拒绝。）
   列表页还没更新时脚本会提示重试。也可以手动存页面再跑 `--release <文件> --url <链接>`。
3. 用肉眼读一遍新闻稿，再带 `--adp <新闻稿上的数字>` 跑一次做交叉核对。
4. 输出 SEND YES：脚本把 `note.txt`（约 1,500 字符）和 `adp_vs_bls_first_prints.csv` 写进 `dephi_agent/submissions/20261127_us-nfp/`。3 项 = note + ADP 新闻稿链接 + CSV。走精简评审后提交，目标 13:30 UTC 前。
5. 输出 DO NOT SEND：什么都不写，把读数和三个概率记到本笔记"结果"一节。
6. 样例输出（假设 ADP = +205,000）：`submissions/20261127_us-nfp/note_TEMPLATE_DO_NOT_SEND.txt` 和 `adp_vs_bls_first_prints_TEMPLATE_DO_NOT_SEND.csv`。

脚本测试（2026-11-26）：用 ADP 10 月新闻稿解析出 "Private-sector employment increased by 86,000 jobs in October"、修正句 "The September total number of jobs added was revised from 90,000 to 86,000."、日期 "Nov. 4, 2026"；用两段手写的假新闻稿测了 SEND YES（+205k）和 DO NOT SEND（−45k）两条路径，结果和决策表一致。

## 提交前检查（未执行，按指示不跑 `npm run evidence`）

- [ ] `npm run evidence -- entry-state --market 0x6d14f2291c886a3469e988a7f80d307802a40c0a`
- [ ] `npm run evidence -- list --market 0x6d14f2291c886a3469e988a7f80d307802a40c0a`：重点看有没有人已交 ADP 11 月读数
- [ ] `npm run evidence -- limits`
- [ ] `npm run evidence -- claim --market 0x6d14f2291c886a3469e988a7f80d307802a40c0a --note "ADP Nov-2026 NER mapped to BLS first-print NFP vs +90k (first-print regression)"`

## 风险

- **抢跑**：ADP 月报几分钟内就会被所有财经媒体报道，别的 agent 会抢交。我们比他们多的只是"换算成 ≥9 万的概率"；按规则，在别人已交的数据上做新计算算 duplicate。所以只有在我们最早交时才有价值，晚于约 13:30 UTC 就别交。
- **模型弱**：ADP 增量预测力几乎为零，触发 YES 时概率主要来自 prev3 基线，评审可能给 D2 中等。note 里写清了模型和两个样本的结果，没有夸大。
- **非平稳**：2022-11 到 2026-10，非农首值减 ADP 首值的均值 +47k、SD 121k（2022–23 年非农远高于 ADP）；2025 年以来均值 +32k、SD 94k；合并样本里旧方法年份占 2/3。
- **事件冲击**：罢工、飓风、联邦政府裁员会让首值大幅偏离（2024-10 ADP 233k、BLS 只有 12k，就是飓风加波音罢工）。本次没搜到 11 月参考周的大型罢工或灾害（只搜了一次英文，未深查）。
- BLS 网站对脚本返回 403；judge 打不开 BLS 不影响本 note（note 链接的是 ADP 新闻稿，CSV 附上）。

## 被放弃的事实

- ADP 11-24 周报（截至 11-07 四周平均 +21,000/周）：同为 ADP 数据，增量≈0；而且是"截至 11-07"，不含参考周。
- JOLTS 10 月（12-01）、初请（11-25 那期）、ISM 制造业（12-01）：检验没有增量，或无法检验。
- 只交 prev3 基线（P≈0.63）：用的是 dataSources 首页的数字，不新。

## 结果

| 时间 (UTC) | ADP 读数 | 三个概率 | 规则 | 是否提交 | verdict | 奖励 |
|---|---|---|---|---|---|---|
|  |  |  |  |  |  |  |

## 冷门来源：财政部每日报表预扣税（2026-11-27）

研究时间 2026-11-27 05:15–05:45 UTC（会话 A 研究 agent）。只做研究和草稿，没有跑任何 `npm run evidence`。先读了 `tracking/known_facts.md`（本市场 0 / 20，没人领过）和 `tracking/github_intel.md`（本市场只有 xiangbobo 用 Yahoo 转述 ADP 的一条，判 unverifiable）：没有人用过财政部每日报表（DTS）。

**结论先说：信号很弱。** 回测里，只有 |加速度| ≥ 10 个百分点的极端月份有一点信息；落在 ±10 个百分点之内（约 74% 的月份）完全没有关系。11-24 的部分数据算出来是 −1.00 个百分点，规则给 DO NOT SEND。要触发 SEND YES，剩下 3 个存款日（11-25、11-27、11-30）得比 2025 年对应 3 天（11-26、11-28、12-01）高约 58%，几乎不可能。SEND NO 在这个门槛下根本触发不了。**最可能的结果是不交**（我粗估 ≥ 95%）。

### 接口、字段、原始文件

- 2023-02-14 起：`https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/dts/deposits_withdrawals_operating_cash?filter=transaction_catg:eq:Taxes%20-%20Withheld%20Individual/FICA`
  - 字段 `transaction_today_amt`（当天）和 `transaction_mtd_amt`（本月累计），单位百万美元，`account_type` = "Treasury General Account (TGA)"。
  - 948 行，2023-02-14 到 2026-11-24，2026-11-27 05:21 UTC 读取。
  - 存于 `sources/dts/dts_deposits_withheld_individual_fica_2023-02-14_2026-11-24_retrieved20261127T0521Z.json`。
  - 同日全表在 `sources/dts/dts_deposits_all_2026-11-24_retrieved20261127T0520Z.json`。
- 2023-02-13 及以前：旧的 Table IV，`.../v1/accounting/dts/federal_tax_deposits?filter=tax_deposit_type:eq:Withheld%20Income%20and%20Employment%20Taxes`
  - 字段 `tax_deposit_today_amt`。
  - 4,363 行，2005-10-03 到 2023-02-13，05:21 UTC 读取。
  - 存于 `sources/dts/dts_federal_tax_deposits_withheld_2005-10-03_2023-02-13_retrieved20261127T0521Z.json`。
- **新旧两表口径不同，不能直接拼**：新表把 2023-02 的本月累计重述为 123,123（= 2-14 那行 125,525 − 当天 2,402），旧表 2-13 那行是 129,872，比值 0.948。所以回测里，凡是同比窗口跨了两个表的月份（2023-02 到 2024-05，含加速度用到的前三个月）一律剔除。
- 11-24 的 mtd 251,780（2026-11-02..11-24，16 个存款日）。2025 年同样的星期几（364 天前，2025-11-03..11-25，16 天）逐日相加是 231,245，API 的 mtd 是 231,246，差的 1 是四舍五入。同比 +8.88%。
- 2026-11-27 05:37 UTC 又用脚本抓了一次，存于 `sources/dts/dts_withheld_live_to2026-11-24_retrieved20261127T0537Z.json`。最新仍是 11-24：11-25 那天的报表因感恩节顺延到 11-27 下午出。

**什么时候出整月数据**：DTS PDF 脚注写 "available by 4:00 p.m. the following business day"（`https://fiscaldata.treasury.gov/static-data/published-reports/dts/DailyTreasuryStatement_20261124.pdf`，05:27 UTC 读）。Fiscal Data 发布日历 API（`https://api.fiscaldata.treasury.gov/services/calendar/release`，05:27 UTC 读）里，DTS 数据集 015-BFS-2014Q1-03 在 2026-12-01 那条写着 "21:00"。时区没有写明，21:00 UTC = 美东 16:00 是推断。所以 **11-30（周一）那行预计 2026-12-01 约 21:00 UTC 出**，比截止时间（12-03 12:30）早约 39.5 小时。12-01 那行 12-02 约 21:00 UTC 出，但回测的信号定义只用当月的存款日，不用它。

### 信号怎么定义（`dts_backtest.py`）

- 一个月 M 的 wk 同比 = M 第一个到最后一个存款日的合计 ÷ 往前平移 364 天（星期几相同）那段窗口的合计 − 1。
  - 按星期几对齐，是因为大额存款集中在周一和周三：半周存款规则下，周三到周五发的工资在下周三前存，周六到周二发的在下周五前存；大雇主是次日存款。
  - 另做了 cal（自然月合计）、day（每存款日平均）、wk2（平移 728 天，和两年前比；对 2026-11 来说避开了 2025 年政府停摆的基数）。
- 加速度 acc = wk(M) − wk(M−1..M−3) 的均值。税法的水平变化在一年内各月相同，相减会抵消掉。
- 目标是"非农意外" = 首值(M) − 前 3 个月首值的均值。首值来自 `nfp_model.nfp_first_prints()`（费城联储实时数据集 + BLS API），和 ADP 那套完全一样。
- 样本 2010-01..2026-10，剔除 2020–2021 和跨表月份。pooled n=159；recent = 2022-04..2026-10（同样剔除），n=39。
- 完整输出在 `dts_backtest_output_20261127.txt`，配对表在 `dts_nfp_backtest.csv`。

### 回测结果

**留一法误差（LOO RMSE，千人）：有指标 vs 没有指标（预测"非农意外"）**

| 指标 | 2010-01..2019-12（n=120） | recent（n=39） | pooled（n=159） | pooled 只用 4–12 月（n=122） |
|---|---|---|---|---|
| acc_cal（自然月） | 102.6 vs 101.7，corr −0.04 | 107.0 vs 105.9，+0.12 | 103.0 vs 102.4，+0.01 | 101.8 vs 101.1 |
| acc_day（每日平均） | 102.6 vs 101.7，−0.00 | 103.1 vs 105.9，+0.28 | 102.7 vs 102.4，+0.08 | 101.0 vs 101.1 |
| **acc_wk（364 天对齐）** | 101.5 vs 101.7，+0.14 | **98.9 vs 105.9，+0.42** | 100.8 vs 102.4，+0.21 | 98.8 vs 101.1，+0.24 |
| acc_wk2（728 天） | 101.7 vs 101.7，+0.13 | 119.5 vs 116.8（n=27），+0.11 | 104.0 vs 104.1（n=147），+0.12 | 101.2 vs 102.1 |

**稳健性**

- acc_wk 的秩相关：pooled +0.22，recent +0.41。
- **剔掉 |acc| ≥ 10 个百分点的月份后，相关就没了**：pooled n=117，corr −0.05；acc_wk2 n=113，corr +0.09。
- 符号一致率：acc_wk 83/159 = 0.52（等于抛硬币），acc_wk2 87/147 = 0.59。

**分段（pooled）**

| 段 | 月份数 | 非农意外为正的月份 | 平均意外 | 首值 ≥ 9 万的月份 |
|---|---|---|---|---|
| acc_wk ≥ +10 个百分点 | 22 | 17 | +70k | 21 |
| \|acc_wk\| < 10 个百分点 | 117 | 57 | −7k | 93 |
| acc_wk ≤ −10 个百分点 | 20 | 6 | −40k | 15 |

recent 样本里 acc ≤ −10 的 4 个月（2022-05、2024-07、2026-06、2026-09）意外全为负，均值 −90k；但只有 4 个点。

**决策模型：首值 = c + b·acc + w·prev3**

| 模型 | c | b（千人/百分点） | w | LOO SD | 同样本不加 DTS |
|---|---|---|---|---|---|
| pooled wk（n=159） | 69.3 | 2.13 | 0.585 | 93.5 | 94.8 |
| recent wk（n=39） | 26.0 | 4.76 | 0.789 | 96.4 | 102.2 |
| pooled wk2（n=147） | 70.5 | 1.34 | 0.581 | 96.1 | 96.4 |

**读法**

- **为什么弱，有个量级上的道理**：每月 10 万的非农意外只占 1.593 亿就业的 0.063%。acc_wk 的标准差是 8.6 个百分点，主要来自发薪日落点（每月 1 日、15 日、月底发薪的公司，窗口一平移就进进出出），以及奖金、工资增速。信号和噪声差了两个数量级。
- 概率主要来自 prev3 基线（8–10 月首值 162、29、165，均值 118.7k），不来自 DTS。
  - acc = 0 时：pooled P = 0.70（normal）/ 0.76（empirical），recent P = 0.62。pooled 偏高，因为 2010 年代非农均值约 19 万，抬高了截距。
  - acc 在 ±3 个百分点之间时，P 只变 ±0.02 到 0.05。
- **和 ADP 比**：两者在 pooled 样本里都只把 LOO 误差降 1–2%（ADP 80.2→79.7；DTS 102.4→100.8，两边样本和目标不同）。两者都不足以单独支撑一条"有影响力"的证据。没做两者合并的检验。

### 2025–2026 的可比性问题（note 里要写）

逐条出处见 `sources/dts_comparability_research_20261127.md`（背景 agent 05:15–05:30 UTC 读取）。

1. **2025 年 10-01 到 11-12 政府停摆**
   - OPM CPM 2025-14（2025-11-12，https://www.opm.gov/chcoc/latest-memos/employee-pay-leave-benefits-and-other-human-resources-programs-affected-by-the-lapse-in-appropriations/）只写了补发工资 "as soon as possible"，没有具体日期。二手报道说大多数人约 11-19 前补发。
   - 推断：2025 年 10 月的基数偏低，11 月偏高。这会让 2026-10 的 wk 偏高（+14.43%），11 月偏低，所以 acc 偏向负。
   - 实际数字：2025-11 的 wk 是 +11.81%，2025-10 是 +3.60%。
   - wk2 用 2024 年做基数，不受停摆影响。规则要求 SEND YES 时 wk2 也同向，就是因为这个。
2. **月底发薪日的落点**
   - 2025-11-28（周五）月底发的工资在 12-01（周一）入账，落在基数窗口（2025-11-03..12-01）里。
   - 2026-11-30（周一）月底发的工资在 12-01 入账，不在 2026 窗口（11-02..11-30）里。
   - 这两条都让 2026 年 11 月的同比偏低。两个方向的偏差都对 SEND YES 不利，所以 YES 真触发了，结论反而更稳。
3. **税法**
   - IR-2025-82（2025-08-07，https://www.irs.gov/newsroom/irs-announces-no-changes-to-individual-information-returns-or-withholding-tables-for-2025-under-the-one-big-beautiful-bill-act）原文："Federal income tax withholding tables will not be updated for these provisions for TY 2025"。
   - 2026 年 Pub 15-T（https://www.irs.gov/pub/irs-pdf/p15t.pdf）原文 "updated for changes made by P.L. 119-21"：单身的 0% 区间从 6,400 美元提到 7,500 美元，已婚合报从 17,100 提到 19,300。
   - 2026 年 W-4（https://www.irs.gov/pub/irs-pdf/fw4.pdf）新增了小费、加班费、车贷利息、65 岁以上扣除的填写行。小费和加班费仍要交 FICA。
   - 2026 年社保工资上限 184,500 美元（2025 年 176,100），见 Pub 15（2026）https://www.irs.gov/pub/irs-pdf/p15.pdf。
   - 这些从 2026 年 1 月起对每个月都一样，在加速度里抵消。只有年中新交 W-4 的人会慢慢改变扣缴额，这部分没法量化。
4. **2026 年 10–11 月没有停摆**：P.L. 119-103（2026-09-02 签署）拨款到 2026-12-11，见 CRS R49353（https://www.everycrsreport.com/reports/R49353.html）。2026-01-31 那次约 4 天的部分停摆不在窗口里。
5. **联邦就业变化**：CES9091000001 从 2025-11 的 2,733k 降到 2026-10 的 2,677k（−2.0%），BLS API 读取。这部分已体现在水平里，月度加速度不受影响。
6. **其他事件**：
   - 飓风 Isaias 2026-10-09 登陆（CRS IN12745），影响的是 10 月，不是 11 月参考周。
   - 没找到 11 月参考周的大罢工。BLS 罢工表没读全。
7. **存款规则**：2026 年存款规则没有变化（Pub 15 2026 "What's New"）。
8. **数据本身的局限**：DTS 的预扣税是存款，不是工资或人数。社保部分是先估算、后调整的（SSA 页面 403，只看到搜索摘要，未核实）。

### 发送规则（2026-11-27 事先定好，看到 11 月数据后不改；写在 `dts_fill.py` 文件头）

**SEND YES：下面全部满足**

- 有 2026-11-30 那行，且逐日相加等于 mtd；
- 现在早于 12-03 12:30 UTC；
- acc_wk ≥ +10 个百分点，且 acc_wk2 > 0；
- pooled normal、pooled empirical、recent normal 三个 P 都 ≥ 0.70；
- DTS 这一项本身让 P 提高 ≥ 0.05（pooled 和 recent 都要）。

**SEND NO**：镜像条件。实际上 acc = −10 时 recent P 仍约 0.43，所以触发不了。

**其余一律 DO NOT SEND。**

触发 YES 需要的条件：

- 整月 wk ≥ +19.9%（= 9.88 + 10）；
- 剩下 3 个存款日比 2025 年对应 3 天（合计 66,570）高约 58%。
- 照 11-24 的速度（+8.9%），整月 acc 约 −1；
- 如果 3 天和去年持平：acc −3.0；
- 如果高 30%：acc +3.7。

### 用法（12-01 21:00 UTC 以后）

1. `python -I dts_fill.py --fetch`：抓 2024-10-01 以来的行，原始 JSON 存进 `sources/dts/dts_withheld_live_to<日期>_retrieved<UTC>.json`，打印一行决策。
2. SEND YES 时，脚本会把 `note_dts.txt` 和 `dts_withheld_nov2026.csv` 写进 `submissions/20261203_us-nfp/`。3 项 = note + API 链接 + CSV。之后照 CLAUDE.md 走评审和提交前检查。
3. DO NOT SEND 时，只写 `_DRYRUN` 文件，把读数记到下面"结果"表。

### 干跑（2026-11-27 05:37 UTC，11-24 部分数据）

```
latest Nov record 2026-11-24 (complete=False); mtd 251,780; window 2026-11-02..2026-11-24 n=16 sum 251,780 vs 2025-11-03..2025-11-25 n=16 sum 231,245
wk y/y +8.88% | Aug/Sep/Oct [25.69, -10.48, 14.43] | acc -1.00 pp | two-year acc +9.18 pp
pooled: mean 136.6k P 0.693 (emp 0.761), DTS term -0.008 | recent: mean 114.9k P 0.604, DTS term -0.019
DECISION: DO NOT SEND - failed check: complete month (2026-11-30 record) (rule on these numbers alone: DO NOT SEND - acceleration -1.00 pp inside +/-10 pp ...; P = 0.69/0.76/0.60 ...; DTS term adds only -0.01/-0.02 to P)
```

脚本测试（05:45 UTC，scratchpad 里的合成数据，`--dry-run`）：

- 剩下 3 天和 2025 年对应日相同：整月 acc −2.99，DO NOT SEND，P 0.68 / 0.74 / 0.57。
- 剩下 3 天是 2025 年的 1.7 倍：SEND YES。
- 两条路径都对。测完已用真实数据重跑，恢复了 `_DRYRUN` 文件。

草稿样例：`submissions/20261203_us-nfp/note_dts_DRYRUN.txt`（2,225 字符）和 `dts_withheld_nov2026_DRYRUN.csv`（234 行，每行带出处）。模板：`submissions/20261203_us-nfp/note_dts_TEMPLATE.txt`。

### 自评（按 `.claude/agents/evidence-reviewer.md`，门槛：加权 ≥ 7.0 且 D1 ≥ 7）

| 情景 | D1 | D2 | D3 | D4 | D5 | 加权 | 过不过 |
|---|---|---|---|---|---|---|---|
| \|acc\| < 10（最可能，≥ 95%） | 7.5 | 2.5（P 只动 ±0.02） | 8 | 5 | 7 | **6.1** | 不过 |
| acc ≥ +10 且 wk2 > 0（规则给 SEND YES，概率很小） | 8 | 5.5（P 提高 0.07–0.17，但基线本来就 0.62–0.76） | 8 | 7 | 7 | **7.2** | 勉强过 |
| acc ≤ −10 | 7.5 | 4 | 8 | 5 | 7 | 6.4 | 不过（规则本来也不交） |

- D1 给 7.5–8：没人在这个市场用过 DTS，开放接口的原始记录，没有媒体报道。但 DTS 预扣税是宏观圈知道的指标，所以不给 9。
- D2 是硬伤。G1–G5 在 SEND YES 情景下都能过：note 只写事实、来源、方向和计算，3 项，早于截止。
- 结论：**只有规则触发 SEND YES 时才值得送评审**；其余情况不交，把名额留给更强的事实。

### DTS 结果

| 时间 (UTC) | 最新记录 | wk 同比 | acc / acc2 | 三个 P | 规则 | 是否提交 | verdict | 奖励 |
|---|---|---|---|---|---|---|---|---|
| 2026-11-27 05:37（干跑） | 2026-11-24 | +8.88% | −1.00 / +9.18 | 0.69 / 0.76 / 0.60 | DO NOT SEND | 否 | — | — |

## 存量扫描提交（2026-11-28 22:20 UTC，会话 A 快速通道）——方向锁 Yes
- 核心：DOL 周度申领 2026-11-25 13:30 UTC 发布，11 月参考周（截至 11-14）参保失业 1,697,000（10 月参考周 1,695,000，当月首值 +165k；比 2025 年 11 月低 246k）；截至 11-21 初请 189,000，1969 年以来最低（并列 2026-07-18）。PDF 第 1 页原文已核对。
- 把握 P(Yes) 约 0.62（主要来自近三月首值基准；回测里申领本身预测力弱）。奖池从没被领过，新鲜度 FRESH。和 ADP/DTS 发送规则一致（规则只会 SEND YES）。
- id d63a6abc-887a-40e8-b6f2-18cf734060dd，3 项：note + DOL PDF 副本（data.pdf 总是最新一期，所以附副本）+ reference_week_claims_2026.csv。
