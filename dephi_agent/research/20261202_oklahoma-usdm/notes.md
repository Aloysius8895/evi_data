# 俄克拉何马 USDM：12-01 地图 D2+ 是否 ≥ 61.5%

研究 agent（会话 A，chill-miner），2026-11-28 00:29–00:45 UTC。做法：`engineering/research`（只用一手来源，结论带出处）。本 agent 没有提交，也没有跑 `claim`；只跑了只读的 `entry-state` 和 `list`。

## 开工前要知道的一件事：这个市场已经有人领过奖

任务说明写"还没有人领过奖"，但追踪数据不是这样：

- `tracking/pots.csv` 第一次记到这个市场（2026-11-27 17:11 UTC）时，判定奖池已经是 17.885655，少了 **2.114345**。
- `tracking/series_rewards.csv`：**Tictac 在 2026-11-27 16:37:21 UTC 领了 2.114345**（开市 16:06 后 31 分钟），金额完全一致。
- `entry-state`（2026-11-28 00:42 UTC）：`judgementPotRemainingBaseUnits = 17885655`。

内容看不到。31 分钟内能交的，多半是"11-24 地图 D2+ = 61.63%，比门槛高 0.13 点，和 11-17 一样"加一个不分条件的周变化基准率。我们的稿子不能把这两样当核心，见下面"新颖度"。`known_facts.md` 里还没有这一条，建议分析 agent 补上。

## 来源关（strategy.md 第 4 条）

| 问题 | 回答 |
|---|---|
| 用哪个来源 | ACIS 网络服务（NOAA 区域气候中心，data.rcc-acis.org）：全州测站逐日降水 `MultiStnData`，以及 PRISM 格点的全州平均 `GridData grid 21`。再和 USDM 数据接口的 1,404 周序列对齐 |
| 为什么别人大概没读过 | 市场列的来源只有 USDM 和 drought.gov。ACIS 是气候学界的接口，没有新闻会引用；"PRISM 日 = 12Z 到 12Z"正好和 USDM 周二截止对齐，这一点要读 PRISM 文档才知道；条件基准率要把两个序列按周对齐才算得出 |
| 判定程序能不能直接打开 | 能。两个接口都是 GET 返回 JSON/CSV，不用 JS、不用登录。提交的链接返回 368 字节的 JSON |
| forecaster 已有什么，这条能改多少 | 已有：当前 61.63%、门槛 61.5%、USDM 周报（里面写 CPC 6–10 天展望偏湿）。市场价 0.54，相当于不分条件的基准率（61% 不跌）。干燥周条件下是 94% 不跌，能改 0.3 以上 |

## 市场信息（从 `tracking/.markets_poll.json` 抄）

- 问题：Will the USDM map valid Dec 1, 2026 show 61.5%+ of Oklahoma in severe drought (D2+)?
- 地址：0xc7f86bbf5c3e046906ee01778e3f2a2330cf3d77
- 类别 / tier：weather_energy_crops / A，wave 2
- 证据截止 (evidenceCutoffAt, UTC)：2026-12-02T13:30:00Z；closesAt 2026-12-03T12:00:00Z
- 当前 yes 赔率：0.542755
- 判定奖池：20，已被领走 2.114345，剩 17.885655
- 唯一裁决来源 (dataSources)：
  - https://droughtmonitor.unl.edu/CurrentMap/StateDroughtMonitor.aspx?OK
  - https://droughtmonitor.unl.edu/Data/DataDownload/ComprehensiveStatistics.aspx
  - https://www.drought.gov/states/oklahoma
- 裁决标准原文（resolutionCriteria）：

```
Resolution criteria:
- "Yes": Wins if the USDM map with a valid date of December 1, 2026 shows that 61.5% or more of Oklahoma's total area is classified as D2 (Severe Drought) or higher (D2+), based on the percent-area statistics published by the U.S. Drought Monitor for Oklahoma, strictly after 2026-11-27T16:06:13.430Z and at or before 2026-12-03T20:00:00.000Z.
- "No": Wins if the USDM map with a valid date of December 1, 2026 shows that less than 61.5% of Oklahoma's total area is classified as D2 or higher (D2+), based on the percent-area statistics published by the U.S. Drought Monitor for Oklahoma, strictly after 2026-11-27T16:06:13.430Z and at or before 2026-12-03T20:00:00.000Z.

Clarifications:
- The relevant figure is the cumulative percent area of Oklahoma in D2+, meaning the sum of D2 (Severe Drought), D3 (Extreme Drought), and D4 (Exceptional Drought) categories as reported in the USDM tabular statistics for the map valid December 1, 2026, which is released on Thursday, December 4, 2026 (or December 3, 2026 if that is the release Thursday), with data valid through Tuesday at 7 a.m. Eastern. The map valid date — not the release date — must be December 1, 2026.
```

2026-12-03 是周四，所以发布日是 12-03（13:30 UTC 左右），在结算窗口内。

## 提交前检查

- [x] `entry-state`（2026-11-28 00:42 UTC）：canSubmit = true，remainingOnMarket = 3，奖池剩 17.885655，tier standard，strikes 0
- [x] `list --market`：items 为空，本账户在这个市场没交过
- [ ] `limits`：没跑，提交的人跑
- [ ] `claim`：没跑（任务规定不跑），提交的人跑

## 数据和计算

### 1. 现在离门槛多远（USDM 数据接口，读于 2026-11-28 00:29 UTC）

| 地图 | D0+ | D1+ | D2+ | D3+ | D4 |
|---|---|---|---|---|---|
| 2026-11-03 | 96.88 | 86.39 | 66.33 | 18.59 | 0.80 |
| 2026-11-10 | 96.87 | 86.40 | 67.18 | 22.44 | 2.52 |
| 2026-11-17 | 96.86 | 84.59 | 61.63 | 20.05 | 2.87 |
| 2026-11-24 | 96.86 | 84.56 | **61.63** | 20.05 | 2.92 |

- 面积：D2+ 43,077.88 平方英里，全州 69,899.87（= None 2,196.15 + D0 累计 67,703.72）。
- 61.5% × 69,899.87 = 42,988.42；43,077.88 − 42,988.42 = **89.46 平方英里**。D2+ 净减少超过 0.13 点（约 89 平方英里，不到一个县的十分之一）就是 No，否则 Yes。
- 县级表（`sources/usdm_ok_county_*.csv`）：77 个县里 22 个全在 D2+、9 个完全不在、46 个被 D2 线切开。11-17 到 11-24，没有一个县的 D2+ 面积变过；只有 Adair 县 D4 从 11.01% 升到 14.93%，D1 全州少了 23 平方英里。
- 来源：`https://usdmdataservices.unl.edu/api/StateStatistics/GetDroughtSeverityStatisticsByAreaPercent?aoi=40&startdate=1/1/2000&enddate=12/5/2026&statisticsType=1`（加 `Accept: text/csv`）；面积版把 `ByAreaPercent` 换成 `ByArea`。

### 2. 这一周（11-24 12Z 到 12-01 12Z）到目前为止没下雨

ACIS `MultiStnData`（读于 2026-11-28 00:37 和 00:41 UTC，两次结果相同）：

| 日期 | 有报告的测站 | ≥ 0.01 英寸的测站 | 最大值 |
|---|---|---|---|
| 11-25 | 216 | 0（1 个站报"微量 T"） | 0.00 |
| 11-26 | 205 | 0 | 0.00 |
| 11-27 | 137（还在陆续上报） | 0 | 0.00 |

PRISM 全州平均（ACIS grid 21，PRISM 日在当天 12:00 UTC 结束）：11-25 = 0.0005 英寸，11-26 = 0.0000，11-27 未发布。NRCC 插值格点（grid 1）：11-25、26、27 都是 0.0000。

对比前两周：截至 11-17 的一周全州平均 0.646 英寸，D2+ 降了 5.55 点；截至 11-24 的一周 0.307 英寸（11-22 一场雨，格点最大 2.0 英寸），D2+ 没变。

### 3. 截止前的预报：没有雨（NWS，读于 2026-11-28 00:34 UTC）

- `api.weather.gov` 格点预报，69 个县各取一点（该县 ACIS 测站的平均坐标；有 8 个县没有测站所以没取）：到 12-01 12:00 UTC 的累计降水预报 **全部是 0.00 英寸**。降水概率最高 35%（Ottawa 县，东北角），中位数 2%。表：`sources/nws_gridpoint_qpf_by_county_to_20261201T12Z.csv`。
- NWS Norman 预报讨论（11-27 5:00 PM CST）："precipitation chances go up towards Wednesday night or Thursday"，即 12-02 夜到 12-03，在 12-01 12Z 截止之后。一个格点（TSA 87,92）的预报里，第一段非零降水在 12-03 06Z。
- NWS Tulsa 预报讨论（11-27 5:24 PM CST）："Some light rain showers expected in wrap around band into Sunday morning"，主要在俄州最东边和阿肯色西北。这是本周唯一的降水机会。
- USDM 11-24 周报的展望段只说东部和西海岸有雨，没提俄克拉何马；它引用的 CPC 6–10 天展望（11-29 到 12-03）偏湿，那场雨落在截止之后。

### 4. 回测：干燥的一周里 D2+ 很少下降

脚本 `scripts/backtest.py`，输出 `sources/ok_d2plus_weekly_change_vs_prism_precip.csv`。地图日 T 的那一周 = PRISM 日 T-6 到 T 的 7 个日值之和。共 1,403 对相邻周（2000-01-11 到 2026-11-24）。"跌破"指 D2+ 下降超过 0.13 点。

| 条件（上周 D2+ ≥ 20%） | 周数 | 跌破 | 比例 | 小跌 ≤0.13 | 不变 | 上升 |
|---|---|---|---|---|---|---|
| 不分降水 | 462 | 182 | 39.4% | 13 | 98 | 169 |
| 周平均 ≤ 0.05 英寸 | 84 | 5 | **6.0%** | 1 | 23 | 55 |
| 周平均 ≤ 0.10 英寸 | 114 | 7 | 6.1% | 2 | 33 | 72 |
| 0.10–0.25 | 67 | 8 | 11.9% | 1 | 19 | 39 |
| 0.25–0.50 | 72 | 15 | 20.8% | 2 | 21 | 34 |
| 0.50–1.00 | 99 | 57 | 57.6% | 7 | 18 | 17 |
| > 1.00 | 110 | 95 | 86.4% | 1 | 7 | 7 |

其他切法：上周 D2+ ≥ 40% 且 ≤ 0.05 英寸：61 周里 3 周（4.9%）。≤ 0.05 英寸且前一周 ≤ 0.50 英寸：52 周里 1 周（1.9%）。换用 NRCC 格点（grid 1）重算：81 周里 5 周（6.2%）。

≤ 0.05 英寸却跌破的 5 周：

| 地图 | 上周 D2+ | 变化 | 当周平均 | 前一周平均 |
|---|---|---|---|---|
| 2002-01-15 | 20.83 | −0.15 | 0.004 | 0.229 |
| 2013-08-27 | 22.26 | −2.82 | 0.029（格点最大 1.67，局地雷雨） | 0.605 |
| 2022-01-11 | 72.26 | −0.37 | 0.023 | 0.668 |
| 2022-03-29 | 64.10 | −0.76 | 0.025 | 1.564 |
| 2026-10-13 | 80.38 | −0.76 | 0.000 | 1.760 |

5 次里 4 次是前一周下了大雨（> 0.6 英寸）之后的"补改"。这次前一周是 0.307 英寸，而且当周地图已经没动 D2 线。

### 5. 文档依据

- PRISM 数据集说明（`sources/prism_datasets.pdf`，https://prism.oregonstate.edu/documents/PRISM_datasets.pdf）："A PRISM day is defined as 1200 UTC-1200 UTC (e.g., 7 AM-7AM EST) ... The dataset uses a day-ending naming convention"。和裁决标准里的"data valid through Tuesday at 7 a.m. Eastern"是同一个时刻。
- ACIS 文档（`sources/acis_ACISWSdoc.html`，https://www.rcc-acis.org/docs_webservices.html）表 9：grid 21 = PRISM，全美，逐日 1981 至今；表 10：`state_mean` = 区域内所有格点的平均。
- 条款：usdmdataservices.unl.edu 没有 robots.txt（404），是官方数据接口；droughtmonitor.unl.edu 的 robots 只禁 `/data/` 等目录，Summary.aspx 可读。mesonet.org 的 robots 禁 `/data/`，所以没碰 Mesonet 数据，只读了一次 Ticker 首页（最新一篇是 11-19，和本周无关）。

## 方向和概率

**Yes，约 0.90（区间 0.85–0.95）**。市场 0.54。

- 干燥周条件基准率：94% 不跌破；加上"前一周不是大雨"：98%。
- 扣掉的部分：周日凌晨东北角可能有零星小雨（预报量 0.00）；新一周可能换作者，作者有时会补改；周六夜大风、气温偏高只会让干旱加重（对 Yes 有利）。

## 候选事实

1. **（选定）本周头三天全州零降水 + 干燥周条件基准率 6.0% 对 39.4%**。出处见上。时间：11-25 到 11-27 的观测，读于 11-28 00:37 UTC，晚于开市（11-27 16:06 UTC）。方向 Yes。
2. **整周实测结果**（12-01 12Z 之后才有）：同一条事实的更新读数，不是新事实。第 1 条被接受后再交，多半判 duplicate；只在第 1 条没交成或被判 unverifiable 时用。模板见下。
3. **县级表：11-24 地图 77 个县的 D2+ 面积一个没变，而那一周全州平均下了 0.31 英寸**。说明这位作者（Simeral）对 0.3 英寸的雨不动 D2 线。和第 1 条有重叠，单独交影响力不大（估 D2 约 5）。不建议交。
4. **下一场雨的时间**：NWS 格点预报第一段非零降水在 12-03 06Z，晚于 12-01 12Z 截止 42 小时。已经放进第 1 条当佐证，不单独交。

被放弃的方向：Mesonet 雨量（robots 禁 `/data/`）；Mesonet Ticker（本周没更新）；WPC 7 天 QPF 图（是图片，读不出数；用 NWS 格点预报代替）。

## 新颖度（为什么和 Tictac 那条大概不是同一个事实）

- Tictac 开市 31 分钟就领了奖，那时能有的是 USDM 自己的数字（61.63、0.13 点的差距）和不分条件的基准率。这些在我们的稿子里只出现在"相关性"一段，不是第一句。
- 我们的第一句是 ACIS 的测站读数（市场来源里没有），核心数字是按 PRISM 周降水分组的条件基准率（要对齐两个序列才有）。
- 风险：如果 Tictac 那条已经包含"本周预报无雨"，判定程序可能把我们的算成 duplicate。估计 duplicate 机会 30% 左右。

## 选定提交

- Note：`submissions/20261128_oklahoma-usdm/note.txt`（2810 字符，英文，四段）
- 文件：`submissions/20261128_oklahoma-usdm/ok_d2plus_dry_week_backtest.csv`（185 KB；第 1–5 节是门槛、本周观测、预报、回测汇总、例外周，第 6 节是 1,403 行逐周数据，新的在前）
- 链接：`submissions/20261128_oklahoma-usdm/links.txt`（ACIS GridData，PRISM 全州平均，11-18 到 12-01；368 字节 JSON）
- 合计 3 项。
- 重建附件：`python -I scripts/build_attachment.py sources ../../submissions/20261128_oklahoma-usdm/ok_d2plus_dry_week_backtest.csv`

**提交前先刷新**：跑 `python -I scripts/watch_week.py sources`。11-27 的测站数会从 137 往上涨，11-28 的也会出现；把 note 第一句的三个"0 of N"和读取时间换成最新的。只要没有 `ALERT` 行，结论不变。

## 监视（决定性数据在截止前还会更新）

脚本：`python -I scripts/watch_week.py sources`（只读 data.rcc-acis.org，一次 3 个请求）。

| 什么时候（UTC） | 看什么 | 字段 |
|---|---|---|
| 每 12 小时 | 测站逐日降水 | `https://data.rcc-acis.org/MultiStnData?state=OK&sdate=2026-11-25&edate=2026-12-01&elems=pcpn&meta=name,county`，每站 `data[i][0]` |
| 11-29 15:00–18:00 | 周六夜冷锋过后东北角有没有量得到的雨 | 同上，11-29 那一列 |
| 每天 | PRISM 全州平均（滞后一天多） | links.txt 里的 URL，`data[i][1].OK` |
| 12-01 16:00–18:00 | 整周测站统计（早晨观测是 13Z，报告当天陆续到） | 同上 |
| 12-02 早上 | PRISM 12-01 那一天的值；可能赶不上 13:30 截止，赶不上就用 NRCC grid 1（当天就有） | 把 URL 里 `"grid":"21"` 换成 `"1"` |
| 每 12 小时 | NWS 预报有没有变 | `python -I scripts/nws_qpf.py sources/acis_ok_multistn_pcpn_20261117_20261128.json sources/nws_qpf_<时间>.csv 2026-12-01T12:00:00` |

`ALERT` 的条件：任一测站某天 ≥ 0.25 英寸，或 PRISM 本周累计 > 0.05 英寸。出现 ALERT 时对照回测表的分组重估（0.10–0.25 英寸：88% 不跌破；0.25–0.50：79%）。方向已定 Yes，不改。

### 12-01 之后的填充模板（第 2 条候选，整周实测）

```
1) Fact
ACIS station records for Oklahoma (NOAA Regional Climate Centers, read <YYYY-MM-DD HH:MM> UTC) show <N_meas> of <N_rep> station-day reports with measurable precipitation (>= 0.01 in) for Nov 25 to Dec 1, 2026, the seven days ending at the 12:00 UTC Dec 1 data cutoff of the USDM map valid Dec 1; the largest daily amount is <MAX> in at <STATION>. The <PRISM|NRCC grid 1> state-mean total for the week is <WEEK_MEAN> in. Computed from USDM and PRISM records since 2000: in the <n> weeks that began with Oklahoma D2+ at 20% or more and had a state-mean weekly total of <bucket>, D2+ fell by more than 0.13 points in <k> (<pct>%).

2) Source
ACIS web services (data.rcc-acis.org): MultiStnData, state=OK, pcpn, 2026-11-25 to 2026-12-01; GridData grid <21|1>, area_reduce state_mean (linked). USDM data services API, StateStatistics, aoi=40: D2+ 61.63% on the map valid Nov 24, 2026.

3) Relevance
Yes requires D2+ of 61.5% or more on the map valid Dec 1. From 61.63%, No requires a fall of more than 0.13 points (about 89 sq mi). The record points to Yes.

4) Working
Week for map date T = PRISM days T-6 to T; 1,403 week pairs, maps 2000-01-11 to 2026-11-24. <bucket row from the CSV: n, fell, fell by less, unchanged, rose>. Rows and URLs are in the attached CSV.
```

分组数字从附件第 4 节取：≤ 0.05 英寸用 84 / 5 / 6.0%，≤ 0.10 用 114 / 7 / 6.1%，0.10–0.25 用 67 / 8 / 11.9%。

## 风险

- 预报错了：周日凌晨东北角的回流雨带比预报大。量要到全州平均 0.5 英寸以上，跌破的比例才过半。
- 作者补改：5 个例外里 4 个是大雨后一周补改。这次前一周 0.31 英寸，地图没动。
- 样本：84 周不独立（干旱期连续多周），6.0% 的置信区间宽；换 NRCC 格点、换门槛（0.10）、换起点（≥ 40%）结果都在 4–7%。
- duplicate：见"新颖度"。

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

教训：

## 评审和提交（2026-11-28，会话 A）

- 评审第 1 轮（Opus）：7.9（D1 7.5, D2 8, D3 8, D4 8.5, D5 8），五关全过，duplicate 约 25–30%，预计 accepted+奖励约 55%。按评审定义差 0.1 为 REVISE，按 CLAUDE.md 7.0 线够交。按 4 条小修改改完（01:07 UTC 重读测站 216/205/137；MultiStnData URL 写进正文；69 of 77 counties；Fact 段只留两句）。原稿存为 note_v1_before_review.txt。
- 提交前检查 01:08 UTC：entry-state canSubmit true、remainingOnMarket 3、奖池 17.885655；list 空；limits 本小时剩 5、tier standard；claim 已登记。
- 提交：id f5da51a1-efc2-4dfb-b3cf-20a9df0abdb3，2026-11-28 01:09:28 UTC，方向 Yes（锁定），3 项：note（2,886 字符）+ ACIS GridData 链接 + ok_d2plus_dry_week_backtest.csv。

## 存量扫描（2026-11-28 22:16 UTC，会话 A 快速通道）：暂无新记录
上次领奖 11-28 12:34 UTC 之后没有超出"61.63% + 本周无雨"的新事实。NWS Norman AFD 11-28 18:33Z：今晚北部有零星小雨，下一场雨 12-02 晚（在 12-01 12Z 截止之后）。把握 P(Yes) 约 0.75。下一个新记录：NASS Oklahoma Crop Progress 11-30 约 21:00 UTC（表土墒情），一次性定时任务 12-01 05:27 本机。
