# 菲律宾 11 月 CPI ≥ 7.8%（会话 B，chill-miner-2）

更新：2026-11-28 01:30 UTC。前一个 agent 的脚本（load_cpi / threshold / unrounded / decomp / regional / parse_doe）和 sources/ 已复用；它的转录文件 `tasks/abfe91ef5a076079d.output` 是 0 字节，没有可用内容。本轮新增 `nowcast.py`、`nowcast_components.csv`、`sources/news/`。

## 市场信息（抄自 market.json）

- 问题：Will PSA report Philippine Nov 2026 headline inflation at ≥7.8% in its Dec 4, 2026 release?
- 地址：0x04442be66b75030e192651cafc4aaf7426182164
- 类别 / tier：official_statistics / A，wave 2
- 开市：裁决标准写 "published strictly after 2026-11-27T16:02:14.019Z"，即 16:02 UTC 开市
- 证据截止：2026-12-03T00:00:00Z；关闭 2026-12-03T20:00Z
- 当前 yes 赔率：0.474726
- 唯一裁决来源：https://psa.gov.ph/price-indices/cpi-ir
- 裁决标准原文：
  > "Yes": Wins if the Philippine Statistics Authority (PSA) Summary Inflation Report for November 2026, published strictly after 2026-11-27T16:02:14.019Z and at or before 2026-12-04T04:00:00.000Z, states the national headline (all-items, all-income households) year-on-year inflation rate for November 2026 at 7.8 percent or higher. "No": ... below 7.8 percent. Clarifications: national headline (all-items, all income households) y/y CPI (2018=100) ... regional, bottom-30%, or core inflation figures are not used.
- 判定奖池：pots.csv 首次记录 17:11:50Z 已是 19.050992（开市后 70 分钟内已有约 0.95 被领，判定流里没找到对应事件）；Fair Compass 18:59:34Z 领 0.616507（feed_events），之后 18.434485 到 00:57Z 不变。

## 来源关（strategy.md 第 4 条）

| 来源 | 为什么别人大概没读 | 判定程序能否打开 |
|---|---|---|
| PSA OpenSTAT PXWeb API（指数、权重、NCR/AONCR 分区叶指数） | API JSON，新闻只报头条 | 能（JSON），但见下面的条款问题 |
| DOE 每周 NCR 加油站价格监测 PDF、Oil Monitor、LPG 调价通知 | DOE 新站是 Next.js，文件只在 cloudfront 媒体库 | PDF 直链能开 |
| PSA Price Situationer（11-01~05、11-15~17 两期，= PSA 在 NCR 以外采 CPI 价格的两个时段） | 只有 Context.ph、Manila Times 转述 | psa.gov.ph 对脚本返回 403（Cloudflare） |

**条款问题（要主会话或用户定）**：psa.gov.ph 和 openstat.psa.gov.ph 的 robots.txt 对 `*` 是 `Allow: /`、`Content-Signal: search=yes,ai-train=no,use=reference`，但**点名 `ClaudeBot`、`anthropic-ai`、`Claude-Web` 为 `Disallow: /`**。前一个 agent 用通用 UA 调了 OpenSTAT API，我本轮也调了 5 次元数据接口（列目录、零售价和农场价表的元数据）。这属于灰区，**之后不再自动抓 PSA 两个域名**，等用户决定。DA 价格监测（da.gov.ph）的 robots.txt 有 `Disallow: /*.pdf$`，所以 DA 每日/每周价格 PDF 一律没下载。

## 1. 阈值（PSA 10 月数据）

- 10 月 CPI（PSA 2026-11-05 发布）：同比 **7.8%**（9 月 7.2%），指数 **138.6**；核心 5.4%；食品 6.4%（新闻：Trading Economics、Manila Times 11-06）。
- 2025 年 11 月指数 **128.9**；2025 年 11 月环比 +0.23%（128.6→128.9）。
- 用 1 位小数的已公布指数算同比，2019-01 到 2026-10 共 94 个月 **94/94** 复现 PSA 公布的同比（threshold.py）。所以 PSA 的同比 = 取整指数之比。
- **Yes 需要 11 月公布指数 ≥ 138.9**（138.9/128.9−1 = 7.758% → 7.8%；138.8 → 7.68% → 7.7%）。
  - 按公布指数：环比 ≥ +0.216%。
  - 按未取整：11 月未取整 ≥ 138.85，10 月未取整在 [138.55, 138.65)，所以需要环比 +0.144% ~ +0.217%。
- 历年 11 月环比（取整指数）：2018 −0.29、2019 +0.29、2020 +0.95、2021 +0.64、2022 +0.93、2023 +0.16、2024 +0.40、2025 +0.23。

## 2. BSP 11 月预测区间（开市前，已定价）

- BSP 声明 "The BSP projects November 2026 inflation to settle within the 7.2–8.2 percent range."，2026-11-27 3:51 pm（马尼拉，SunStar 转载页 datePublished 字段写 2026-11-27T15:51:54Z，像是把当地时间标成 Z；按当地 15:51 = 07:51 UTC）。早于 16:02 UTC 开市。
- 驱动：电价、LPG 上行；国内油价下降部分抵消；大米、蔬菜、肉、鱼供给好、价格可能下降。
- 10 月区间 7.1–8.1，实际 7.8。下次货币委员会 12-17。
- 原文副本：`sources/news/bsp_nov_forecast_sunstar_read20261128T0116Z.html`。
- 市场 0.475 基本等于"区间中点 7.7 附近、7.8 是抛硬币"。

## 3. 11 月分项（一手价格）

有效权重 = 2018 权重 × 10 月叶指数 / 10 月总指数（decomp.py `effw`）：汽油 2.216%、柴油 0.946%、LPG 1.847%、电 4.534%、客运 5.140%、大米 8.06%、肉 6.48%、鱼 6.17%、蔬菜 3.54%。NCR 在全国分项里的隐含份额（regional.py 回归）：汽油 0.129、柴油 0.241、LPG 0.219、电 0.245。

**PSA 采价时间**（PSA 技术说明，搜索摘要）：NCR 以外每月 1–5 日和 15–17 日两轮；NCR 的食品和油品每周采。

### 油品（DOE）

- DOE 每周调价（周二生效），汽油 / 柴油（元/升）：11-03 +3.50/−1.00；**11-10 −16.80/−4.10**（Shell −12.20，Clean Fuel −13.00）；11-17 −1.50/−3.80；11-24 −3.00/−2.60（Oil Monitor 24 November，DOE 媒体库 2026-11-27 06:00Z 上传）。
- DOE NCR 监测站点均价（RON91，按周二开始的周）：10 月 88.17 / 88.98 / 84.52 / 84.20，均值 86.47；11 月 87.46 / 72.27 / 70.15 / 估 67.60（= 70.15 − 0.85×3.00），均值 74.37 → **NCR −14.0%**。柴油 93.11 → 88.39，**−5.1%**。
- 回测：同样规则算 9→10 月 NCR 汽油 +5.21%，PSA NCR 汽油叶指数 +5.38%；柴油 −0.27% 对 +0.06%。
- AONCR（1–5、15–17 日）：用 Oil Monitor 累计调价，11 月比 10 月汽油 −8.71 元（−10.1%），柴油 −2.0%。但 PSA 的 AONCR 油品指数历来只走采价日变化的约一半：9→10 月汽油 0.50、柴油 0.55，8→9 月 0.45、0.45（4 对，样本内拟合，均值 0.49）。
- 全国：汽油 −6.1%（半传导）到 −10.6%（全传导），柴油 −2.0% 到 −2.7% → 合计 **−0.15 到 −0.26 pp**。

### LPG（DOE）

- 10 月：10-01/02 +12.64/kg（Petron Gasul 11kg NCR 1,291 → 1,430）；10-27 −50/11kg。11 月：11-03 +3.74~4.00/kg（NCR 11-03~10 监测 Gasul 1,427）；11-11~13 −2~−4/kg（Petron −44/11kg）；11-19、11-22 各 −2/kg（部分品牌）。
- 回测：9→10 月 Gasul +10.77%，PSA NCR LPG +11.12%。
- 11 月 Gasul 路径：NCR 月均 −1.8%，AONCR 采价日 −2.4% → **−0.04 pp**。BSP 说"LPG 上行"，和 DOE 通知对不上（可能只看了 11-03 那次上调），存疑。

### 电（Meralco）

- Meralco 11 月 +0.4895/kWh，住宅 15.0615 → 15.5510（+3.25%），Tribune 2026-11-13 04:43Z。副本在 `sources/news/`。
- 回测：10 月 Meralco +0.32 → +2.17%，PSA NCR 电 +2.11%。
- AONCR 电 2026 年月均约 +1.5%，取 +1.0~+2.0 → 全国 +1.55~+2.31% → **+0.07~+0.10 pp**。

### 客运

- 9 月底 LTFRB 加价已在 10 月 PSA 里（10 月"其他公路客运" +5.9%）。没搜到 11 月的回调或二次加价。取 0。

### 食品（PSA Price Situationer，二手转述）

- 11-01~05（Context.ph 2026-11-17 02:07Z）：特级米 64.30（10 月下半月 64.07）；kasim 猪肉 318.46（324.08，−1.7%）；胡萝卜 149.52（134.72，+11%）；红洋葱 148.85（145.76）；galunggong 241.73（略高）。
- 11-15~17（Manila Times 2026-11-28 00:12 +08:00 = **11-27 16:12Z**，写 PSA "reported Friday"，即 11-27 马尼拉时间，早于开市）：特级米 64.19（月初 64.31，10 月中 64.07）；galunggong 239.27（241.89）；liempo 339.48（月初 338.81，10 月中 342.97）；卷心菜 138.79（月初约 151.42）；红洋葱 151.22；calamansi 92.53；食用油 202.06（201.22）。
- 合起来：米持平，肉 −1%~−2%，鱼小跌，部分蔬菜涨。粗估食品贡献 **0 ± 0.15 pp**。DA 11-23 说节日食品价格稳定。没找到 11 月台风。

### 非食品核心（房租、餐饮、其他）

- 2026 年 1–10 月均 +0.22 pp（1 月含年度调价 +0.41），7–10 月均 +0.15 pp。

## 4. 合成和概率（nowcast.py）

| 分项 | pp |
|---|---|
| 油品 | −0.15 ~ −0.26 |
| LPG | −0.04 |
| 电 | +0.07 ~ +0.10 |
| 客运 | 0 |
| 能源合计 | −0.09 ~ −0.23 |
| 非食品核心 | +0.15 ~ +0.22 |
| 食品 | 0 ± 0.15（Situationer） |
| **环比合计** | 约 **−0.05 ~ +0.10**，需要 ≥ +0.14~+0.22 |

- 11 月指数中心 ≈ 138.6–138.7 → 同比 **7.5–7.6%**。
- 蒙特卡洛 P(Yes)：食品 0±0.15 时 0.23（核心取 1–10 月）/ 0.12（核心取 7–10 月）；食品 0±0.25 时 0.32；食品取 2018–25 年 11 月中位数 +0.15 时 0.54；食品像 10 月一样跌时 0.15。
- **方向 No，P(Yes) ≈ 0.25（区间 0.12–0.35）**，比市场 0.475 低。
- 局限：AONCR 油品"半传导"系数只有 4 对样本、都是样本内拟合；AONCR 电价是假设；食品只用了新闻转述的 7–8 个品项；叶指数重建 106 个月里 86 个能复现公布指数（误差最大 0.09 点），10 月重建 138.5999。

## 5. 候选事实

| # | 事实 | 首次公开（UTC） | 方向 | D1 估计 | 备注 |
|---|---|---|---|---|---|
| 1 | 阈值：公布指数 ≥ 138.9，环比 ≥ +0.22%（未取整 +0.14~+0.22） | 10 月 CPI 11-05 | 中性偏 No | 5 | 开市后 3 小时 Fair Compass 领过一次，可能就是这个或 BSP 区间 |
| 2 | BSP 7.2–8.2 | 11-27 约 07:51 | 中性 | 3 | 开市前，已定价 |
| 3 | DOE 油价：NCR 周均汽油 −14.0%、柴油 −5.1%；全国贡献 −0.15~−0.26 pp | DOE PDF 11-12 ~ 11-27 06:00 | No | 5 | "油价换算通胀"已 4 次卡 D1 6，BSP 也说过油价下降 |
| 4 | Meralco +3.25% → +0.07~+0.10 pp | 11-13 | Yes | 4 | 主流新闻 |
| 5 | DOE LPG 通知：11 月 Gasul 月均 −1.8% | 11-06 ~ 11-24 | No | 5 | 和 BSP 说法相反，算有点信息量，但数据在开市前 |
| 6 | PSA Price Situationer 11-15~17：米、鱼、肉持平或小跌 | PSA 11-27（马尼拉白天）；MT 文章 16:12Z | No | 6 | PSA 页面时间戳没核实（403）。若 PSA 发布时间晚于 16:02Z 可升到 7，可能性低 |
| 7 | 分项合成：环比 −0.05~+0.10，同比 7.5–7.6% | 计算，输入都在开市前 | No | 6 | 计算新，输入旧；按 CLAUDE.md 不够 D1 7 |

**没有 D1 ≥ 7 的事实，没写草稿**（任务第 6 条的条件不满足）。

## 6. 监视（截止 12-03 00:00 UTC 前）

| 信号 | 地址 | 预计时间 | Yes / No 的读法 |
|---|---|---|---|
| BusinessWorld 分析师调查（中位数） | https://www.bworldonline.com/economy/ （标题通常 "Inflation likely ... in November — poll"） | 往例在 PSA 发布前 1–2 天，约 12-01/02 马尼拉晚上上线（≈ 12-01~02 12:00–16:00Z） | 中位数 ≥ 7.9 → Yes；≤ 7.6 → No。调查是开市后的新汇总，但会有很多人抢 |
| Reuters 调查 | 新闻转载（不链付费页） | 约 12-01~02 | 同上 |
| DOE 媒体库新文件 | https://d24qbtp4vooyzi.cloudfront.net/api/media?sort=-createdAt&limit=40&depth=0 （JSON，按 createdAt 看新上传） | "NCR Price Monitoring 11242026" 预计 11-30~12-01 上传 | RON91 均价 ≤ 68 → 和本模型一致（No）；> 70 说明 11-24 那周没降，汽油贡献少 0.01–0.02 pp |
| DOE 12-01 调价 | 同上 + 新闻 | 11-30 公告 | 只影响 12 月，不影响 11 月 CPI |
| PSA Price Situationer 下一期（12-01~05） | https://psa.gov.ph/statistics/price-situationer/selected-agri-commodities | 晚于截止 | 不用 |
| 裁决 | https://psa.gov.ph/price-indices/cpi-ir | 12-04 10:00 马尼拉 = 02:00Z | 截止后 |

## 提交前检查

本 agent 不提交。没有草稿，不需要跑。

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
| — | — | — | — | — | — |

## 会话B 决定（2026-11-28 01:20 UTC）

- psa.gov.ph / openstat.psa.gov.ph 的 robots.txt 点名 Disallow ClaudeBot、anthropic-ai、Claude-Web：之后不再抓这两个域名（任何 UA 都不抓），只引用公开 URL 和已公开数字；da.gov.ph 的 PDF 照 robots.txt 不下。
- 截止前检查定时任务：12-02 06:17 UTC（BusinessWorld 调查、DOE 11-24 周价格）。

## 2026-11-29 coverage (session B agent)

- P(Yes) = 0.35（偏边缘），方向 **No**。核心记录：DOE Oil Monitor "As of 24 November 2026"（DOE 媒体库上传 2026-11-27 06:00 UTC，11-29 05:43 UTC 重读），年内累计净涨幅汽油 P50.75、柴油 P54.13，对比 10-27 那期 P68.55、P65.63 → 11 月净降汽油 17.80、柴油 11.50 Php/L。按日加权、以 10-27~11-02 NCR 监测 common price 均值（RON91 83.29、柴油 93.96）为基数：汽油 -11.9%、柴油 -6.6%，全传导拉动 -0.33 pt；Yes 需环比 ≥ +0.216%（指数 138.9），其余项目要贡献 +0.54 pt，2026 年 1–10 月 10 个月里 4 个月做到。
- 草稿：`submissions/20261129_ph-cpi/note_cov.txt`。没抓 psa.gov.ph（robots 点名禁 ClaudeBot）；PSA 指数 138.6、128.9 来自 11-28 已读的 OpenSTAT 副本（threshold.py 输出），note 只引 PSA 公开 URL。BSP robots.txt 对我们返回 403，没抓 BSP。
- 为什么：油价在 11 月大跌是截止前最大的已知分项；不确定在 PSA 非 NCR 采价的传导（以前估约一半）和食品。半传导时其余项目要 +0.38 pt，2026 年 10 个月里 6 个月做到；BSP 11-27 区间 7.2–8.2 的中点 7.7 也只略低于门槛。综合分项合成（约 0.25）和这两点，P(Yes) 取 0.35，离 0.40 的线不远。
