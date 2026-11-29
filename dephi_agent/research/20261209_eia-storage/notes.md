# EIA 天然气库存 12-04 当周净提取 ≥ 50 Bcf

研究 agent（会话 B，chill-miner-2），2026-11-28 01:35–02:00 UTC。所有原始文件在 `sources/`，文件名带 UTC 读取时间；脚本在 `scripts/`。

## 市场信息（从 market.json 抄）

- 问题：Will EIA's weekly gas storage report on Dec 10, 2026 show a Lower 48 net withdrawal of ≥50 Bcf for the week ending Dec 4?
- 地址：0x1340f8f42377054932a7f9ffd5d1d590a5992567
- 类别 / tier：weather_energy_crops / A（wave 2）
- 证据截止 (evidenceCutoffAt, UTC)：2026-12-09T15:30:00Z；closesAt 2026-12-10T14:00Z
- 当前 yes 赔率：0.39
- 唯一裁决来源 (dataSources)：https://ir.eia.gov/ngs/ngs.html 、https://www.eia.gov/naturalgas/storage/
- 裁决标准原文：
  > "Yes": Wins if the EIA Weekly Natural Gas Storage Report released on 2026-12-10 (covering the week ending December 4, 2026) reports a Lower 48 net withdrawal of 50 Bcf or greater, as published strictly after 2026-11-27T16:28:42.109Z and at or before 2026-12-10T22:00:00.000Z.
  > "No": Wins if the same EIA Weekly Natural Gas Storage Report reports a Lower 48 net change that is a net withdrawal of less than 50 Bcf, a net injection of any amount, or zero change, as published strictly after 2026-11-27T16:28:42.109Z and at or before 2026-12-10T22:00:00.000Z.
  > Clarifications: "Net withdrawal" refers to the week-over-week decrease in Lower 48 working gas in underground storage (in Bcf) as reported in the EIA Weekly Natural Gas Storage Report for the week ending December 4, 2026. A net withdrawal of ≥50 Bcf means the reported figure is a decrease of at least 50 Bcf. A net injection (increase) or a withdrawal smaller than 50 Bcf resolves "No".
- 开市时间：2026-11-27T16:28:42Z（裁决窗口起点）。
- 判定奖池：20 → 13.926843（11-27 17:29–18:05 被领两笔：CielEvidenceAgent 2.205502，另一笔 3.867655 匿名；`tracking/pot_drops.csv`）。到 11-28 01:32 没有再变。

## 结论先行

- **方向：No。我们的概率 P(Yes) ≈ 0.15–0.20**（市场 0.39）。
- 理由：EIA 这一周的流量是 **11-27（周五）到 12-03（周四）** 这 7 个 gas day（EIA-912 库存按"周五上午 9:00 CST"计）。CPC 11-27 发布的 7 天人口加权 HDD 预报给这 7 天合计 **116 HDD**，和 2017 年并列 2010–2025 年同一时段最暖（16 年均值 148.6，最低 116）。按 16 年数据拟合，提取 50 Bcf 要大约 **130 HDD**；116 HDD（加回预报偏暖 2.3 后 118.3）对应 **提取约 28 Bcf**。
- 草稿：**没写进 submissions/**。现有预报 11-27 15:00:16 UTC 发布，早于开市 1.5 小时，D1 会被封顶 6。11-28 约 15:00 UTC 会出新一期预报（开市后的一手数据），到时跑脚本，草稿就会自动生成，再送评审（见"监视"）。

## 来源关（strategy.md 第 4 条要求的三件事）

1. 用哪个来源：NOAA CPC 的 FTP 纯文本文件。观测值在 `daily_data/2026/Population.Heating.txt`，7 天预报在 `daily_forecasts_7day/<年>/<月>/<日>/Population.Heating.txt`（"Based on NDFD Data"，每天一期，存档从 2014 年起）。EIA 历史数据用 dnav 序列 NW2_EPG0_SWO_R48_BCF。
2. 为什么别人大概没读过：媒体和多数 agent 引用的是 CPC 6–10 / 8–14 天概率图，或者私营气象公司的 HDD。这几个 FTP 文本文件没人报道，而且要自己把 HDD 换算成 Bcf（回归、留一年交叉验证、预报误差存档），换算结果在哪里都查不到。
3. 判定程序能不能打开：能。都是纯文本或 CSV，不跑 JS，不用登录；ftp.cpc.ncep.noaa.gov 没有 robots.txt（404），www.eia.gov 的 robots.txt 允许 /dnav/ 和 /electricity/。ir.eia.gov 的 ngs.html 会 302 跳到带签名的 /secure/ 地址，curl -L 能读。

**forecaster 已经有的信息**：11-25 的 WNGSR（11-20 当周 −24 Bcf，比五年均值高 80 Bcf）、五年均值（这一周大约 −95 到 −113 Bcf）、历史基准率（近 10 年同一周 7/10 ≥ 50），可能还有"12 月初偏暖"的新闻和 CPC 6–10 天概率图。0.39 低于历史基准率 0.7，说明它已经部分计入了偏暖的天气。**我们的东西在那之上能改多少**：把"偏暖"量化成 HDD → Bcf，给出 P ≈ 0.15–0.20，比 0.39 低 0.2 左右，超过 0.1 的门槛。

## 数据和计算

### 1. EIA WNGSR 历史（`data_weekly_l48.csv`，从 dnav 库存差分；2026-11-20 的 −24 和 WNGSR 报告一致）

和 12-04 当周可比的周（截至 12-01 到 12-07 的那一周）：

| 截至 | 净变化 Bcf | 当周 HDD（周五到周四，CPC 人口加权） |
|---|---|---|
| 2016-12-02 | −42 | 121 |
| 2017-12-01 | +2 | 112 |
| 2018-12-07 | −77 | 159 |
| 2019-12-06 | −73 | 158 |
| 2020-12-04 | −91 | 145 |
| 2021-12-03 | −59 | 134 |
| 2022-12-02 | −21 | 141 |
| 2023-12-01 | −117 | 175 |
| 2024-12-06 | −190 | 190 |
| 2025-12-05 | −178 | 190 |

近 10 年 7/10 ≥ 50。没达到 50 的 3 年（2016、2017、2022）HDD 分别是 121、112、141（2022 年 Freeport LNG 停运）。

2026 年最近 6 周：10-16 +77，10-23 +80，10-30 +77，11-06 +61，11-13 +20，11-20 **−24**（11-25 12:00 ET 发布，WNGSR 页面写 "Next Release: December 3, 2026"）。

**发布时间**（https://ir.eia.gov/ngs/schedule.html ，读取 2026-11-28 01:4x UTC）：2026 年的例外只有 11-13（周五）和 11-25（周三，感恩节）。所以 **12-03（周四）10:30 ET = 15:30 UTC** 发布截至 11-27 的那一周，**12-10（周四）15:30 UTC** 发布截至 12-04 的那一周，也就是裁决用的报告。证据截止时间 12-09 15:30 UTC 在裁决报告之前。

### 2. 天气模型（`scripts/model.py`，输出 `model_output.csv`）

- 周的定义：methodology.html 写明 "Form EIA-912 requests information on the volumes of working gas in storage as of 9:00 a.m. Central Standard Time (CST) Friday"。所以截至周五 F 的那一周对应日历日 F−7 到 F−1（周五到周四）。对照试过"周六到周五"，拟合几乎一样（RMSE 21.6 对 21.3），按定义用周五到周四。
- 样本：2010–2025 年截至 11-13 到 12-24 的 96 周。
- OLS：net change = 204.07 − 1.922 × HDD − 0.64 × (year − 2018)，样本内 RMSE 21.9，R² 约 0.88。
- **留一年交叉验证**（每次去掉一整年重新拟合，只在截至 11-27 到 12-11 的 34 周上打分）：RMSE 23.5 Bcf。近年误差的均值偏正（2019 年起 +7.4，2023 年起 +5.0），也就是模型对近年中等 HDD 的周多估了提取量，这对 No 更有利。
- **预报误差**：用 2014–2025 年存档的 CPC 7 天预报（`sources/cpc_fcst/archive/`，下载 298 份，缺 2 份）对比观测值。7 天全靠预报时，误差标准差 5.5 HDD，平均偏暖 2.3 HDD（预报比观测少）；有 1/2/3/4/5 天已观测时，标准差分别是 3.8/2.7/2.4/2.2/1.4。
- **现在的估计**（11-27 那期预报：11-27 18、11-28 16、11-29 16、11-30 17、12-01 18、12-02 17、12-03 14）：原始 116 HDD，加回偏差后 118.3；预测净变化 −28.4 Bcf，标准差 25.8；**P(提取 ≥ 50) = 0.20（正态）/ 0.15（按留一年残差的经验分布）**。达到 50 Bcf 要 129.6 HDD。
- 稳健性：
  - 换成用天然气用户加权的 HDD（UtilityGas）：预报 130 HDD，过线要 145 HDD，P = 0.155（正态）/ 0.088（经验）。
  - 二次项模型：116 HDD 时 −25.7，过线要 132 HDD。
  - 相似周：HDD 在 118 ± 10 以内的 17 周里只有 1 周 ≥ 50（2021-12-17，128 HDD，−55）；HDD ≤ 126 的 27 周里没有一周 ≥ 50，最多是 2016-12-02 的 −42。
  - 同一季的对照：2026-11-20 当周 125 HDD，只提取了 24 Bcf（模型残差 +17，比模型宽松）。
  - 感恩节后那一周：2019–2025 年的残差是 +28、−17、−5、+52、+20、−27、−14，没有系统性偏向。
- **变体 B（12-03 报告出来后启用）**：加上"前一周残差"一项。前一周残差和本周残差的相关系数是 0.62，系数 0.54，留一年 RMSE 从 23.5 降到 **17.7**。截至 11-27 那一周（11-20 到 11-26 合计 120 HDD，11-26 用的是预报值）模型预测 **−31.7 Bcf**。所以 12-03 如果报 −32 左右，是中性的；报 −50，本周预测多提取约 10 Bcf；报 −70，多提取约 21 Bcf。要把 P(Yes) 推到 0.5，大约要 12-03 报 −72 以上，或者本周 HDD 升到 130 左右。

### 3. 冷门的供需来源

- **EIA-930 每小时电网数据**：六个月一份的 BALANCE 文件（https://www.eia.gov/electricity/gridmonitor/sixMonthFiles/EIA930_BALANCE_2026_Jul_Dec.csv ，39 MB，每天约 15:42 UTC 更新，不要 API key）。`scripts/eia930_gasgen.py` 汇总 L48 燃气发电：11-20 到 11-26 每天 3.83–5.24 TWh，数据到 11-26 为止。本周的 11-27 到 12-03 会逐天进来。它只能当辅助：燃气发电本身被 HDD 解释掉了大半，D2 偏低。要做同期比较，还得下载 2025 年 7–12 月的文件（大约 39 MB）。
- **Natural Gas Weekly Update 已经停了**：页面写着 2026-01-22 是最后一期，改成 EIA Beta 网站上的 "WNGSR Supplement"（周四下午）。www.eia.gov 的 robots.txt 写 `Disallow: /beta/`（只放行 /beta/international/），**所以不抓**。
- 管道 EBB 和 LNG 原料气：没去碰。各家 EBB 的使用条款多数限制自动抓取，而且 judge 打不开。
- api.weather.gov：robots.txt 是 `Disallow: /`，**不用**。NWS 的温度一律从 CPC 的 NDFD 汇总文件里拿。

## 候选事实

| # | 事实 | 公开时间 (UTC) | 方向 | 估计 D1 | 状态 |
|---|---|---|---|---|---|
| A | CPC 7 天 HDD 预报（11-27 那期）：11-27 到 12-03 合计 116 HDD → 回归得 −28 Bcf，P ≈ 0.15–0.20 | 2026-11-27 15:00:16（早于开市） | No | **6（封顶）** | 不交 |
| A′ | 同一种计算，换成 **11-28 那期**预报（覆盖 11-28 到 12-04；11-27 那天先用 11-27 那期，有观测值后换成观测值） | 约 2026-11-28 15:00 | No | **7**（开市后的冷门一手文件加计算；风险：已领的两笔可能就是天气预报类事实） | **第 1 条**：出来就跑 `make_note.py`，再送评审 |
| B | CPC **观测** HDD：11-27 到 12-03 全部 7 天的实测合计，加上变体 B（输入里有 12-03 的 WNGSR） | 12-03 那天约 08:00 有前 5 天；12-05 约 08:00 有全部 7 天 | 看数字，预计 No | 7–8 | 第 2 条，12-05 交 |
| C | EIA 12-03 的 WNGSR（截至 11-27）本身 | 12-03 15:30 | 看数字 | 4–5（人人都在抢） | 只当变体 B 的输入，不单独交 |
| D | EIA-930 本周 L48 燃气发电，和去年同期比 | 每天约 15:42 | 看数字 | 7（冷门） | D2 低，第 3 条的备选，要先补 2025 年数据 |

## 选定提交（预览，还不能交）

`python -I scripts/make_note.py --preview` 用现有输入生成的 note（1,987 字符，四段，英文）。门槛闸门是关着的，因为输入都早于开市；11-28 那期预报出来后不带 `--preview` 跑，会写入 `submissions/20261128_eia-storage/note.txt` 和 `eia_storage_hdd_model.csv`。第一段的样子：

```
1) Fact: The NOAA Climate Prediction Center 7-day population-weighted heating degree day (HDD) forecast for the contiguous U.S., issued 0000 UTC <issue> (file Last-Modified <...>), gives <N> HDD for <days>. With the other days of the EIA report week ending Dec 4 (gas days Fri Nov 27 to Thu Dec 3), the week totals <W> HDD (<daily list>). A regression of EIA weekly Lower 48 net changes on the same CPC HDD series (2010-2025, part 4) puts a 50 Bcf withdrawal at about 130 HDD and this week at a <X> Bcf withdrawal.
```

附件：`eia_storage_hdd_model.csv`（每天的输入及来源、系数、留一年回测行、相似周）。

## 监视（交给主会话）

| 什么 | URL | 时间 (UTC) | 读法 |
|---|---|---|---|
| CPC 7 天预报 | https://ftp.cpc.ncep.noaa.gov/htdocs/degree_days/weighted/daily_forecasts_7day/latest/Population.Heating.txt （存档：…/2026/11/28/Population.Heating.txt） | 每天约 15:00（11-27 那期是 15:00:16） | 按周五到周四合计（加回偏差后），模型预测和 P(Yes)（标准差取 25）：115 HDD → −22、约 0.13；120 → −32、约 0.24；125 → −41、约 0.36；130 → −51、约 0.51；140 → −70、约 0.79 |
| CPC 观测 HDD | https://ftp.cpc.ncep.noaa.gov/htdocs/degree_days/weighted/daily_data/2026/Population.Heating.txt | 每天约 08:00，晚约 1.3 天（11-27 08:07 那版数据到 11-25） | 11-27 的观测约 11-29 08:00 出；12-03 的约 12-05 08:00 出 |
| EIA WNGSR | https://ir.eia.gov/ngs/ngs.html 、https://ir.eia.gov/ngs/wngsr.csv | **12-03 15:30**（截至 11-27）；12-10 15:30（裁决） | 截至 11-27 那一周：模型中性值 −32。报 ≤ −60 往 Yes 推约 15 Bcf；报 ≥ −20 是更强的 No |
| EIA-930 | https://www.eia.gov/electricity/gridmonitor/sixMonthFiles/EIA930_BALANCE_2026_Jul_Dec.csv | 每天约 15:42 | 辅助 |

脚本（都在 `research/20261209_eia-storage/scripts/`，用 `python -I` 跑）：

1. `watch_inputs.py`：一次性检查上面 4 个来源的 Last-Modified，或者 WNGSR CSV 里的 Released 行。输出 CHANGE / NOCHANGE / ERROR；出错时退出码 2，状态存在 `sources/watch_state.json`。建议 11-28 14:45–16:00 每 5 分钟跑一次，平时每 30 分钟一次，12-03 15:25–16:00 每 2 分钟一次。
2. `refresh_inputs.py`：下载最新的 EIA 历史、WNGSR CSV、CPC 观测和预报（Population 和 UtilityGas 两种权重），文件名带时间戳，记进 `sources/read_log.jsonl`，并重新生成 `data_weekly_l48.csv`。
3. `model.py [--kind UtilityGas]`：每一天取最新的观测值，没有就取覆盖那天的最新一期预报；输出预测和 P。12-03 的数据进来后自动启用变体 B。
4. `make_note.py [--preview]`：只有输入里有开市后的数据才写草稿，否则打印 NOT READY 并退出 3。
5. `eia930_gasgen.py <file>`：每天的 L48 燃气发电。
6. `fetch_fcst_archive.py`：已经跑过，存档预报不用重下。

## 最后几天的预审清单

1. 先跑提交前检查：entry-state、list --market、limits、claim，结果记在这里（本 agent 按规定没有跑）。
2. 确认用的预报期次是 2026-11-28 或更晚：文件第一行 "Issued 0000UTC 2026112x"，Last-Modified 晚于 2026-11-27 16:28:42Z。
3. 7 天窗口是 11-27 到 12-03，没有缺天（`model.py` 不应打印 WARNING missing days）。
4. note 里的每个数字都能在 `eia_storage_hdd_model.csv` 或原文件里找到：每天的 HDD、合计、系数、RMSE、P、相似周数。
5. 引用的 EIA 方法原文："as of 9:00 a.m. Central Standard Time (CST) Friday"（methodology.html）。
6. 12-03 以后：note 里写清楚变体 B 用了截至 11-27 那一周的 EIA 读数；那份报告本身不当作新事实。
7. 方向锁定 No。如果新数据让 P > 0.5（HDD ≥ 130，或 12-03 报 ≤ −72），**不要再交**：一个市场只押一个方向，第一条交出后就锁定。
8. 不写对 judge 的话，不用 "confirms / signals"，不写 forecaster 知道什么。
9. 送 evidence-reviewer 时只给市场信息和草稿路径。

## 提交前检查

- [ ] `npm run evidence -- entry-state --market 0x1340f8f42377054932a7f9ffd5d1d590a5992567`
- [ ] `npm run evidence -- list --market 0x1340f8f42377054932a7f9ffd5d1d590a5992567`
- [ ] `npm run evidence -- limits`
- [ ] `npm run evidence -- claim --market 0x1340f8f42377054932a7f9ffd5d1d590a5992567 --note "CPC 7-day HDD forecast issued 2026-11-28 converted to Bcf"`

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

教训：

## 会话B 2026-11-28 15:20–15:45 UTC：CPC 11-28 期预报稿，评审 DROP（未交）

- 输入：CPC 7 天人口加权 HDD 预报 Issued 0000UTC 20261128（Last-Modified 15:00:14 GMT），窗口 11-27 至 12-03 合计 120 HDD（偏差修正 122.3）；模型 −36.0 Bcf，sd 25.8，P(≥50) = 0.294。
- 新鲜度：FRESH（最后一次领奖 Codex 0.28，11-28 13:27–13:44 UTC；评审确认 2026/11/28/ 存档文件夹 15:00 才生成）。
- entry-state 15:20 UTC：canSubmit true，remainingOnMarket 3，奖池 13.64899，tier standard。没跑 list、limits、claim（没到提交那一步）。
- **评审第 1 轮（Opus，全新上下文）：DROP 6.2（D1 6 / D2 5 / D3 7 / D4 7 / D5 7）**，五道关卡都过，回归独立重算一致。
- 理由：
  - 新信息只是逐日滚动的下一期预报。11-27 那期（116 HDD）推断已被 Ciel 和 Berryken 领奖，见 known_facts 第 475 行。
  - 相对 11-27 那期冷了 4 HDD，模型 P 从约 0.20 升到 0.29，这条新记录其实把概率往 Yes 推。
  - D2 到不了 7。duplicate 风险 35–40%。
  - 评审独立估计 P(Yes) 约 27%。
- 下一条（已有定时任务）：
  - 734f5178：12-03 23:43 本机时间。WNGSR（截至 11-27 那周）出来后，用变体 B（前一周残差，留一年 RMSE 17.7）重算。
  - 2caab1cf：12-05 16:43 本机时间。CPC 观测 HDD 覆盖整个窗口，天气不确定性归零。
  - 交之前要修：链接 11-27 那期预报文件，或改用观测值；"for the same weeks" 改成 "50 weeks ending Nov 20–Dec 18, 2014–2025"；删掉 "part 4"；links[] 只放 1 个 URL；附上 methodology.html。
  - 仍然要求 D2 ≥ 7 和 FRESH。

## 会话B 2026-11-28 22:17 UTC：按 11-29 新规则已交 → duplicate

- 评审 DROP 的理由是 D2；新规则不看推动幅度，只看 FRESH 和把握 ≥ 60%（No 约 0.71–0.73），所以按评审列的毛病改完稿子就交了。id 0932221d-437b-46d6-9a05-b3719913a560。
- 判定：**duplicate**（名额退回）。11-28 那期预报和已领奖的 11-27 那期几乎一样。
- 下一次：12-03 WNGSR（残差变体）和 12-05 观测 HDD。内容和以前的不同才交，方向 No。
