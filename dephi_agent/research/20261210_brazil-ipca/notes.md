# 巴西 11 月 IPCA 环比 ≥ 0.35%（会话 B，研究 agent chill-miner-2，2026-11-28 02:20 UTC）

## 市场信息（抄自 market.json）

- 问题：Will IBGE report Brazil's Nov 2026 IPCA monthly change at ≥0.35% (2 decimals) in its Dec 11, 2026 release?
- 地址：0x829818f0b3fdf066746c9824331f9f9c6f5b14f0
- 类别 / tier：official_statistics / A（第 2 波）
- 开市（裁决窗口起点）：2026-11-27T16:43:59Z
- 证据截止：2026-12-10T12:00:00Z；IBGE 发布：2026-12-11 09:00 BRT = 12:00 UTC（IBGE 日历 API 确认）
- Yes 赔率：0.364（开市时）
- 判定奖池：20 → 18.903950（11-27 17:48–18:05 被领 0.503401，18:22–18:39 被领 0.592649；到 11-28 02:07 UTC 没有再动）
- dataSources：IBGE IPCA 页面、IBGE 新闻室 releases、IBGE indicators
- 裁决标准原文：

> - "Yes, ≥0.35%": Wins if the IBGE official release of the November 2026 IPCA, published strictly after 2026-11-27T16:43:59.066Z and at or before 2026-12-11T19:00:00.000Z, reports a monthly change (variação mensal) of 0.35% or higher when expressed to two decimal places.
> - "No, below 0.35%": … below 0.35% …
> Clarifications: headline variação mensal (%) for Brazil, two decimals, IBGE's official November 2026 IPCA release (reference period 11/2026, scheduled for December 11, 2026). A corrected figure published before 2026-12-11T19:00Z applies.

## 结论先说

- **方向和概率：现在 P(Yes) ≈ 0.42（区间 0.35–0.50），略高于市场 0.364，但差距在误差内。暂不锁方向。** 决定性数据在 12-01（FGV IPC-S 11 月收官）、12-02（IPC-Fipe 11 月）、11-30 和 12-07（BCB Focus 周一更新）出来，按下面的"发送规则"再定方向。
- **没有写草稿。** 现在能拿到的、开市后才出现的一手事实只有 ANP 11-22–28 周油价（11-27 更新，具体时刻不明），它对总指数的影响约 +0.01–0.03 pp，而且属于"油价换算 CPI"一类（strategy.md：多次 duplicate），D2 太低，不交。其余有用数据（IPCA-15、IPC-M、IPC-S 第 3 期、IPC-Fipe 第 3 期、FGV 黑五特别稿）都在开市前，D1 封顶 6。

## 来源关（strategy.md "冷门一手来源优先"）

| 来源 | 为什么别人大概没读 | 判定程序能不能直接打开 |
|---|---|---|
| FGV IBRE IPC-S 新闻页 `portalibre.fgv.br/noticias/...`（葡语） | 英文新闻只报 IBGE；IPC-S 是 FGV 的周度指数，月末那一期和全月 IPCA 窗口相同 | 能：服务器端 HTML，标题里就有数字（"registrou taxa de variação de 0,38%"）。robots.txt 只有 `User-agent: *`，没点名 Claude |
| IPC-Fipe JSON 接口 `www.fipe.org.br/IndicesConsulta-IPCUltimaQuadrissemana` / `IndicesConsulta-IPCPesquisa?...` | 圣保罗市指数，葡语，数据藏在页面背后的 AJAX | 能：GET 返回 JSON。网页本身要跑 JS，提交时要附 JSON 副本。fipe.org.br 无 robots.txt |
| BCB Focus Olinda 接口（每日中位数） | Focus 周报人人看，但**日度**数据和"11-27 当天中位数"要查接口 | 能：OData JSON。robots 404 |
| BCB SGS 191（IPC-Br）、7453（IPC-M） | 历史序列，用来做回测 | 能：JSON |
| IBGE SIDRA 表 1737、3065、7060、7062 | 一手 | 能：JSON。注意 `agenciadenoticias.ibge.gov.br` 对 curl 和 WebFetch 都返回 403 |
| ANP 周度油价 xlsx | 葡语 xlsx | 能下载，但要附副本 |
| **不用**：CEAGESP、CEPEA（robots.txt 点名禁止 ClaudeBot / anthropic-ai / Claude-User）；Conab 连不上 | | |

## 已有数据（全部开市前公开，forecaster 大概率已有）

| 数据 | 值 | 发布 | 出处 |
|---|---|---|---|
| IPCA 10 月 | 0.14% | 11-12 | SIDRA 1737 |
| IPCA-15 11 月（10-15 至 11-16 采价） | **0.22%**（市场预期 0.34%） | 11-26 12:00 UTC | SIDRA 3065；FGV 评论页 11-26 写明"ante os 0,34% esperados" |
| IPCA-15 10 月 | 0.32% | 10 月 | SIDRA 3065 |
| Focus 11 月 IPCA 中位数 | 0.38%（11-19，IPCA-15 之前）；10-30 至 11-18 为 0.35 | 11-23 周一 | Olinda |
| FGV IPC-M 11 月（10-21 至 11-20） | 0.39%（10 月 0.45）；食品 1.02→1.39 | 11-27 08h BRT = 11:00 UTC（开市前 5.7 小时） | portal.fgv.br/noticias/igp-m-novembro-2026；SGS 7453 |
| FGV IPC-S 11 月第 1/2/3 期 | 0.38 / 0.38 / 0.38 | 11-09 / 11-16 / 11-23 | portalibre.fgv.br |
| IPC-Fipe 11 月第 1/2/3 期 | 0.48 / 0.43 / 0.47（食品 1.36/1.17/1.16） | 11-11 / 11-17 / 11-25 | Fipe JSON |
| FGV 黑五特别稿 | 到 11-17，耐用和半耐用品价格比平常月份低 0.35 pp（2016 年以来最低）；耐用品 −0.62% | 11-27 | portalibre.fgv.br/noticias/release-especial-black-friday |
| ANEEL 电价旗 | 10 月绿、11 月绿（9 月黄） | 10-30 公布 | 新闻（多家） |

IPCA-15 11 月分项要点（SIDRA 7062）：食品在家 +2.02%（权重 15.46），番茄 +38.92%；机票 −9.57%；汽油 −1.23%；居民电价 −0.85%；水费 −0.96%。

## 模型和回测

脚本：`scripts/nowcast2.py`、`scripts/focus_compare.py`、`scripts/decision_grid.py`（都在本目录运行，`python -I`）。数据：`history_ipca_ipca15_fgv_fipe.csv`（2007-01 至 2026-11）。

1. **窗口卷积**：把月份拆成半月，IPCA-15(m) ≈ ½x(m−1 下半) + x(m 上半)… 推出 IPCA(m) 和 IPCA-15(m)、IPCA(m−1)、IPCA-15(m−1) 线性相关。OLS 2007–2026（n=238）：IPCA = 0.062 + 1.235·IPCA15 − 0.702·IPCA(m−1) + 0.330·IPCA15(m−1)，留一法残差 sd 0.153。代入 11 月：**0.341，P(≥0.345)=0.49**。只用 IPCA-15 一个变量：0.25，P≈0.30。
   - 直觉：10 月 IPCA（0.14）远低于 10 月 IPCA-15（0.32），因为 9 月黄旗 → 10 月绿旗的电价下调已在 10 月全额计入，IPCA-15 11 月只吃了一半，11 月 IPCA 不再有这个拖累。
2. **加 IPC-M 11 月（0.39）**：预测 0.406，P=0.68。**加 IPC-Fipe Q3−Q2**：0.407。
3. **但 Focus 比我们的模型准**（2016–2026，n=130）：Focus 当月 27 日中位数 MAE 0.098；次月 5 日中位数 MAE 0.081；模型 +IPC-M 留一法 MAE 0.116；+IPC-S 收官 0.101。滚动样本外 2021–2026（n=70）结论相同。
4. **合并模型**（decision_grid.py）：IPCA = −0.040 + 0.947·Focus27 + 0.293·IPCA15 − 0.280·IPCA(m−1) + 0.165·IPCA15(m−1)，留一法 sd 0.120。IPCA-15 低于预期 0.12，Focus 在 11-26/27 大概率下修到 0.29–0.32（**未公布，11-30 才出**）。Focus=0.30 → 预测 0.323，P=0.43；Focus=0.27 → P=0.34；Focus=0.33 → P=0.52。
5. **分项自下而上**：相对 IPCA-15 的 0.22，① 电价 10、11 月都是绿旗，11 月电价约 0 → +0.035 pp；② ANP 汽油 10 月均价 6.510、11 月 6.4725（−0.58%），按 IBGE 和 ANP 的系统差修正后 11 月汽油约 −0.85% → +0.02 pp；③ 乙醇 ANP 4.1225→4.2525（+3.15%）对 IPCA-15 的 +0.76% → +0.015 pp；④ 水费若回到 0 → +0.018 pp。合计 +0.07～+0.10 → 0.29～0.32，再加食品（IPC-M 食品在加速，IPC-S 稳在 0.38）和黑五折扣（约 −0.03～−0.05）、机票（±0.05）。中心约 0.32，P≈0.40。

**综合：P(Yes) ≈ 0.42。** 市场 0.364 基本合理，Yes 略被低估。

## 候选事实

| # | 事实 | 时间（UTC） | 方向 | D1 估计 | 结论 |
|---|---|---|---|---|---|
| 1 | IPCA-15 11 月 0.22%（预期 0.34） | 11-26 12:00 | No | ≤5（开市前、数据源本身） | 已被定价，可能是 11-27 那两笔奖励之一 |
| 2 | FGV IPC-M 11 月 0.39%，食品 1.39% | 11-27 11:00 | Yes | 6（开市前 5.7 h） | 可能已被领，不交 |
| 3 | IPC-S 第 3 期 0.38 / IPC-Fipe 第 3 期 0.47 | 11-23 / 11-25 | 弱 Yes | 6 | 不交 |
| 4 | FGV 黑五特别稿：耐用品 −0.62% | 11-27 | No | 6 | 不交；但它说"下一次更新"会包含黑五当天和之后一周，**更新稿是开市后的新事实**，见监视表 |
| 5 | ANP 11-22–28 周油价：汽油 6.47 持平、乙醇 4.32（11 月 +3.15%） | 11-27 更新 | 弱 Yes（+0.01～0.03 pp） | 7（可能开市后） | D2 太低，且属于"油价换 CPI"，不交 |
| 6 | 窗口卷积模型 P=0.49 / +IPC-M 0.68 | — | Yes | 6（在已有数据上的计算，strategy.md 11-28 "历史基准率不算新信息"） | 只作辅助 |
| 7 | **FGV IPC-S 11 月收官（第 4 期）** | **12-01 11:00** | 看数 | **7–8** | 第一条候选 |
| 8 | **IPC-Fipe 11 月月度** | **12-02**（Fipe 日历） | 看数 | 7 | 第二条候选（和 #7 是不同机构、不同样本） |
| 9 | **Focus 11-27 中位数（11-30 周一公布）**、**12-04 中位数（12-07 公布）** | 11-30、12-07 约 11:25 UTC | 看数 | 7（但人人都看 Focus，抢跑风险高） | 12-07 那次最准（次月初中位数 96% 判对过线方向，见下）；作为第三条 |
| 10 | IPC-S 12 月第 1 期（11-08 至 12-07 对上月） | 12-08 11:00 | 看数 | 7 | 备选 |
| 11 | IPC-Fipe 12 月第 1 期 | 12-09 | 看数 | 7 | 备选 |
| 12 | FGV 黑五特别稿更新 | 未定（12 月初？） | 大概率 No | 7 | 备选；它只覆盖耐用和半耐用品，影响约 −0.03～−0.05 pp |

## 发送规则（预审；信号到了按这个核对）

方向在第一次提交时锁定，之后 3 条同方向。所有 P 用 `python -I scripts/decision_grid.py --focus F --ipcs X [--fipe_q4 Q]` 现算。

1. **11-30（周一）约 11:30 UTC**：跑 `scripts/update_sources.py`，记下 Focus 11-26、11-27 两天的中位数 F。不单独交（D1 有，但抢的人多、且只是"别人的预测"）。
2. **12-01 11:00 UTC IPC-S 收官 X 出来**：
   - P ≥ 0.52 → 方向 Yes，按模板 A 写，走精简评审后交。
   - P ≤ 0.28 → 方向 No，同样交。
   - 0.28 < P < 0.52 → 不交，等 12-02 Fipe。
   - 参考格（行 F，列 X）：

     | F \ X | 0.25 | 0.30 | 0.35 | 0.40 | 0.45 | 0.50 | 0.55 |
     |---|---|---|---|---|---|---|---|
     | 0.27 | 0.34 | 0.37 | 0.40 | 0.43 | 0.46 | 0.49 | 0.52 |
     | 0.30 | 0.41 | 0.44 | 0.47 | 0.50 | 0.53 | 0.56 | 0.59 |
     | 0.33 | 0.48 | 0.51 | 0.54 | 0.57 | 0.60 | 0.63 | 0.66 |

3. **12-02 Fipe 11 月 Q**：加 `--fipe_q4 Q` 重算，同样的阈值。Fipe Q4−Q2 系数只有 0.14，Fipe 单独很难翻转结论；方向已锁时作为第二条。
4. **12-07 Focus（12-04 中位数）**：最准的单一指标，IPCA ≈ −0.035 + 1.11·Focus，留一法 sd 0.104；中位数离 0.345 超过 0.05 时，2016 年以来 96% 的月份判对了过线方向。Focus 12-04 中位数 → P：0.28→0.25，0.30→0.32，0.32→0.40，0.34→0.49，0.36→0.57，0.38→0.66，0.40→0.73。只在和已锁方向一致时交。
5. 截止 12-10 12:00 UTC 前的最后两个：IPC-S 12 月第 1 期（12-08）、Fipe 12 月第 1 期（12-09）。

### 模板 A（IPC-S 收官，英文；数字用 {} 占位，交前全部用原始页面核对）

```
1) Fact: FGV IBRE's IPC-S for the fourth quadrissemana of November 2026 (the full calendar month, November vs October; published 2026-12-01 08:00 BRT, read {READ_UTC} UTC) rose {X}%, after 0.38% in each of the first three November readings and 0.32% for October.
   Original line: "{PT_TITLE_LINE}" ({EN_TRANSLATION}).
2) Source: FGV IBRE, IPC-S release page {URL}, dated 2026-12-01. Release calendar: portalibre.fgv.br/calendario-de-divulgacao (entry "01/12/2026 08h IPC-S – 4ª quadrissemana - Nov/2026").
3) Relevance: the market resolves on IBGE's November 2026 IPCA headline monthly change, Yes at 0.35% or higher. The IPC-S month-close covers the same calendar window as the IPCA (1-30 Nov vs 1-31 Oct), while the IBGE IPCA-15 (0.22%, published 2026-11-26) covers 15 Oct-16 Nov. It points toward {Yes/No}.
4) Working: OLS on 2016-01..2026-10 (n=130 months): IPCA = -0.028 + 0.691*Focus median on day 27 + 0.373*IPCA-15 - 0.323*IPCA(previous month) + 0.184*IPCA-15(previous month) + 0.175*IPC-S month close; leave-one-out residual sd 0.116. Inputs for November 2026: Focus median {F} (BCB Olinda, survey date 2026-11-27), IPCA-15 0.22, October IPCA 0.14, October IPCA-15 0.32, IPC-S {X}. Computed estimate {PRED}%; probability of a print at or above 0.345 under normal residuals {P}. Rows, sources and the regression are in the attached CSV.
```

写稿时：系数要用 decision_grid.py 当天重新拟合的结果；如果 11-30 Focus 没公布 11-27 那天（假日等），用最后一个可用日期并写明。附件 CSV = `history_ipca_ipca15_fgv_fipe.csv` 加 Focus 列，放 `submissions/<日期>_brazil-ipca/`。

### 交前核对清单

- [ ] 原始页面打开过、数字逐个对过（IPC-S 标题、日期 `<time datetime>`），页面副本存 sources/
- [ ] Focus 值从 Olinda 原始 JSON 读取，不是周报 PDF 的四舍五入值
- [ ] decision_grid.py 用最新 sources 重跑，系数和 P 写进 note 前再核一遍
- [ ] 方向和之前已交的一致（第一次交时锁定）
- [ ] note 四段、英文、无"this confirms / likely / the forecaster"之类；前 400 字符有数字、日期、机构
- [ ] 查 tracking/pots.csv：这个市场奖池在信号发布后有没有被领（有 → 很可能同一事实已交，改交下一个）
- [ ] 跑 entry-state、list --market、limits、claim（主会话做）

## 监视（全部是公开 GET，频率低）

| 时间（UTC） | 什么 | URL | 怎么判 |
|---|---|---|---|
| 每周一 ~11:30（11-30、12-07） | Focus 日度中位数 | `https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/odata/ExpectativaMercadoMensais?$top=40&$filter=Indicador eq 'IPCA' and DataReferencia eq '11/2026' and baseCalculo eq 0&$orderby=Data desc&$format=json` | 见发送规则 4 |
| 12-01 11:00 | IPC-S 11 月收官 | `https://portalibre.fgv.br/noticias`（列表里找 slug 含 `ipc-s` 和 `quarta-quadrissemana-de-novembro`） | 见发送规则 2；F≈0.30 时 X ≥ 0.45 才到 P 0.53（Yes）；No 要 F ≤ 0.24 且 X ≤ 0.25 才到 P ≤ 0.28 |
| 12-02 11:00 | IPC-S Capitais（7 个城市） | 同上 | 只作参考 |
| 12-02（Fipe 日历） | IPC-Fipe 11 月 | `https://www.fipe.org.br/IndicesConsulta-IPCUltimaQuadrissemana`（出现 Mes=11, Quadrissemana=4） | 相对 Q2 0.43：Q4 ≥ 0.55 偏 Yes，≤ 0.35 偏 No |
| 12-04（周五）ANP 更新 | 11-29–12-05 周油价 | ANP "últimas semanas pesquisadas" 页 | 只作参考，不交 |
| 12-07 11:00 | IGP-DI / IPC-DI 11 月 | portalibre | 应与 IPC-S 收官同值，不是新事实 |
| 12-08 11:00 | IPC-S 12 月第 1 期 | portalibre | 备选 |
| 12-09 | IPC-Fipe 12 月第 1 期 | Fipe JSON | 备选 |
| 不定 | FGV 黑五特别稿更新 | portalibre `release-especial-black-friday` 或新 slug | 半耐用品若出现约 −0.9 pp 的折扣 → 偏 No |

一键刷新：`python -I scripts/update_sources.py [--grid]`（在本目录运行；任何抓取失败打印 ERROR 并退出码 2，不会被当成"没变化"）。

## 脚本和文件

- `scripts/backtest.py`：只用 IPCA-15 的回测
- `scripts/nowcast.py`：加 IPC-Fipe 季
- `scripts/nowcast2.py`：各种特征组合（`--ipcs`、`--fipe_q4`、`--csv`）
- `scripts/focus_compare.py`：和 Focus 比，含滚动样本外
- `scripts/decision_grid.py`：发送规则用的概率格（`--focus --ipcs --fipe_q4`）
- `scripts/anp_weekly.py`：ANP 全国周均价
- `scripts/items.py`：IPCA / IPCA-15 分项贡献排序（在 sources/ 里运行）
- `scripts/update_sources.py`：监视刷新
- `sources/`：SIDRA（1737、3065、7060、7062）、SGS（189、191、193、433、7453、7478）、Focus（11 月和 2016 年起历史）、Fipe 季度（2005–2026）和日历、FGV 页面（IGP-M 11 月、IPC-S 第 2/3 期、IPCA-15 评论、黑五特别稿、发布日历）、ANP 周度 xlsx（9-06 至 11-28）。文件名带读取时间（UTC）。

## 局限

- IPC-S 收官 = IPC-Br（SGS 191）：用 2025-12、2026-01、02（更正后）、04、08、09、10 七个月的新闻数字和 SGS 对过，都相等；更早的月份没逐一核对。
- Focus "27 日快照"在历史上有时包含、有时不包含当月 IPCA-15（IPCA-15 发布日在 20–27 日间浮动），2026-11 的快照包含。
- 没有 IPC-S 周度历史（FGV Dados 要登录），所以没法用 IPC-S 第 2 期和 IPCA-15 窗口对齐做差分。
- 机票、食品下半月走势没有开市后的一手读数。

## 提交前检查（主会话做）

- [ ] entry-state
- [ ] list --market
- [ ] limits
- [ ] claim

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

## 2026-11-29 coverage (session B agent)

- P(Yes) ≈ 0.42，**SKIP**，不写稿。
- 2026-11-29 05:42 UTC 查 BCB Olinda（Focus 11 月 IPCA，baseCalculo 0）：最新一条仍是 2026-11-19 中位数 0.38，11-26/27 的数要 11-30 才出。开市后没有新的一手读数，模型（合并模型 0.43、自下而上 0.40、窗口卷积 0.49）都在 0.35–0.50。
- 按发送规则等 12-01 11:00 UTC IPC-S 收官、12-02 IPC-Fipe、11-30/12-07 Focus。
