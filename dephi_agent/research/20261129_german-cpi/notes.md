# 德国 11 月 CPI (VPI) ≥ 2.8%

研究日期 2026-11-26（UTC），研究 agent 撰写。所有数字都来自下面"来源"一节列出、本次实际打开过的文件；原始副本在 `sources/`，计算脚本在 `scripts/build_model.py`，生成的表格是 `submissions/20261126_german-cpi/german_cpi_nov2026_working.csv`。

## 市场信息（从 markets/latest.json 抄，快照 2026-11-26 07:35 UTC）

- 问题：Will Destatis's preliminary German CPI (VPI) annual rate for Nov 2026, published 2026-11-30, be 2.8% or higher?
- 地址：0x0d79f61a3cf6c6a83501fcb6abd22eddb4ab6a58
- 类别 / tier：official_statistics / A（wave 1）
- 证据截止 (evidenceCutoffAt, UTC)：2026-11-29T08:00:00Z；closesAt 2026-11-30T08:00:00Z
- 当前 yes 赔率：0.568335
- 奖池：快照里 judgement 20000000、settlement 30000000；任务说明给的是 judgment pot 还剩 15.33/20，说明已经有人拿过一次奖励
- 唯一裁决来源 (dataSources)：https://www.destatis.de/EN/Themes/Economy/Prices/Consumer-Price-Index/_node.html
- 裁决标准原文：

> Resolution criteria:
> - "Yes, 2.8% or higher": Wins if the Destatis preliminary Consumer Price Index (VPI) annual rate for November 2026, published in the press release issued strictly after 2026-11-24T09:17:34.007Z and at or before 2026-11-30T16:00:00.000Z, is 2.8% or higher.
> - "No, below 2.8%": Wins if the Destatis preliminary Consumer Price Index (VPI) annual rate for November 2026, published in the press release issued strictly after 2026-11-24T09:17:34.007Z and at or before 2026-11-30T16:00:00.000Z, is below 2.8%.
>
> Clarifications:
> - The annual rate is the year-on-year change in the German CPI (VPI) for November 2026 as stated in Destatis's preliminary ("provisional") press release scheduled for 2026-11-30. If Destatis publishes a corrected or revised preliminary figure within the settlement window, the most recently published figure takes precedence.

要点：看的是**全国 VPI** 的同比（不是 HVPI），一位小数；只看 11-30 的初值新闻稿（窗口内如有更正，以最新为准）。

## 提交前检查（留给主 agent，本 agent 没有运行 `npm run evidence`）

- [ ] `npm run evidence -- entry-state --market 0x0d79f61a3cf6c6a83501fcb6abd22eddb4ab6a58`：canSubmit = true，judgment pot 还有剩
- [ ] `npm run evidence -- list --market 0x0d79f61a3cf6c6a83501fcb6abd22eddb4ab6a58`：本账户剩几次，没发过同一事实
- [ ] `npm run evidence -- limits`
- [ ] `npm run evidence -- claim --market 0x0d79f61a3cf6c6a83501fcb6abd22eddb4ab6a58 --note "Nov 2026 fuel price fall (ADAC/WOB) vs CPI threshold 126.1"`

## 核实过的基础事实

1. **门槛**。Destatis 的 VPI 同比用一位小数的指数计算。原文（Destatis HVPI 主题页 FAQ，读取 2026-11-26）："Für den nationalen Verbraucherpreisindex (VPI) bleibt die Darstellung der Indizes und Berechnung der Veränderungsraten unverändert mit jeweils einer Nachkommastelle." 2025 年 11 月指数为 122.7（Destatis 新闻稿 447，2025-12-12，表中 "Overall index | 1,000.00 | 122.7 | 2.3 | -0.2"）。所以 2026 年 11 月指数要 ≥ 126.1（126.1/122.7 = +2.771%，显示为 2.8%；126.0 → +2.689%，显示为 2.7%）。
2. **10 月起点**。2026 年 10 月指数 126.5，同比 +2.8%，环比 −0.1%（Destatis 新闻稿 392，2026-11-11 发布，2026-11-17 因"gas central heating operating costs"录入错误更正，环比初值 −0.2% 改为 −0.1%，HICP 由 2.8% 改为 2.9%）。Bundesbank API 的同一序列"last update 2026-11-17 16:41"，值为 126.5。从 126.5 降到 126.1 以内，未四舍五入的环比下限约 −0.36%（10 月未取整值在 126.45 到 126.55 之间时，下限在 −0.32% 到 −0.40% 之间）。
3. **单看基数**，结论偏 Yes：2024 年和 2025 年 11 月的环比都是 −0.2%（2023 年 −0.4%）。今年照搬 −0.2% 就会得到 126.2 到 126.3，也就是 2.9%。这大概就是市场给 0.57 的原因。
4. **11 月油价**（新事实）：
   - ADAC 2026-11-25："ein Liter Super E10 kostet aktuell nach Angaben des ADAC 1,866 Euro und damit 7,2 Cent weniger als vergangene Woche, der Preis für einen Liter Diesel liegt bei 2,085 Euro, ein Rückgang von 9,6 Cent binnen Wochenfrist."
   - ADAC 11 月 4 次周读数（11-04、11-11、11-18、11-25）：E10 依次为 2,041、1,978、1,938、1,866 €/l，均值 1.956；柴油依次为 2,260、2,217、2,181、2,085，均值 2.186。
   - ADAC 10 月月均（2026-11-02）："Ein Liter Super E10 kostete im Durchschnitt 2,114 Euro"，柴油 "lag damit im Monatsmittel bei 2,261 Euro"；10 月 E10 最低一天是 30.10，2,068 €。11 月每一次读数都低于 10 月最低那一天。
   - 欧盟 Weekly Oil Bulletin（德国，含税，每周一）：Euro-super 95 在 11 月 2 日到 23 日的均值 2047.25 €/1000 l，10 月 5 日到 26 日的均值 2189.0，−6.48%。柴油 2218.75 对 2272.0，−2.34%。取暖油 1653.68 对 1703.85，−2.94%。11-23 当周 Euro-super 95 为 1964，比 10 月均值低 10.3%。
   - 背景：ADAC 说油价下跌是因为风险溢价消退，Brent 在 91 到 95 美元之间（11-25 稿）。Tankrabatt（约 17 ct/l）从 10-01 起生效，到年底到期，11 月没有变化（ADAC 2026-11-02 稿和 11-25 稿）。
5. **权重**（Destatis Wägungsschema 2020，PDF 2023-04-25）：Superbenzin 23.19‰、Dieselkraftstoff 6.92‰、Autogas u.a. 0.35‰（合计 Kraftstoffe 30.46‰，与新闻稿一致），Leichtes Heizöl 1.70‰。vpi142a 表给出"Gesamtindex ohne Heizöl und Kraftstoffe 967,84 ‰"，"Heizöl und Kraftstoffe 32,16 ‰"（Stand 17. November 2026）。
6. **10 月分项指数**（Destatis Preismonitor，数值为相对 2020 年均值的 %，加 100 即指数）：Diesel 200.2，Super 168.3，Heizöl 338.0，Gas 189.3（9 月 186.3，即 10 月 +1.6%），Strom 118.2。

## 计算（scripts/build_model.py；全部结果在 CSV）

- 有效权重 = 2020 权重 × 10 月分项指数 / 126.5：Super 加其他燃料为 3.13%，柴油 1.10%，轻质取暖油 0.45%。
- 11 月燃料和取暖油对 CPI 环比的拉动：按 WOB 算 −0.242 个百分点，按 ADAC 算 −0.284 个百分点（ADAC 没有取暖油数据，取暖油沿用 WOB）。2025 年 11 月同一组项目是 **+0.057**。只这一项，同比就比照搬去年的路径少约 0.30 到 0.34 个百分点。
- **WOB 能否代表 CPI 分项**：2020-02 到 2026-10 共 81 个月，WOB 月均环比与 CPI 分项环比的相关系数：Super 0.986（均差 −0.02，标准差 0.82 个百分点，最大偏差 2.33），柴油 0.988（标准差 0.96），取暖油 0.935（标准差 4.09，但权重小）。
- **其余篮子**（CPI 剔除取暖油和燃料，967.84‰）= (1000×CPI − 油品项)/967.84。验算：2026 年 10 月同比 +1.706%，Destatis 公布值 +1.7% ✓。它在 CPI 里的份额为 0.9532。
- 历年 11 月，各列依次为 CPI 环比、油品拉动、其余篮子环比、其余篮子同比：

| 年 | CPI m/m | 油品拉动 pp | 其余 m/m | 其余 y/y |
|---|---|---|---|---|
| 2020 | −0.20 | −0.09 | −0.12 | n/a |
| 2021 | +0.19 | +0.12 | +0.07 | 3.5% |
| 2022 | +0.18 | −0.21 | +0.41 | 8.5% |
| 2023 | −0.42 | −0.11 | −0.33 | 3.7% |
| 2024 | −0.25 | −0.01 | −0.25 | 2.6% |
| 2025 | −0.24 | +0.06 | −0.31 | 2.4% |
| 2026-10 | | | | 1.7% |

- 达到 Yes 的条件：10 月取 126.5 时，其余篮子 11 月环比要 ≥ −0.12%（WOB）或 ≥ −0.075%（ADAC）。10 月未取整值换成 126.45 或 126.55 时，范围是 −0.03% 到 −0.16%。
- 情景：每个类比年分"原值"和"趋势调整"两种（其余篮子环比减去该年同比/12，再加 1.706/12），乘以两种油价来源，再乘以"燃气和电力额外 +0.05pp"加与不加两种。
  - 类比 2023、2024、2025 年：24 个变体，结果在 125.5 到 126.0 之间，即 **2.3% 到 2.7%，没有一个 ≥ 2.8%**。
  - 类比 2020、2021、2022 年：20 个变体中 15 个 ≥ 2.8%（2.7% 到 3.3%）。但那几年其余篮子的同比是 3.5% 到 8.5%，2020 年还是封城加降增值税的年份。
  - 只做趋势调整、类比 2021 到 2025 年：20 个变体中 4 个 ≥ 2.8%。
- 盈亏平衡：用 2023、2024、2025 年的原值，并额外加 0.05pp，Yes 要求燃料环比不低于 −2.2%、−4.0%、−2.6%。实测为 −5.4%（WOB 加权）或 −6.4%（ADAC 加权）。
- 2026 年动能：剔除能源的环比，7 月到 10 月累计 2026 年约 0.81%，2025 年约 1.07%（由 Bundesbank 能源分项倒算），看不出能源成本在向其他商品传导而加速。

## 第 2 轮修改（按 review_round1.md 的 7 条，2026-11-26）

新数字全部用 `scripts/build_model.py` 从原始数据复算，CSV 已重新生成。

- **10 月校准**：CPI 10 月环比 Super −5.77%、柴油 −5.16%（由 Preismonitor 指数算出；第 392 号新闻稿原文 "motor fuels (-5.5%, including supergrade petrol: -5.8%; diesel: -5.1%)"）。
  - WOB 同期 −6.66% / −5.80%。
  - ADAC 同期 −6.71% / −5.24%。ADAC 的 9 月月均由 02.11 稿倒推："rund 15,2 Cent"、"12,5 Cent"，得 9 月 2.266 / 2.386。
  - 差距：WOB 汽油 +0.90、柴油 +0.64；ADAC 汽油 +0.94、柴油 +0.08；取暖油 CPI +4.64，WOB +3.09。
  - 和评审的 −6.7 / −5.2 一致。
- **打折后的拉动**：把 11 月的代理值加上 10 月的差距，只对汽油和柴油做；取暖油不打折，因为它单月噪声的标准差有 4.1。
  - WOB：−0.207pp（Super −5.58%，柴油 −1.70%）
  - ADAC：−0.254pp（−6.55% / −3.25%）
  - 和评审的约 −0.20 / −0.25 一致。
- **月末效应**：
  - ADAC 11-25 比四次均值低：E10 −0.0897 €/l，柴油 −0.1008 €/l。
  - WOB 11-23 比 11 月均值低：Euro95 −83.25，柴油 −93.75，取暖油 −103.98（€/1000 l）。
  - 假设 11-30 和 11-23 相同，WOB 拉动变为 −0.280pp。
- **边角情形**：2023–25 类比 × 4 种拉动 × 原值/趋势调整 × 加不加 0.05，共 48 个变体，全部在 2.3% 到 2.7%。
  - 最接近的一个是 WOB 打折 + 2024 原值 + 0.05，得 126.001。
  - 它要到 126.1，10 月未取整的值必须 ≥ 126.549。而 10 月公布 126.5 意味着未取整值 < 126.55，所以只剩约 0.001 的窄缝。评审写的是约 126.54，我算出 126.549。
- **2015–2019 近似类比**（2015 年篮子：汽油 25.66 + 其他燃料 0.71、柴油 8.64、轻质取暖油 7.01‰；WOB 价格代替分项指数）：
  - 11 月 CPI 环比 −0.632、−0.628、−0.413、−0.605、−0.699，和评审一致。
  - 油品拉动 −0.04 到 +0.09（近似）；其余篮子环比 −0.45 到 −0.73。
  - 72 个变体全部在 2.1% 到 2.5%。
  - 注意：2015 年篮子里包价旅游权重是 26.62‰，2020 年篮子是 13.22‰，所以 11 月的跌幅偏大，这组类比偏向 No。
- **2020 年说明**：Destatis 2020 年第 496 号新闻稿："temporary value added tax reduction, which was implemented on 1 July 2020"，以及 "restrictions to contain the corona pandemic have again been introduced on 2 November 2020"。
- **盈亏平衡**：明确写出"取暖油环比为 0"这个假设。结果仍是 −2.2%、−4.0%、−2.6%；估计值 −4.6%（WOB 打折）到 −6.4%（ADAC）。
- **其他计数**：2021–22 类比 32 个变体里 27 个 ≥ 2.8%；2020 年 8 个里 6 个；趋势调整的 2021–25 共 40 个里 11 个。
- **note**：4,722 字符，第一句就给出主张和核心数字；情景计数挪进 CSV，note 只留一行摘要。仍然是 3 项。

## 我的概率

P(≥2.8%) ≈ **15–20%**（区间 5% 到 30%；第 2 轮加入打折后的拉动以后，趋势调整的 2021–25 有 11/40 个变体 ≥ 2.8%）。只用 2023 到 2025 年做类比时接近 0；把 2021、2022 年的趋势调整类比也算进去，约 20%。主要上行风险：间接能源传导（Bundesbank 也提到）、燃气继续上涨（10 月 +1.6%）、旅游和航空的季节性比往年弱。

## 候选事实（按优先级）

1. **【选定】11 月油价大跌，结合 CPI 门槛的计算** → No。
   - 内容：ADAC 截至 11-25 的读数和 WOB 截至 11-23 的数据。燃料和取暖油拉低 11 月 CPI 环比 0.24 到 0.28pp，去年同期是 +0.06pp。要 ≥ 2.8%，其余篮子的 11 月环比必须比 2023 到 2025 年每一年都高 0.13 到 0.25 个百分点。
   - 新颖度（坦白说）：**油价下跌本身是公开新闻**。ADAC 每周的稿子 dpa 会转发，forecaster 很可能大致知道"11 月油价在跌"。但下面这些我没找到任何人发表过：把它换算成 CPI 拉动、门槛指数 126.1、以及"其余篮子要比近三年都强"这个结论。公开的预测反而偏 Yes：Bundesbank 月报（dpa 2026-11-19）写道 «Bis Jahresende könnte sich die Inflationsrate um das aktuelle Niveau bewegen, denn der Tankrabatt wirkt noch dämpfend»（说的是 HVPI）；Trading Economics 的日历上，11-30 那一期 "Inflation Rate YoY Prel" 的前值是 2.8%、TEForecast 是 3.0%，consensus 一栏空白（读取 2026-11-26）。用德语和英语搜索"November 2026 Inflation Prognose"，没有找到经济学家的 11 月具体预测，也没有 Reuters 调查。风险：已经有人在这个市场拿过一次奖（奖池 15.33/20），那份证据可能正是"油价下跌"，那样我们的 note 可能被判 duplicate 或 "already had"。我们和它的区别在于门槛算术和分解，但规则说"a new calculation on data that is already on the market"不算新事实。
2. **【备选，同向 No】其余篮子动能放缓**：Destatis 公布的"ohne Heizöl und Kraftstoffe"同比从 2025 年 11 月的 2.4% 降到 2026 年 10 月的 1.7%；核心通胀 2.1%（7 到 9 月是 2.4%）。这些是 Destatis 已公开的数字，forecaster 多半已经有了，单独提交价值低，而且和第 1 条重叠。只建议在第 1 条被判"没有新信息"后，另找角度时再考虑。
3. **【备选，同向 No】WOB 11-30 数据或 ADAC 11 月月均**：会在 12-01 到 12-03 发布，晚于证据截止，**不可用**。截止前能拿到的新数据点，最多是 ADAC 可能在 11-27 或 11-28 发的稿子（平时每周三发，下一次大概是 12-02）。
4. 【不提交】反方向的事实，比如燃气分项 10 月 +1.6%、Bundesbank 说"um das aktuelle Niveau"：和我们押的方向相反，或者已经公开。
5. 【不提交】各州 CPI 和 HICP 快报：11-30 发布，晚于截止。

## 选定提交

- 草稿：`submissions/20261126_german-cpi/note.txt`（英文，第 2 轮 4,722 字符；第 1 轮 7,289 字符；四段：Fact / Source / Relevance and direction / Working）。
- 3 项：note、链接 https://presse.adac.de/meldungen/adac-ev/verkehr/preis-fuer-diesel-faellt-staerker-als-bei-benzin.html （WebFetch 能读到，HTTP 200 无跳转）、附件 `german_cpi_nov2026_working.csv`（含 WOB 逐周数据、ADAC 读数、CPI 输入、校准、历年 11 月分解、44 个情景、盈亏平衡）。
- note 里引用的其他 URL 都用 curl 检查过（2026-11-26），全部 HTTP 200，没有跳转。

## 来源（发布日期 / 读取日期 2026-11-26）

| 来源 | 发布 | 链接 | 本地副本 |
|---|---|---|---|
| ADAC "Preis für Diesel fällt stärker als bei Benzin" | 2026-11-25 | https://presse.adac.de/meldungen/adac-ev/verkehr/preis-fuer-diesel-faellt-staerker-als-bei-benzin.html | sources/adac_preis-fuer-diesel-..._retrieved20261126.md |
| ADAC "Spritpreise: Benzin und Diesel weiter gefallen" | 2026-11-18 | https://presse.adac.de/meldungen/adac-ev/verkehr/spritpreise-benzin-und-diesel-weiter-gefallen.html | sources/adac_spritpreise-..._retrieved20261126.md |
| ADAC "Kraftstoffpreise: Super E10 wieder unter 2 Euro" | 2026-11-11 | https://presse.adac.de/meldungen/adac-ev/verkehr/kraftstoffpreise-super-e10-wieder-unter-2-euro.html | sources/adac_kraftstoffpreise-super-e10-..._retrieved20261126.md |
| ADAC "Kraftstoffpreise: Rückgang bei Benzin und Diesel" | 2026-11-04 | https://presse.adac.de/meldungen/adac-ev/verkehr/kraftstoffpreise-rueckgang-bei-benzin-und-diesel.html | sources/adac_kraftstoffpreise-rueckgang-..._retrieved20261126.md |
| ADAC "Tankrabatt bringt im Oktober leichte Entspannung an den Zapfsäulen"（10 月月均） | 2026-11-02 | https://presse.adac.de/meldungen/adac-ev/verkehr/tankrabatt-bringt-im-oktober-leichte-entspannung-an-den-zapfsaeulen.html | sources/adac_tankrabatt-..._retrieved20261126.md |
| ADAC 新闻列表（日期核对） | — | https://presse.adac.de/meldungen/adac-ev/verkehr/ | sources/adac_list_retrieved20261126.md |
| EU Weekly Oil Bulletin price history（最新一行 2026-11-23） | 每周更新 | https://energy.ec.europa.eu/document/download/906e60ca-8b6a-44e7-8589-652854d2fd3f_en?filename=Weekly_Oil_Bulletin_Prices_History_maticni_4web.xlsx | sources/eu_wob_prices_history_retrieved20261126.xlsx；德国列抽取为 eu_wob_germany_prices_with_taxes_weekly.csv |
| Destatis 新闻稿 392（10 月终值，11-17 更正） | 2026-11-11 / 11-17 | https://www.destatis.de/EN/Press/2026/11/PE26_392_611.html | sources/PE26_392_611.html |
| Destatis 新闻稿 447（2025 年 11 月终值） | 2025-12-12 | https://www.destatis.de/EN/Press/2025/12/PE25_447_611.html | sources/PE25_447_611.html |
| Destatis 10 月快报（德/英） | 2026-10-30 | https://www.destatis.de/DE/Presse/Pressemitteilungen/2026/10/PD26_382_611.html | sources/PD26_382_611.html, PE26_382_611.html（只核对用） |
| Bundesbank API，VPI 2020=100（Destatis 数据） | last update 2026-11-17 | https://api.statistiken.bundesbank.de/rest/data/BBDP1/M.DE.N.VPI.C.A00000.I20.A?format=csv&lang=en | sources/bbk_vpi_index_2020eq100_retrieved20261126.csv |
| Bundesbank API，6 个分项（含能源 NRGY00） | 同上 | https://api.statistiken.bundesbank.de/rest/data/BBDP1/M.DE.N.VPI.C..I20.A?format=csv&lang=en&startPeriod=2018-01 | 只在 scratchpad 里，用于动能核对 |
| Destatis Preismonitor 汽车与交通（diesel、super） | 数据截至 2026-10 | https://www.destatis.de/DE/Themen/Wirtschaft/Konjunkturindikatoren/Preismonitor/_Grafik/_Interaktiv/auto-verkehr.html?showChartData=1 | sources/destatis_preismonitor_auto-verkehr(.csv/_retrieved20261126.html) |
| Destatis Preismonitor 能源与水（heizoel、gas、strom） | 数据截至 2026-10 | https://www.destatis.de/DE/Themen/Wirtschaft/Konjunkturindikatoren/Preismonitor/_Grafik/_Interaktiv/energie-wasser.html?showChartData=1 | sources/destatis_preismonitor_energie-wasser(.csv/_retrieved20261126.html) |
| Destatis Wägungsschema 2015（第 2 轮） | 2019-02-21 | https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/Methoden/Downloads/waegungsschema-2015.pdf?__blob=publicationFile&v=4 | sources/destatis_waegungsschema_2015.pdf |
| Destatis 2020 年第 496 号新闻稿（2020 年 11 月，增值税和防疫限制，第 2 轮） | 2020-12-11 | https://www.destatis.de/EN/Press/2020/12/PE20_496_611.html | sources/PE20_496_611.html |
| Destatis Wägungsschema 2020 | 2023-04-25 | https://www.destatis.de/DE/Themen/Wirtschaft/Preise/Verbraucherpreisindex/Methoden/Downloads/waegungsschema-2020.pdf?__blob=publicationFile&v=3 | sources/destatis_waegungsschema_2020.pdf |
| Destatis vpi142a（特殊汇总权重） | Stand 2026-11-17 | https://www.destatis.de/DE/Themen/Wirtschaft/Konjunkturindikatoren/Basisdaten/vpi142a.html | sources/destatis_vpi142a_weights_retrieved20261126.html |
| Destatis HVPI 主题页（一位小数原文） | FAQ 无日期 | https://www.destatis.de/DE/Themen/Wirtschaft/Preise/HVPI/_inhalt.html | sources/destatis_hvpi_inhalt_retrieved20261126.html |
| dpa/inFranken：Bundesbank 月报引语 | 2026-11-19 | https://www.infranken.de/deutschland/bundesbank-erwartet-inflationsschub-nach-jahreswechsel-art-6412423,PRINT | sources/dpa_infranken_bundesbank_20261119_retrieved20261126.html |
| Trading Economics 德国通胀页（新颖度检查，不是证据） | 读取 2026-11-26 | https://tradingeconomics.com/germany/inflation-cpi | sources/tradingeconomics_germany_inflation_retrieved20261126.html |
| EU WOB 落地页 | — | https://energy.ec.europa.eu/data-and-analysis/weekly-oil-bulletin_en | sources/eu_wob_landing_page_retrieved20261126.html |

GENESIS-Online 的游客 API（GAST）返回 401，现在要注册账号，所以改用 Bundesbank API 和 Preismonitor 拿同一批 Destatis 数据。

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
| 2db6ff54-2a14-4f49-ad90-788a1d720e00 | 2026-11-26 15:08:57 | duplicate（status not_accepted，15:14 UTC 前已判定） | "We already have this information." | 0 | — |

提交前检查（2026-11-26 15:08 UTC）：entry-state canSubmit true、remainingOnMarket 3、judgment pot 15326210；list 为空；limits 本小时剩 5；claim 已登记 "Nov 2026 fuel price fall (ADAC/WOB) vs CPI threshold 126.1"。服务器收到 note 4,789 字符、1 个链接、1 个文件（26,423 字节）。

教训：
- 判 duplicate 说明这个市场上已有人交过同一事实（规则：可能是任何人）。最可能是"11 月油价大跌"本身：ADAC 每周发稿、dpa 转发，在我们 11-26 研究前，奖池已被拿走 4.67。规则写明"在已上市数据上做新计算"不算新事实，所以门槛换算和情景再多，也救不回来。
- 奖池已被动过的市场，最显眼的新闻数据要当成"已经有人交了"。要交就得用别人不会碰的原始数据。
- 按规则，judged duplicate 会把这个市场的名额和这一小时的次数还回来（每账户 24 小时最多 10 次），所以本市场仍剩 3 次。

## 存量扫描（2026-11-28 22:40 UTC，会话 A 快速通道）：没有新记录
截止 11-29 08:00 UTC 前没有又新又明确的一手记录。各州 CPI 和全国快报同在 11-30（截止后）；奥地利快报 12-01。比利时 Statbel 11 月 CPI（页面时间 11-27 12:00Z，晚于上次领奖 11-27 10:57–11:13）信号混杂：燃料 −7.5%（已判重复的那类），但燃气 +7.7%、电 +3.0%、整体 +0.40% m/m 偏 Yes，和我们的 No 不一致，不交。把握：P(Yes) 15–20%。
