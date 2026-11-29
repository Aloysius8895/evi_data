# 墨西哥 INEGI 11 月 CPI ≥ 3.80%

研究日期：2026-11-26 17:00–17:15 UTC 前后（本机时钟 11-27 01:00，UTC+8）。做法照 engineering/research：只用一手来源（INEGI 公报 PDF、经济部 SNIIM 查询页）。

## 市场信息（从 markets/latest.json 抄）

- 问题：Will INEGI report Mexico's annual CPI (INPC) inflation for Nov 2026 at 3.80% or higher on Dec 9, 2026?
- 地址：0xb50e81264ad92791f9849f7f83e0dbad03a39861
- 类别 / tier：official_statistics / A
- 证据截止 (evidenceCutoffAt, UTC)：2026-12-08T10:00:00.000Z；closesAt 2026-12-09T10:00Z
- 当前 yes 赔率：0.568582（快照）；判定奖池剩约 17.50 / 20（known_facts：已被领 2.50）
- dataSources：https://en.www.inegi.org.mx/app/saladeprensa/ ，https://www.inegi.org.mx/programas/inpc/2018/
- 裁决标准原文：

```
Resolution criteria:
- "Yes, 3.80% or higher": Wins if the INEGI official monthly INPC bulletin published strictly after 2026-11-24T09:56:24.388Z and at or before 2026-12-09T18:00:00.000Z reports Mexico's annual CPI (INPC) inflation for November 2026 at 3.80% or higher.
- "No, below 3.80%": Wins if the INEGI official monthly INPC bulletin published strictly after 2026-11-24T09:56:24.388Z and at or before 2026-12-09T18:00:00.000Z reports Mexico's annual CPI (INPC) inflation for November 2026 below 3.80%.

Clarifications:
- The figure used is the annual general inflation rate (variación anual del INPC) for the full month of November 2026, as stated in the official INEGI monthly INPC indicator bulletin (Boletín de Indicador del INPC) scheduled for release on or around December 9, 2026. Biweekly (quincenal) releases are not used.
```

## 提交前检查（主会话做，本 agent 没跑任何 npm run evidence）

- [ ] entry-state --market 0xb50e8126…：canSubmit、judgment pot
- [ ] list --market：本账户在此市场剩几次（本地 evidence-log.jsonl 里没有这个市场的记录，2026-11-26 查）
- [ ] limits
- [ ] claim --note "SNIIM wholesale produce 2nd half Nov 2026 vs 1st half, INEGI-weighted composite + 2018-2025 backtest"

## 已知（别人交过，避开）

- INEGI 11 月上半月：同比 3.96%，半月 +0.54%，指数 148.110（公报 701/26，11-24）。
- 推断 2：在它上面算"下半月要多少才过 3.80%"。我们的 note 里这个门槛只作为计算的一步出现，核心事实是 SNIIM 下半月价格和回测。

## 核心数字（全部来自已下载的原始记录）

| 数 | 出处 |
|---|---|
| 2025 年 11 月月度 INPC 142.645；上/下半月 142.470、142.819；下半月 +0.24% | 718/25（2025-12-09）第 1、3 页；sources/inpc_2q2025_12_retrieved20261127.pdf |
| 2026 年 11 月上半月 148.110，+0.54%，同比 3.96% | 701/26（2026-11-24）第 1 页 |
| 2026 年 10 月上/下半月 146.739、147.313 | 684/26（2026-11-09）第 3 页 |
| 2018–2025 下半月 11 月环比：0.33、0.09、-0.10、0.51、-0.11、-0.10、-0.12、0.24 | 各年 12 月发布的 11 月月度公报（sources/inpc_2q20XX_12_*.pdf） |
| 权重 = 影响度/变化：jitomate 0.199/28.95、tomate verde 0.065/39.31、chile serrano 0.016/17.20、chile poblano 0.011/26.97、cebolla -0.062/-16.88、calabacita -0.016/-11.81 | 701/26 Cuadro 2 |
| papa -0.022/-6.29、limón -0.019/-16.53、naranja -0.012/-8.90、plátanos -0.010/-4.83、aguacate -0.009/-7.20 | 684/26 Cuadro 2 |

门槛（threshold.py）：要 ≥ 3.80%（即 ≥ 3.795% 四舍五入），11 月月度指数 ≥ 142.645 × 1.03795 = 148.0584，下半月指数 ≥ 148.0068，下半月环比 ≥ -0.070%。历史 8 年里有 4 年（2020、2022、2023、2024）低于这个线，所以单看基准率是五五开。

## SNIIM 数据和方法

- 来源：经济部 SNIIM 批发市场"Frutas y Hortalizas"按日期查询，全部 destino 市场，价格按公斤（calculado），取"Precio Frec"。robots.txt 不禁止 /NUEVO/Consultas/。脚本每次请求间隔 3 秒。
- 查询模板（换 ProductoId 和日期）：https://www.economia-sniim.gob.mx/NUEVO/Consultas/MercadosNacionales/PreciosDeMercado/Agricolas/ResultadosConsultaFechaFrutasYHortalizas.aspx?fechaInicio=01/11/2026&fechaFinal=26/11/2026&ProductoId=839&OrigenId=-1&Origen=Todos&DestinoId=-1&Destino=Todos&PreciosPorId=2&RegistrosPorPagina=5000 （https 和 http 都返回 200，590 KB，2026-11-26 17:12 UTC 测试）
- 产品 ID：839 Tomate Saladette、836 Tomate Bola、842 Tomate Verde、246 Chile Serrano、242 Chile Poblano、233 Chile Jalapeño、183 Cebolla Bola、740 Papa Alpha、170 Calabacita Italiana、133 Aguacate Hass、426 Limón s/semilla、551 Naranja Valencia mediana、732 Plátano Tabasco、880 Zanahoria mediana、405 Lechuga Romanita grande、275 Chayote。综合指标只用有 INEGI 权重的 11 个。
- 方法（backtest_q2nov.py）：每个"市场×产地×包装"序列取上半月（1–15 日）和下半月（16 日起）的对数均价，差值对所有两期都有的序列取几何平均（和 INEGI 第一阶段的 Jevons 一致）；乘 INEGI 的有效权重，加总成"综合影响度"（pp）。
- 验证（sniim_quincena.py，sniim_changes*.csv）：2026 上半月 SNIIM 对 INEGI：jitomate +26.3 / +28.95，tomate verde +24.6 / +39.31，serrano +14.9 / +17.20，poblano +16.0 / +26.97，cebolla -17.3 / -16.88，calabacita -25.1 / -11.81。2025 年 11 月月度：jitomate +14.46 / +14.34，calabacita +18.7 / +17.05，papa -3.1 / -3.68，limón -5.4 / -7.46。方向一致，幅度大体一致。

## 结果

2026 下半月（11-17 至 11-26，8 个交易日；11-16 是假日）对上半月，全国：

| 品种 | SNIIM 变化 | 影响度 pp |
|---|---|---|
| Jitomate (saladette) | +1.48% | +0.010 |
| Tomate verde | +14.17% | +0.023 |
| Chile serrano | +15.13% | +0.014 |
| Chile poblano | +1.16% | +0.001 |
| Cebolla | -3.33% | -0.012 |
| Calabacita | +2.52% | +0.003 |
| Papa | +5.15% | +0.018 |
| Limón | +13.92% | +0.016 |
| Naranja | -4.99% | -0.007 |
| Plátanos | +1.36% | +0.003 |
| Aguacate | +1.70% | +0.002 |
| 合计 | | **+0.072** |

回测（sniim_q2nov_backtest.csv）：

| 年 | 综合 pp | INEGI 下半月环比 % |
|---|---|---|
| 2018 | 0.215 | 0.33 |
| 2019 | 0.056 | 0.09 |
| 2020 | -0.086 | -0.10 |
| 2021 | 0.252 | 0.51 |
| 2022 | -0.059 | -0.11 |
| 2023 | -0.034 | -0.10 |
| 2024 | -0.113 | -0.12 |
| 2025 | 0.219 | 0.24 |
| 2026 | 0.072 | ? |

8 年符号全部一致；OLS：headline = 0.005 + 1.546 × composite，r = 0.96，残差 SE 0.071。2026 拟合 +0.116% → 月度 148.196 → 同比 3.89%。

稳健性（robustness.py → robustness.csv）：

| 变体 | 2026 综合 | 拟合 | 同比 |
|---|---|---|---|
| 基准（全国，16–30 日） | 0.072 | +0.116 | 3.89% |
| 历史也只用 16–26 日 | 0.072 | +0.132 | 3.90% |
| jitomate 改用 Tomate Bola | 0.038 | +0.075 | 3.87% |
| 只用墨西哥城 Central de Abasto | **-0.082** | **-0.066** | **3.80%（贴线）** |
| 去掉 jitomate | 0.061 | +0.301（拟合差，r 0.74） | — |

不利结果：墨西哥城中央批发市场单独看，jitomate 下半月 -13%、tomate verde -6.6%、naranja -23.6%、plátano -21.7%，综合为负，拟合正好贴线。这个变体回测 r = 0.91，比全国低；SNIIM 全国是各市场等权，INEGI 的城市权重里墨西哥城都市区占比大，所以这是真实风险。日内路径：全国 jitomate 下半月一直在上半月均值 ±3% 内，11-25、26 两天 +1.6%、+1.3%；墨西哥城 jitomate 11-18 到 11-23 是 -27% 到 -16%，11-25、26 回到 +6%、+9%。serrano、papa、limón 到 11-26 还在涨。

其他背景（不写进 note）：
- Buen Fin 2026 是 11-13（周五）到 11-17（周二），和 2025 年一样跨两个半月（见 [unotv](https://www.unotv.com/negocios/el-buen-fin-2026-durara-cinco-dias-la-edicion-16-sera-del-13-al-17-de-noviembre/)，二手新闻，只作背景）。2025 年下半月非农产品部分约 +0.02 pp（0.24 − 0.219）。
- 电价：上半月电费 +20.74%，和 2025 年上半月 +20.70% 几乎一样；2025 年月度电费也是 +20.70%，说明补贴结束的效应在上半月就进完了，下半月不再加。
- 液化气：CNE 每周发最高价，搜到的 11 月下旬数字前后矛盾，没有用。

## 概率

指向 Yes。全国模型拟合 +0.12%（离 -0.07% 的线约 2.6 个残差 SE），但样本只有 8 年、墨西哥城变体贴线、11-27 到 11-30 还有 4 个交易日、非农产品项可能有意外。我的概率：**Yes 约 75%**。

## 新颖度判断

- 搜了西语"inflación segunda quincena noviembre 2026 pronóstico jitomate Central de Abasto"：只有零售价格新闻（10 月 INEGI 参考价），没有人用 SNIIM 做下半月综合或回测。
- 风险：known_facts 推断有人交了"下半月要多少"的门槛。我们的 note 主张是 SNIIM 下半月价格 + 回测，门槛只是计算一步。按 strategy.md 第 7 条，核心数据是没有媒体报道过的开放查询记录，不受 D1 封顶。

## 草稿

- note：submissions/20261127_mexico-cpi/note.txt（第 2 轮版，约 2,480 字符）
- link：INEGI 701/26 PDF https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2026/inpc/inpc_1q2026_11.pdf（第 2 轮改）
- 附件：submissions/20261127_mexico-cpi/sniim_q2nov_v2.csv（第 2 轮版，214 行；第 1 轮的 sniim_q2nov_backtest.csv 已从 submissions 删除，研究目录保留）

## 发送规则（主会话用）

1. 评审 PASS 后尽快交（奖池按先后减半）。交前在研究目录重跑：
   `python -I sniim_fetch.py 16/10/2026 <今天 dd/mm/yyyy> sources/sniim_raw` → 把新 CSV 和 2024/2025/2018–2023 文件一起交给 `python -I backtest_q2nov.py sources/sniim_raw > sniim_q2nov_backtest.csv` 和 `python -I robustness.py sources/sniim_raw`。注意 backtest 会读目录里所有 `sniim_prices_*.csv`，同一天同一序列会去重；旧的 2026 文件可以留着。
2. 新数据下：2026 全国综合 ≥ 0.02 pp 且拟合 ≥ +0.03%：把 note 里的日期窗口（"Nov 17-26"、"read 2026-11-26 (UTC)"、链接里的 fechaFinal）和 7 个产品变化、综合、拟合、同比、墨西哥城变体的数字改成新值，CSV 换成新版再交。
3. 综合落在 -0.02 到 0.02 pp：不交这条（方向不清）。
4. 综合 < -0.02 pp：方向反了，不按本稿交；回到研究笔记重想。
5. 11-30（周一）的数据 12-01 出齐后不再改这条；同一事实不交第二次。
6. 12-08 10:00 UTC 证据截止；12-09 INEGI 发 11 月月度公报（684/26 首页："Próxima publicación mensual: 9 de diciembre de 2026"）。

## 截止前还会有的一手数据

- SNIIM：11-27、11-30 两个交易日（12-01 前齐）。
- Banxico "Encuesta sobre las expectativas de los especialistas"（11 月调查）惯例在 12 月第一个工作日发布，只是预测，不是证据来源。
- INEGI 在 12-09 之前不发 CPI 相关数据。

## 来源（读取 2026-11-26 UTC，文件名写 retrieved20261127 是本机日期）

| 来源 | 发布 | 链接 | 本地副本 |
|---|---|---|---|
| INEGI 701/26 11 月上半月 | 2026-11-24 | https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2026/inpc/inpc_1q2026_11.pdf | sources/inegi_inpc_1q2026_11_retrieved20261127.pdf |
| INEGI 684/26 10 月月度 | 2026-11-09 | https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2026/inpc/inpc_2q2026_11.pdf | sources/inpc_2q2026_11_retrieved20261127.pdf |
| INEGI 718/25 2025 年 11 月月度 | 2025-12-09 | https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2025/inpc/inpc_2q2025_12.pdf | sources/inpc_2q2025_12_retrieved20261127.pdf |
| INEGI 2018–2024 年 11 月月度公报 | 各年 12 月 7–9 日 | https://www.inegi.org.mx/contenidos/saladeprensa/boletines/<年>/inpc_2q/inpc_2q<年>_12.pdf | sources/inpc_2q<年>_12_retrieved20261127.pdf |
| INEGI 2025 年 11 月上半月、2025 年 10 月、2026 年 9 月、2026 年 10 月上半月 | — | 同目录 inpc_1q2025_11、inpc_2q2025_11、inpc_2q2026_10、inpc_1q2026_10 | sources/ |
| SNIIM 果蔬按日价格（16 个产品，2018–2026 的 10–11 月） | 每个工作日更新 | 见上面查询模板 | sources/sniim_raw/（原始 HTML + 解析 CSV） |
| INEGI 月度开放数据（只到 2024-07，没用上） | — | https://www.inegi.org.mx/contenidos/programas/inpc/2018/datosabiertos/inpc_indicador_mensual_csv.zip | scratchpad |
| INEGI 2024 年各州权重（CCIF × 州） | 2024（8-28 修订） | https://www.inegi.org.mx/contenidos/programas/inpc/2018a/doc/ponderadores_inpc_2024_entidad.xlsx | sources/inegi_weights/ |
| INEGI 2024 年全国生成品权重 | 2024 | https://www.inegi.org.mx/contenidos/programas/inpc/2018a/doc/Ponderadores_INPC%202024_Nacional_Final.xlsx | sources/inegi_weights/ |

## 第 2 轮修改（评审 review_round1.md：REVISE 7.2）

重跑时间：SNIIM 2026 数据 2026-11-26 17:20 UTC 重抓（`sniim_fetch.py 16/10/2026 27/11/2026`，旧文件移到 sources/sniim_raw_old/）。按日行数：11-23 475、11-24 482、11-25 458、11-26 378（不完整）→ 窗口终点取 11-25。脚本 `composite_v2.py <raw> <entidad.xlsx> 25`，输出 sniim_q2nov_v2.csv（214 行），已复制到 submissions。

逐条：
1. CSV 前 12 行：11 个产品（变化、序列数、权重及算式、影响度、各自 SNIIM 查询 URL），接着综合、门槛、OLS、拟合。完成。
2. 4 个变体放在摘要后面（等权、仅墨西哥城、权重不更新、历史也只用 16–25 日）。完成。
3. 2026 按日表：11 个产品 × 16 个交易日（11-03 到 11-25）的全国几何均价和序列数，176 行，放在变体后面、历史前面。完成（没放最顶上，因为第 1 条要求前面是产品行）。
4. 日期统一为 "Nov 17-25 (Nov 16 holiday, no trading)"，终点是最后完整交易日。完成。
5. 城市加权：用 INEGI ponderadores_inpc_2024_entidad.xlsx 里各州"Alimentos y bebidas no alcohólicas"权重给 SNIIM 市场加权；同州多个市场平分。工作簿 Nota 1：墨西哥城的权重包含都市区（含州际相连的墨西哥州各市），所以 Ecatepec 算进墨西哥城，Toluca 算墨西哥州。墨西哥城都市区 = 5.053 / 22.052 = 22.9%。Tlaxcala 没有 SNIIM 市场，不计入。完成。
6. 权重更新：每项 × (1 + 自身公布变化) / (1 + 同期总指数变化)，701/26 的 6 项用上半月，684/26 的 5 项用 10 月月度。完成；"不更新"作为变体。
7. 链接换成 701/26 PDF；SNIIM URL 进 CSV 每个产品行。完成。

### 新结果（主规格：州加权 + 更新权重，2026 窗口 11-17 至 11-25）

| 品种 | 变化 | 影响度 pp |
|---|---|---|
| Jitomate | -2.85% | -0.025 |
| Tomate verde | +10.08% | +0.023 |
| Chile serrano | +14.41% | +0.016 |
| Chile poblano | +0.64% | +0.000 |
| Cebolla | -3.29% | -0.010 |
| Calabacita | +2.21% | +0.003 |
| Papa | +7.69% | +0.025 |
| Limón | +13.40% | +0.013 |
| Naranja | -9.04% | -0.011 |
| Plátanos | -3.38% | -0.007 |
| Aguacate | +1.21% | +0.001 |
| 合计 | | **+0.028** |

回测（州加权）：2018 0.298/0.33，2019 0.127/0.09，2020 -0.065/-0.10，2021 0.353/0.51，2022 -0.057/-0.11，2023 -0.019/-0.10，2024 -0.181/-0.12，2025 0.323/0.24；8 年符号全对，OLS a = -0.016，b = 1.111，r = 0.94，SE 0.086。
2026 拟合 **+0.015% → 月度 148.121 → 同比 3.84%**。

| 变体 | 综合 | 拟合 | 同比 |
|---|---|---|---|
| 主规格 | 0.028 | +0.015 | 3.84% |
| 市场等权 | 0.080 | +0.094 | 3.88% |
| 只用墨西哥城 Central de Abasto | -0.125 | -0.108 | 3.78% |
| 权重不更新 | 0.026 | +0.032 | 3.85% |
| 历史也只用 16–25 日 | 0.028 | +0.030 | 3.85% |
| （参考）2026 含不完整的 11-26 | 0.035 | +0.023 | 3.84% |

和第 1 轮比，结论变弱：州加权让墨西哥城（jitomate 跌）权重变大，jitomate 从 +1.5% 变成 -2.9%，综合从 0.072 降到 0.028。拟合离 -0.07% 的线 0.085，约 1 个残差 SE。2026 的综合落在历史上从没出现过的区间（最小的正值是 2019 年 0.127，最大的负值是 2023 年 -0.019），所以回测对它的指引有限。

### 交不交

- 主会话规则：加权版为负或拟合同比 < 3.83% 不交。现在加权版 +0.028、拟合同比 3.84%，**刚过线**。
- 我第 1 轮写的规则（综合 ≥ 0.02 且拟合 ≥ +0.03%）：拟合 +0.015% **没过**。
- 我的概率：Yes 约 65%（第 1 轮 75%）。
- 建议：现在不交。等 11-26、11-27 数据完整（约 11-28 00:00 UTC 以后）再跑一次 `composite_v2.py ... 27`；拟合同比 ≥ 3.85% 且主规格综合 ≥ 0.03 pp 才交，否则放弃这条。D2 现在偏弱：拟合在 3.84%，对 forecaster 来说只比 0.57 的市场价略偏 Yes。

### 交之前

- 重跑 `python -I sniim_fetch.py 16/10/2026 <当天> sources/sniim_raw`，看最后一天行数（约 460–490 才算完整），窗口终点取最后完整交易日，再跑 `composite_v2.py`。
- note 里改：read 时间、"Nov 17-25"、7 个产品变化、+0.028、+0.015%、148.121、3.84%、墨西哥城 -0.125 / 3.78%、等权 3.88%。门槛数不变。
- entry-state、list、limits、claim 结果记在这里。

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

## 冷门一手来源扫描（会话B 2026-11-27）

扫描时间 2026-11-27 05:49–06:10 UTC，subagent 做，没跑任何 `npm run evidence`，没提交。原始页面存在 `sources/sniim_pecuarios/`（文件名带抓取时间），计算脚本 `sources/sniim_pecuarios/sniim_pecuarios_calc.py`（`python -I sniim_pecuarios_calc.py .` 在该目录跑）。robots.txt：SNIIM 只禁 /Analisis/、/Sicia*、*.xls，`/SNIIM-Pecuarios-Nacionales/` 允许；请求间隔 6–8 秒（连发时出现过两次 503，放慢后正常）。

先写清 forecaster 已有的：INEGI 11 月上半月 3.96%（已被领奖）、"下半月要多少"的倒推、SNIIM 果蔬（我们自己的主线）。下面的来源只在这之上看能不能再改 0.1 以上。

| 来源网址 | curl 结果和时间 | 能给出什么事实、对准哪条裁决标准 | 为什么别人大概没读过 | 何时有数据（"进行中"时段） | 监视建议 | 预计 D1 |
|---|---|---|---|---|---|---|
| SNIIM 畜产品·鸡蛋（白蛋，各批发市场，每周三一条）：https://www.economia-sniim.gob.mx/SNIIM-Pecuarios-Nacionales/e_Hue.asp?prod=H01&destino=0&sem=0&mes=11&anio=2026&RegPag=1000 （不带 `e_` 的 Hue.asp 会 302 到这里；纯 HTML，GET 就能开） | 200，63,760 B，2026-11-27 05:58 UTC | 下半月（11-18、11-25）对上半月（11-04、11-11），71 个"市场×包装"序列几何平均 **−1.47%**。INEGI 2024 权重 huevo 1.024%，按 0.7–1.0 的传导约 **−0.010 到 −0.015 pp**，方向偏 No，量很小（主模型离线约 0.085 pp）。对准月度 INPC 同比 ≥ 3.80%。校验：SNIIM 月度 11/10 对 INEGI huevo 月度（各年 12 月公报 Cuadro 2）：2018 6.70/2.83，2019 7.22/6.52，2020 7.42/5.58，2023 12.73/9.65；2026 10/9 月 4.35/2.16（684/26）；2026 上半月 3.97/6.59（701/26）。6 个点方向全对，幅度 INEGI 约为 SNIIM 的 0.4–1.7 倍 | 畜产品是 SNIIM 另一个子系统（ASP 老页面，西语，按周），新闻只报零售蛋价；我们自己的主线也没用 | 11 月数据**已经齐了**（11 月最后一个周三是 11-25）。没有"进行中"时段 | 不用轮询。主稿重跑时把它作为第 12 个产品并进综合（用更新后的权重），或作为变体；不单独交 | 7（来源新），但 D2 约 2：单独改不了 0.1 |
| SNIIM 畜产品·整鸡（每日；主要是墨西哥城 4 个配送中心，另有 La Paz、Durango、Nayarit、Querétaro、Zacatecas）：https://www.economia-sniim.gob.mx/SNIIM-Pecuarios-Nacionales/e_Ent.asp?prod=P01&origen=0&destino=0&del=01&al=30&mes=11&anio=2026&RegPag=1000 （`al=31` 配 11 月会 500） | 200，73,891 B，2026-11-27 05:58 UTC | 下半月（至 11-26）对上半月 **+3.44%**（17 个序列）；权重 pollo 1.788%，全传导约 +0.06 pp，偏 Yes。**但校验不过**：2020 年 11 月 SNIIM 月度 −11.11%，INEGI pollo +2.59%，方向相反；2018 2.91/1.36；2026 上半月 2.81/1.99 | 同上 | 每个工作日更新，11-27、11-30 还有两天 | 12-01 00:00 UTC 后重抓一次 | 7（来源新），但 D3 差：和 INEGI 对不上，**不能用作证据**，最多放附件当参考 |

### 查过、放弃

- **PROFECO "Quién es Quién en los Precios"**：datos.gob.mx 的 `programa_quien_es_quien_precios_2026`（200，05:53 UTC）"Última actualización septiembre 22, 2026"，数据只到 2026 年 7 月；qqp.profeco.gob.mx 是 JS 单页应用（200，2,282 B 空壳）；旧的 datos.profeco.gob.mx/datos_abiertos/qqp.php 404。开市后没有新数据。
- **CRE/CNE 加油站价格 XML**（https://publicacionexterna.azurewebsites.net/publicaciones/prices ，200，2.43 MB，05:53 UTC）：只有当前快照，没有历史；Wayback 最近一份是 2026-06-15，拿不到上半月基准。当前全国普通汽油均值 23.68、中位 23.99 比索/升，贴着自愿限价 24，半月变化不会大。放弃。
- **液化气每周最高价（CNE）**：每周都有大量新闻（UnoTV、Milenio、ADN40 按州列价），属于已在市场上的数据；一手名单主要发在 CNE 的 X 账号，gob.mx/cne/documentos、/prensa 404，找不到判定程序能直接打开的页面。INEGI 上半月 Gas LP 只 +0.59%。放弃。
- **INEGI 半月开放数据**：`.../datosabiertos/inpc_indicador_quincenal_csv.zip` 返回 200 但只有 2,263 B、不是 zip（Last-Modified 2018-12-07）；月度开放数据只到 2024-07（见上文）；BIE API 要 token。拿不到按品目的半月序列，所以没法用 INEGI 自己的数据做新的下半月计算。
- **Banxico SIE**：没测；SIE API 要 token，网页版要跑 JS，周度序列里也没有和 CPI 直接相关的。
- **CFE 电价夏季补贴**：上文已算过，补贴结束的效应在上半月就进完（电费 +20.74%，2025 年同期 +20.70%，2025 年月度也 +20.70%），下半月没有新信息。
- **ANTAD**：是销售额，不是价格，和 INPC 没有直接对应。

### 结论

除了已有的 SNIIM 果蔬主线，没找到能单独过 D1 ≥ 7 且 D2 够大的冷门来源。鸡蛋数据可以直接并进主稿的综合指标（让 CSV 更完整，效果约 −0.01 pp）；整鸡数据和 INEGI 对不上，不用。**没有写新草稿。**

## 会话B 2026-11-28 15:20 UTC 重跑（定时任务 a9302975）

- SNIIM 重抓 `sniim_fetch.py 16/10/2026 28/11/2026 sources/sniim_raw`（第一次 503，等 60 秒重试成功；旧的 2026 文件移到 sources/sniim_raw_old/run_20261126/）。按日行数：11-25 458、11-26 458、11-27 482 → 窗口终点取 **11-27**（11-28 周六还没有数据）。
- `composite_v2.py ... 27` → `sniim_q2nov_v2_end27.csv`（11-25 版另存 sources/sniim_raw_old/run_20261126/sniim_q2nov_v2_end25.csv）。backtest、robustness 同时重跑。
- 主规格（州加权 + 更新权重，11-17 至 11-27）：综合 **+0.045 pp**（11-25 版 +0.028），拟合下半月 **+0.035%**，月度 148.136，同比 **3.849%**（显示 3.85%）。门槛 148.007（下半月 ≥ −0.070%），拟合离线 0.105，约 1.2 个残差 SE（0.086）。
- 变体：市场等权 3.89%；**只用墨西哥城 Central de Abasto 3.79%**（综合 −0.089）；权重不更新 3.86%；历史也只用 16–27 日 3.86%。
- 7 个产品变化：Jitomate −1.17%、Tomate verde +10.04%、Chile serrano +14.95%、Cebolla −3.74%、Papa +9.21%、Limón +14.35%、Naranja −9.45%（其余 Chile poblano +1.39、Calabacita +1.45、Plátanos −4.19、Aguacate +1.25）。
- **判断：不交。** 定时任务的门槛是"加权拟合同比 ≥ 3.85% 且只用墨西哥城 ≥ 3.80%"：加权 3.849% 只是四舍五入到线上，墨西哥城 3.79% 没过。按 2026-11-28 新交稿线还要 D2 ≥ 7：拟合离门槛约 1.2 个 SE，墨西哥城变体方向相反，推动不够 0.10。新鲜度本身没问题（11-26/27 的 SNIIM 数据晚于本市场最后一次领奖，即 11-26 15:27 以前）。
- 下一次：定时任务 3bfc4392（11-30 23:10 本机时间，最后一次重跑，用到 11-30 的数据）。同样的两道门槛加 D2 ≥ 7，不过就放弃这个事实。

## 会话B 2026-11-28 22:55 UTC：已交（11-29 覆盖优先新规则取代上面的两道门槛）

- note `submissions/20261127_mexico-cpi/note_v3.txt`（11-17 至 11-27 数据）+ `sniim_q2nov_v2_end27.csv`，链接是 701/26 PDF。
- **我的独立把握：Yes 约 0.68**。模型按 1.2 个 SE 给约 0.89；下调的原因：只用墨西哥城时是 3.79%，11-28 至 11-30 还没有数据，2026 年的综合值落在历史上没出现过的区间。
- FRESH（领奖都在 11-26 15:27 以前）。id b9f4257f-cba5-46e8-b1d2-770d0dea2726 → **accepted，奖励 0（below_minimum），结算最多 15**。方向锁定 Yes。
