# 日本 2026 年 7–9 月期 GDP 二次速报 年率 ≥ 0.0%

研究日期：2026-11-26（UTC）。用了 `engineering/research` skill（一手来源、带引用的笔记写进本目录）。原始资料在 `sources/`（文件名带 `retrieved20261126`）。脚本和输出：

| 文件 | 作用 |
|---|---|
| `fetch_history.py` | 从 ESRI 发布档案下载历次 1 次 / 2 次速报的实质季调水平表（`--all` 为 2016Q1–2026Q2 全部季度） |
| `revisions.py` → `analysis_output_revisions_20261126.txt`、`julsep_revisions_2003_2025.csv` | 2003–2025 年 7–9 月期 1 次→2 次速报修正（从水平值算年率） |
| `mof_parse.py` → `mof_capex_first_release.csv` | 解析财务省法人企业统计 42 期报道发表 PDF：首页季调设备投资、第 5 表不含软件设备投资水平、第 6 表在库 |
| `capex_model.py` → `analysis_output_capex_model_20261126.txt` | 旧模型：GDP 修正对"MOF 首页季调前期比 − ESRI 1 次设备投资前期比"回归（只作对照） |
| `ip_model.py` → `analysis_output_ip_model_20261126.txt`、`ip_model_backtest.csv`、`ip_model_grid.csv` | **主模型**：按 ESRI 公布的推计公式，把 MOF 数字换算成 2 次速报设备投资和 GDP 的修正，并做 29 季回测 |
| `fill_note.py` | 12 月 1 日用：读 MOF 新 PDF → 校验 → 跑模型 → 按发送规则和新鲜度门槛决定是否写 `note_final.txt` 和 MOF 第 1 页 + 第５表页的文本副本（输出到 `submissions/20261201_japan-gdp/`） |
| `review_preround.md` | 方法预审（2026-11-27，REVISE，10 条必须修改，已全部完成，见"选定提交"） |

所有脚本用 `python -I <脚本> "<本目录绝对路径>"` 运行（`fill_note.py` 的参数见文件头）。

## 市场信息（从 markets/latest.json 抄）

- 问题：Will Japan's ESRI second preliminary Jul-Sep 2026 real GDP (released 2026-12-08 08:50 JST) show q/q annualized growth ≥ 0.0% (seasonally adjusted)?
- 地址：0x55224cfb33522244ac64f969e5a38a5d4413fc23
- 类别 / tier：local_language / A，wave 1
- 证据截止 (evidenceCutoffAt, UTC)：2026-12-06T12:00:00.000Z；closesAt 2026-12-07T12:00:00.000Z
- 当前 yes 赔率：0.490848（快照）；判定奖池 19.60 / 20（主 agent 提供，2026-11-26 15:20 UTC）
- 裁决来源 (dataSources)：https://www.esri.cao.go.jp/en/sna/data/sokuhou/files/2026/toukei_2026.html ，https://www.esri.cao.go.jp/en/news/index.html
- 裁决标准原文：

> Resolution criteria:
> - "Yes, ≥ 0.0% annualized": Wins if the Japan ESRI second preliminary GDP estimate for July–September 2026, published strictly after 2026-11-24T09:41:22.780Z and at or before 2026-12-08T02:00:00Z, reports a quarter-on-quarter annualized real GDP growth rate (seasonally adjusted) of 0.0% or above.
> - "No, below 0.0% annualized": Wins if the Japan ESRI second preliminary GDP estimate for July–September 2026, published strictly after 2026-11-24T09:41:22.780Z and at or before 2026-12-08T02:00:00Z, reports a quarter-on-quarter annualized real GDP growth rate (seasonally adjusted) below 0.0%.
>
> Clarifications:
> - The measured figure is the seasonally adjusted, annualized quarter-on-quarter real GDP growth rate from the "Quarterly Estimates of GDP for Jul.–Sep. 2026 (The Second Preliminary Estimates)" release by Japan's Cabinet Office Economic and Social Research Institute (ESRI), scheduled for 2026-12-08 at 08:50 JST (2026-12-07T23:50:00Z). The settlement window's upper bound of 2026-12-08T02:00:00Z is after this scheduled release time.
>
> Corrected Nov 26, 2026: the end of the settlement window was moved from 2026-12-07T20:00:00Z to 2026-12-08T02:00:00Z so that it covers the time the official result is published. The on-chain metadata keeps the original text.

**舍入问题**：ESRI 公布一位小数。未舍入值在 [−0.05, 0) 时会印成 "−0.0"，标准没说 "−0.0" 算不算 "0.0% or above"。所以模型里同时给了 P(未舍入 ≥ −0.05) 和 P(未舍入 ≥ 0.00)，两者只差约 0.02。

## 提交前检查（按指示没跑任何 `npm run evidence`）

- [ ] `npm run evidence -- entry-state --market 0x55224cfb33522244ac64f969e5a38a5d4413fc23`
- [ ] `npm run evidence -- list --market 0x55224cfb33522244ac64f969e5a38a5d4413fc23`：重点看有没有人已经交了"法人企業統計 7–9 月"或"需要側推計値/仮置き"的计算
- [ ] `npm run evidence -- limits`
- [ ] `npm run evidence -- claim --market 0x55224cfb… --note "MOF Jul-Sep 2026 capex ex-software vs ESRI 1st-prelim demand-side placeholder 13.12%"`

## 来源清单

| # | 内容 | 链接 | 发布 | 读取 | 本地副本 |
|---|---|---|---|---|---|
| S1 | ESRI 2026 年发布档案（裁决来源之一） | https://www.esri.cao.go.jp/en/sna/data/sokuhou/files/2026/toukei_2026.html | 2026-11-16 更新 | 2026-11-26 | `sources/esri_toukei_2026_en_*.html` |
| S2 | 7–9 月期 1 次速报 实质季调水平 / 前期比 / 年率 / 寄与度 CSV | https://www.esri.cao.go.jp/jp/sna/data/data_list/sokuhou/files/2026/qe263/tables/gaku-jk2631.csv（同目录 ritu-、nritu-、kiyo-） | 2026-11-16 | 2026-11-26 | `sources/qe263_*.csv` |
| S3 | 1 次速报 需要側・供給側・共通推計項目（jkksuikei.csv） | https://www.esri.cao.go.jp/jp/sna/data/data_list/sokuhou/files/2026/qe263/tables/jkksuikei.csv | 2026-11-16 | 2026-11-26 | `sources/jkk/jkksuikei_2026_qe263_*.csv`；2019–2026 历次 61 个文件同目录 |
| S4 | ESRI 公表予定：2 次速报和 2025 年度年次推計（支出側系列等）同在 2026-12-08 08:50 | https://www.esri.cao.go.jp/jp/sna/kouhyou/kouhyou_top.html | — | 2026-11-26 | `sources/esri_kouhyou_top_*.html` |
| S5 | ESRI「2026 年７－９月期 2 次速報値に係る利用上の注意」 | https://www.esri.cao.go.jp/jp/sna/data/reference1/siryou/2026/pdf/announce_20261126.pdf | **2026-11-26** | 2026-11-26 | `sources/esri_announce_20261126_*.pdf` |
| S6 | ESRI「7－9 月期 1 次速報値における推計方法の変更等」 | https://www.esri.cao.go.jp/jp/sna/data/reference1/siryou/2026/pdf/announce_20261027.pdf | 2026-10-27 | 2026-11-26 | `sources/esri_announce_20261027_*.pdf` |
| S7 | ESRI QE 推計手法解説書 2020 年基準版（2026-11-26 改訂） | https://www.esri.cao.go.jp/jp/sna/data/reference1/pdf/kaisetsu_q_20261126.pdf | 2026-11-26 | 2026-11-26 | `sources/esri_kaisetsu_q_20261126_*.pdf` |
| S8 | ESRI「2025 年度年次推計に係る利用上の注意」 | https://www.esri.cao.go.jp/jp/sna/data/data_list/kakuhou/files/2025/sankou/pdf/tyui2025.pdf | 2026-11-26 | 2026-11-26 | `sources/esri_tyui2025_*.pdf` |
| S9 | MOF 法人企業統計 公表予定：7–9 月期 **2026-12-01（火）8:50** | https://www.mof.go.jp/pri/reference/ssc/results/release_info.htm | 更新 2026-09-01 | 2026-11-26 | `sources/mof_ssc_release_info_*.html` |
| S10 | MOF 法人企業统计 2016Q1–2026Q2 报道发表 PDF（42 期） | https://www.mof.go.jp/pri/reference/ssc/results/r8.4-6.pdf 等（列表见 update.htm） | 各期 | 2026-11-26 | `sources/mof/` |
| S11 | MLIT 建設総合統計 2026 年 7、8、9 月分概要 | https://www.mlit.go.jp/report/press/joho04_hh_001402.html（9 月分，2026-11-17） | 2026-09-17 / 10-20 / 11-17 | 2026-11-26 | `sources/mlit/` |
| S12 | ESRI 2003–2025 年 7–9 月期和 2016–2026 年各季 1 次 / 2 次速报 gaku-jk CSV | URL 列表 `sources/history/urls.txt` | 各期 | 2026-11-26 | `sources/history/`（111 个） |
| S13 | 第一生命经济研究所 新家義貴《2026年7-9月期GDP（１次速報値）》 | https://www.dlri.co.jp/report/macro/678218.html | 2026-11-16 | 2026-11-26 | 未存（WebFetch 摘要） |

## 关键数据（全部来自上表）

- **1 次速报**（S2，2026-11-16）：实质 GDP 季调水平 4–6 月 599,598.8 → 7–9 月 599,455.9（10 亿 2020 年连锁日元），前期比 −0.024%，年率 **−0.095%**（印 −0.1）。设备投资 +1.65% q/q，民间消费 −0.27%，公共投资 −1.07%，民间在库寄与 +0.01 pt，公的在库寄与 +0.36 pt（国家备蓄原油抽取放缓），净出口寄与 −0.6 pt。
- **设备投资 +1.6% 的一部分是 R&D 回弹**（S13 原文："４-６月期には特許権の海外譲渡に伴う研究開発投資の減少という特殊要因により押し下げられていたが、７-９月期にはその影響が剥落した"，即"4–6 月期被专利权对外转让导致的研发投资减少压低，7–9 月期该影响消失"）。jkksuikei（S3）里共通推計項目（含 R&D、软件）4–6 月 12,212.2 → 7–9 月 13,182.4（+7.9%，名目原系列）。**所以不能拿 MOF 首页的季调设备投资直接和 ESRI 的 +1.6% 比**：MOF 不含 R&D。
- **ESRI 推计方法**（S7 第 3 节"民間企業設備"，原文）：
  - "需要側推計値は、２次QE以降で作成する。民間非金融法人企業分及び民間金融機関分については『法人季報』…速報の延長推計は補助系列の前期比を用いる"（需求侧估计值从 2 次速报起才编制；用法人季报做辅助系列，速报期按辅助系列的前期比外推）。
  - "民間企業設備統合値 ＝ k·Ip + (1−k)(It−Ig)…ウェイト k ＝0.4901"（并行推计项目 = 0.4901 × 需求侧 + 0.5099 × 供给侧，占设备投资约 6 成；另约 4 成是共通推计项目：R&D、软件等）。
  - "１次QEでは、需要側推計値は作成できないが、その季節調整済前期比…が供給側推計値のトレンドサイクル成分…増減率と同じであると仮定して需要側推計値を作り"（1 次速报假定需求侧的季调前期比等于供给侧趋势循环成分的增速，做一个占位值）。
  - 民间在库：原材料、仕掛品"１次QEではARIMAモデルによる推計値を使用"，2 次用四半期別法人企業統計。公共投资：1 次速报缺"建設総合統計"第 3 个月，用公共工事前払金保証統計回归外推。
- **1 次速报的需求侧占位值**（S3）：Ip 4–6 月 18,478.2 → 7–9 月 20,902.7（10 亿日元，名目原系列，含可抵扣消费税），**原系列增速 13.12%**；供给侧 23,668.3；共通 13,182.4。三者按公式合计 35,495.3，与 ESRI 名目原系列设备投资 32,724.2 的比值 0.922（4–6 月同为 0.922，消费税口径差，比例稳定，不影响百分比计算）。
- **MOF 4–6 月期**（S10 r8.4-6.pdf 第 5 表）：全产业（除金融保险）不含软件设备投资 115,141 亿日元（1–3 月 165,662），7–9 月 2025 年为 122,225。最近 4 季不含软件同比：2025Q3 +2.85%，Q4 +7.32%，2026Q1 −1.39%，Q2 +3.64%（平均 +3.1%）。
- **公布时间**：MOF 7–9 月期 2026-12-01 08:50 JST = **2026-11-30 23:50 UTC**（S9）；按往年命名，PDF 应为 https://www.mof.go.jp/pri/reference/ssc/results/r8.7-9.pdf（2026-11-26 仍 404）。ESRI 2 次速报 2026-12-08 08:50 JST，同时反映 2025 年度年次推計（S4、S5）。
- **S5（今天发布）其他内容**：7–9 月期 R&D 出货额（市场生产者）从 1 次速报时的 5.0 兆日元（同比 +5.3%）改为 5.1 兆（+5.4%），4–6 月 4.9 → 5.0（+5.3% 不变）；季调异常值处理沿用 99% 信赖区间。对 7–9 月期前期比影响约 +0.003 pt，可忽略。

## 计算结果

### 1. 历年 7–9 月期 1 次 → 2 次修正（`revisions.py`，ESRI 自己的水平值）

需要的修正：+0.095 pt（到 0.00）或 +0.045 pt（到 −0.05）。两种门槛下计数相同：

| 样本 | n | 上修次数 | 修正 ≥ +0.095 | 均值 | 中位数 |
|---|---|---|---|---|---|
| 2003–2025 | 23 | 8 | 7 | −0.30 | −0.54 |
| 去掉基准年改定（2005、2011、2016、2020、2025） | 18 | 7 | 6 | −0.33 | −0.39 |
| 2010–2025 | 16 | 8 | 7 | +0.12 | −0.11 |
| 2016–2025 | 10 | 5 | 5 | +0.10 | −0.10 |

核对：由水平值算出的年率和 ESRI 公布的一位小数一致（如 2025：−1.76→−2.31，公布 −1.8→−2.3；2019：0.24→1.80，公布 0.2→1.8）。结论：长样本略偏 No，近 10 年五五开，不够硬，不单独交。

### 2. 机制模型（`ip_model.py`，主模型）

回测 29 季（2019Q2–2026Q2，MOF 首页从 2019Q2 起含软件，第 5 表括号内数字一直是不含软件）：
- ESRI 2 次速报里需求侧 Ip 的原系列增速 − MOF 不含软件原系列增速：中位数 **−0.06 pt**，17/29 季在 ±1 pt 内（最大偏差 2020Q1 −8.3）。说明"Ip 按 MOF 增速外推"在数据上成立。
- 机械设备投资修正 = 0.4901 × Ip_Q2 × (MOF 增速 − 占位增速) / 设备投资合计；与实际修正同号 22/29，实际 = −0.05 + 0.62 × 机械（R² 0.76）。
- 换算到 GDP（× 设备投资占实质 GDP 份额 0.1835 × 4）：实际 = a + b × 机械，b = 0.39（全部 29 季，R² 0.24）、0.54（去 2020）、0.87（机械值 |≤1.2| 的 25 季）；残差 SD 0.75；同号 22/29。GDP 层面弱，是因为在库、公共投资、年次推计也在动（"其他修正"均值 +0.14，SD 0.96；7–9 月期 RMS 0.77）。
- 2026Q3：每 1 pt MOF 增速 ≈ 0.187 pt 年率（机械值）。

**盈亏平衡（预测年率 = −0.05）**：MOF 7–9 月期不含软件设备投资 Q3/Q2 增速 M1 11.35%、M1b 12.05%、M1c 12.37%、M2 13.36%，即水平 **128,210–130,527 亿日元**，相当于同比 +4.9% 至 +6.8%（对 122,225）。

现行发送规则（2026-11-27 按预审第 5 条和主会话改定，见"选定提交"）下的区间，`fill_note.decide()` 以 100 亿日元步长扫描：

| MOF 7–9 月期水平（亿日元） | 增速 | 4 个模型的值 | 结果 |
|---|---|---|---|
| ≤ 123,500 | ≤ 7.3% | M1、M1b、M1c、M2 的 P(≥−0.05) 全部 ≤ 0.35（123,500 时 M1 0.349） | SEND No |
| 123,600–137,100 | 7.4%–19.1% | 不满足任一条件 | DO NOT SEND |
| ≥ 137,200 | ≥ 19.2% | 4 个模型 P(≥0.00) 全部 ≥ 0.75（137,200 时 M1 0.751） | SEND Yes（历史 7–9 月期最高 15.1%） |

参考点：122,000（+5.96%）预测年率 M1 −0.44、M1b −0.66、M1c −1.09、M2 −1.44；完整网格见 `ip_model_grid.csv`。预审估计：PASS-No 区间约 15% 的可能，其余多数是不交。

历年 7–9 月期对照（MOF 实际 vs ESRI 占位）：2019 13.30 vs 10.25；2020 11.82 vs 11.90；2021 10.29 vs 11.98；2022 15.11 vs 14.23；2023 12.18 vs 12.38；2024 12.55 vs 12.47；2025 10.02 vs 12.44。今年占位 13.12% 是 2019 年以来第二高（仅次于 2022）。MOF 7–9 月期增速超过 13.36% 的 1/7 年，超过 12.05% 的 4/7 年。

### 3. 旧模型对照（`capex_model.py`）

用 MOF 首页季调前期比（含软件）− ESRI 1 次设备投资前期比回归 GDP 修正（42 季，R² 0.25）：盈亏平衡 MOF 首页季调 +1.0% 至 +1.9%。**今年不可靠**：ESRI 的 +1.6% 含 R&D 回弹，MOF 不含 R&D，这个模型会系统性偏向"下修"。只作对照，不进 note。

### 4. 没用上的线索

- MOF 在库（第 6 表仕掛品 + 原材料 同比增减）对 ESRI 在库修正没有解释力（29 季 R² ≈ 0.00），不进模型。
- MLIT 建設総合統計（S11）：公共出来高同比 7 月 +2.2%、8 月 +2.6%、9 月 +3.1%（2026-11-17 公布，晚于 1 次速报一天）；9 月/（7+8 月）比 0.551，去年同期 0.547。ESRI 的外推值没公布，方向和幅度都不确定，估计对年率影响在 ±0.05 pt 量级，不交。
- 年次推計（2025 年度）和季调重估：事先无法得知。

## 候选事实

1. **【选定，Phase 2，12 月 1 日】MOF 7–9 月期不含软件设备投资原系列增速 vs ESRI 1 次速报需求侧占位 13.12%，按 ESRI 公式换算 2 次速报 GDP。** 原始出处：MOF r8.7-9.pdf 第 5 表 + ESRI jkksuikei.csv + 推计手法解说书。方向待定（规则见下）。新颖度：MOF 数字当天见报，但见报的是首页"含软件同比"；占位值藏在 jkksuikei.csv 参考表里，换算要公式和 29 季回测。**风险**：三菱总研（MRI）、大和总研在 MOF 公布当天或次日发同类测算（WebSearch 摘要，原文未打开：MRI https://www.mri.co.jp/knowledge/insight/dep/2026/i5inlu000003zfgw-att/dep20260602.pdf 称 2026 年 1–3 月期"GDP設備投資の需要側推計値は1次速報時点の仮置き値から下振れると試算"；大和总研对 2025 年 10–12 月期有同类测算），所以**必须在 MOF 公布后 1 小时内交，最晚 03:00 UTC**（预审：1 小时内 D1 8，1–3 小时 7.5，智库预测上线或过 03:00 后 ≤ 6），先 `list --market` 看有没有人交过。
2. **【现在可交，不建议】占位值 13.12% 与盈亏平衡**：要 Yes，MOF 7–9 月期不含软件设备投资同比需 +4.9% 至 +6.8%，最近 4 季平均 +3.1%；历年 7–9 月期 MOF 增速超过 12.05% 的 4/7 年。方向偏 No 但弱（P 约 0.40–0.45），而且会在 12 月 1 日决定性数据出来前锁定方向，违反"一个市场一个方向"时被动。不交。
3. **【不交】历年 7–9 月期修正基率**（计算 1）：近 10 年 5/10，信息量小。
4. **【不交】S5 里 R&D 出货额 5.0 → 5.1 兆**：影响约 +0.003 pt。
5. **【不交】9 月建設総合統計**：方向不确定。

## 选定提交：发送规则、检查清单、命令（2026-11-27 按预审改定）

预审 `review_preround.md` 结论 REVISE，10 条必须修改已全部完成（逐条见本节末）。主会话决定：**只在 PASS 区间自动发，没有任何"问用户"分支**（发布时用户可能在睡觉）。

### 规则（`fill_note.decide()`）

- SEND No：M1、M1b、M1c、M2 四个模型的 P(未舍入 ≥ −0.05) 全部 ≤ 0.35 → MOF 7–9 月期不含软件水平 **≤ 123,500 亿日元**（增速 ≤ 7.3%）
- SEND Yes：四个模型的 P(未舍入 ≥ 0.00) 全部 ≥ 0.75 → **≥ 137,200**（增速 ≥ 19.2%）
- 其余一律 DO NOT SEND，只把读数记进本笔记。

### 脚本的硬性检查（任一不过 = DO NOT SEND）

首页日期 2026-12-01；标题 令和8年7-9月期（正则接受 -、－、ー、～、〜、~、–、‐）；第５表 4～6 列 = 115,141（差 ≤ 0.5% 时用印出值并警告）；`--level`（手抄的第５表 7～9 括号数）= 解析值；由水平算的同比 = 第５表 7～9 列括号里印的同比（±0.05 pt，29 期历史 PDF 全部通过）；7–9 对 4–6 增速在 0–25%；读取时间在 [2026-11-30 23:50, 2026-12-01 03:00) UTC；奖池比 23:45 基线掉 < 1.0；`--thinktank none`；note 和副本不含 nan（按单词匹配，Finance 不算）、{、}、TEMPLATE；note ≤ 8,000 字符；pdftotext 副本非空；输出目录里已有 note_final 或副本时拒绝（`--overwrite` 才覆盖）；模拟模式拒绝写进 submissions/。脚本会打印第５表所在页码。

### 交 3 项

1. note：`submissions/20261201_japan-gdp/note_final.txt` 全文（约 5,200 字符）
2. `links[] = https://www.mof.go.jp/pri/reference/ssc/results/r8.7-9.pdf`
3. 文件：`submissions/20261201_japan-gdp/mof_r8_7-9_extract_p1_p<页>.txt`：MOF PDF 第 1 页和第５表那页的 pdftotext（`-table`）文本。文件头写"出典：財務省「四半期別法人企業統計調査（令和8年7-9月期）」1・<页>頁のテキストを抽出"、PDL1.0、URL、读取时间 UTC、PDF 的 SHA-256、页码。不用 pypdf 解密重组页面。回测 CSV（`ip_model_backtest.csv`）只留本地。

**副本的退路**：本机 pdftotext（xpdf 4.00，`C:\Program Files\Git\mingw64\bin\pdftotext.exe`）已在 2026-04–06 月期和 2025-07–09 月期真实 PDF 上测通（AES 加密的 PDF 也能抽文本，副本 182 行，含第５表全産業行和括号行）。如果当天 pdftotext 报错或抽不出字，脚本会停（"text copy failed"）。这时不装任何东西，改用截图：用自带浏览器（`anthropic-skills:built-in-browser` 或 `anthropic-skills:chrome-browser`）打开 PDF URL，分别截第 1 页和第５表那页，截图里要能看见地址栏 URL；文件名写 `mof_r8_7-9_p1_<UTC 时间>.png`、`mof_r8_7-9_p7_<UTC 时间>.png`。只能附 1 个文件，所以附第５表那页（含全産業括号行和注３），note 里写明"screenshot of page 7, taken <UTC>"，第 1 页的日期和标题写进 note 正文。然后手动把 note 里 "The attached TXT is a pdftotext extract…" 一句改成截图说明，再过一遍第 8 步检查。

### 12 月 1 日发送前检查清单（UTC）

1. **22:50–23:40**：读 competition.md 末尾 changelog；`npm run evidence -- entry-state --market 0x55224cfb33522244ac64f969e5a38a5d4413fc23`（canSubmit、本账户剩 3 次）；`list --market …` 为空（或没有人交过法人企業統計 / 需要側推計値的计算）；`limits`；`claim --market … --note "MOF Jul-Sep 2026 capex ex-software vs ESRI 1st-prelim demand-side placeholder 13.12%"`；结果记进本笔记。
2. **23:45**：再读 entry-state，记奖池基线（11-26 16:00 时 19.599806）。
3. **防误发**：`submissions/20261201_japan-gdp/` 应为空或不存在；模板只在 `submissions/20261126_japan-gdp/note_TEMPLATE_DO_NOT_SEND.txt`，不要附。
4. **23:50 起**每 1–2 分钟查 https://www.mof.go.jp/pri/reference/ssc/results/r8.7-9.pdf （404 → 200）或 https://www.mof.go.jp/pri/reference/ssc/update.htm 的新链接。下载到一个新建的空目录，例如 `research/20261206_japan-gdp/sources/mof_20261201/mof_ssc_r8.7-9_retrieved20261201.pdf`，记读取时间 UTC。
5. **肉眼核对**：用 `--parse-only` 打印第５表全産業括号行，与 PDF 页面（浏览器里看）逐字对：4～6 是 (115,141) (3.6)，7～9 是本期数和同比。把 7～9 的数抄进 `--level`。
   ```
   python -I "c:\maven\Trading\Evidence Mining\dephi_agent\research\20261206_japan-gdp\fill_note.py" --parse-only "<pdf>"
   ```
6. **新鲜度**：再读 entry-state 的奖池（`--pot-now`）；搜"法人企業統計 2次QE予測 2026年7-9月期"（大和、ニッセイ、第一生命、三菱总研、三菱 UFJ）和时事社、路透头条，只用来判断，有任何 2 次速报预测上线就不交；没有就写 `--thinktank none`。
7. **运行**：
   ```
   python -I "c:\maven\Trading\Evidence Mining\dephi_agent\research\20261206_japan-gdp\fill_note.py" --mof-pdf "<pdf>" --level <第５表7～9括号数> --read-utc "2026-12-01 HH:MM" --pot-baseline <23:45 奖池> --pot-now <现在奖池> --thinktank none
   ```
   输出 `SEND NO` / `SEND YES` 才继续；`DO NOT SEND` 就停，把读数和原因记进本笔记。
8. **检查 note**：≤ 8,000 字符；四段齐全；数字与 TXT 副本逐一对上；没有对 judge 说话的句子。
9. **00:50 前提交（最晚 03:00）**：
   ```
   npm run evidence -- submit --market 0x55224cfb33522244ac64f969e5a38a5d4413fc23 --note-file "<…\submissions\20261201_japan-gdp\note_final.txt>" --link https://www.mof.go.jp/pri/reference/ssc/results/r8.7-9.pdf --file "<…\submissions\20261201_japan-gdp\mof_r8_7-9_extract_p1_p7.txt>"
   ```
   （参数名与 `gensyn-delphi-skills/reference/competition.md` 第 76 行一致；交后确认 links 1 个、files 1 个。）
10. **交后**：`result --wait`，结果写进本笔记"结果"表、`docs/review-calibration.md` 和报告。

### 预审 10 条完成情况

1. 3 项 = note + MOF 链接 + MOF 文本副本（`make_copy()`，带出处头），CSV 只留本地 —— 完成，真实 PDF 测通。
2. note 逐字引用第５表 4～6、7～9 括号值（带页码）、注３原句、jkksuikei.csv 两行原文和列名、消费税脚注 —— 完成（数值从当天 PDF 和本地 CSV 读出，不手填）。
3. 占位值改成"按供给侧趋势假定的占位值，2 次速报用法人季报重建"，引用 "１次QEでは、需要側推計値は作成できないが…と仮定して"，"which lowers" 改成 "under ESRI's documented method, lowers" —— 完成。
4. 第 1 段先讲"MOF 不含软件增速 x% 对占位 13.12%"，含软件季调头条只留一个括号并注明不是 ESRI 输入 —— 完成。
5. 规则收紧：No 四模型含 M1 ≤ 0.35；Yes 改用 p_0 四模型 ≥ 0.75；其余不交 —— 完成，边界 123,500 / 137,200 与预审一致。
6. 防错校验（同比对印出值、0–25%、打印页码、禁止 nan/{/TEMPLATE、标题正则加 〜 – ‐、括号行在 k+1 到 k+4 行内找）—— 完成；同比校验在 29 期历史 PDF 上 0 误报。
7. 稳健回测一句 + 8 季内联表 —— 完成（由回测数据自动生成：8/8 同号，负向 5/5，中位 0.43 倍；预审写 0.42，差异是舍入）。
8. −0.05 门槛解释 + 同时给 P(≥0.00) —— 完成。
9. 输出改到 `submissions/20261201_japan-gdp/`；模板改名 `submissions/20261126_japan-gdp/note_TEMPLATE_DO_NOT_SEND.txt`（旧 note.txt 已删）—— 完成。
10. 新鲜度门槛写进脚本：读取时间窗、奖池掉幅、`--thinktank none` —— 完成。

### 脚本测试（2026-11-27，输出在 scratchpad，测完已删）

- `--parse-only` 真实 2026 年 4–6 月期 PDF：标题 令和8年4-6月期、日期 2026-09-01、第５表在第 7 页、括号行 (111,098)…(115,141) (3.6)、算出同比 3.639 对印出 3.6；文本副本 16,417 字符，无禁止字符串。2025 年 7–9 月期 PDF 同样通过（2.853 对 2.9）。
- 真实 4–6 月期 PDF 走发送模式：拒绝（日期、标题、4–6 月水平、增速 −30.5% 四条）。
- 模拟：122,000 → SEND NO（note 5,214 字符）；124,000 → DO NOT SEND；130,000 → DO NOT SEND；138,000 → SEND YES。
- 必须拒绝的情况全部拒绝：`--level` 与解析值不符；读取时间 03:05；首页季调值为 nan（note 含 nan）；印出同比不符；奖池掉 1.1；没给 `--thinktank none`。
- 测试中发现并修好一个漏洞：模拟模式写进 submissions/ 的保护因盘符大小写（c: / C:）失效，曾在 `submissions/20261201_japan-gdp/` 写出一个模拟 note，已立即删除该文件和目录，改用 `os.path.normcase` 后三种路径写法都拒绝。

## 我的概率（MOF 公布前）

P(印出 ≥ 0.0) ≈ **0.42**。依据：(1) 1 次速报只差 0.095 pt，方向基本由修正决定；(2) 盈亏平衡要 MOF 不含软件同比 +4.9% 至 +6.8%，最近 4 季平均 +3.1%，按同比外推 Q3/Q2 约 9.4%，按历年季节比中位数约 12.2%，两种都在盈亏平衡附近或以下；(3) 历年 7–9 月期修正长样本均值 −0.30，近 10 年 +0.10；(4) 9 月公共工程略强（小幅上修可能）。MOF 出来后按上表更新。

## 风险

- 年次推計（2025 年度）会改 2025 年度水平和季调因子，7–9 月期前期比可能因此变动 ±0.5 pt 以上；模型的"其他修正"SD 0.77–0.97 已经包含历年 12 月的这部分，但今年无法单独估计。
- MOF 2026-06-30 公告改了欠测值补完方法（法人企業統計首页 https://www.mof.go.jp/pri/reference/ssc/index.htm 更新信息"法人企業統計調査における欠測値の補完方法の改善について"，PDF 未读），7–9 月期与 4–6 月期可比性略有风险；4–6 月期和 1–3 月期回测偏差分别为 +0.25、+0.97 pt，没看到明显断层。
- 29 季样本小；2020 年疫情季影响斜率。预审指出：M2 只用机械值的 RMSE 0.965，比"预测为 0"的 0.850 还差；正截距主要来自 2019、2020；7–9 月期 ESRI 需求侧增速比 MOF 平均高 +0.58 pt（偏 Yes，模型没计入）。所以规则要求 4 个模型（含最保守的 M1）一致，只在 PASS 区间发。
- 同类测算会在 MOF 公布当天出现在 MRI / 大和报告里；晚交会被判 duplicate 或零奖励。
- 舍入："−0.0" 是否算 Yes 未明。

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

教训：

## 服务产业动态调查 9 月（2026-11-27）

研究时间 2026-11-27 05:20–05:50 UTC（研究 agent，用 `engineering/research` skill 的做法：一手来源、带出处）。结论先说：**9 月实数和 ESRI 1 次速报的外推值几乎一样，这条渠道对 2 次速报的影响接近 0（家计消费部分约 +0.01 pp 年率，加上软件投资部分合计约 +0.1 pp），回测关系也弱。不写 note，不交。**

### 来源（读取时间均为 2026-11-27 UTC）

| # | 内容 | 链接 | 发布 | 读取 | 本地副本 `sources/mbss/` |
|---|---|---|---|---|---|
| V1 | 总务省统计局《サービス産業動態統計調査 2026年９月分（速報）》概要 | https://www.stat.go.jp/data/mbss/kekka/pdf/m202609rprt.pdf | 2026-11-24（Last-Modified 2026-11-23 23:31:04 GMT = 08:31 JST） | 05:27 | `m202609rprt_retrieved20261127.pdf`（sha256 前 16 位 7dc29c6b3c5ed7aa），文本 `m202609rprt_pdftotext_layout.txt` |
| V2 | 同上 详细结果（表３ 中分类、时系列第１表） | https://www.stat.go.jp/data/mbss/kekka/pdf/m202609.pdf | 同上（23:31:03 GMT） | 05:27 | `m202609_retrieved20261127.pdf`（f75042bb5bc62823） |
| V3 | e-Stat ＜時系列＞第１表 事業活動の産業（中分類）別売上金額，2026 年 9 月速报版 / 8 月速报版（= 1 次速报时 ESRI 能拿到的版本） | https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040529846&fileKind=4 ；8 月版 statInfId=000040518944 | 2026-11-24 / 2026-10 | 05:35 | `estat_mbss_202609_timeseries_t1_*.xlsx`、`estat_mbss_202608_timeseries_t1_*.xlsx`（另有 2025-08、2025-09 版） |
| V4 | 旧调查《サービス産業動向調査》时系列第１表 2024 年 9 月速报版（2014–2024 月度同比） | https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040226289&fileKind=4 | 2024-11 | 05:33 | `history/estat_mssi_202409_timeseries_t1_*.xlsx`（2015–2023 各年 9 月版是 .xls，本机没有 xls 读取库，没用） |
| V5 | ESRI QE 推計手法解説書（2026-11-26 版），笔记 S7 | https://www.esri.cao.go.jp/jp/sna/data/reference1/pdf/kaisetsu_q_20261126.pdf | 2026-11-26 | 本地 | `../esri_kaisetsu_q_20261126_retrieved20261126.pdf` |
| V6 | 观光厅 宿泊旅行統計 2026 年 9 月第 1 次速报（只核对了 ESRI 对宿泊业用的 G 法资料存在，没算出同比） | https://www.mlit.go.jp/kankocho/content/002028774.xlsx | 2026-10 末 | 05:41 | `kankocho_shukuhaku_202609_1st_retrieved20261127.xlsx` |

V1 原文："９月の月間売上高は、40.6兆円。前年同月比4.1％の増加"；13 个月同比 2025-09 起：8.3 5.9 5.4 7.5 5.6 4.6 5.7 4.8 3.6 5.0 5.0 3.6 4.1。报告开头："ＧＤＰの四半期別速報（ＱＥ）を始めとする各種経済指標の精度向上等に資することを目的として"。V3 两个版本里 7 月 +5.0%、8 月 +3.6% 完全相同（速报值在确报前不改）。

### ESRI 怎么用这份调查（V5 原文）

1. **进入哪个需求项目**：主要是**家计最终消费里的服务**和**软件投资**。
   - 家计消费分三块（第Ⅱ章 1.(1)）："並行推計項目（…約４割）"、"共通推計項目（同約５割）"、"財貨・サービスの販売"。共通推計项目里除住宅租金、医疗介护、水电外，"表１で共通推計項目となっている項目で上記以外のものについては、「Ⅰ.供給側推計の方法」で得られる品目別の推計値を用いる"。家计调查里的"外食…宿泊料…理髪料"等不进并行推计（补足说明），即餐饮、住宿、理美容等服务走供给侧。
   - 供给侧（第Ⅰ章）：91 品目出货额按"補助系列の前期比で延長推計"，再乘"国内家計最終消費支出配分比率"。参考５：61 废弃物、66 道路运输、67 水运、69 其他运输、71 宿泊、72 饮食、73 通信、74 放送、75 互联网附随、76 信息服务、79、82 广告、83 物品租赁、84 其他对事业所服务、85 教育、87 汽车整备、89 娱乐、90 其他对个人服务的基础统计都是『サービス産業動態統計』，公表时期"速報（翌々月下旬）"。**医疗・福祉不用这份调查**（注2："医療･福祉は、共通推計項目として需要側で推計"）。
   - 软件（第Ⅱ章 3.(2)(b)）：受注型、游戏、组込み、パッケージ软件"それぞれ『サービス産業動態統計』の「受託開発ソフトウェア業」、「ゲームソフトウェア業」及び「その他のソフトウェア業」の売上高を補助系列として分割・延長推計"，进民间企业设备的**共通推計項目**（不是 MOF 渠道管的需求侧 Ip）。这些细分类是未公开的调查票集计（注４）。
2. **1 次速报的占位方法**（参考５"基本的な欠落月補外方法"）：大多数服务业是 **A："最初の１か月又は２か月の前年同月比を欠落月の前年同期の伸びとして補外推計"**，即 9 月 = 去年 9 月 ×（7+8 月合计同比）。鉄道、宿泊、飲食、娱乐、航空用 **G："業界資料等…の前年同月比等を欠落月の伸びとして補外推計"**（JR 各社、宿泊旅行統計、日本フードサービス協会外食产业数据等）。2 次速报换成 11-24 公布的 9 月速报实数。

### 2026 年 7–9 月的计算（`services_model.py` → `analysis_output_services_20261127.txt`）

- サービス産業計：7+8 月合计同比 **+4.304%**，9 月实际 **+4.1%** → 9 月比 A 法占位低 79.5 bn 日元，= Q3 销售额（116,323 bn）的 **−0.068%**。
- 按 ESRI 家计配分比率加权、只算 A 法行业：**+3.1 bn 日元**（各行业正负抵消：78 洗濯理美容 +8.8、39 信息服务 +16.5、79 其他生活关联 −8.0、44 道路货物 −7.1、89 汽车整备 −4.7…），= 1 次速报名目家计消费 86,943.6 bn 的 +0.004%，GDP 年率约 **+0.007 pp**。
- G 法行业（如果当作 A 法）：+17.4 bn，约 +0.04 pp，主要是宿泊业（9 月 +11.4% 对 7–8 月 +4.86%）。ESRI 实际用的是观光厅等行业资料，真实偏差无法从公开数据算出，上限约 ±0.06 pp。
- 软件投资（代理：信息服务业 39 号，9 月 +8.3% 对 7–8 月 +5.84%，× 76 品目 GFCF 配分 0.4893）：**+45.1 bn ≈ +0.11 pp 年率**。但 ESRI 用的是未公开的"受託開発ソフトウェア業"等细分类，39 号还含配分为 0 的情报处理・提供服务，系数可能在 0.3–0.6 之间，只能当粗估。
- 合计（家计 A + 软件）约 +48 bn ≈ **+0.1 pp 年率**，同 1 次速报离 0.0 的差距（+0.095 pp）同一量级，但远小于历年"其他修正"的 SD 0.77–0.97 pp。

### 回测（`services_backtest.csv`，2015Q1–2026Q2，每季 3 个月份同比）

调查数据版本：2024Q3 及以前用 2024-09 版（早年是确报、经标本交替调整的值，不是当时的速报值），之后用 2026-09 版。修正值来自笔记已有的 `sources/history`（实质季调）和 `sources/jkk`（家计共通推計项目，名目原系列，2019 起）。

| X（第 3 个月意外） | Y | 样本 | n | 相关 | 同号 |
|---|---|---|---|---|---|
| サービス産業計（% of Q） | 民间消费 q/q 修正 | 全部季度 | 43 | +0.20 | 29/43 |
| 同上 | 同上 | 去掉 2020–21 | 35 | +0.45 | 25/35 |
| 同上 | 同上 | 只 7–9 月期 | 11 | +0.51 | 8/11 |
| 同上 | 家计共通推計项目 q/q 变化的修正（bn） | 全部 | 30 | +0.53 | 22/30 |
| 同上 | 同上 | 只 7–9 月期 | 7 | +0.86 | 6/7 |
| 家计加权 A 法 | 家计共通推計项目修正 | 全部 | 30 | +0.48 | 19/30 |
| 家计加权 A 法 | 实质 GDP 年率修正 | 全部 | 43 | −0.06 | 21/43 |
| サービス産業計 | 实质 GDP 年率修正 | 全部 | 43 | +0.07 | 24/43 |
| 信息服务 39 × 0.4893 | 设备投资共通推計项目修正 | 2019Q1–2026Q2 | 30 | +0.30 | 20/30 |

读法：机制存在（意外和家计共通推計项目的修正相关 0.5 左右），但到 GDP 年率层面没有预测力（相关 ≈ 0）。2026Q3 的意外本身又接近 0（−0.07%，历年 7–9 月期绝对值中位数约 0.4%），所以这条渠道今年基本不动。

### 和设备投资渠道的关系、对概率的影响

- 方向：中性到微弱偏 Yes（+0.0 至 +0.15 pp）。不改变我的 P(Yes) ≈ 0.42，至多 +0.01–0.02。
- 软件那一块属于设备投资的共通推計项目，与 MOF 渠道（需求侧 Ip）可加，但 `ip_model.py` 的"其他修正"均值已经包含历年软件修正，今年这一项比平常略偏上，量级 0.1 pp，不足以改动 `fill_note.decide()` 的边界（边界由 4 个模型一致决定，余量远大于 0.1 pp）。不改脚本。
- **冲突风险**：若 12-01 MOF 读数落在 SEND No 区间，而此前交了这条"偏 Yes"的服务业事实，就违反"一个市场只押一个方向"。这是不交的第二个理由。

### 新颖度检查

- `tracking/known_facts.md`：本市场只有 Kikok.ai 0.400194，推断是 1 次速报本身或历年修正统计，不重叠。`tracking/github_intel.md`：本市场没有任何公开提交（zKCelestia 分工表列了本市场，无记录）。
- WebSearch（05:45 UTC）"サービス産業動態統計 2026年9月 2次速報 GDP 予測"、"2026年7-9月期 GDP 2次速報 予測 上方修正 下方修正"：只找到 1 次速报前的智库预测（大和、第一生命、三菱 UFJ、日本综研、三菱总研）和 4–6 月期 2 次速报的预测，没有人把 9 月服务业调查和 7–9 月期 2 次速报连起来。报告 11-24 08:31 JST 上网，比开市（11-24 09:41 UTC）早约 10 小时，原始数字本身在开市前已公开；新的只是"占位值 vs 实数"的计算。

### 自评（按 evidence-reviewer 标准，假设写成 note）

D1 6.5（连线新，但原始数字开市前已公开，而且事实内容是"几乎没有变化"）、D2 2（影响 ≈ 0.01–0.1 pp，对 0.0 门槛几乎不动概率）、D3 5（要读日文手册的补外规则和 30 多个行业的配分比率，judge 很难几分钟核实）、D4 5、D5 6。加权 = 0.35×6.5 + 0.25×2 + 0.20×5 + 0.10×5 + 0.10×6 = **4.9**，D1 < 7。**不过线，DROP**：不写 `note_services.txt`。

### 可以留着的东西

- `services_model.py` 可复用：以后任何季度的 2 次速报（下一次 2027-03 的 10–12 月期）都可以在 12 月服务业速报（2 月下旬）出来后直接跑；意外大（|サービス産業計| ≥ 0.5% of Q，2015–2026 年 46 个季度里 15 个）时才值得写。
- 一个更有力的版本需要软件细分类（受託開発ソフトウェア業）的月度数据，公开表里没有。

## 存量扫描（2026-11-28 22:20 UTC）：没有新记录
上次领奖 11-26 15:27 UTC；11-17 建设统计、11-24 服务业调查都 STALE。把握 P(Yes) 约 0.42，两边都不到 60%。决定性记录仍是财务省法人企业统计 11-30 23:50 UTC（定时任务已设）。
