# 中央公园 12-04 最低气温 ≥ 46°F（会话 B）

研究 agent（chill-miner-2），2026-11-28 00:52–01:40 UTC。所有原始文件在 `sources/`，文件名带读取时间（UTC）。

## 市场信息（从 market.json 抄）

- 问题：Will Central Park's minimum temperature on Dec 4, 2026 be 46°F or higher per the NWS Daily Climatological Report for NYC?
- 地址：0x1d93301a27f43e038363fba7b37cf24ba026450a
- 类别 / tier：weather_energy_crops / A，wave 2
- 开市：约 2026-11-27 17:11 UTC（pots.csv 第一次出现）；证据截止 2026-12-03 05:00 UTC；closesAt 12-05 09:00 UTC
- 当前 yes 赔率：0.415
- 裁决来源：https://forecast.weather.gov/product.php?site=NWS&product=CLI&issuedby=NYC ，https://www.weather.gov/okx/centralparkhistorical
- 裁决标准原文：
  > "Yes, 46°F or higher": Wins if the NWS Daily Climatological Report (CLI) for Central Park, NY covering December 4, 2026 — issued strictly after 2026-11-27T16:07:35.400Z and at or before 2026-12-05T17:00:00Z — reports a minimum temperature of 46°F or higher for that date. … The authoritative value is the MINIMUM temperature (°F) for December 4, 2026 as recorded in the final (approximately 1:30 AM EST) CLI issuance covering that full calendar day, not the preliminary afternoon issuance.
- 已被领：17:29–17:47 UTC 一笔 2.565（Spiff），17:47–18:05 一笔 1.624。推断是开市时的 NWS 点预报（Thu night low 46）/ NBM 和气候基准率这类显而易见的事实。剩余判定奖池 15.81。

## 1. 裁决细节：CLI 日是什么

- CLI 的"日"是当地**标准时间**午夜到午夜（EST = UTC−5），即 **2026-12-04 05:00Z 到 12-05 05:00Z**。最终版 CLI 约 12-05 01:30 EST（≈06:30Z）发（11-27 的最终版 06:30Z 发，`api.weather.gov/products/types/CLI/locations/NYC` 已核对）。
- NBM / MOS 的"夜间最低"窗口是 7 PM–8 AM 当地时间（00Z–13Z），**和 CLI 日不一样**：12-04 的日最低 = min(周五 00:00–07:00 的降温末段，周五白天，周五 19:00–24:00)。
- 对本市场意味着：
  - 周四夜里如果在午夜前最冷（例如午夜后有暖平流），那段最低算进 12-03，对 12-04 反而有利（Yes）。
  - 周五傍晚到午夜之前如果冷锋过境，气温掉下去也算进 12-04（No 的主要风险）。目前所有指导都显示锋面在周六（12-05）才到：NBE 周五 19 时（00Z 12-05）气温 56，周五夜最低 54；NBP 周五夜最低 P10 = 47。
  - 冷锋在周五午夜后才到，不影响 12-04。
- CLI 最低气温取 5 分钟/逐时观测的极值，通常比逐时预报的最低再低 0–1°F。

## 2. 一手预报：开市后各次发布（12-04 有关的值）

| 产品 | 发布（UTC） | 12-04 有关数字 | 文件 |
|---|---|---|---|
| NBM NBE 12z | 11-27 13:14（开市前） | 夜最低（截至 12Z 12-04）TXN **48** ±4；周五夜 53 | `nbm_nbe_20261127T12z_*` |
| NBM NBE 16z | 11-27 16:44（开市前） | TXN **46** ±3；周五最高 60；周五夜 54 | `nbm_nbe_20261127T16z_*` |
| NBM NBE 17z–23z、00z 11-28 | 17:42 … 01:16 | 都是 **46** ±3；周五 19 时 56；周五夜 54 ±5 | `nbm_nbe_*` |
| NBM NBP 12z | 11-27 13:12（开市前） | 夜最低 mean 48，P10 43，P25 45，P50 48，P75 51，P90 53 | `nbm_nbp_20261127T12z_*` |
| NBM NBP 19z | 11-27 20:11 | mean **48** sd 3，P10 44，**P25 46**，P50 48，P75 50，P90 51；周五夜 P10 47 / P50 54 | `nbm_nbp_20261127T19z_*` |
| NBM NBP 00z | 11-28 01:13 | 同 19z | `nbm_nbp_20261128T00z_*` |
| NWS OKX 点预报 / 格点 | updateTime 11-27 20:45 | Thursday Night low **46**；逐时最低 47（12-04 05–07 EST，10Z–12Z）；Friday high 62，降水概率 37–67% 在周五晚到周六 | `forecast_/hourly_/gridpoint_OKX_34_45_*` |
| GFS MOS 长期（MEX）12z | 11-27 约 16Z（开市前） | 周四夜 **45**；周五最高 58；周五 19 时 52 | `iem_mos_MEX_run20261127T1200Z_*` |
| WPC 中期讨论 PMDEPD | 11-27 18:55 | "relatively warm temperatures … across the eastern U.S. by late week"；雨"toward the East by next Friday"；GFS 比 ECMWF/CMC 慢 | `pmdepd_20261127T1855Z.json` |
| CPC 6–10 天展望 | 11-27 20:00（3 PM EST） | 12-03～07：东部 CONUS 偏暖概率 > 80%，信心 4/5 | `cpc_fxus06_read*.html` |
| OKX AFD | 11-27 14:38、17:37、20:12，11-28 00:43 | 只讲到周一，没提 12-03/04 | `afd_*.json` |

要点：
- **NBM 两个产品不一致**：确定性的 NBE 从 16z 起是 46，概率版 NBP 的均值/中位数一直是 48（P25 从 45 升到 46）。查过 v5.0 历史（2026-09-01～11-21 共 164 次 13z），NBP 均值和 NBE 相等的占 89%，差 2°F 的只有 5 次，所以现在这个差距少见。
- NBE 的 46 在开市前（16:44Z）就有了；开市后 NBM 没有实质变化。NWS 点预报 46 也是常见的、谁都能拉的数。
- MEX（GFS MOS）45，比 NBM 低 1。

## 3. 气候和回测

### 3a. 气候基准率（ACIS，`acis_knyc_daily_1869_2026_read20261128T0117Z.json`）

| 窗口 | 年份 | n | 最低 ≥ 46 | 比例 | 中位数 |
|---|---|---|---|---|---|
| 12-04 当天 | 1991–2025 | 35 | 4 | 11.4% | 38 |
| 12-01～07 | 1991–2025 | 245 | 32 | 13.1% | 36 |
| 11-27～12-10 | 1996–2025 | 420 | 56 | 13.3% | 36 |
| 12-01～07 | 2011–2025 | 105 | 11 | 10.5% | 37 |

基准率 ~11–13%，早就在市场里（D1 ≤ 4），不交。

### 3b. NBM 确定性 TXN 回测（本次新做，核心计算）

方法：每天 13Z 那一轮 NBE（v4：IEM 档案 + NOAA 开放数据 AWS 桶；v5：AWS），取"截至 12Z 第 D 天的夜间最低" TXN，对 ACIS 的中央公园 CLI 日最低（第 D 天）。领先天数 L = D − 发布日。脚本 `backtest_nbe.py`（IEM）、`backtest_nbp.py download nbe <起> <止>`（AWS），统计 `calib_nbe.py`，决策表 `decision_table_nbe.csv`。

| 样本 | 领先 | 条件 | n | P(obs ≥ TXN) | P(obs ≥ TXN+1) | P(obs ≥ TXN−1) | 平均 obs−TXN |
|---|---|---|---|---|---|---|---|
| v4 冬季（11-05～1-25，2020-21～2025-26 六季） | 6–7 天 | 全部 | 982 | 0.529 | 0.443 | 0.613 | −0.39 |
| 同上 | 6–7 | TXN ≥ 42 | 169 | 0.420 | 0.325 | 0.509 | −1.82 |
| 同上 | 6–7 | 下一夜 TXN ≥ 本夜 +3 | 260 | **0.635** | 0.562 | 0.723 | +1.32 |
| 同上 | 6–7 | 下一夜 +3 且 TXN ≥ 42 | 18 | 0.611 | 0.611 | 0.778 | +1.61 |
| v5（2026-09-01～11-21 发布） | 6–7 | 全部 | 161 | 0.571 | 0.466 | 0.696 | −0.04 |
| 同上 | 6–7 | 下一夜 +3 | 26 | 0.846 | 0.769 | 0.885 | +1.85 |
| v4 冬季 | 1 天 | 全部 | 491 | 0.582 | — | — | — |
| v4 冬季 | 1 天 | 下一夜 +3 | 185 | 0.778 | — | — | — |

解读：
- 冬季"温和夜"（TXN ≥ 42）平均实测比 TXN 低 1.8°F：常见原因是 D 日晚些时候冷锋到，CLI 日最低落在傍晚（日界线效应）。
- 下一夜预报更暖（≥ +3）时，这种情况被排除，实测反而比 TXN 高 1.3°F。**本次正是这种情形**：周四夜 46，周五夜 54（+8）。
- 即使到 1 天领先，P(obs ≥ TXN) 也只有 0.58–0.63：CLI 日最低和 NBM 夜间最低口径不同，误差下限大约 ±2°F。

### 3c. NBM 概率版 NBP 校准（`backtest_nbp.py`、`calib_nbp.py`）

| 样本 | 领先 | 条件 | n | obs ≥ P10 | obs ≥ P25 | obs ≥ P50 | obs ≥ P75 |
|---|---|---|---|---|---|---|---|
| v4 冬季 | 6–7 | 全部 | 982 | 0.905 | 0.790 | 0.603 | 0.344 |
| v4 冬季 | 6–7 | 均值 44–52 | 84 | 0.833 | 0.643 | 0.321 | 0.131 |
| v4 冬季 | 6–7 | 下一夜均值 ≥ 本夜 +3 | 264 | 0.958 | 0.909 | 0.750 | 0.428 |
| v4 冬季 | 6–7 | 下一夜 +3 且均值 ≥ 42 | 15 | 0.933 | 0.933 | 0.667 | 0.333 |
| v5 9–11 月 | 6–7 | 全部 | 161 | 0.894 | 0.814 | 0.553 | 0.329 |
| v5 9–11 月 | 6–7 | 下一夜 +3 且均值 ≥ 42 | 22 | 0.955 | 0.864 | 0.864 | 0.500 |

现在 P25 = 46，所以 NBP 口径下 P(Yes) ≈ 0.79–0.91。但 v4 的 NBP 均值历史上比 NBE 低约 1.9°F（657 对），v5 里两者几乎总相等；现在 NBP 比 NBE 高 2，属于少见情形（v5 里 5 次，实测 ≥ TXN 只有 2 次）。所以 NBP 的 0.8 不可全信。

### 3d. 方向和概率

- NBE 46 + 回测：全部样本 0.53–0.57，"下一夜更暖"条件 0.64（冬季 n=260）/ 0.85（v5 n=26）。
- NBP P25 46：0.8 上下，但 NBP/NBE 不一致，打折。
- MEX 45：按同样的误差分布约 0.44–0.47。
- NWS 点预报 46，逐时最低 47：和 NBE 一致。
- 综合：**P(Yes) ≈ 0.58（区间 0.50–0.65），方向偏 Yes**，市场 0.415 偏低约 15 个点。

## 候选事实

| # | 事实 | 首次公开（UTC） | 方向 | 估计 D1 | 结论 |
|---|---|---|---|---|---|
| 1 | NBE 回测：6 个冬季 982 次 6–7 天预报，"下一夜更暖 ≥ 3°F"时 CLI 最低 ≥ TXN 的比例 63.5%（n=260），对当前 TXN 46 / 周五夜 54 | 计算是新的；所用 NBE 46 在 16:44Z（开市前）已有 | Yes | 7（计算新、档案冷），但输入的预报是开市前的 | **暂不交**：效果中等（41.5→约 60），而且这个校准只能用一次，留到 12-01/02 配最新一轮 NBM 用 |
| 2 | NBP 19z/00z：夜最低 P25 46、中位数 48、P10 44；周五夜 P10 47 | 11-27 20:11（开市后），但均值 48 在 13:12 已有 | Yes | 6 | 不交：和 NBE 不一致，单独交像挑数据 |
| 3 | 周五夜不冷：NBE 周五 19 时 56、周五夜 54 ±5；NBP 周五夜 P10 47 | 16:44 起 | Yes（排除傍晚冷锋） | 5 | 并入 #1 的计算 |
| 4 | CPC 6–10 天（11-27 20:00）东部偏暖 > 80% | 开市后 | Yes（弱） | 5 | 不交：大众产品，不对准 46°F |
| 5 | WPC PMDEPD（18:55）：周末前东部偏暖，雨周五到东部，GFS 偏慢 | 开市后 | 中性 | 4 | 不交 |
| 6 | 气候基准率 11–13% | 开市前 | No | ≤ 4 | 不交（已在价里） |

**没有写草稿**：按任务要求，只有 D1 ≥ 7 且明显改变概率的事实才写。#1 计算是新的，但现在的输入（NBM 46）开市前就有，而且 NBP/NBE 不一致，只能把概率从 0.42 推到约 0.6。最合算的用法是在 12-01～12-02 用最新一轮 NBM（领先 2–3 天）配同一张决策表交，到时 NBM 数是开市后的新发布、回测条件更清楚（领先 1–3 天的决策表 n=185–491）。

## 提交前检查（交时再做）

- [ ] `npm run evidence -- entry-state --market 0x1d93301a27f43e038363fba7b37cf24ba026450a`
- [ ] `npm run evidence -- list --market 0x1d93…450a`
- [ ] `npm run evidence -- limits`
- [ ] `npm run evidence -- claim --market 0x1d93…450a --note "NBM KNYC night-min calibration vs CLI (backtest)"`

## 6. 监视（截止 12-03 05:00 UTC 前）

脚本：`python -I research/20261203_nyc-min-dec04/fetch_knyc_guidance.py`（一次拉 IEM 的 NBE/NBS/MEX/GFS/LAV、NWS 格点、NOMADS 最新 NBE 和 NBP 的 KNYC 段，并按 `decision_table_nbe.csv` 查出 P(min ≥ 46)）。单独拉某一轮：`python -I research/20261203_nyc-min-dec04/fetch_nbm_text.py 20261202 13 nbe`。

| 来源 | 网址 | 更新时间 | 看什么 |
|---|---|---|---|
| NBM NBE（每小时） | `https://nomads.ncep.noaa.gov/pub/data/nccf/com/blend/prod/blend.<YYYYMMDD>/<HH>/text/blend_nbetx.t<HH>z` | 每小时，约 :40 出 | TXN（FRI 04 那一列 12Z）、周五 00Z 12-05 的 TMP、SAT 05 12Z 的 TXN |
| NBM NBP | 同目录 `blend_nbptx.t<HH>z` | 00/07/12/19z，约 1 小时后 | TXNP2（P25）、TXNP5 |
| NBM 历史档案 | `https://noaa-nbm-grib2-pds.s3.amazonaws.com/blend.<YYYYMMDD>/<HH>/text/` | — | 回测用 |
| IEM MOS 档案 | `https://mesonet.agron.iastate.edu/api/1/mos.json?station=KNYC&model=NBE`（MEX、NBS、GFS 同） | NBE 00/12Z；MEX 约 04Z、16Z | MEX 周四夜 n_x |
| NWS 格点 | `https://api.weather.gov/gridpoints/OKX/34,45`（`/forecast`、`/forecast/hourly`） | 一天多次 | 12-04 05Z–12-05 05Z 逐时最低 |
| OKX AFD | `https://api.weather.gov/products/types/AFD/locations/OKX` | 约 4 次/天 | 冷锋时间（周五傍晚 vs 周六）、"lows in the mid/upper 40s" |
| WPC PMDEPD | `https://api.weather.gov/products/types/PMD/locations/EPD` | 约 07Z、19Z | 锋面进度、GFS/ECMWF 分歧 |
| CPC 6–10 | `https://www.cpc.ncep.noaa.gov/products/predictions/610day/fxus06.html` | 每天约 20Z | — |
| CLI | `https://api.weather.gov/products/types/CLI/locations/NYC` | 最终版约 06:30Z | 裁决用 |

**决策表（`decision_table_nbe.csv`，P(CLI 最低 ≥ 46)，按当时 NBE TXN）**

| 领先 | 条件 | n | TXN 44 | 45 | 46 | 47 | 48 |
|---|---|---|---|---|---|---|---|
| 2 天（v4 冬季） | 下一夜 +3 | 185 | 0.44 | 0.61 | 0.78 | 0.90 | 0.94 |
| 2 天（v4 冬季） | 全部 | 491 | 0.29 | 0.44 | 0.58 | 0.71 | 0.77 |
| 2 天（v5） | 全部 | 82 | 0.34 | 0.48 | 0.63 | 0.76 | 0.82 |
| 1 天（v4 冬季） | 下一夜 +3 | 185 | 0.49 | 0.61 | 0.78 | 0.88 | 0.95 |

**交的规则（预审）**：12-01 19Z～12-02 19Z 之间，最新 NBE 对 12-04 的 TXN 和周五夜的值一出：
- TXN ≥ 48 且周五夜 ≥ TXN+3 → 查表 ≥ 0.9，和市场差距大，写 Yes 草稿（事实 = 那一轮 NBE + 回测比例），送评审。
- TXN ≤ 44，或周五夜 < TXN（冷锋提前到周五傍晚）→ 查表 ≤ 0.45，No 方向，写 No 草稿。
- TXN 45–47 → 查表 0.6–0.9 视条件，和市场差 ≥ 15 点才写。
- 最后机会：12-03 00Z NBE（约 01:15Z 出）和 12-03 约 03:30Z 的 AFD，截止 05:00Z。

## 姊妹市场：12-10 最低 ≥ 38°F（`research/20261209_nyc-min-dec10/`）

- 同一套脚本和回测可直接用，只把阈值 46 改成 38，日期改成 12-10（CLI 日 = 12-10 05Z～12-11 05Z）。`decision_table_nbe.csv` 的列是"TXN 相对阈值的偏差"，换阈值要重算（`calib_nbe.py` 改一行）。
- 12-10 的夜间最低（截至 12Z 12-10）要到 11-29 12Z 那轮 NBX（FHR 264）才进范围；11-28 00Z NBX 只到 12-09 00Z。现有：NBX 00z 周二夜（截至 12Z 12-08）42 ±6。
- 气候：12 月上旬中央公园最低中位数约 36，≥ 38 的基准率要另算（ACIS 文件已在本目录 `sources/`）。
- CPC 8–14 天（11-27）：12-05～11 东部仍偏暖（新英格兰 > 80%）。

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
| （未交） |  |  |  |  |  |

## 文件

- 脚本：`fetch_knyc_guidance.py`（监视）、`fetch_nbm_text.py`（单轮 NBM 文本）、`backtest_nbe.py`（IEM 档案）、`backtest_nbp.py`（AWS 档案，NBP/NBE 都能下）、`calib_nbe.py`、`calib_nbp.py`
- 结果表：`backtest_nbe_rows.csv`、`backtest_nbp_rows.csv`、`backtest_nbp_v5_rows.csv`、`decision_table_nbe.csv`
- 原始：`sources/`（NBM 文本 KNYC 段带 URL 和 Last-Modified 头；IEM JSON；NWS JSON；ACIS JSON；AFD/PMDEPD/CPC）
- 档案 CSV：`sources/nbe_knyc_archive*.csv`、`sources/nbp_knyc_archive*.csv`（每行带 source_url）
- 前一个 agent 的记录文件是空的（0 字节），没有可用内容。

## 会话B 2026-11-28 02:20 UTC：api.weather.gov 不再抓

- https://api.weather.gov/robots.txt 是 "User-agent: * / Disallow: /"（02:18 UTC 读）。`fetch_knyc_guidance.py` 里的 `nws_grid()` 调用已注释掉；只用 NOMADS（NBM 文本）、IEM（MOS）、ACIS。之前 00:52Z 抓的 api.weather.gov 文件（forecast/hourly/gridpoint/points）不作为提交来源引用，NWS 点预报只能经 forecast.weather.gov 页面（先查 robots）或 NOMADS 产品引用。

## 2026-11-28 22:20 UTC sweep（子 agent）

- NOMADS robots.txt = 404（无限制）。NBE 21z 11-28（Last-Modified 21:40:21Z）：周四夜 TXN 46 XND 3，12Z TMP 46，00Z 12-04 TMP 51；周五最高 59；00Z 12-05 TMP 56；周五夜 54 XND 5。NBP 19z（20:12Z）：TXNMN 47，P10 43 / P25 45 / P50 46 / P75 48 / P90 51。IEM NBE 12z 47；MEX 12z 46。
- 查表（6–7 天，下一夜 +3）：0.635（v4 n=260），0.846（v5 n=26）；4–5 天 0.707。独立估计 P(Yes) ≈ 0.65。
- 草稿：`submissions/20261129_nyc-min-dec04/note.txt`（2175 字符，链接 AWS 档案副本）。未评审、未交、未 claim。

## 会话B 2026-11-28 22:45 UTC：已交（11-29 覆盖优先新规则）

- 核心记录：NBM NBE KNYC 11-28 21Z（NOMADS Last-Modified 21:40:21 UTC），12Z Dec 4 TXN 46 / XND 3，TMP 51→46，下一晚 54。主会话核对了 S3 副本里 KNYC 那一栏，逐项一致。
- **我的独立把握：Yes 约 0.62**（回测：下一晚暖 ≥ 3°F 时实测 ≥ TXN 的比例，6–7 天 63.5%（n=260），4–5 天 70.7%（n=324））。
- FRESH（最后一次领奖 11-27 18:05）。id 4cde70c3-21d8-4190-9a57-aaae3f8561fc → **accepted，奖励 0，结算最多 15**。方向锁定 Yes；第 2、3 条要等新一轮 NBM 仍 ≥ 46 再交。
