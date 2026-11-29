# 莱茵河 Kaub 水位 > 115 cm（12-03 12:00 UTC）

会话 B（chill-miner-2）研究笔记。写于 2026-11-28 01:20 UTC。用的 skill：`engineering/research`。
前一个研究 agent（11-28 00:30–00:53 UTC）抓了大部分原始数据后因额度中断；本笔记复用它的文件和计算（`scratchpad/rhine/` 里的 rating.py、dlag.py、extract2.py、mosmix.py），并补了 01:07 UTC 的新抓取。

## 市场信息（从 market.json 抄）

- 问题：Will the Rhine water level at Kaub (WSV Pegelonline, W) be above 115 cm at 12:00 UTC on Dec 3, 2026?
- 地址：0x1caa8ede6a19d50c0984e0b6101ee1cf1be7035d
- 类别 / tier：weather_energy_crops / A，wave 2
- 证据截止：2026-12-02T12:00:00Z；市场关闭 2026-12-03T08:00Z
- 当前 yes 赔率：0.569（market.json 快照）
- 裁决来源：PEGELONLINE Kaub（25700100，UUID 1d26e504-7f9e-480a-b52c-5932be6549ab）参数 W
- 裁决标准原文：

> "Above 115 cm": Wins if the WSV PEGELONLINE water level reading (parameter W) for the Rhine gauge at Kaub (station number 25700100, UUID 1d26e504-7f9e-480a-b52c-5932be6549ab) strictly after 2026-11-27T16:03:55Z and at or before 2026-12-03T16:00:00Z records a value strictly greater than 115 cm at 12:00 UTC on 2026-12-03.
> "At or below 115 cm": ... records a value of 115 cm or less at 12:00 UTC on 2026-12-03.
> Clarifications: The measurement used is the official raw water-level value (W, in cm) published by PEGELONLINE for the Kaub gauge at exactly 12:00 UTC on 2026-12-03; if that exact timestamp is unavailable, the closest available reading within ±15 minutes of 12:00 UTC on that date is used.

- 开市时间：2026-11-27T16:03:55Z（裁决窗口起点）。判定奖池已被领两次：17:11–17:29 UTC（0.611501）和 19:47–20:04 UTC（0.513956，adhiffaizin11），剩 17.199350 / 20（`tracking/pot_drops.csv`）。两笔都很小，像是"当前水位 / 官方预报"这类显而易见的事实，forecaster 已经部分掌握。

## 提交前检查

- [ ] entry-state / list / limits / claim：**未跑**（本次是研究任务，按指令不运行 `npm run evidence`）。

## 1. 现状和退水

- Kaub W（Pegelonline，15 分钟）：峰值 241 cm（11-25 18:00 MEZ），11-27 00:00 MEZ 217，11-27 12:00 202→196，11-28 00:00 MEZ 186；**11-28 00:45–02:00 MEZ 一直是 185**（`sources/fresh_20261128T010755Z/kaub_W_P2D.json`）。日降幅 31 cm（11-26→27）→ 约 20 cm/天（最近 12 小时），在减速。
- 洪水前基流很低：11-08 只有 9–15 cm，11-15/16 约 60 cm。所以退水的"底"远低于 115 cm，问题是 12-03 前退到哪。
- Kaub 水位-流量关系（Pegelonline W/Q 对，30 天，`scratchpad/rhine/rating.py`）：**115 cm ↔ 967 m³/s**，116 ↔ 973，120 ↔ 995，125 ↔ 1020；约 5.4 m³/s 每厘米。所以问题等价于 "12-03 12:00 UTC Kaub Q > ~970 m³/s"。
- 当前流量构成（11-28 00:00 UTC 前后，Pegelonline）：Basel ~800–890（BAFU，水电站调峰噪声大）、Maxau 961、Speyer 1030、Worms 1130、Main/Raunheim 145–175、Neckar/Rockenau 35、Mainz 1330、Kaub 1380。洪水主要来自上莱茵（瑞士 + 黑森林/孚日），Main 和 Neckar 贡献小。
- Main 日均：336（11-24）→275→190→165→145（11-28），洪前基流 75–90。预计 12-03 约 95–120。
- 传播时间（前一 agent 差分相关）：Worms→Kaub 约 14–15 h，Speyer→Kaub 约 27 h，Maxau→Kaub 约 38–39 h，Mainz→Kaub 约 9 h。
- 残差 R = Kaub Q(t) − Worms Q(t−14h) − Main Q（12 h 均值，滞后 6 h）：洪前低流量期 −5 到 +25；本次退水期 +4 到 +56（11-28 00:00 UTC 为 +33）。12-03 取 +20 ± 25。

## 2. 官方预报

| 预报 | 发布方 | 起报 / 发布时间 | 12-03 相关数字 | 开市前/后 |
|---|---|---|---|---|
| 4 天确定性预报（WV，ELWIS 表） | BfG | 起报 11-27 07:00 MEZ（06:00 UTC） | 预报到 11-29 07:00 MEZ 为 159；之后"Abschätzung"到 12-01 07:00 MEZ 为 **124 cm**（12-01 05:00–07:00 MEZ） | 开市前 |
| 14 天概率预报（PDF + 分位数 CSV） | BfG | 基于 11-27 00:00 MEZ，文件 Last-Modified 11-27 10:05 UTC；PDF 写"arbeitstäglich"（工作日发布） | 12-03 **日均**：5% 107 / 10% 112 / 20% 117 / 25% 119 / 50% 128 / 75% 137 / 95% 151；"低于 117 cm 的概率" 12-02 9%，**12-03 20%**，12-04 33% | 开市前 |
| RLP 洪水预报中心 Kaub（API） | Landesamt RLP HVZ | basis 11-27 12:00 UTC，下次 11-28 08:00 UTC，时长 48 h | 11-29 12:00 UTC：p10 152 / p50 **160** / p90 174 cm | 开市前 |
| RLP Worms（API 23900200） | RLP | basis 11-27 22:00 UTC（约 3 小时更新一次） | 11-29 22:00 UTC Worms Q p10 846 / p50 **895** / p90 962；W 121 cm | **开市后** |
| HVZ BW Worms 水位（GIF 09018-2001） | LUBW 洪水预报中心 | 图注 "Samstag, 28. November 2026 01:34:42 (MEZ)"，再版 02:04:45 MEZ | "weitere Tendenz" 12-02 22:00 UTC 约 **109 cm**（Bandbreite 95–124），"kein Niederschlag" 情景约 98 cm；12-03 12:00 MEZ 约 104 cm | **开市后** |
| HVZ BW Maxau 流量（GIF 09016-2002） | LUBW | 11-28 01:34 MEZ | 11-30/12-01 小幅回涨到 ~840 m³/s，12-03 约 760 | **开市后** |
| HVZ BW Basel 流量（GIF 09012-2002） | LUBW / BAFU 数据 | 11-28 01:58 MEZ | 11-30/12-01 回涨到 ~740，12-02 约 690 | **开市后** |
| BAFU Basel-Rheinhalle 流量预报（2289） | 瑞士 BAFU | "Vorhersage ab 27.11.26 22:00"（21:00 UTC） | 中位数 12-01 10:00 MEZ 697，12-02 10:00 MEZ 659；12-02 16:00 Min–Max 627–656（集合很窄 = 干） | **开市后** |
| DWD MOSMIX_L | DWD | 11-27 21:00 UTC | 流域 12 站：11-29 0–3.5 mm、11-30 0–1.7 mm、12-01 起基本 0；Feldberg 11-27 日均 −9.6 °C，11-29 回暖到 +2.4 °C | **开市后** |

注意：
- 当前实测比 BfG 4 天预报高：11-28 01:00–03:00 MEZ 实测 185，BfG WV 同时段 179–178（高 6–7 cm）；RLP p50 185（正好命中）。
- BfG 14 天中位数（128）和 BfG 4 天确定性估计（12-01 早 124，而 14 天表 12-01 日均中位数 139）对不上，说明 14 天集合里含更多降水。

## 3. 链式估算（上游 → Kaub）

公式：Kaub Q(12-03 12:00 UTC) ≈ Worms Q(12-02 22:00 UTC) + Main Q(12-03) + R。
Worms 用 HVZ BW 11-28 01:34 MEZ 图的像素读数（`scratchpad/rhine/worms_w_px.csv`，前一 agent extract2.py），Worms W→Q 用 Pegelonline 的 W/Q 对。结果在 `chain_estimate_20261128T0108Z.csv`。

| Worms 曲线 | Worms W（12-02 22 UTC） | Worms Q | Main 100 / R 20 | Main 120 / R 20 | Main 85 / R 0 | Main 140 / R 40 |
|---|---|---|---|---|---|---|
| Tendenz（中央） | 109.4 | 838 | 958 → **113.4 cm** | 978 → **117.0** | 923 → 106.8 | 1018 → 124.6 |
| Bandbreite 下沿 | 94.6 | 771 | 100.6 | 104.5 | 93.9 | 112.1 |
| Bandbreite 上沿 | 124.1 | 911 | 126.8 | 130.1 | 120.1 | 136.8 |
| 无降水情景 | 97.6 | 784 | 103.2 | 107.0 | 96.4 | 114.5 |

交叉检查：同一链式算法对 12-01 06 UTC 给出约 121 cm，BfG 4 天估计是 124 cm（差 3 cm）；对 11-29 12 UTC 给出约 153 cm，BfG 4 天 153、RLP p50 160。链式结果和 BfG 确定性预报一致，略低于 RLP。

**结论：中央估计 113–117 cm，正好压在 115 cm 线上；1 σ 约 10 cm。** 关键不确定：11-29/30 的小降水 + 黑森林融雪带来的小回涨（HVZ "Tendenz" 比 "无降水" 高 ~11 cm Worms），以及 Main 退得多快。

## 4. 方向和概率

- 链式（开市后的 HVZ/BAFU/MOSMIX）：P(Yes) ≈ 45–50%。
- BfG 14 天（开市前，11-27 00:00 起报）：P(日均 ≥117) = 80%，折算 P(Yes) ≈ 80%+。
- 实测目前比 BfG 4 天预报高 6–7 cm（偏 Yes）。
- 综合：**P(Yes) ≈ 55%（区间 45–65%）**，和市场 0.569 基本一致。**没有明显方向优势。** 如果非要押：略偏 No 于 BfG 14 天那 80%，但不偏离市场价。

## 5. 候选事实（D1 = 新颖度估计；开市前公开的封顶 6）

| # | 事实 | 出处 / 时间 | 方向 | D1 | 备注 |
|---|---|---|---|---|---|
| 1 | BfG 14 天：12-03 日均低于 117 cm 的概率 20%，中位数 128 | vorhersage.bafg.de，11-27 10:05 UTC | Yes | ≤6 | 开市前；很可能就是已领奖的那两条之一 |
| 2 | BfG 4 天 WV：12-01 早 124 cm | Pegelonline WV / ELWIS，11-27 06:00 UTC | 中性偏 Yes | ≤6 | 开市前，市场 dataSource 同站 |
| 3 | RLP Kaub 预报 11-29 12 UTC p50 160 | hochwasser.rlp.de API，basis 11-27 12:00 UTC | 中性 | ≤6 | 开市前，只覆盖 48 h |
| 4 | HVZ BW Worms 趋势 12-02 22 UTC ≈109 cm → 链式算出 Kaub 12-03 ≈113–117 cm | hvz.baden-wuerttemberg.de GIF，11-28 00:34 UTC | 把概率拉向 50%（相对 BfG 偏 No） | 7 | 冷门德语地方源 + 计算；但结论恰好在线上，信息量不大 |
| 5 | BAFU Basel 流量预报 12-02 ≈650–660 m³/s，集合 Min–Max 627–656 | hydrodaten.admin.ch，起报 11-27 21:00 UTC | 偏 No（上游来水继续减） | 7 | 冷门瑞士源，但单独不对应 Kaub，需要再链式换算 |
| 6 | RLP Worms 预报 11-29 22 UTC Q 895（p10 846 / p90 962） | RLP API，basis 11-27 22:00 UTC | 中性 | 6–7 | 只到 11-29 |
| 7 | Kaub 实测 185 cm，比 BfG 4 天预报高 6–7 cm，退水在减速 | Pegelonline，11-28 00:45–02:00 MEZ | 偏 Yes | 4–5 | 所有人都能拉到的实时读数 |
| 8 | MOSMIX：流域 11-29 起 3 天累计 < 5 mm | DWD opendata，11-27 21:00 UTC | 偏 No（无新洪峰） | 5–6 | 公开天气源 |

## 6. 是否写稿

**没写。** 指令要求"D1 ≥ 7 且明显移动概率"。D1 能到 7 的两条（#4、#5）算出来的结果正好在阈值附近（113–117 cm），只把概率推向 50%，相对市场 0.569 不是明显移动；而且一个市场只押一个方向，现在押哪边都没把握。等下面的决定性信号。

## 7. 监视清单（到 12-02 12:00 UTC 截止）

| 信号 | URL | 更新时间 | 指向 Yes | 指向 No |
|---|---|---|---|---|
| Kaub 实测 W | https://pegelonline.wsv.de/webservices/rest-api/v2/stations/1d26e504-7f9e-480a-b52c-5932be6549ab/W/measurements.json?start=P2D | 15 分钟 | 12-01 12:00 UTC ≥ 130；12-02 12:00 UTC ≥ 124 | 12-01 12:00 UTC ≤ 120；12-02 12:00 UTC ≤ 118 |
| BfG 4 天 WV（含 Abschätzung） | https://pegelonline.wsv.de/webservices/rest-api/v2/stations/1d26e504-7f9e-480a-b52c-5932be6549ab/WV/measurements.json ；表格：https://www.elwis.de/DE/dynamisch/gewaesserkunde/wasserstaende/index.php?target=2&pegelId=1d26e504-7f9e-480a-b52c-5932be6549ab | 每天起报 07:00 MEZ（06:00 UTC），发布约 06–08 UTC。**11-29 那期**覆盖到 12-03 07:00 MEZ；**11-30 那期**完整覆盖 12-03 12:00 UTC | 12-03 13:00 MEZ 值 ≥ 121（再加上实测偏高的修正） | ≤ 110 |
| BfG 14 天分位数 | https://vorhersage.bafg.de/14-Tage-Vorhersage/Kaub_Quantile_25700100.csv 、 https://vorhersage.bafg.de/14-Tage-Vorhersage/Kaub_14Tage.pdf | 工作日约 10:05 UTC；下一期很可能是 **11-30（周一）**（11-28 01:07 UTC 查 Last-Modified 仍是 11-27 10:05） | 12-03 行 25% 分位 ≥ 117 | 12-03 行中位数 ≤ 115 |
| RLP Kaub 预报（48 h，p10–p90） | https://www.hochwasser.rlp.de/api/v1/measurement-site/25700100 | 每天一次（nextUpdateTime 08:00 UTC）；**12-01 那期**（basis 约 08:00–12:00 UTC）开始覆盖 12-03 12:00 UTC | p10 > 115 | p90 ≤ 115 |
| RLP Worms 预报 | https://www.hochwasser.rlp.de/api/v1/measurement-site/23900200 | 约 3 小时 | 12-02 22 UTC Worms Q p50 ≥ 860 | ≤ 800 |
| HVZ BW Worms W / Maxau Q / Basel Q | https://www.hvz.baden-wuerttemberg.de/gifs/09018-2001.GIF 、 09016-2002.GIF 、 09012-2002.GIF | 约每 30 分钟重绘 | Worms 趋势 12-02 22 UTC ≥ 114 cm | ≤ 104 cm |
| BAFU Basel 流量预报 | https://www.hydrodaten.admin.ch/plots/q_forecast/2289_q_forecast_de.json | 每天数次 | 11-30/12-01 中位数 > 780 | < 680 |
| DWD MOSMIX（降水） | https://opendata.dwd.de/weather/local_forecasts/mos/MOSMIX_L/single_stations/<站号>/kml/MOSMIX_L_LATEST_<站号>.kmz（10908 Feldberg、10803 Freiburg、06601 Basel、10731 Rheinstetten、10637 Frankfurt 等） | 每 6 小时 | 11-29–12-02 流域累计 > 15 mm | < 5 mm（现状） |

截止前最强的计算（预审）：12-02 12:00 UTC 时，用实测 Worms Q（12-02 08–12 UTC）+ Main Q + R（+20 ± 25）推 Kaub 12-03 12:00 UTC。Worms→Kaub 只差 14 h，误差约 ±25 m³/s（±5 cm）。如果结果离 967 m³/s 超过 40 m³/s（约 7 cm），那是一个有工作量、方向明确的事实，可以写稿送评审。需要 Worms Q 大致 ≥ 870 − (Main − 100) 才偏 Yes，≤ 790 − (Main − 100) 偏 No。

## 原始文件

- `sources/pegelonline_30d/*.json`（00:34 UTC）、`sources/fresh_20261128T010755Z/`（Kaub W P2D、WV、HVZ GIF 3 张 + 头信息，01:07 UTC）
- `sources/bfg_14d/`（14 天 PDF 和分位数 CSV，00:41 UTC）、`sources/elwis_*.html`（00:37–00:52 UTC）
- `sources/rlp_api_*.json`（00:40–00:51 UTC）、`sources/bafu/`（00:49 UTC）、`sources/dwd_mosmix/`（00:47 UTC）、`sources/hvz_bw/`（00:38 UTC）
- 计算：`chain_estimate_20261128T0108Z.csv`；脚本副本在 `calc/`（chain.py、rating.py、dlag.py、extract2.py、像素读数 worms_w_px.csv）

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
| — | — | — | — | — | — |

## 2026-11-29 coverage (session B agent)

- 读取时间 05:42–05:50 UTC，原始文件 `sources/cov_20261129T0545Z/`。
- **P(Yes) ≈ 0.15，方向 No，写了 `submissions/20261129_rhine-kaub/note_cov.txt`。**
- 核心记录：BfG 14 天概率预报 2026-11-28 那一期（Last-Modified 2026-11-28 10:05:04 UTC，开市后）：12-03 日均 5% 85 / 25% 95 / 50% **102** / 75% 109 / 90% **115** / 95% 120 cm。上一期（11-27）12-03 中位数 128、90% 146，一期下调 26–31 cm。
- 佐证（没写进 note）：Kaub 实测 11-29 05:30 UTC 162 cm，低于 RLP 预报 p50（约 166）、接近 p10；Worms Q 978、Maxau Q 834（05:15 UTC）都在快速下降；BAFU Basel 预报（06:35 MEZ 11-29）中位数到 12-02 约 650–700 m³/s，没有回涨。链式粗算 Kaub Q(12-03 12Z) ≈ Maxau(12-01 22Z) + ~140；要 > 967 m³/s 需要 Maxau ≥ ~827，而 Maxau 现在已经 834 且每 6 小时降约 40。
- 反向的一条：BfG 4 天 WV（起报 11-28 07:00 MEZ）的 Abschätzung 在 12-01 23:00–12-02 07:00 MEZ 停在 124 cm（不再下降），和 14 天那期 12-02 日均中位数 109 不一致。11-29 07:00 MEZ 那期 WV（约 06–08 UTC 发布）会覆盖到 12-03 07:00 MEZ，主会话提交前应再看一眼；如果它给 12-03 早上 ≥ 118，就不要交。
