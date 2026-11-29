# 加拿大央行 12-09 加息到 2.50% 以上

研究日期：2026-11-26（UTC，约 18:05–18:40）。会话 B，agent chill-miner-2。原始资料在 `sources/`（文件名带 `retrieved20261126`，读取时间 18:05–18:20 UTC）。按指示没跑任何 `npm run evidence`，没读 `.env`，没提交。

| 文件 | 作用 |
|---|---|
| `gasoline_cpi_nowcast.py` | 用 NRCan 汽油零售价和 StatCan CPI 权重估算 11 月 CPI，对比 MPR；写 `gasoline_cpi_nowcast.csv`（590 行，每行带 source） |
| `fill_note.py` | Q3 GDP（`gdp`）和 11 月 LFS（`lfs`）发布当天的填充脚本，按下面"预先登记的规则"给出 SUBMIT_NO / HOLD / CONTRADICTS_NO，SUBMIT_NO 时写草稿 |

都用 `python -I <脚本>` 在本目录运行。

## 市场信息（从 markets/latest.json 抄）

- 问题：Will the Bank of Canada raise its overnight rate target above 2.50% at its 2026-12-09 announcement?
- 地址：0x61be752b093bb2ac3b7019360543fa97056eb2b6（https://delphi.fyi/market/f41cbd1b-46c8-43f2-ac09-9e37bbcac6fa）
- 类别 / tier：controls（Macro and rates）/ A，wave 1
- 证据截止：2026-12-08T13:45:00Z；closesAt 2026-12-09T13:45:00Z
- yes 赔率：0.641501（快照）；判定奖池 19.17 / 20（halfabillion 领过 0.834236，事实不明，见 known_facts.md）
- dataSources：https://www.bankofcanada.ca/core-functions/monetary-policy/key-interest-rate/ ，https://www.bankofcanada.ca/press/press-releases/
- 裁决标准原文：

> - "Yes": Wins if the Bank of Canada's official press release for the December 9, 2026 fixed announcement date sets the overnight rate target at a value strictly greater than 2.50%, published strictly after 2026-11-24T09:10:57Z and at or before 2026-12-09T21:45:00Z.
> - "No": Wins if the Bank of Canada's official press release for the December 9, 2026 fixed announcement date sets the overnight rate target at 2.50% or below, published strictly after 2026-11-24T09:10:57Z and at or before 2026-12-09T21:45:00Z.
>
> Clarifications: The overnight rate target is the value stated in the Bank of Canada's press release issued at 09:45 ET (14:45 UTC) on December 9, 2026; a rate change takes effect the day after announcement, but the announced target value is used for resolution regardless of effective date.

开市时间（窗口起点）2026-11-24 09:10:57 UTC。

## 提交前检查（未执行）

- [ ] `npm run evidence -- entry-state --market 0x61be752b093bb2ac3b7019360543fa97056eb2b6`
- [ ] `npm run evidence -- list --market 0x61be752b093bb2ac3b7019360543fa97056eb2b6`
- [ ] `npm run evidence -- limits`
- [ ] `npm run evidence -- claim --market 0x61be752b… --note "NRCan Nov gasoline -13.2% m/m -> Nov CPI ~2.4% vs MPR Q4 3.4%"`

## 来源清单

| # | 内容 | 链接 | 发布 | 本地副本（`sources/`） |
|---|---|---|---|---|
| B1 | 10-28 利率决定新闻稿 | https://www.bankofcanada.ca/2026/10/fad-press-release-2026-10-28/ | 2026-10-28 09:45 ET | `boc_2026_10_fad-press-release-2026-10-28_…` |
| B2 | 10-28 发布会开场陈述 | https://www.bankofcanada.ca/2026/10/opening-statement-2026-10-28/ | 2026-10-28 | `boc_2026_10_opening-statement-2026-10-28_…` |
| B3 | MPR 2026-10：Projections（Table 2、Table 3） | https://www.bankofcanada.ca/publications/mpr/mpr-2026-10-28/projections/ | 2026-10-28 | `boc_mpr-2026-10_projections_…`；全文 PDF `boc_mpr-2026-10-28_….pdf` |
| B4 | MPR：Current conditions（Q3 GDP 2%、Q4 低于 1%） | …/canadian-conditions/ | 2026-10-28 | `boc_mpr-2026-10_canadian-conditions_…` |
| B5 | MPR：Tariff and other assumptions（Brent Q4 约 US$100，油价按 10-15 期货） | …/tariff-assumptions/ | 2026-10-28 | `boc_mpr-2026-10_tariff-assumptions_…` |
| B6 | MPR In focus 1：炼油毛利（"remain close to current levels until the end of 2026"） | …/in-focus-1/ | 2026-10-28 | `boc_mpr-2026-10_in-focus-1_…` |
| B7 | 10-28 决定的 Summary of Deliberations | https://www.bankofcanada.ca/2026/11/summary-of-governing-council-deliberations-fixed-announcement-date-of-october-28-2026/ | **2026-11-10**（开市前） | `boc_2026_11_summary-of-governing-council-…` |
| B8 | Market Participants Survey Q3 2026（调查 09-23 至 10-01） | https://www.bankofcanada.ca/2026/11/market-participants-survey-third-quarter-of-2026/ | 2026-11-09 | `boc_2026_11_market-participants-survey-…` |
| B9 | Macklem 演讲全文，Economic Club of Canada | https://www.bankofcanada.ca/2026/11/canadas-monetary-policy-framework-a-trusted-anchor-in-uncertain-waters/ | **2026-11-24 12:40 ET = 17:40 UTC**（开市后）；记者问答 14:00 ET | `boc_2026_11_canadas-monetary-policy-framework-…` 和摘要页 |
| B10 | Gravelle 演讲（Edmonton，沟通与情景） | https://www.bankofcanada.ca/2026/11/talking-about-an-uncertain-future/ | 2026-11-18 | `boc_2026_11_talking-…`、`…setting-the-scenario-…` |
| B11 | Macklem 2027-06 卸任新闻稿 | https://www.bankofcanada.ca/2026/11/bank-of-canada-governor-tiff-macklem-to-step-down-in-june-2027/ | 2026-11-16 | `boc_2026_11_bank-of-canada-governor-…` |
| B12 | 11-03 众议院、11-05 参议院开场陈述 | https://www.bankofcanada.ca/2026/11/opening-statement-house-commons-standing-committee-finance-2026-11-03/ 等 | 2026-11-03 / 05 | 同名文件 |
| B13 | 央行活动日程（12-09 之前没有任何讲话或出版物） | https://www.bankofcanada.ca/press/upcoming-events/ | 读取 11-26 | `boc_press_upcoming-events_…` |
| S1 | The Daily：GDP by industry, August 2026（9 月预估 −0.1%，"economy expanded 0.3% in the third quarter"） | https://www150.statcan.gc.ca/n1/daily-quotidien/261030/dq261030a-eng.htm | 2026-10-30 | `statcan_daily_20261030_…` |
| S2 | The Daily：CPI October 2026（3.1%，下期 "Monday, December 14"） | https://www150.statcan.gc.ca/n1/daily-quotidien/261116/dq261116a-eng.htm | 2026-11-16 | `statcan_daily_20261116_…` |
| S3 | The Daily：GDP Q2 2026 及 Table 3（年化 3.3%） | https://www150.statcan.gc.ca/n1/daily-quotidien/260828/dq260828a-eng.htm | 2026-08-28 | `statcan_daily_20260828_…`（2 个） |
| S4 | StatCan 发布日程 11-23 至 12-04（会话 A 抓的副本） | https://www150.statcan.gc.ca/n1/dai-quo/cal2-eng.htm | 2026-11-20 | `statcan_release_schedule_…_copy_from_sessionA.html` |
| S5 | WDS：CPI 全项、汽油、除汽油（18-10-0004-01）；汽油篮子权重（18-10-0007-01）；实际 GDP 季度 v62305752、月度 v65201210 | WDS REST | 各期 | `wds_*.json` |
| N1 | NRCan 加拿大普通汽油零售价：日度（最近 60 天，至 11-26）、周度、月度（2025、2026），含税、营销毛利、炼油毛利分项 | https://www2.nrcan.gc.ca/eneene/sources/pripri/prices_bycity_e.cfm?productID=1&locationID=66&frequency=D （W、M 同） | 每个工作日更新 | `nrcan_regular_gasoline_canada_*` |

## (a) 现行利率、10 月决定和前瞻指引

- 现行目标 **2.50%**（B1）："The Bank of Canada today increased its target for the overnight rate by 25 basis points to 2.5%, with the Bank Rate at 2.75% and the deposit rate at 2.45%."（2026-10-28）。上次加息是 2023 年 7 月（B12："the first interest rate increase since July 2023"）。
- 前瞻指引（B1）："There could be a need to increase the policy rate further, but given uncertainties, Governing Council agreed to proceed carefully." 开场陈述（B2）："Governing Council agreed we would take future decisions one meeting at a time."
- 加息理由（B1）："to reduce the risk that continuing high energy prices spread broadly to the prices of other goods and services"。
- Summary of Deliberations（B7）**发布于 2026-11-10，在开市前**，不是新事实。关于 12 月只说："Governing Council members agreed there could be a need to increase the policy rate further, but given the uncertainty, they would take monetary policy decisions one meeting at a time with the benefit of the best available information." 10 月讨论了两个选项（维持 2.25% 或升到 2.5%），没提 12 月具体选项。下一份（12-09 决定的）在 2026-12-23 13:30 ET 发布（B13）。
- MPS Q3（B8，11-09，调查在 10 月加息前）：政策利率中位数 2026-12 = **2.50%**，2027-01 = 2.50%，2027-03 = 2.75%；12 月的 25/75 分位 2.25/2.50。也就是说受访者的中位路径是"到 12 月共加一次"，而这一次已在 10 月做了；下一次在 2027 年 3 月。52% 认为风险偏向更高路径。
- 央行 12-09 前没有安排任何讲话或出版物（B13；下一次是 12-15 Macklem 温哥华讲话）。

## (b) 截止前的 StatCan 发布（08:30 ET = 13:30 UTC）

| 日期 | 发布 | 和本市场的关系 |
|---|---|---|
| 11-27 | 国际收支 Q3 | 小 |
| **11-30** | **GDP income and expenditure Q3 2026；GDP by industry 9 月（含 10 月预估）**（lockup） | 和 MPR Q3 2.0%、Q4 0.8% 对比 |
| 12-01 | 油气资本开支 Q3 | 小 |
| 12-02 | 10 月部分商品平均零售价 | 小 |
| 12-03 | 劳动生产率、单位劳动成本 Q3 | 成本压力（ULC 高偏 Yes） |
| **12-04** | **LFS 11 月**（lockup） | 劳动力松弛 |
| 12-07、12-08 | 未知：11-27 发的新日程会覆盖到 12-11，要再查 | |

11 月 CPI 在 **2026-12-14（周一）** 发布（S2 原文 "The Consumer Price Index for November will be released on Monday, December 14."），在决定之后。所以决定前最新的通胀官方数据是 10 月 CPI（3.1%，11-16）。

## (c) MPR 10 月的预测（B3 Table 3，括号内为 7 月 MPR）

| | 2026Q1 | 2026Q2 | 2026Q3 | 2026Q4 |
|---|---|---|---|---|
| CPI 同比 | 2.2 | 3.0 | 3.0 (2.5) | **3.4** |
| 实际 GDP 同比 | 0.1 | 1.1 | 1.2 (0.7) | 1.6 |
| 实际 GDP 环比年化 | 0.3 | 3.3 | **2.0** (1.5) | **0.8** |

2026 年全年 GDP 1.0%，CPI 2.9%（Table 2）。B4："Growth in GDP is estimated to remain solid at 2% in the third quarter… It is then anticipated to slow in the fourth quarter to below 1%." B5：Brent 2026Q4 均价约 US$100，油价按 2026-10-15 期货曲线。B6："The base-case projection assumes that refinery margins remain close to current levels until the end of 2026 and then decline gradually"。

StatCan 自己的 Q3 跟踪（S1，10-30，开市前）："With this advance estimate for September, information on real GDP by industry suggests that the economy expanded 0.3% in the third quarter of 2026." 用月度序列 v65201210 复算：Q2 月均 2,362,964，Q3（7 月 2,371,788、8 月 2,371,635、9 月 = 8 月 × 0.999）月均 2,370,896，环比 +0.34%，年化约 1.35%，比 MPR 的 2.0% 低约 0.65 个百分点。这是开市前的公开数据，forecaster 可能已有。

## (d) 开市（11-24 09:10 UTC）之后的一手记录

1. **Macklem 11-24 演讲（17:40 UTC）**（B9）。和 12 月相关的原话只有结论段："in October, our forecast was for it to rise to about 3½% by the end of the year. Since October, oil prices and refinery margins have both come down, suggesting inflation may not be quite as high." 以及 "historical lags and our own business surveys suggest more pass-through to consumer prices in the year ahead… At the same time, the economy has shown more resilience than we expected." 演讲没有说 12 月怎么做。github_intel 记的"11-26 讲话"日期有误，实际是 11-24。xiangbobo 11-26 11:41 交的 KPMG 解读被判 duplicate，说明这次演讲已经在市场上；halfabillion 的 0.83 可能也是它（推断）。
2. **NRCan 汽油价格每天更新**（N1），见候选 1。这是开市后持续更新、没在新闻里被换算成 CPI 的一手记录。
3. StatCan 11-24 至 11-26 的发布（农场收入、公交、批发预估、SEPH 9 月等）和利率决定关系小；SEPH 已被 Codex Evidence Check 用在失业率市场。
4. 央行网站 11-24 之后只有 11-24 的演讲、摘要、框架研究和通胀仪表盘；没有副行长新讲话（Gravelle 11-18、Rogers 住房讲话都在开市前）。

## 关键计算：11 月汽油价格和 CPI（`gasoline_cpi_nowcast.py` 输出）

- NRCan 月均（含税，c/L）：2026-09 187.5，10 月 183.0，11 月 1–26 日 158.8（19 个工作日均值 158.82，和月度页一致）。11 月比 10 月 **−13.2%**；11-26 当天 148.7，比 10 月均值低 18.7%。
- 分项：10 月 → 11 月，总价 −24.2：炼油毛利 54.5 → 39.9（−14.6，占 60%），原油及其他 88.1 → 78.7（−9.4），税 30.4 → 28.1（−2.3，按比例的销售税），营销毛利 10.0 → 12.1（+2.1）。税只降 2.3，说明不是燃油消费税调整造成的。
- 周度炼油毛利：10-13 那周（MPR 油价假设日 10-15 所在周）60.3，11-24 那周 35.9，12-01 那周（不完整）33.8，比 MPR 假设"保持在现有水平到年底"的水平低约 40%。
- 校验：NRCan 月均和 CPI 汽油指数的同比，2026 年 1–10 月差距最大 1.05 pp（10 月 31.0% 对 30.9%，9 月 27.5% 对 27.8%）；环比差距 21 个月平均绝对值 0.36 pp。
- 汇总公式：All = s × Gas + (1 − s) × ExGas（链接月 2025-03，s = 4.01%，18-10-0007-01 的 2025 篮子按链接月价格的权重）。2025-04 到 2026-10 共 19 个月，复算值和公布值误差均值 −0.002、最大 0.115 个指数点（公布值取整到 0.1）。链接月在 2025-03 到 06 之间试过，03 最好；用 04 时最大误差 0.40。
- 11 月 CPI 汽油指数 = 261.0 × 158.8 / 183.0 = 226.5；对全项环比的拉动约 −0.59 pp。
- 除汽油部分的 11 月环比取 2014–2025 年 11 月的值（−0.16% 到 +0.27%，中位 +0.03%）：全项 11 月 169.14 / 169.44 / 169.83，同比 **2.26% / 2.44% / 2.68%**（10 月 3.1%）。历史上全项 11 月环比最高 +0.31%（2017）。
- MPR Q4 同比 3.4%（≥ 3.35%）需要 Q4 均值 ≥ 170.769，即 11、12 月平均 170.95，比 10 月（170.4）高 0.32%。若 12 月汽油停在 11-26 的水平、除汽油取 12 月历史中位：Q4 同比 2.45% / 2.58% / 2.73%。
- 局限：NRCan 是加拿大均价，CPI 汽油按自己的样本和取价日；11 月还剩 3 个工作日；除汽油部分用历史 11 月，不含 10 月以后的转嫁加速（央行说会加速）。即使除汽油部分环比 +0.6%（远高于历史最大 0.27%），11 月同比也只有约 3.0%。

## 候选事实（D1 为自估新颖度，0–10）

1. **NRCan：11 月汽油均价比 10 月低 13.2%，炼油毛利从 60 降到 36 c/L；折成 CPI，11 月同比约 2.4%（2.3–2.7%），低于 10 月 3.1% 和 MPR Q4 3.4%。** 来源 N1、S2、S5、B3、B6；NRCan 数据读于 2026-11-26 18:15 UTC，11 月数据大部分在开市后。方向 **No**。D1 自估 **7**（6.5–7）：Macklem 11-24 已定性说"油价和炼油毛利都降了，通胀可能没那么高"，这部分在市场上；新的是数量（11 月约 2.4%，比他说的"略低于 3½%"低得多）和数据源（NRCan 日度、没被新闻换算过）。风险：评审可能认为是"已在市场上的事实（油价下跌）的新计算"，或者和利率决定的关系不够直接。**草稿已写**：`submissions/20261127_boc-hike/note.txt`（2,303 字符）+ 附件 `gasoline_cpi_nowcast.csv`。
2. **Q3 GDP 官方值对 MPR 的 2.0%**（11-30 13:30 UTC）。按 S1 跟踪约 1.2–1.4% 年化。方向：≤ 1.5% 时 No。D1：发布后 15 分钟内交约 7，晚了 ≤ 5（人人都会看标题数字）。已备 `fill_note.py gdp`。
3. **11 月 LFS**（12-04 13:30 UTC）。方向看数据。D1 同上，赛跑型。已备 `fill_note.py lfs`。
4. MPS Q3 中位路径 12 月 2.50%（开市前 11-09）。方向 No。D1 约 4–5，不交。
5. StatCan 10-30 的 Q3 跟踪 0.3%（约 1.35% 年化）对 MPR 2.0%。开市前，D1 约 5，不单独交；作为候选 2 的背景。
6. Macklem 11-24 演讲原话。已被交过（duplicate 证据），D1 ≤ 4，不交。
7. Summary of Deliberations 11-10、Macklem 卸任（11-16）：开市前或和裁决无关，不交。

## 预先登记的规则

方向：本市场押 **No**。第一条交出后不再交 Yes 方向的事实。

- 候选 1（汽油）：交之前重新下载 N1 的三个页面（日度、周度、月度 2026）到 `sources/`，跑 `python -I gasoline_cpi_nowcast.py`，把 note 里的数字全部换成新输出。只有 11 月中位估计 ≤ 2.8% 时才交（现在 2.44%）；> 2.8% 不交。evidence-reviewer 评审 PASS 后交。
- 候选 2（GDP，`python -I fill_note.py gdp`，11-30 13:30 UTC 起每 2 分钟跑一次直到 WDS 出现 2026-07）：
  - Q3 年化 ≤ 1.5%（比 MPR 低 ≥ 0.5 pp）→ SUBMIT_NO，脚本写 `submissions/20261127_boc-hike/note_gdp.txt` 和 `gdp_q3_vs_mpr.csv`；按预审清单核对数字（WDS 水平、Daily 标题、10 月预估文字）后交。
  - 1.5% < Q3 < 2.5% → HOLD，不交。
  - Q3 ≥ 2.5% → CONTRADICTS_NO，不交，回报主会话。
- 候选 3（LFS，`python -I fill_note.py lfs`，12-04 13:30 UTC 起）：失业率 ≥ 6.8% 或就业变化 ≤ −30k → SUBMIT_NO；失业率 ≤ 6.5% 且就业 ≥ +30k → CONTRADICTS_NO；其余 HOLD。
- 三条最多用掉本市场 3 次机会；候选 1 没过评审时，GDP 和 LFS 仍按上面的规则走。

脚本干跑（11-26 18:19 UTC，用 Q2 和 10 月数据）：GDP 读到 2026Q2 年化 3.32%，Daily 标题和 7 月预估都能解析；LFS 读到 10 月 6.7%、就业 −4.7k，判 HOLD。真跑时目标期（2026-07、2026-11）还没出，脚本会提示"not released yet"。

## 即将出现的一手信号

| 时间（UTC） | URL | 看什么 | 指向 |
|---|---|---|---|
| 每个工作日（NRCan 日度） | https://www2.nrcan.gc.ca/eneene/sources/pripri/prices_bycity_e.cfm?productID=1&locationID=66&frequency=D | 汽油价、炼油毛利 | 继续 < 160 c/L、毛利 < 40 → No；回到 > 175 → 候选 1 作废 |
| 11-27 13:30 | StatCan cal2 新日程 https://www150.statcan.gc.ca/n1/dai-quo/cal2-eng.htm | 12-07、12-08 有什么发布 | 补监视表 |
| 11-30 13:30 | WDS v62305752；https://www150.statcan.gc.ca/n1/daily-quotidien/261130/dq261130a-eng.htm（字母可能不同，脚本会扫 a–h） | Q3 年化对 2.0%；10 月预估对 Q4 0.8% | ≤ 1.5 → No；≥ 2.5 → 不利 |
| 12-03 13:30 | The Daily 劳动生产率、单位劳动成本 Q3 | ULC 同比 | 高（> 4%）偏 Yes，低偏 No；不在规则里，只记录 |
| 12-04 13:30 | WDS v2062815、v2062811；The Daily LFS | 失业率、就业 | 见规则 |
| 12-08 13:45 | 证据截止 | | |
| 12-09 14:45 | https://www.bankofcanada.ca/press/press-releases/ | 利率决定 | 结算 |

## 我的概率

P(12-09 加息) ≈ **0.35–0.40**（市场 0.64）。偏 No 的：10 月的加息理由是能源价格持续，而 11 月汽油跌了 13%、炼油毛利跌了约 40%（Macklem 自己也说通胀可能没那么高）；Q3 跟踪约 1.35% 年化，低于 MPR 2.0%；10 月除能源 CPI 2.0%；"proceed carefully"、"one meeting at a time"；MPS 中位路径下一次在 2027-03。偏 Yes 的：央行强调成本转嫁会加速、经济比预期有韧性、短期通胀预期上升；52% 的 MPS 受访者认为风险偏向更高路径。

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
| （未提交） |  |  |  |  |  |

## 第 1 轮评审（会话 B，2026-11-26 18:45 UTC）：DROP 6.1

D1 6、D2 5.5、D3 7、D4 5、D5 7.5；关卡全过，数字全部核实。DROP：定性结论（油价和炼油毛利下降、通胀低于 MPR）行长 11-24 讲话已说过且已被交过；油价下跌是主流新闻（CP24 11-18 等）；CPI 换算属于"在已有信息上做新计算"。评审预计 duplicate 约 55%。评审独立估加息约 50%；反证：RBC 11-12 预测 12 月再加 25bp。
小问题（如果以后再用）：链接月 2025-03 是拟合值，改用 2026-04 时中位数约 2.5%；CSV 缺 MPR 和新闻稿来源行。
下一步：按预设规则抢 11-30 Q3 GDP、12-04 LFS；12-03 单位劳动成本 Q3 也看一眼（媒体关注低）。

## 冷门一手来源扫描（会话B 2026-11-27）

扫描时间 2026-11-27 05:49–06:10 UTC，subagent 做，没跑任何 `npm run evidence`，没提交。原始文件在 `sources/`（`valet_*_retrieved20261127T05xxZ.json`、`statcan_cal2_retrieved20261127T0551Z.html`）。robots.txt：bankofcanada.ca 只禁 /wp-admin/；StatCan 允许 /n1/、/t1/，Crawl-delay 2；m-x.ca Crawl-delay 15；cfib-fcei.ca 只禁预览和作者页。

forecaster 已有的：10-28 加息到 2.50% 和"one meeting at a time"、Macklem 11-24 讲话（油价和炼油毛利下降）、10 月 CPI 3.1%、市场价 0.64。下面的来源只在这之上看。

| 来源网址 | curl 结果和时间 | 能给出什么事实、对准哪条裁决标准 | 为什么别人大概没读过 | 何时有数据（"进行中"时段） | 监视建议 | 预计 D1 |
|---|---|---|---|---|---|---|
| 央行 Valet：国库券拍卖结果 https://www.bankofcanada.ca/valet/observations/group/AUC_TBILL_RESULTS/json?start_date=2026-11-01 （纯 JSON） | 200，3.0 MB（start_date=2026-10-01），2026-11-27 05:50 UTC | 98 天期平均收益率：10-20 2.529%，11-03 2.605%，**11-17 2.658%**（到期 2027-02-24，覆盖 12-09 和 1 月两次决定）；350 天期 3.078%。**12-01 拍卖**（98 天到 2027-03-10、182 天、364 天）是开市后的新记录。和 2.50% 目标、CORRA 2.55% 比，收益率在往上走，说明市场在给后续加息定价，**方向偏 Yes，和我们登记的 No 相反**。对准"12-09 新闻稿利率 > 2.50%"只能间接：国库券同时反映 12 月和 1 月，拆不开 | 预测者看的是新闻里的"掉期定价 X%"，很少有人读拍卖逐笔 JSON | 12-01 拍卖，投标截止 10:30 ET（15:30 UTC），结果一般当天上午发；"进行中" = 12-01 15:30–17:00 UTC | 12-01 15:30–17:00 UTC 每 10 分钟查一次该 URL，信号 = `AUC_TBILL_AUCTION_DATE` 为 2026-12-01 的行出现 `AUC_TBILL_AVG_YIELD`；98 天期 ≤ 2.55% 才算偏 No 的新事实（目前趋势相反） | 5（市场价格类，"一手"但和新闻里的掉期定价是同一件事；D2 低，市场价已含） |
| 央行 Valet：货币市场日度 https://www.bankofcanada.ca/valet/observations/group/MONEY_MARKET/json?recent=15 | 200，2026-11-27 05:50 UTC | 1 个月国库券：11-20 2.49%，11-23 2.62%，11-24 2.60%；3 个月 2.64–2.67%；6 个月 2.88–2.96%；1 年 3.01–3.08%；CORRA 2.55–2.56%（高于目标 5–6 bp）。用 11-04 至 11-06（1 个月券到期在 12-09 之前）的"券减 CORRA"约 −5 bp 当基准，11-24 的 1 个月券隐含 12-09 加息约 20 bp（约八成），但 11-20 同样算法约 0，**噪声太大** | 同上 | 每个工作日，滞后约 1–2 天 | 不建议做证据；只作背景 | 4 |
| 央行 Valet：商品价格指数周度 https://www.bankofcanada.ca/valet/observations/group/BCPI_WEEKLY/json?recent=8 | 200，2026-11-27 06:04 UTC | 能源分项 10-28 1650.99 → 11-18 1478.94（−10.4%）；除能源 552.52 → 545.46（−1.3%），金属 1095.74 → 1072.55。偏 No（成本压力回落） | 央行自己的指数，新闻几乎不报周度 | 每周更新（最新一周 11-18，下一期大约 12-01 前后） | 每周二、三各查一次，看是否出现 2026-11-25 的行 | 5（能源部分属于"油价已上新闻"，按 strategy.md 不做；除能源 −1.3% 太小） |
| StatCan The Daily 12-03：Labour productivity, hourly compensation and unit labour cost, Q3 2026（cal2 日程第 2 页） | 日程页 200，28,962 B，05:51 UTC（日程版本 11-20，只到 12-04） | Q3 单位劳动成本同比；高（> 4%）偏 Yes，低偏 No。对准"利率 > 2.50%"间接 | 媒体关注远低于 GDP、LFS | 12-03 13:30 UTC | 12-03 13:30 起每 2 分钟查 https://www150.statcan.gc.ca/n1/dai-quo/index-eng.htm ，出现 "unit labour cost" 链接即信号 | 6 |
| StatCan 新日程（覆盖 12-07、12-08） https://www150.statcan.gc.ca/n1/dai-quo/cal2-eng.htm | 同上；现版本底部写 "Produced by Statistics Canada, November 20, 2026" | 只用来补 12-07、12-08 有什么发布 | — | 新日程按惯例 11-27（周五）13:30 UTC 后上线 | 11-27 13:30 后查一次，底部日期变成 November 27 即更新 | — |

### 查过、放弃

- **CFIB Business Barometer 11 月**：页面 200；价格计划 PDF、数据 Excel 的 Last-Modified 都是 **2026-11-18**，主报告 2026-11-18 20:31 GMT，都在开市（11-24）之前；12 月期在决定之后才出。不算冷门新记录。
- **蒙特利尔交易所 CORRA 期货**（https://www.m-x.ca/en/trading/data/quotes?symbol=CRA ，200，94,888 B，05:52 UTC，页面内嵌 JSON）：CRAZ26 结算 97.185（隐含 2.815%，对应 12-16 至 2027-03-17），能看出市场给了大约一次加息，但 12 月和 1 月拆不开；属于"人人能拿到的公开价格"，evidence.md 说这类不加分；TMX 数据使用条款没核实。放弃。
- **央行自己的出版物**：upcoming-events 页（200，05:51 UTC）在 12-09 前只有利率决定本身，之后是 12-15 Macklem 讲话、12-23 Summary of Deliberations。BOS、消费者预期调查 Q4 都在 1 月；Business Leaders' Pulse 没有单独的月度发布（只并进 BOS，/publications/business-leaders-pulse/ 404）。
- **CORRA 本身**：只反映回购市场资金面（现在高于目标 5–6 bp），不含加息预期。
- **StatCan 小发布**：制造业预估 10 月（11-23，开市前）、批发预估 10 月（11-25）都会并进 11-30 GDP 里的 10 月预估；12-02 的 10 月零售均价已经在 10 月 CPI 里；SEPH 9 月已被 Codex 领奖（known_facts）。
- **省级劳动数据**：都是 LFS 的省级切分，12-04 和 LFS 同时出，不是新事实。
- **Job Bank 开放数据**：已在 new_directions（加拿大失业率市场）里列过，11 月文件要 12-02 到 12-09 才上传，不重复。

### 结论

没有找到现在就能交、D1 ≥ 7 的冷门事实。值得注意：央行自己的货币市场数据（国库券拍卖收益率上升、1 年期 3.0% 以上、CORRA 期货隐含约一次加息）指向市场在给加息定价，和本笔记登记的 No 方向相反；本市场还没交过，方向没锁定，交第一条之前主会话要把这一点算进概率。**没有写新草稿。**

- 2026-11-28 22:30 UTC 扫描（subagent）：BoC 新闻稿和出版物页最新 11-25（回购市场通知），upcoming-events 12-09 前无讲话；StatCan 11-27 只有国际收支 Q3 等小发布；Q3 GDP 11-30 13:30 UTC 才出。BCPI 周度 11-25：能源 1457.68（10-28 为 1650.99，-11.7 pct），除能源 539.17；仍属"油价已上新闻"，不做核心。无可交记录，不写稿。

## 2026-11-29 coverage (session B agent)

- P(Yes) ≈ 0.45，**SKIP**（没有一方 ≥ 60%）。BoC 新闻稿页 11-29 05:42 UTC 重读：最新仍是 Macklem 卸任、框架续约、10-28 加息到 2.5%，开市后没有新的利率相关新闻稿。
- 为什么：偏 No 的是汽油和能源价格下跌（NRCan、BCPI 能源 -11.7%），偏 Yes 的是国库券拍卖收益率上升（98 天 2.658%）、央行强调转嫁和韧性；评审独立估约 0.50。决定性的 Q3 GDP 11-30 13:30 UTC、LFS 12-04 13:30 UTC 才出，按已登记的规则抢。
