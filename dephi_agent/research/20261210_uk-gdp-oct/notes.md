# 英国 10 月月度 GDP ≥ 0.1%（uk-gdp-oct）

研究 agent（会话 B，chill-miner-2），2026-11-26 18:05–19:30 UTC。没有运行 `npm run evidence`，没有提交，没有读 .env。所有数字可用 `python -I scripts/analysis.py` 从 `sources/` 复算。

## 市场信息（从 markets/latest.json 抄，快照 2026-11-26T18:03Z）

- 问题：Will UK ONS report monthly GDP growth ≥0.1% for Oct 2026 (first estimate, MoM) in its Dec 11 release?
- 地址：0x10d5075e3fb5b43f3d67205cd89694b97a92d0e1
- 类别 / tier：official_statistics / A
- 证据截止 (evidenceCutoffAt, UTC)：2026-12-10T06:00:00Z（closesAt 2026-12-11T06:00Z）
- 当前 yes 赔率：0.615（判定奖池剩 19.52/20；anzceel 已领 0.479819，事实不明，见 tracking/known_facts.md）
- 唯一裁决来源 (dataSources)：https://www.ons.gov.uk/releases/gdpmonthlyestimateukoctober2026 ；https://www.ons.gov.uk/economy/grossdomesticproductgdp/datasets/gdpmonthlyestimateuktimeseriesdataset/current
- 裁决标准原文：

> "Yes, ≥0.1% growth": Wins if the ONS GDP monthly estimate bulletin for October 2026, published on its official release page strictly after 2026-11-24T09:58:43.976Z and at or before 2026-12-11T14:00:00.000Z, reports a month-on-month GDP growth figure (first estimate, seasonally adjusted) of ≥0.1% for October 2026.
> "No, below 0.1%": Wins if that same first-estimate bulletin reports a month-on-month GDP growth figure of less than 0.1% (including zero or negative) for October 2026.
> Clarifications: The month-on-month figure is the percentage change in real GDP (chained volume measure, seasonally adjusted) between September 2026 and October 2026, as stated in the ONS GDP monthly estimate bulletin for October 2026 released on 11 December 2026 at 07:00 UTC.

注意：ONS 公布值保留 1 位小数，所以"≥0.1%"等价于未取整的增长 ≥ 0.05%。10 月环比是对**修订后**的 9 月算的（12-11 那次发布会同时修订 8、9 月）。

## 提交前检查（本 agent 未运行，主会话提交前必须跑）

- [ ] `entry-state --market 0x10d5075e…`
- [ ] `list --market 0x10d5075e…`
- [ ] `limits`
- [ ] `claim --market 0x10d5075e… --note "<事实>"`

## (a) 9 月月度 GDP（ONS 2026-11-12 发布）

来源：ONS "GDP monthly estimate, UK: September 2026"，发布 2026-11-12，读取 2026-11-26 18:20 UTC，https://www.ons.gov.uk/economy/grossdomesticproductgdp/bulletins/gdpmonthlyestimateuk/latest （页面标题 "September 2026"，下次发布 11 December 2026）。正文副本：`sources/ons_gdp_monthly_sep2026_bulletin_20261112.txt`。时间序列：MGDP 数据集 CSV https://www.ons.gov.uk/file?uri=/economy/grossdomesticproductgdp/datasets/gdpmonthlyestimateuktimeseriesdataset/current/mgdp.csv （副本 `sources/ons_mgdp_20261112.csv`；GDP 指数 CDID ECY2，环比 ECYX，3 个月环比 ED3H）。

| 项目 | 数值 |
|---|---|
| 9 月环比 | +0.2%（服务 +0.2、生产 +0.3、建筑 +0.8） |
| 8 月环比 | 0.0%（从 +0.1 下修） |
| 7 月环比 | +0.4%（未修订） |
| 3 个月对 3 个月（7–9 月） | +0.7%（第 9 个连续正增长）；服务 +0.9、生产 +0.1、建筑 −0.7 |
| 同比（9 月） | +2.1% |
| ECY2 指数（1dp） | 7 月 103.0、8 月 103.0、9 月 103.3 |
| 2026 年 1–9 月首次估计 | 0.0, 0.5, 0.3, −0.1, 0.1, 0.3, 0.4, 0.1, 0.2（修订三角表，见下） |

9 月里可能在 10 月回吐或反弹的项（低层级行业数据 `sources/ons_lowlevel_shares_recent_mom.csv`，份额 = 2026-09 SA CVM 占总 GVA）：

| 行业 | 占 GVA | 9 月环比 | 10 月可能方向 |
|---|---|---|---|
| 62 计算机编程咨询 | 3.45% | −1.9%（此前连涨 6 个月；对 GDP −0.07pp） | 反弹 → Yes |
| 72 科学研发 | 1.14% | −4.5% | 反弹 → Yes |
| 45 汽车批发零售修理 | 1.51% | +3.0%（8 月 +2.9%；9 月换牌照月） | 回吐 → No |
| 68.3 中介房地产 | 0.76% | +5.6% | 回吐 → No |
| 49.3-5 陆路运输 | 1.22% | +3.0% | 回吐 → No |
| C10-12 食品饮料烟草 | 1.42% | +2.9% | 回吐 → No |
| 33 机械修理安装 | 0.43% | +6.1% | 回吐 → No |

9 月服务业 MBS 回收率 87.0%（2025 年平均最终 97.9%），建筑 76.6%，所以 9 月水平还会修订，进而影响 10 月环比。公报 "Cross industry themes" 写明 9 月的车辆生产高增长是 2025 年 9 月 JLR 网络攻击的低基数所致，这是同比效应，不是 10 月的环比一次性因素。

公报第 7 节 "Real time indicators: look ahead to October 2026"（原文要点）：消费需求 10 月比 9 月有改善（零售客流、借记卡消费环比上升）；10 月末 Storm Austen 和 Storm Boelo 造成交通指标走弱（船舶到港和航班下降）；新住宅 EPC 远低于一年前；批发电价约为一年前两倍、气价涨幅更大；10 月零售数据 11-20 发布。

一次性因素：
- 风暴 Austen、Boelo：Met Office 总结为 2026-10-22 至 25（周四到周日），https://www.metoffice.gov.uk/api/assets/file/2026_07_storm_austen_boelopdf?prefix=assets （未读全文，只看到搜索摘要；日期在 ONS RTI 中也有印证）。主要落在周末，对月度产出影响估计小。
- 中东冲突导致的能源价格（ONS RTI 11-19：10 月电力系统价 15.548 p/kWh，环比 +20%，同比 +104%；燃气 SAP 7.236 p/kWh，同比 +170%）。
- 政府 "Be Ready" 宣传 10-22 启动，超市耐储食品销量上升（ONS 零售公报 11-20）。
- 没有找到 10 月的罢工、网络攻击、银行假日或预算日期带来的一次性冲击（只搜了一轮，未穷尽）。

## (b) 已发布的 10 月指标

| 指标 | 10 月读数 | 发布时间 | 开市（11-24 09:58 UTC）前/后 | 来源 |
|---|---|---|---|---|
| ONS 零售销量（含燃油，SA） | +0.7% 环比（9 月 −0.6，下修）；J5EK 指数 102.9 → 103.6；3 个月 +0.4% | 2026-11-20 07:00 | 前 | https://www.ons.gov.uk/businessindustryandtrade/retailindustry/bulletins/retailsales/latest ；https://www.ons.gov.uk/businessindustryandtrade/retailindustry/timeseries/j5ek/drsi ；副本 `sources/ons_retail_sales_oct2026_bulletin_20261120.txt`、`sources/ons_rsi_j5ek_volume_sa.csv` |
| ONS 实时指标（RTI，**已改为月度**，下次 12-17） | 零售客流 +6% 环比；Revolut 借记卡 SA +1% 环比；VAT 营业额扩散指数 净 −1（比 9 月低 4 点；服务业低 5 点）；航班和船舶到港 SA 下降；新车注册 SA −6% 环比；潜在裁员 +3% | 2026-11-19 | 前 | https://www.ons.gov.uk/economy/economicoutputandproductivity/output/bulletins/economicactivityandsocialchangeintheukrealtimeindicators/latest ；副本 `sources/ons_rti_20261119_bulletin.txt` |
| SMMT 新车注册 | 152,730 辆，同比 +5.4%；ONS SA 序列（cars+LCV）220,141 → 207,774，环比 −5.6% | 2026-11-05（ONS 表 11-12） | 前 | ONS 数据集 https://www.ons.gov.uk/file?uri=/economy/economicoutputandproductivity/output/datasets/uknewvehicleregistrationsandproduction/2026/smmtvehicleregandproddataset121126.xlsx （副本 `sources/ons_smmt_vehicle_reg_prod_121126.xlsx`） |
| S&P Global UK 服务业 PMI | 终值 52.8（初值 53.1，9 月 52.1），8 个月最高 | 2026-11-04 | 前 | 二手：https://tradingeconomics.com/united-kingdom/services-pmi/news/598095 （S&P 原稿未读） |
| **SMMT 10 月汽车产量** | **未发布**（截至 11-26 18:10 UTC 的 RSS 无此稿） | 预计 11 月末至 12 月初，00:01 UK | **后** | 9 月稿 2026-10-29：https://www.smmt.co.uk/vehicle-production-rises-but-regulatory-and-competitive-pressures-threaten-recovery/ （9 月 74,031 辆，同比 +36.3%；轿车 70,831） |
| **HMRC 10 月房产交易** | 未发布 | 2026-11-27（gov.uk 公告） | **后** | https://www.gov.uk/government/statistics/monthly-property-transactions-completed-in-the-uk-with-value-40000-or-above |
| ONS 10 月建筑、生产、服务指数 | 与 GDP 同日（12-11）发布 | — | — | — |

结论：开市后到截止前，**没有一项会显著改变 10 月 GDP 估计的一手数据**。零售、RTI、PMI、注册量都在开市前公布。开市后的只有 SMMT 产量（汽车制造占 GVA 0.47%）和 HMRC 房产交易（与 68.3 中介房地产相关，占 0.76%），影响都在 ±0.03pp 量级。

## (c) 计算

全部可由 `scripts/analysis.py` 复算。样本：2018-05 起（ONS 从 2018 年 7 月开始按月发布，之前的"首次估计"不是实时值），去掉 2020–21 年和 2022 年 1–3 月。

1. **无条件基准率**：74 个月里首次估计 ≥ 0.1 的占 54.1%。最近 3 个 10 月的首次估计都是负的（2023 −0.3、2024 −0.1、2025 −0.1），但 2026 年 1–9 月 9 个里有 7 个 ≥ 0.1。
2. **条件基准率（偏 No）**：上月首次估计 ≥ 0.2 时，下月首次估计 ≥ 0.1 只有 10/29（34.5%）。2026 年内的 4 次是 3 次 ≥ 0.1（3 月、7 月、8 月），1 次没有（4 月）。从 2010 年起算是 50%，所以结论对样本起点敏感。来源：修订三角表 https://www.ons.gov.uk/file?uri=/economy/grossdomesticproductgdp/datasets/revisionstrianglesformonthlygdp/current/mgdprevisiontriangles20261112.zip （副本 `sources/ons_mgdp_revision_triangle_mom_20261112.xlsx`，抽取后 `sources/ons_mgdp_first_estimates_mom.csv`）。
3. **零售对 GDP 首次估计**：FE = 0.063 + 0.082 × 零售环比，n=74，相关 0.34，残差标准差 0.26。10 月零售 +0.68 → 预测 0.12，P(≥0.05) ≈ 0.60。零售的解释力很弱，和市场 0.62 一致。
4. **分行业代理**：
   - 汽车制造（C29，占 0.47%）对 SMMT SA 产量环比：C29 = 0.075 + 0.335 × x，n=68，相关 0.57。SMMT SA 产量环比 ±20% 只对应 GDP ±0.03pp。按 2022–24 年 10 月季节因子均值 1.157，NSA 约 76,000 辆对应 SA 持平（`fill_smmt_oct.py`）。
   - 汽车批发零售（G45，占 1.51%）对 SA 注册量：G45 = 0.246 + 0.230 × x，相关 0.33；10 月注册量 −5.6% → G45 −1.05% → GDP −0.016pp。
   - 零售业（G47，占 4.35%）+0.7% → 约 +0.03pp。
   - 加起来，可识别部分合计约 +0.01pp，其余全是噪声。
5. **分行业 AR(1) 均值回归（偏 Yes）**：20 个大类各自估计环比的一阶自相关（2010–2026，去掉 2020–21），预测 10 月 = 12 个月趋势 + ρ ×（9 月 − 趋势），按份额加权：**+0.19%**（只用趋势是 +0.18%）。主要贡献来自 J（62 反弹，+0.06pp）和 M（72 反弹，+0.09pp）。假设残差标准差约 0.27，P(≥0.05) ≈ 0.70。
6. **被否掉的代理：Elexon 发电量**。我们取 FUELHH 的英国本土输电网发电（不含互联线），比较 2016–2025 年 10 月对 9 月的变化与 ONS D35.1 的 10 月 SA 环比：相关 0.07（n=8）。ONS 的电力产出不跟输电网发电量走，所以不用。数据：`sources/elexon_fuelhh_sepoct_2016_2026_monthly.csv`，脚本 `scripts/elexon_monthly.py`。2026 年 10 月对 9 月是 +10.4%，处在历年 −1.3% 到 +15.1% 的范围内。

**综合**：结论对方法敏感。总量层面的条件基准率给 34–50%，分行业均值回归给约 70%，零售回归给 60%。市场 0.62 落在这个区间中部，**没有可以单独押方向的事实**。

## 候选事实（D1 = 自评新颖度 0–10）

| # | 事实 | 方向 | 一手数据时间 | D1 | 说明 |
|---|---|---|---|---|---|
| C1 | 条件基准率：上月首次估计 ≥ 0.2 后，下月 ≥ 0.1 只有 10/29（2018-05 起） | No | 修订三角表 11-12（开市前） | 5 | 计算没人公布过，但数据在开市前就有，按 strategy.md 的校准 D1 封顶 6；对样本起点敏感（2010 起是 50%），2026 年内是 3/4，稳健性差 |
| C2 | 分行业 AR(1) 均值回归给出 10 月 +0.19%（62 和 72 的 9 月下跌反弹） | Yes | 低层级数据 11-12（开市前） | 5 | 同样受开市前数据封顶；和 C1 方向相反，说明方法不稳 |
| C3 | 零售 +0.7% 和注册量 −5.6% 合成后对 GDP 贡献约 +0.01pp | 中性 | 11-20 / 11-05（开市前） | 3 | 零售大概率已被交过或已定价（anzceel 那条可能就是它） |
| C4 | SMMT 10 月产量 → C29 → GDP 贡献 | 看数据 | **开市后**（待发布） | 7（若真有极端读数） | 一手、开市后、映射没人做过；但对 GDP 只有 ±0.03pp，判定奖励可能很小。只有 SA 环比超过 ±15%（NSA < 66,000 或 > 87,000）才值得交 |
| C5 | HMRC 10 月房产交易 → 68.3 中介房地产（9 月 +5.6%） | 看数据 | **开市后**（11-27） | 6 | 关联弱，没做历史回归；暂不推荐 |
| ✗ | Elexon 发电量 | — | — | — | 和 ONS 电力产出相关 0.07，已否掉 |

## 选定提交

**现在不写草稿。** 没有 D1 ≥ 7 的候选：开市后的一手数据（SMMT、HMRC）还没发布，而且即使发布，对 GDP 的影响也在 ±0.03pp，不足以把概率推离 0.62 太多。C1 和 C2 的计算是新的，但数据在开市前就有（D1 ≤ 6），而且两者方向相反。按 CLAUDE.md 第 4 步的后备规则，12-09 被判定的提交若少于 10 条，7.0 分以上可以不看 D1；到时 C1 可以作为候补，但要先解决稳健性（起点敏感）。

## 截止前的一手信号（截止 2026-12-10 06:00 UTC）

| 信号 | URL | 预计时间 (UTC) | 什么读数偏 Yes / No | 处理 |
|---|---|---|---|---|
| SMMT 10 月汽车产量 | https://www.smmt.co.uk/feed/ ；https://www.smmt.co.uk/post_category/manufacturing/ | 11-27 至 12-04 某日 00:01 UK（9 月稿是 10-29 周四，8 月稿是 9-30 周三） | 全部车辆 NSA > 87,000（SA 约 +15%）偏 Yes；< 66,000（SA 约 −13%）偏 No；中间不交 | `python -I fill_smmt_oct.py <NSA 全部车辆>` 出 C29 和 GDP 贡献；极端时写 C4 草稿并过评审 |
| HMRC 10 月房产交易 | https://www.gov.uk/government/statistics/monthly-property-transactions-completed-in-the-uk-with-value-40000-or-above | 2026-11-27 09:30 UK | 住宅 SA 环比大跌（< −5%）偏 No（68.3 回吐） | 先做 68.3 对交易量的历史回归再说 |
| ONS 营业洞察 BICS（双周） | https://www.ons.gov.uk/economy/economicoutputandproductivity/output/bulletins/businessinsightsandimpactontheukeconomy/latest | 约 12-03 | 说的是 11 月和 12 月预期，和 10 月关系弱 | 只看有没有 10 月的营业额问题 |
| S&P Global UK PMI 11 月终值 | https://www.pmi.spglobal.com/Public/Release/PressReleases | 12-01（制造业）、12-03（服务业） | 是 11 月，和 10 月无关 | 不交 |
| ONS 10 月 GDP 正式发布 | https://www.ons.gov.uk/releases/gdpmonthlyestimateukoctober2026 | 12-11 07:00 | 裁决本身，晚于证据截止 | — |

RTI 已改为月度（下次 12-17），零售 12-18，都在截止之后。

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

教训：月度 GDP 这类"统计局自己就是唯一来源"的市场，开市后到截止前基本没有新的一手数据，判定奖池里最值钱的已经被开市前那批数据（零售、RTI）领走了（anzceel 0.48）。下次遇到同类市场，开市当天就要交。

## 冷门一手来源扫描（会话B 2026-11-27）

扫描 agent，2026-11-27 06:02–06:20 UTC。没有运行 `npm run evidence`，没有提交，没有装任何东西。所有 curl 用普通 UA，HTTP 状态和时间如下。ONS 的 robots.txt 返回 "Page not found"（没有禁止规则）；gov.uk 和 assets.publishing.service.gov.uk 是开放政府许可。

**先更正上文一处**：RTI 的**公报**改成了月度（下次 12-17），但 RTI 的**周度数据集和仪表盘**照旧每周四 09:30 UK 更新：11-26 已发、12-03 会发、12-10 09:30（晚于证据截止 06:00 UTC）。来源：ONS 发布日历 https://www.ons.gov.uk/releasecalendar?release-type=type-upcoming&after-day=26&after-month=11&after-year=2026&before-day=11&before-month=12&before-year=2026&limit=50&sort=date-oldest （200，06:03 UTC）。这些周度数据只多了 11 月的周，10 月的值在开市前就已公布，所以对本市场基本没用。

**开市后到截止前（11-24 09:58 → 12-10 06:00 UTC）和 10 月产出有关的一手发布**（ONS 日历 + gov.uk 统计公告 API `https://www.gov.uk/api/search.json?filter_format=statistics_announcement&filter_release_timestamp=from:2026-11-26,to:2026-12-10`，200，06:04 UTC，共 189 条）：DBT 建材月报 12-02、HMRC 房产交易 11-27、BoE Money & Credit 11-30、ONS 天气影响文章 12-04、BICS 第 169 波 12-03、RTI 周度 12-03、VisitEngland 酒店入住率（10 月）11-26，以及 SMMT 产量（已有 `fill_smmt_oct.py`）。ONS 的 IoP、IoS、建筑、贸易都是 12-11 07:00 和 GDP 同时发布。劳动力市场和 PAYE RTI 12 月那期在 12-11 之后。DESNZ Energy Trends 下次 12-17。

### 候选表

| 来源网址 | curl 结果和时间 | 能给出什么事实、对准哪条裁决标准 | 为什么别人大概没读过 | 何时有数据（"进行中"时段） | 监视建议 | 预计 D1 |
|---|---|---|---|---|---|---|
| **DBT《Building materials and components statistics: November 2026》**：公告 https://www.gov.uk/government/statistics/announcements/building-materials-and-components-statistics-november-2026 ；发布后的版本页（内容 API）https://www.gov.uk/api/content/government/statistics/building-materials-and-components-statistics-november-2026 ；表格是 assets.publishing.service.gov.uk 上的 xlsx（上一期：https://assets.publishing.service.gov.uk/media/6ae85b8701fb27f6e79984b4/construction_building_materials_-_tables_October_2026.xlsx ） | 公告页 200（06:05 UTC，"2 December 2026 9:30am"，confirmed）；11 月版内容 API 现在 404（06:06 UTC，未发布）；10 月版 xlsx 200，1,269,976 字节，纯 xlsx 不用登录（06:06 UTC），副本 `sources/dbt_building_materials_tables_oct2026_20261104.xlsx` | 表 11a 混凝土砌块 SA 交付量、表 9a 砖 SA 交付量的 **10 月**数（11-04 那期数据到 9 月：砖 103.0 百万块，砌块 4,349 千平方米）。对准 10 月 GDP 环比里的建筑业（F 占 GVA 5.47%，9 月 +0.8%）。历史对照（`scripts/cold_bricks_blocks_corr.py`，2018-02 至 2026-09，去掉 2020–21 和 2022-01 至 03，ONS 建筑 SA 指数用 11-12 那一版）：**砌块环比对 ONS 建筑环比相关 0.53，斜率 0.095（n=77）**；2022-04 起相关 0.63、斜率 0.107；2024 起相关 0.43、斜率 0.050；2018–19 年只有 0.21。砖只有 0.12。砌块对 GDP 首次估计的相关只有 0.16 | DBT 建材表是建筑业内刊物读的，GDP forecaster 看 ONS 头条和 PMI；known_facts、github_intel 里都没有；没有媒体把砌块交付和月度 GDP 连起来 | 12-02 09:30 UTC 一次性发布。进行中时段：12-02 09:00–10:30 UTC | 12-02 09:25 起每 5 分钟查内容 API，从 404 变成 200 且 `details.attachments` 出现 "tables November 2026" 的 xlsx 就是信号；平时不用查。取到后读 11a、9a 的 "October 2026 [p]" 行（9 月也会修订，用新版 9 月作基数） | 6；只有砌块 SA 环比 ≥ +10%（≥ 约 4,784）或 ≤ −10%（≤ 约 3,914）时到 7。影响力有限：±10% → 建筑 ±0.5–1.1% → GDP ±0.03–0.06pp |
| **ONS《Impact of weather on consumer and business spending, UK: December 2026》** https://www.ons.gov.uk/releases/impactofweatheronconsumerandbusinessspendingukdecember2026 | 200（06:03 UTC），"4 December 2026 9:30am"，原定 12-09，为赶 12-07/08 ESCoE 会议提前 | 摘要只说用固定效应面板和机器学习估计天气对经济活动波动的影响。**如果**正文给出 2026 年 10 月（Storm Austen、Boelo，10-22 至 25）对消费或企业支出的估计值，就是一条开市后才有的 ONS 一手数字，对准 10 月环比的一次性因素 | 首次发布的研究文章，不在任何人的日历上；内容要等发布才知道 | 12-04 09:30 UTC。进行中时段：12-04 09:30–11:00 UTC | 12-04 09:30 起每 10 分钟查发布页，页面从 "This release is not yet published" 变成带文章链接即为信号；在正文里搜 "October 2026"、"Austen"、"Boelo"、"storm" | 3–7（看内容；多半只是方法，没有 10 月数字） |
| ONS RTI 周度数据集 12-03（例：Revolut https://www.ons.gov.uk/economy/economicoutputandproductivity/output/datasets/revolutspendingondebitcards ，11-26 版 xlsx https://www.ons.gov.uk/file?uri=/economy/economicoutputandproductivity/output/datasets/revolutspendingondebitcards/2026/revolutspendingondebitcardsdataset261126.xlsx ） | 数据集页 200；xlsx 200，695,674 字节，纯 xlsx（06:04 UTC） | 11-26 版表 5 的 10 月 SA 总额 122.098，比 9 月 121.345 高 **0.62%**（11-19 公报写的是 +1%，可能是取整或修订）。名义消费，和零售重叠 | 少有人下载 xlsx 看修订 | 12-03 09:30 UTC | 不单独监视；12-03 顺手看一次 10 月值有没有大改 | 3 |

### 查过并放弃的来源

- **HMRC 10 月房产交易**（11-27 09:30 UTC，https://www.gov.uk/government/statistics/monthly-property-transactions-completed-in-the-uk-with-value-40000-or-above ；上一期 ODS 200，06:09 UTC，副本 `sources/hmrc_mpt_tables_20261030.ods`）：用 `scripts/cold_hmrc_683_corr.py` 做了上文 C5 要的回归。UK 住宅 SA 交易环比对 ONS 68.3 中介房地产环比，2010 起（去掉 2020–21）n=177，**相关 0.21，斜率 0.076**；滞后一期是 −0.09。9 月 68.3 是 +5.6%，HMRC SA 却是 −0.5%，说明 68.3 不跟交易量走。即使交易量 −10%，对 GDP 也只有约 −0.006pp。**放弃 C5。**
- **BICS**（数据集页 200，06:08 UTC）：10 月营业额问题在第 168 波（参考期 10 月，11-19 发布，开市前）。第 169 波（12-03）是单数波，按 166–168 波的规律没有营业额问题，只有能源、燃料方面的担忧。不满足"开市后更新"。
- **BoE Money & Credit 10 月**（11-30 09:30 UTC，https://www.bankofengland.co.uk/statistics/money-and-credit/2026/october-2026 ，200，06:07 UTC）：是信贷和货币数据，和产出关系弱，消费那部分已经被零售覆盖。
- **VisitEngland 酒店入住率（10 月数据，11-26）**：visitbritain.org 返回 Cloudflare 质询页（"Just a moment..."，06:08 UTC），判定程序打不开；住宿业占比也小。
- **NHS England 10 月活动数据**（RTT、癌症、HES 都在 12-10 09:30，晚于截止）；digital.nhs.uk 的 GP 预约页对 curl 返回 403（06:10 UTC）。
- **HMRC PAYE RTI**：12 月那期在 12-11 之后；11 月那期在开市前。
- **DESNZ Energy Trends**：下次 12-17（7–9 月季报），10 月电力和燃气要到 12 月下旬。上文已经否掉 Elexon（相关 0.07）。
- **Defra 牛奶（12-03，10 月）、海洋渔业（11-27）、HMRC 酒精公报（11-27）**：对 GVA 的份额太小（远低于 0.1%），不值得做。
- **BRC/KPMG、S&P PMI 11 月、BoE DMP（12-03）**：说的是 11 月，不是 10 月；BRC 原稿要会员。
- **DfT 道路交通（12-09）**：数据只到 9 月，按季度发布。
- **国家燃气工业用气、Elexon 日数据**：10 月的数在开市前就有，不满足 (a)。

### 结论

现在**没有** D1 ≥ 7、方向清楚的事实，所以不写 `note_cold.txt`。唯一值得配监视器的是 DBT 建材月报（12-02 09:30 UTC），只在砌块 SA 环比到 ±10% 以上时才交，方向跟读数走（大跌偏 No，大涨偏 Yes）。写稿时用"砌块 → ONS 建筑"回归（附 `cold_bricks_blocks_corr.py` 的输出），要写明斜率在不同样本里从 0.05 到 0.11 不等。ONS 天气文章（12-04）发布后看一眼有没有 10 月的数字。

## SMMT 10 月产量发布（会话B 2026-11-27 07:53–07:56 UTC）

- 页面监视器 07:53 UTC 报 SMMT RSS 新稿 "Car production up again but road to recovery fragile"（pubDate 2026-11-27 00:01 +0000）。https://www.smmt.co.uk/car-production-up-again-but-road-to-recovery-fragile/ ；副本 `sources/smmt_feed_20261127.xml`。
- 10 月全部车辆 NSA **64,141**（轿车 61,746，商用车 2,395），同比 +4.8%（去年 10 月 61,223 是 JLR 网络攻击月）。
- 低于预案的 66,000 门槛 → 按 C4 预案写草稿。`python -I fill_smmt_oct.py 64141`：SA 环比 −15.6%（季节因子 2022/2023/2024 分别给 −15.0/−12.5/−19.2%），C29 −5.2%，GDP 贡献 **−0.024pp**（−0.030 到 −0.019）。
- 新算的历史对照（`scripts/smmt_oct_check.py`）：2018-05 起，SMMT SA 环比 ≤ −10% 的 11 个月里 GDP 首次估计 ≥ 0.1 有 5 个（45%），全样本 34/65（52%）。推动很弱。
- 草稿 `submissions/20261127_uk-gdp-oct/note.txt`（2,385 字符）+ `smmt_oct2026_c29.csv`，已派 evidence-reviewer（Fable）。
- 同日 09:30 UTC HMRC 10 月房产交易发布（C5，未做回归，暂不写）。
- **评审第 1 轮（Fable，07:57–08:05 UTC）：DROP，5.3（D1 6 / D2 3 / D3 6.5 / D4 4 / D5 7.5），duplicate 约 35–40%。** 理由：C29 占 GVA 0.47%，贡献只有 −0.024pp，回测 5/11 对 34/65 无差别，改措辞救不回来。另：去掉 Sep25、Apr19、May19 后回归相关从 0.57 掉到 0.31，C29 推算从 −5.2% 变成 −1.9%；10 月制造业 PMI 52.8（开市前）方向相反。草稿里有 6 处小错（读取时间、55,453 应为 55,461、−6.4 应为 −6.3、窗口应为 2019-02 起、"all inputs" 不成立、"JLR" 不在来源里），留在 `submissions/20261127_uk-gdp-oct/` 未改。
- 结论：这条不占名额，不锁 No。这个市场只交能动 GDP ≥ 0.05pp 的开市后一手数据；现在只剩 12-02 DBT 砌块（±10% 才看）。C5 HMRC 房产交易（68.3 占 0.76%）同理影响太小，不写。

## 2026-11-29 coverage (session B agent)

- P(Yes) = 0.60（边线），方向 Yes，写了 `submissions/20261129_uk-gdp-oct/note_cov.txt`（1,965 字符）。
- 核心记录：ONS 零售 10 月 +0.7%（9 月下修为 −0.6%），发布 2026-11-20 07:00 UTC；佐证 ONS 9 月 GDP 公报（11-12）点名零售 −0.4% 是 9 月消费类服务最大拖累。两页 2026-11-29 05:43 UTC 重新打开核对。
- 计算：SIC 47 占 GVA 4.352% → 10 月贡献 +0.030pp，比 9 月（−0.44% → −0.019pp）多 +0.050pp。
- 为什么 0.60：2026 年 1–9 月首次估计 7/9 ≥ 0.1；零售、借记卡、服务业 PMI 偏 Yes；分行业均值回归给约 0.70；反面是 SMMT 产量 SA −15.6%（−0.024pp）、VAT 扩散指数走弱、"上月 ≥ 0.2 后" 条件基准率 34–50%。把握刚到线，事实开市前已公开（可能就是 anzceel 那条），判定奖励预计低，主要图结算奖池。
