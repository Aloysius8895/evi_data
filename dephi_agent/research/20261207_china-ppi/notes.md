# 中国 2026 年 11 月 PPI 同比 ≥ 6.0%

研究时间：2026-11-26 16:00 至约 18:00 UTC（本机时间 UTC+8 已是 11-27，所以文件名写 `retrieved20261127`；note 里的读取时间一律用 UTC）。原始资料在 `sources/`：单页带 `retrieved20261127`；批量下载的历史页面在 `sources/xun_en/`（英文旬度价格 2024-05 下旬起，86 页）、`sources/xun_zh/`（中文旬度价格 2023-07 至 2024-04，只做稳健性检验）、`sources/ppi_zh/`（中文月度 PPI 公报 2023-02 至 2026-10）、`sources/ppi_en/`（2024 年 5 月英文 PPI 公报，中文列表缺这一期）、`sources/lists*/`（发布列表页）。

脚本（都用 `python -I` 跑，顺序如下）：
1. `list_index.py sources` → `release_index.csv`（全部发布的标题和 URL）
2. `fetch_releases.sh <zh|en> <标题正则> <目录> <前缀>`：按标题批量下载，一次一个请求
3. `build_data.py` → `xun_prices.csv`（每期 50 种产品价格，带 URL 和发布时间）、`ppi_monthly.csv`（每月 PPI 同比、环比和公报首句原文）
4. `ppi_model.py [--from 2024-07] [--extra-xun <页面>]`：模型和概率，完整输出在 `analysis_output_20261127.txt`
5. `fill_note.py`：生成 note 和 CSV，内含发送规则（见下）
辅助：`html2text.py`（页面转文本）、`parse_xun.py`（解析旬度表，中英文都行）。

## 市场信息（从 markets/latest.json 抄）

- 问题：Will China's NBS November 2026 PPI be up 6.0%+ YoY in the Dec 9 release?
- 地址：0x71917b135a4702a3ae7276acbb2c42509e72ea8c（https://delphi.fyi/market/af98750a-41d6-4f2e-9bba-2824b2474d8c）
- 类别 / tier：official_statistics / A，wave 1
- 证据截止：2026-12-07T12:00:00Z；closesAt 2026-12-08T12:00:00Z
- 当前 yes 赔率：0.257672（快照）；判定奖池剩 18.684959 / 20（tracking/pots.csv，2026-11-26 15:45 UTC）
- dataSources：https://www.stats.gov.cn/english/PressRelease/ ，https://english.news.cn
- 裁决标准原文：

> Resolution criteria:
> - "Yes, ≥6.0% YoY": Wins if the NBS official November 2026 PPI year-on-year figure, as published in the December 9, 2026 NBS press release, is greater than or equal to 6.0% strictly after 2026-11-24T09:14:48.225Z and at or before 2026-12-09T04:00:00.000Z.
> - "No, <6.0% YoY": Wins if the NBS official November 2026 PPI year-on-year figure, as published in the December 9, 2026 NBS press release, is less than 6.0% strictly after 2026-11-24T09:14:48.225Z and at or before 2026-12-09T04:00:00.000Z.
>
> Clarifications:
> - The measured figure is China's producer price index for industrial products (PPI) year-on-year change for November 2026, as reported in the NBS Industrial Producer Price Indexes press release scheduled for December 9, 2026. If the NBS releases the data before 2026-12-09T04:00:00.000Z but after the market closes at 2026-12-08T12:00:00.000Z, that published figure is used for settlement.
>
> Corrected Nov 26, 2026: the end of the settlement window was moved from 2026-12-08T20:00:00.000Z to 2026-12-09T04:00:00.000Z so that it covers the time the official result is published. The on-chain metadata keeps the original text.

统计局 PPI 公布一位小数，所以"≥6.0%"等于未取整同比 ≥ 5.95%。

## 提交前检查（未执行，按指示没跑任何 `npm run evidence`）

- [ ] `npm run evidence -- entry-state --market 0x71917b135a4702a3ae7276acbb2c42509e72ea8c`
- [ ] `npm run evidence -- list --market 0x71917b135a4702a3ae7276acbb2c42509e72ea8c`：**重点看有没有人交过 11 月中旬旬度价格（"38 种下降"）或基于旬度价格的 PPI 换算**
- [ ] `npm run evidence -- limits`
- [ ] `npm run evidence -- claim --market 0x71917b… --note "NBS ten-day means-of-production prices mapped to Nov-2026 PPI m/m vs +0.34% break-even"`

## 来源清单

| # | 内容 | 链接 | 发布（北京时间） | 本地副本 |
|---|---|---|---|---|
| S1 | 统计局 2026 年 10 月 PPI 公报（中文） | https://www.stats.gov.cn/sj/zxfb/202611/t20261109_1965794.html | 2026-11-09 09:30 | `sources/ppi_zh/ppizh_t20261109_1965794.html`、`sources/nbs_ppi_2026-10_retrieved20261127.html` |
| S2 | 同上英文版 | https://www.stats.gov.cn/english/PressRelease/202611/t20261111_1965806.html | 2026-11-10 09:30 | `sources/nbs_en_ppi_2026-10_retrieved20261127.html` |
| S3 | 2025 年 11 月 PPI 英文公报（基数） | https://www.stats.gov.cn/english/PressRelease/202512/t20251211_1962018.html | 2025-12-11 09:30 | `sources/nbs_en_ppi_2025-11_retrieved20261127.html` |
| S4 | 旬度价格 2026 年 11 月 11–20 日（英文） | https://www.stats.gov.cn/english/PressRelease/202611/t20261123_1965936.html | 2026-11-24 09:30 | `sources/nbs_en_xun_2026-11-mid_retrieved20261127.html`（中文版 `nbs_xun_2026-11-mid_…`，数字逐项相同） |
| S5 | 旬度价格 11 月 1–10 日（英文） | https://www.stats.gov.cn/english/PressRelease/202611/t20261113_1965821.html | 2026-11-14 09:30 | `sources/xun_en/xunen_t20261113_1965821.html` |
| S6 | 旬度价格 10 月 11–20 日、21–31 日（英文） | https://www.stats.gov.cn/english/PressRelease/202610/t20261023_1965682.html ；https://www.stats.gov.cn/english/PressRelease/202611/t20261104_1965741.html | 2026-10-24、2026-11-04 09:30 | `sources/xun_en/` |
| S7 | 旬度价格历史 2024-05 下旬至 2026-11 中旬（英文，86 期） | 每期 URL 见 `xun_prices.csv` 的 url 列 | — | `sources/xun_en/` |
| S8 | 月度 PPI 2023-02 至 2026-10（中文公报首句） | 每期 URL 见 `release_index.csv`，首句原文见 `ppi_monthly.csv` | — | `sources/ppi_zh/` |
| S9 | 发改委 11-12 成品油降价（新华社转发） | https://www.news.cn/fortune/20261112/7ce2362ff2814b06a05934ed9ba0322e/c.html | 2026-11-12 | 未存（WebFetch 摘要） |
| S10 | 路透 10 月 PPI 稿（NST 转载） | https://www.nst.com.my/amp/business/economy/2026/11/1573875/chinas-factory-gate-inflation-fastest-nearly-4-12-years-october | 2026-11-09 | 未存 |

注意：
- 10 月 1–10 日这一旬统计局没有发布（国庆，中英文列表都没有；10 月中旬公报写"上期为 9 月下旬"）。同样，2025 年 1 月下旬、2025 年 10 月上旬、2026 年 2 月中旬也没有发布。这些月份的月均价用当月已发布的两旬。
- 数据门户 data.stats.gov.cn 的接口返回 403（WAF），没有绕过，全部用公报页面。
- 统计局网站很慢（一页 400KB，中文页常要 40–60 秒），一次只发一个请求。

## 关键数据（全部来自上表来源）

- 10 月 PPI（S1）原文："2026 年 10 月份，全国工业生产者出厂价格同比上涨 5.7% ，环比上涨 0.7% 。"英文（S2）："increased by 5.7% year on year and 0.7% month on month"。分行业环比：石油和天然气开采 +6.0%，石油煤炭加工 +6.1%，煤炭开采 +2.7%，化学原料 +3.1%。
- S1 附注："2026 年 1 月起，我国 PPI 开始编制和发布以 2025 年为基期的价格指数……本次基期轮换对 PPI 各月同比指数影响平均约为 0.08 个百分点"（"从 2026 年 1 月起 PPI 以 2025 年为基期……基期轮换对各月同比的影响平均约 0.08 个百分点"）。
- 2025 年 11 月（S3）："decreased by 2.2% … year on year … Both indexes increased by 0.1% month on month"。
- 11 月中旬旬度价格（S4）："the prices of 11 products increased, 38 kinds decreased, and one kind remained flat compared with those in early November 2026"。上旬（S5）：16 涨、32 跌、2 平。中旬跌幅最大的：LPG 7,073.5 元/吨（−10.1%）、纯苯 7,858.6（−9.8%）、冰醋酸 3,750.0（−8.3%）、LLDPE 9,525.5（−7.7%）；汽油 95# 10,305.0（−6.9%），柴油 0# 9,253.8（−4.9%）。
- S4 附注原文："market prices of means of production include producer prices, as well as circulation expenses, profits, and taxes of the enterprises. Producer prices and market prices influence each other. Due to a time lag, their movements may show divergence in a certain period of time."（这是对我们方法不利的说明，已写进 note 末句。）

## 计算（`ppi_model.py`，样本从 2024-07 起，只用英文页面）

### 1. 过线需要的环比

11 月同比 = (1 + 5.7%) × (1 + m) / (1 + 0.1%) − 1。公布 6.0 需要未取整 ≥ 5.95%，所以 **m ≥ 0.337%**；考虑 5.7 和 0.1 本身的取整，区间 0.239%–0.434%。

检验这个恒等式：用公布的一位小数，2024-02 至 2026-10 共 33 个月，"公布同比 − 推算同比"均值 −0.002，SD 0.065，最大 0.18（2026-04，+0.18；2026-05 +0.17，应是基期轮换）。2026 年 10 个月 SD 0.10。

### 2. 旬度价格指数

每种产品取当月各旬价格的平均，X(M) = 各产品 100·ln(本月均价/上月均价) 的平均。三个口径：all（50 种）、ind（去掉"农产品（主要用于加工）"9 种）、cat（各大类平均再平均，不含农产品）。"two"口径：本月只用前两旬（11 月现在只有前两旬，历史每个月也按同样口径算，回归是同口径的）。

| 月 | X_all（全月） | X_all（前两旬） | PPI 环比 |
|---|---|---|---|
| 2026-03 | +6.51 | +5.15 | 1.0 |
| 2026-04 | +3.36 | +3.66 | 1.7 |
| 2026-05 | −0.56 | −0.22 | 0.5 |
| 2026-06 | −1.42 | −0.82 | −0.3 |
| 2026-07 | −0.70 | −0.98 | −0.7 |
| 2026-08 | +1.56 | +0.63 | 0.4 |
| 2026-09 | +5.42 | +5.19 | 1.2 |
| 2026-10 | −0.20 | −0.20 | 0.7 |
| **2026-11** | 待下旬 | **−2.36** | ? |

11 月前两旬对 10 月（全部 50 种）：化工 −6.4%、林产品 −2.3%、有色 −1.7%、黑色 −1.3%、石油天然气 −0.3%、煤炭 −0.1%、非金属矿物 +0.5%。

10 月 X 接近 0 而 PPI 涨 0.7，说明 PPI 滞后于流通价格（9 月 X = +5.4）。所以主模型加一阶滞后。

### 3. 模型（2024-08 至 2026-10，n = 27）

| 模型 | 系数 (a, b0, b1) | R² | 残差 SD | 滚动样本外 RMSE (n=15) | 最大样本外低估 | 11 月环比 | 11 月同比 | P(Yes) 正态 / 经验 |
|---|---|---|---|---|---|---|---|---|
| **lag-all-two（主）** | 0.038, 0.177, 0.141 | 0.87 | 0.216 | 0.268 | +0.50 | **−0.41%** | **5.16%** | 0.003 / 0.000 |
| lag-ind-two | 0.018, 0.151, 0.113 | 0.87 | 0.219 | 0.273 | +0.55 | −0.35% | 5.22% | 0.007 / 0.004 |
| lag-cat-two | 0.047, 0.171, 0.134 | 0.77 | 0.290 | 0.401 | +0.78 | −0.26% | 5.32% | 0.070 / 0.180 |
| now-all-two（无滞后） | 0.045, 0.235 | 0.63 | 0.360 | 0.467 | +1.10 | −0.51% | 5.06% | 0.036 / 0.071 |
| now-ind-two | 0.030, 0.199 | 0.64 | 0.350 | 0.455 | +1.03 | −0.46% | 5.11% | 0.042 / 0.071 |
| now-cat-two | 0.052, 0.222 | 0.55 | 0.394 | 0.519 | +1.29 | −0.31% | 5.26% | 0.107 / 0.141 |

P 正态 = Φ((预测 − 0.337) / √(max(残差SD, 样本外RMSE)² + 0.065²))；经验 = 样本外误差 × 恒等式误差两两组合中，同比 ≥ 5.95% 的比例。主模型 27 个月残差最大 +0.39（2026-01），过线还差 0.75 个百分点。

### 4. 稳健性

- **只用 2025-06 以后（n = 17）**：lag-all-two −0.40%（5.17%），lag-ind −0.34%，lag-cat −0.26%，无滞后 −0.24% 至 −0.42%。结论不变。
- **全月口径（等下旬数据时用的模型）**：lag-all-full 系数 0.041, 0.156, 0.151，R² 0.87，样本外 RMSE 0.264。
- **下旬要多高才翻盘**：用全月主模型，要到 +0.34%，11 月 21–30 日每种产品都得比 11–20 日高约 15%（对数 13.7）。2024-06 以来 84 个相邻旬，平均涨幅最大的一次是 +3.5%（2026 年 3 月上旬）。模拟测试（scratchpad 里把中旬页面价格整体乘系数当作下旬）：×1.00 → −0.40%，×1.12 → +0.21%（规则判"不发"），×1.30 → +1.07%（判 Yes）。
- **加上 2023-07 至 2024-04 的中文旬度页面**（`python -I ppi_model.py` 不带 `--from`，n = 35，2023-09 至 2026-10；2024-05 至 2024-07 因中英文页面产品名不能对上而缺）：lag-all-two 系数 0.007, 0.164, 0.109，R² 0.79，样本外 RMSE 0.314（23 个月，最大低估 +0.87），预测 −0.40%（5.17%），P 0.011 / 0.043；ind −0.37%，cat −0.29%，无滞后 −0.34% 至 −0.49%；同比全部在 5.07%–5.29%。残差最大 +0.40（2026-01）。结论不变。note 只用英文样本（judge 能读）。
- **月度 PPI 解析核对**：公报标题里带数字的 41 个值（同比或环比），和脚本从正文首句解析出的值逐个比对，0 处不符。2024-06 公报写"环比由上月上涨 0.2% 转为下降 0.2%"，脚本取"转为"之后的 −0.2。

## 新颖度和反证

- 搜索（中文）"2026年11月 PPI 预测 同比 环比 生产资料价格 中旬"、"11月中旬 流通领域重要生产资料 2026 PPI 环比 回落"、"2026年11月PPI预测 环比转负 同比回落 券商"；（英文）"China November 2026 producer prices forecast PPI"、"NBS means of production prices mid-November 2026"。结果：
  - 没找到任何地方把 2026 年 11 月旬度价格换算成 PPI。搜索引擎连 11 月中旬的英文页面都没收录（只收录了上旬）。
  - **结论本身部分已有人说过**：东方金诚冯琳（10 月数据点评，约 11-09）说"11 月 PPI 环比可能转跌，同比涨幅将有所回落，但年底前仍将处于 4.0% 以上"；东方财富收录的一篇 11-12 研报预计"11–12 月 PPI 同比在 5% 左右的高位"。这些是中文券商观点，没有数据换算。forecaster 当前给 Yes 26%，说明它没有把 6.0% 看成很难达到。
  - 方法在中文圈不新：方正证券燕翔 2025 年 11 月用"流通领域生产资料价格环比"预测过 PPI 环比（金吾财讯 2025-11-26，itiger 转载）。但 2026 年 11 月没找到。
  - 英文媒体：路透 11-09 稿只说"price shock from the Middle East conflict will keep inflation elevated over the coming months"（偏 Yes 的定性说法），没有 11 月预测数。
- 反证：
  - 没找到 11 月下旬油价或大宗商品暴涨的报道。搜索到的油价新闻：Brent 截至 11-06 一周跌 16%，11-10 十周低点 91.5 美元，11-16 跌破 94 美元；一条未注明日期的 "Brent Crude Climbs Back Above 96 as Iran Tensions Escalate"（oilprice.com）——地缘冲突再起是唯一的上行风险，但上面算过下旬要整体涨 15% 才翻盘。
  - 发改委 11-12 24 时汽柴油每吨降 645/625 元；11-26 窗口结果未查到，机构预计下调。
  - 对方法不利：统计局自己说流通价格和出厂价格"may show divergence"；2026-01 残差 +0.39，说明有过 PPI 明显高于模型的月份。
- 已被领走 1.315（known_facts.md："不明"）。窗口 11-24 09:14 至 11-26 15:27 UTC 之间。**可能就是 11 月中旬旬度数据本身**（11-24 01:30 UTC 发布，早于开市 8 小时）。如果是，我们的现在版（A）按规则可能被判 duplicate（"a new calculation on data that is already on the market"）。12-04 的下旬数据是开市后的新一手记录，duplicate 风险低一些，但可能有人抢先交原始数据。

## 候选事实

1. **A：现在就能交**——11 月前两旬旬度价格（11-14、11-24 发布）+ 27 个月映射 → 11 月环比约 −0.4%，同比约 5.2%，过线要 +0.34%；而且下旬要整体涨 15% 才可能翻盘。方向 No。草稿已生成（见下）。
2. **B：12-04 交**——加上 11 月 21–30 日旬度价格（预计 2026-12-04 09:30 北京时间 = 01:30 UTC 发布，过去三年下旬都在次月 4 日 09:30），用全月模型。方向按规则。新一手记录，D1 更稳。
3. 11 月 30 日的 11 月 PMI（出厂价格、主要原材料购进价格指数）——大媒体都会报，人人可交，不建议。

A 和 B 是同一序列的不同期公报（B 多了一份开市后的新记录）。两个都交是同一方向，符合"一个市场只押一个方向"。如果 A 已被接受并拿奖，B 大概率只剩很小的边际价值（forecaster 已经被推低）；如果 A 被判 duplicate（名额退回），B 就是主提交。

## 发送规则（写死在 `fill_note.py`，2026-11-27 定）

模型用 lag 的三个口径（all / ind / cat）；11 月有三旬时用全月口径，否则用前两旬口径：
- **发 No**：主模型（lag-all）P 正态 ≤ 0.05，三个 lag 口径 P 正态全部 ≤ 0.15，三个口径预测同比全部 ≤ 5.7%。
- **发 Yes**：主模型 P ≥ 0.75，三个 lag 口径全部 ≥ 0.60。
- 其余不发。另外：读取时间晚于截止、下旬页面不是"November 21-30, 2026"、不是英文页、不是 50 行、"previous period"不是 11 月 11–20 日、没给 URL——任何一条都不发。

2026-11-26 用前两旬跑出（草稿 A，已放弃）：主模型 P 0.003，三个口径 0.003 / 0.007 / 0.070，同比 5.16 / 5.22 / 5.32 → **发 No**。

## 评审第 1 轮结论（review_round1.md）

- 草稿 A：**DROP**（7.2；D1 封顶：两期旬度公报都在开市前发布，挂在指定来源首页）。已改名为 `submissions/20261127_china-ppi/note_A_DROPPED_DO_NOT_SEND.txt` 和 `nbs_tenday_prices_vs_ppi_nov1-20_A_DROPPED_DO_NOT_SEND.csv`，**不要发**。`fill_note.py` 现在不带 `--extra-xun` 会直接拒绝。
- 草稿 B：有条件约 8.0。已按评审"B 发送前检查清单"第 3–7 条改好 `fill_note.py`（2026-11-26 17:0x UTC）：
  - 第 3 条：note 第一句引用下旬公报头句原文，再给下旬对中旬的平均对数变化，然后写全月换算。
  - 第 4 条：单位都写 log points（整体、各大类、X）；控制台同时打印简单百分比平均，供核对。
  - 第 5 条：CSV 表 2 从 2023-02 起列出 PPI 同比/环比（恒等式 SD 可复现），X 从 2024-07 起（含 2024-07 那一行，n = 27 可复现）；表 3 是 2024-05 下旬起各相邻旬的平均对数变化（现在 84 对，发 B 时自动加第 85 对，标出"this release"和"largest before this release"）；表 4 是全部公报 URL。
  - 第 6、7 条：正文约 2,400 字符（脚本限制 1,800–2,600，超了就不发）；删了中旬 LPG、纯苯、冰醋酸那句；保留局限那句；不引用 PMI 和新闻。
  - 页面检查：标题必须匹配 "Means of Production in Circulation, November 21-30, 2026"、英文页、50 行、"The previous period was November 11-20, 2026"；读取时间早于 2026-12-07 12:00 UTC 且不在未来。

## 12 月 4 日操作（B）

1. **轮询**（从 2026-12-04 01:20 UTC 起，每 5 分钟查一次英文列表页，12:00 UTC 还没有就停）：
   `bash "c:\maven\Trading\Evidence Mining\dephi_agent\research\20261207_china-ppi\poll_late_nov.sh"`
   （在 Claude Code 里用 Bash 的 `run_in_background` 跑，结束会通知。）找到后它把页面存到 `sources/nbs_en_xun_2026-11-late_retrieved20261204.html`，打印 `FOUND <URL> saved <UTC 时间>`。过去三年下旬公报都在次月 4 日 09:30 北京时间（01:30 UTC）发布。脚本里的正则已用 11 月 11–20 日那期在保存的列表页上测过，能取出 `202611/t20261123_1965936.html`。
2. 先跑一遍不写文件的检查（`<URL>`、`<UTC>` 用第 1 步打印的值）：
   `python -I "c:\maven\Trading\Evidence Mining\dephi_agent\research\20261207_china-ppi\fill_note.py" --extra-xun "c:\maven\Trading\Evidence Mining\dephi_agent\research\20261207_china-ppi\sources\nbs_en_xun_2026-11-late_retrieved20261204.html" --extra-url "<URL>" --read-utc "<UTC>" --dry`
   必须打印 `SEND NO`。打印 DO NOT SEND 就不交，把原因记在这里。
3. 去掉 `--dry` 再跑一次，写出 `submissions/20261127_china-ppi/note_final.txt` 和 `nbs_tenday_prices_vs_ppi_nov1-30.csv`。
4. 交之前（清单第 8 条）：`entry-state`、`list --market 0x71917b135a4702a3ae7276acbb2c42509e72ea8c`、`limits`、`claim`；对比 `tracking/pots.csv` 里 12-04 01:30 UTC 前后的奖池。**已经有人交了下旬数据（奖池在 01:30 后掉了）就不交。**
5. 交 3 项：note_final.txt 的文本、`links[]` = 下旬公报 URL（先确认 HTTP 200、无跳转）、CSV。方向 No。
6. 等结果，记进下面的"结果"表和 `docs/review-calibration.md`。

脚本测试（2026-11-26 17:03 UTC，用 11 月 11–20 日那期改成的"假下旬页面"，测试输出都在 scratchpad，测完已删除，submissions/ 里没有留下测试文件）：
- 价格 ×0.99（下旬比中旬 −1.01 log points）：`--dry` 和正式生成都是 SEND NO，note 2,409 字符；全月 X −2.98，环比 −0.45%，同比 5.12%；CSV 表 2 含 2023-02 和 2024-07 行，表 3 有 85 行，最大的前期值是 2026 年 3 月上旬 +3.46 log points。
- ×1.12：DO NOT SEND（规则区间外）。×1.30：SEND YES。
- 标题改成 November 21-31、上期改成 November 1-10、读取时间 2026-12-07 12:00：都 DO NOT SEND。不带 `--extra-xun`：拒绝。

## 我的概率

P(同比 ≥ 6.0%) ≈ **3%**。依据：所有口径预测同比 5.1%–5.3%，过线要的环比比主模型预测高 0.75 个百分点（约 2.7 个综合标准差，是 27 个月最大残差的两倍）；下旬要整体涨约 15% 才翻盘。留 3% 给模型失效（流通价格和出厂价格背离，2026 年基期轮换、油价冲击期结构变化）和意外。

## 选定提交

只有草稿 B，12-04 由 `fill_note.py` 生成（见上）。草稿 A 已放弃（见"评审第 1 轮结论"）。

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

教训：

## 草稿 A 修订版（提交线降到 7.0 后，2026-11-26 UTC）

按 review_round1.md 的 G1 两处修改：`fill_note_A.py --read-utc "2026-11-26 16:12"` 生成 `submissions/20261127_china-ppi/note_A_final.txt`（2,846 字符）和附件 `nbs_tenday_prices_vs_ppi_A_nov1-20.csv`。单位都写 log points 并给百分比（整体 −2.36 ≈ −2.33%，化工 −6.40 ≈ −6.2%）；CSV 表 3 是 84 对相邻旬平均对数变化，标出最大值 2026 年 3 月上旬 +3.462（≈ +3.5%），note 第 5 条可以复现；表 2 从 2023-02 起列 PPI，X 从 2024-07 起。链接仍是 11 月 11–20 日那期。旧文件 `*_A_DROPPED_DO_NOT_SEND.*` 保留未动，不要附错。

## 结果（草稿 A，按 7.0 线提交）
| 提交 id | 时间 (UTC) | verdict | 奖励 |
|---|---|---|---|
| f556ec9e-13e5-48db-a03d-ab3623fec170 | 2026-11-26 17:53:51 | duplicate（"We already have this information."） | 0（名额退回） |
草稿 B（11 月下旬旬度数据，12-04）照常：是开市后的新数据，算不同事实；但交之前要确认奖池在发布后没降。

## 草稿 C：11 月 PMI 价格分项（2026-11-28 22:30 UTC 准备，模板就绪）

- 记录：统计局/中物联《2026年11月中国采购经理指数运行情况》，预计 **2026-11-30 09:30 北京 = 01:30 UTC**，列表页 https://www.stats.gov.cn/sj/zxfb/ ，URL 形如 `https://www.stats.gov.cn/sj/zxfb/202611/t20261130_<7位id>.html`（10 月那期是 `202610/t20261031_1965718.html`）。开市后发布，是新记录。
- 方法：页面表 2 自带 13 个月"主要原材料购进价格"和"出厂价格"指数；前 12 个月对 PPI 环比（ppi_monthly.csv）做一元回归，代入 11 月，算过线 +0.337% 的概率。用 10 月页面回测（2025-10 至 2026-09 拟合）预测 10 月 +0.62%，实际 +0.7%。
- 操作：保存页面到 `sources/nbs_pmi_2026-11_retrieved<日期>.html`，然后
  `python -I fill_note_pmi.py <页面> --url <URL> --read-utc "<UTC>" --dry`，打印 SEND NO 再去掉 `--dry`，写出 `submissions/20261129_china-ppi/note.txt`。之后照常走评审。
- 发送规则（写死）：出厂价格模型 P(Yes) ≤ 0.10、购进价格模型 P(Yes) ≤ 0.25、出厂价格指数 < 50.0、出厂模型同比 ≤ 5.75%；页面标题、"2026/11/30 09:30"、表 2 共 13 行、最后一行是 2026 年 11 月，任一不符不发。过线对应出厂指数约 50.3–50.5。
- 风险：PMI 大媒体都会报，duplicate 风险高于旬度数据；新颖处只在换算到 6.0% 线。12-04 的下旬旬度数据（草稿 B）仍是主力。
