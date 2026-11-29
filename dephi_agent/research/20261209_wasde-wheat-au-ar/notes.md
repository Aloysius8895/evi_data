# WASDE 12 月：澳大利亚小麦 > 32.5 Mt、阿根廷小麦 > 23.0 Mt

研究时间：2026-11-28 00:29–01:20 UTC（会话 A，agent chill-miner，研究 agent）。用的 skill：`engineering/research`（一手来源，带引用）。没有提交，没有跑 `claim` / `submit`。

## 来源关（写稿前先答三件事）

| 来源 | 为什么别人大概没读过 | 判定程序能否直接打开 |
|---|---|---|
| 阿根廷农业秘书处 SAGyP 月报 PDF（西班牙语，magyp.gob.ar） | 西语政府 PDF，英文媒体只转 BCBA / BCR 的数；面积修订藏在正文里 | 能。PDF 带文字层，curl 直接 200 |
| USDA FAS《World Agricultural Production》通函 WAP 11-26（PDF） | 人人看 WASDE 表，很少有人读通函里"面积取自哪里"那一句 | 能。PDF 直链 |
| ESMIS 上 10 年的 12 月 WASDE 文本文件 | 公开，但要逐个文件解析才得到"12 月比 11 月"的表 | 能。纯文本 |

forecaster 已有的信息（估计）：11 月 WASDE 两个数正好压在门槛上（澳 32.50、阿 23.00）；BCR 24.3 Mt（11-12）这类新闻标题。能改多少：阿根廷的面积修订把"USDA 为什么会上调"从泛泛的"当地估计更高"变成"USDA 自己引用的面积已被原出处改掉"，估计 +0.05 到 +0.10；澳大利亚的基准率估计 +0.05 左右，决定性的是 12-01 ABARES。

## 两个市场共同的底数（已核对）

USDA WASDE-677（2026-11-10 发布，ESMIS 发布页 `/2026-11-10`），表 "World Wheat Supply and Use (Cont'd)" 第 19 页，2026/27 Proj.：

```
    Argentina
                     Oct    3.81   21.50    0.01    0.25    7.45   16.00    1.87
                     Nov    3.81   23.00    0.01    0.25    7.45   16.50    2.87
    Australia
                     Oct    6.36   31.00    0.24    5.50    9.15   23.50    4.94
                     Nov    6.57   32.50    0.24    6.00    9.65   24.50    5.15
```

来源：<https://esmis.nal.usda.gov/sites/default/release-files/796142/wasde1126.txt>，副本 `sources/wasde1126.txt`。
**两个市场的门槛都等于 11 月的数**，所以问题等价于"12 月 WASDE 会不会再上调"。持平或下调都是 No。

### 10 年回测：12 月 WASDE 相对 11 月（2016–2025，逐个文件解析）

脚本 `sources/parse_wasde.py`，全部解析结果 `sources/wasde_parsed_all.csv`，汇总 `sources/wasde_dec_vs_nov_2016-2025_both.csv`，每行带 12 月文件的 ESMIS 链接。抽查了 2016、2019、2024、2025 四个原始文件的表行，和解析结果一致。

| 年度 | 澳 10 月 | 澳 11 月 | 澳 12 月 | 12−11 | 阿 10 月 | 阿 11 月 | 阿 12 月 | 12−11 |
|---|---|---|---|---|---|---|---|---|
| 2016/17 | 28.3 | 28.3 | 33.0 | +4.7 | 14.4 | 14.4 | 14.4 | 0 |
| 2017/18 | 21.5 | 21.5 | 21.5 | 0 | 17.5 | 17.5 | 17.5 | 0 |
| 2018/19 | 18.5 | 17.5 | 17.0 | −0.5 | 19.5 | 19.5 | 19.5 | 0 |
| 2019/20 | 18.0 | 17.2 | 16.1 | −1.1 | 20.5 | 20.0 | 19.0 | −1.0 |
| 2020/21 | 28.5 | 28.5 | 30.0 | +1.5 | 19.0 | 18.0 | 18.0 | 0 |
| 2021/22 | 31.5 | 31.5 | 34.0 | +2.5 | 20.0 | 20.0 | 20.0 | 0 |
| 2022/23 | 33.0 | 34.5 | 36.6 | +2.1 | 17.5 | 15.5 | 12.5 | −3.0 |
| 2023/24 | 24.5 | 24.5 | 25.5 | +1.0 | 16.5 | 15.0 | 15.0 | 0 |
| 2024/25 | 32.0 | 32.0 | 32.0 | 0 | 18.0 | 17.5 | 17.5 | 0 |
| 2025/26 | 34.5 | 36.0 | 37.0 | +1.0 | 19.5 | 22.0 | 24.0 | +2.0 |
| 2026/27 | 31.0 | 32.5 | 待 12-10 | | 21.5 | 23.0 | 待 12-10 | |

- 澳大利亚：上调 6、持平 2、下调 2。11 月已上调过的两年（2022、2025）12 月都再上调。
- 阿根廷：上调 1（2025）、持平 7、下调 2。**USDA 12 月对阿根廷很少动**，这是 Yes 方向的主要反证。
- 没做的：2006–2015。2011–2015 的文件在 ESMIS 列表第 25 页以后，没抓；2006–2010 的旧版式没解析。样本就是 10 年，note 里写明了。

---

## 市场 A：澳大利亚

### 市场信息（抄自 `tracking/.markets_poll.json`）

- 问题：Will USDA's Dec 10, 2026 WASDE put Australia's 2026/27 wheat production above 32.5 million tonnes?
- 地址：0x87ae0bb3a3545c5aa2a149c8b63fc82b50d84b6a
- 类别 / tier：weather_energy_crops / A，wave 2
- 证据截止 (UTC)：2026-12-09T17:00:00Z；closesAt 2026-12-10T16:00:00Z
- 当前 yes 赔率：0.433171
- 奖池：judgement 20 USDC。**注意**：`tracking/summary.md`（2026-11-28T00:22Z）显示这个市场已被领走 0.875108，和任务说明里"还没人领过"不一致，主会话请以最新 entry-state 为准。
- 唯一裁决来源 (dataSources)：`https://www.usda.gov/oce/commodity/wasde`，`https://apps.fas.usda.gov/psdonline/app/index.html`
- 裁决标准原文：

```
Resolution criteria:
- "Yes": Wins if the USDA WASDE report released on December 10, 2026 (strictly after 2026-11-27T16:29:43.817Z and at or before 2026-12-11T00:00:00.000Z) states Australia's 2026/27 wheat production estimate at strictly greater than 32.5 million metric tonnes.
- "No": Wins if the USDA WASDE report released on December 10, 2026 (strictly after 2026-11-27T16:29:43.817Z and at or before 2026-12-11T00:00:00.000Z) states Australia's 2026/27 wheat production estimate at exactly 32.5 million metric tonnes or less.

Clarifications:
- The figure used is the Australia 2026/27 wheat production number (in million metric tonnes) as published in the official USDA World Agricultural Supply and Demand Estimates (WASDE) report dated December 10, 2026.
```

### 提交前检查（主会话做，研究 agent 没跑）

- [ ] entry-state / list --market / limits / claim

### 候选事实

1. **12 月对 11 月的基准率（已核对，Yes）。** 10 年里 6 次上调；11 月已上调的 2 年 12 月都再上调。草稿 `submissions/20261128_wasde-wheat-au/note.txt`，附件 `wasde_dec_vs_nov_2016-2025.csv`。新颖度一般：数据在开市前就公开，属于"官方数据上的计算"；那 0.875 的已领奖励很可能就是"11 月正好等于门槛"或同类基准率。我估 D1 约 6–7，duplicate 机会约一半。
2. **USDA 自己说 11 月上调的原因（已核对，Yes，背景）。** WAP 11-26 第 1–2 页：产量 32.5 Mt，单产 2.95 t/ha（+5%），收获面积 11.0 Mha 不变；"the wheat crops are mostly in excellent condition as reported by industry sources and observed by FAS/Canberra and FAS/Washington on a recent crop assessment tour"；西澳和新州南部"finishing the growing season strong"。来源 <https://apps.fas.usda.gov/PSDOnline/Circulars/2026/11/production.pdf>，副本 `sources/fas_production_2026-11.pdf`。已并进事实 1 的 note 当背景，不单独交。
3. **ABARES 12 月作物报告（待发布，决定性）。** 见下面"监视"。ABARES 9 月版给 2026-27 小麦 29.9 Mt（只从搜索摘要读到，**没有打开 ABARES 原页核对**：agriculture.gov.au 对 curl 和 WebFetch 都超时）。下一版日期已从一份政府文件核对：南澳财政部的摘要 PDF 写 "Next release of ABARES Crop Report is 1 December 2026"（`sources/sa_treasury_abares_sep2026.pdf`）。
4. **GIWA 11 月作物报告（已读，定性，没数字可用）。** <https://www.giwa.org.au/wa-crop-reports/2026-giwa-crop-reports/giwa-crop-report-november-2026/>：西澳小麦"generally a tonne per hectare less than last year"（Geraldton 区）、南部"yielding well"，收获过半。正文里没读到全州小麦吨数（表可能是图片）。方向不清，不用。副本 `sources/giwa_2026-11.txt`。

没来得及查：GrainCorp / CBH / Viterra 每周收粮量，USDA GAIN 澳大利亚 Grain and Feed Update，PIRSA 南澳春季作物报告。

### 概率

我的估计：Yes 约 0.55–0.60（市场 0.43）。依据：基准率 6/10，11 月上调后 2/2；USDA 说作物"excellent"、收获到 12 月。主要不确定：ABARES 12-01 的数。**未核对的记忆**（不能写进 note）：往年 12 月 WASDE 的澳大利亚数大多贴近 ABARES 12 月版的数（例如 2022 年 36.6 对 36.6，2023 年 25.5 对 25.5）；要用必须先从 ABARES 各年 12 月版原文核对。

### 监视（给主会话）

- **什么**：ABARES《Australian Crop Report》2026 年 12 月版，全国小麦 2026–27 产量（kt 或 Mt）。
- **哪里**：列表页 <https://www.agriculture.gov.au/abares/research-topics/agricultural-outlook/australian-crop-report>；按往期规律新版页面应是 `.../australian-crop-report/december-2026`（推测，未验证）。字段：全国冬季作物表里的 "Wheat" 行、"2026–27 f" 列；正文摘要通常第一段就有。
- **何时**：2026-12-01（周二）早 8 点堪培拉时间。搜索摘要写 "8am AEST"；按 AEDT（UTC+11）是 2026-11-30 21:00 UTC，按 AEST（UTC+10）是 22:00 UTC。从 20:45 UTC 开始盯。
- **坑**：agriculture.gov.au 用我们的 User-Agent 请求会挂起超时（curl 60 秒、WebFetch 60 秒都失败）。监视器要用浏览器（自带 chrome-browser / built-in-browser），或者盯 ABARES 的新闻稿页 `https://www.agriculture.gov.au/about/news/`。站点条款没查，别用反爬绕。
- **模板**：`submissions/20261128_wasde-wheat-au/note_template_abares_dec.txt`，里面有发送规则（≥ 33.0 → Yes；≤ 32.5 → No；中间不发）。
- 这是人人都盯的发布，属于赛跑；我们多出来的只有回测表。要想不被判 duplicate，得在模板里加上"ABARES 12 月数对 USDA 12 月数"的历史对照，而这需要先核对 ABARES 往年 12 月版（预审时做）。

---

## 市场 B：阿根廷

### 市场信息（抄自 `tracking/.markets_poll.json`）

- 问题：Will USDA's Dec 10, 2026 WASDE report Argentina's 2026/27 wheat production above 23.0 million tonnes?
- 地址：0x141c1def5ce0797f46ca53cd196eebe0f9e45f12
- 类别 / tier：weather_energy_crops / A，wave 2
- 证据截止 (UTC)：2026-12-09T17:00:00Z；closesAt 2026-12-10T16:00:00Z
- 当前 yes 赔率：0.402109
- 奖池：`pot_drops.csv` 有两笔：0.518131（11-27 18:22–18:39 UTC）和 1.684554（11-27 22:21–22:38 UTC）；`summary.md`（00:22Z）显示合计已领 3.114817，说明还有第三笔约 0.912。
- 唯一裁决来源 (dataSources)：`https://www.usda.gov/oce/commodity/wasde`，`https://apps.fas.usda.gov/psdonline/app/index.html`
- 裁决标准原文：

```
Resolution criteria:
- "Yes, above 23.0 Mt": Wins if the USDA December 10, 2026 WASDE report, released strictly after 2026-11-27T16:33:45.966Z and at or before 2026-12-11T00:00:00.000Z, states Argentina's 2026/27 wheat production estimate at strictly greater than 23.0 million metric tonnes.
- "No, 23.0 Mt or below": Wins if the USDA December 10, 2026 WASDE report, released strictly after 2026-11-27T16:33:45.966Z and at or before 2026-12-11T00:00:00.000Z, states Argentina's 2026/27 wheat production estimate at exactly 23.0 million metric tonnes or less.

Clarifications:
- The figure used for settlement is the Argentina 2026/27 wheat production number as published in the foreign wheat supply-and-demand table of the December 2026 WASDE report (WASDE-678), expressed in million metric tonnes. If USDA publishes a corrected or revised version of this report before 2026-12-11T00:00:00.000Z, the most recently published figure is used.
```

### 提交前检查（主会话做）

- [ ] entry-state / list --market / limits / claim

### 候选事实

1. **SAGyP 11-19 月报把播种面积从 6.60 改到 6.92 Mha，而 USDA 11 月的 23.0 Mt 用的正是旧面积（已核对，Yes）。选定。**
   - SAGyP《Estimaciones Agrícolas – Informe Mensual, 19 de noviembre de 2026》第 3 页：面积 10 月 6.600.000 ha → 11 月 6.920.000 ha（+4,8 %）；首次产量估计 24.700.000 t；单产 36,3 qq/ha；已收 23%。原文："La nueva estimación de superficie refleja un incremento del 4,8 % respecto de lo informado en octubre, alcanzando 6,92 millones de hectáreas a nivel nacional, información obtenida en base al procesamiento de los primeros datos objetivos relevados en el operativo de campo en el marco del Método de Segmentos Aleatorios (MSA). A la fecha, el promedio de rinde a nivel país se estima en unos 36,3 qq/ha, por lo que se espera una producción final de 24,7 millones de toneladas." 链接见 `submissions/20261128_wasde-wheat-ar/links.txt`，副本 `sources/sagyp_mensual_2026-11-19.pdf`。读取 2026-11-28 00:37 UTC。
   - USDA FAS WAP 11-26 第 1 页（2026-11-10）："USDA estimates Argentina wheat production for marketing year (MY) 2026/27 at 23.0 million metric tons ... Wheat yield is estimated at 3.59 tons per hectare ... Harvested area is estimated at 6.4 million hectares (mha), unchanged from last month" 和 "The Argentina Ministry of Agriculture has published a planted area of 6.6 mha. Abandonment of wheat, outside of the outlier year of MY 2016/17, ranges from 2 to 10 percent."
   - 计算（我们算的）：6.4 / 6.6 = 0.9697；6.92 × 0.9697 = 6.71 Mha；6.71 × 3.59 = 24.09 Mt。弃收 2% → 24.35 Mt，10% → 22.36 Mt；弃收超过 7.4% 才会掉到 23.0 以下。
   - 先例：SAGyP 2025-11-20 月报做了同样的事（6.60 → 6.90 Mha，+4,5%；首次估计 24,7 Mt，`sources/sagyp_mensual_2025-11.pdf`）；2025-12-09 的 WASDE-666 把阿根廷从 22.0 调到 24.0，WAP 12-25 写 "Harvested area is estimated at 6.5 million hectares, up 3 percent from last month"。
   - 反证（写进了 note 的 Limitation）：10 年里 12 月只上调过 1 次。
   - 新颖度：SAGyP 的 24.7 Mt 标题数很可能已经有人交了（11-27 那两三笔奖励之一）。我们不同的地方是"USDA 通函点名引用的 6.6 Mha 已被原出处改成 6.92"这条连接，加上按 USDA 自己的单产和弃收比例的换算。风险：如果评审把它看成"同一份报告换个算法"，会判 duplicate。我估 duplicate 机会 40–50%。
2. **BCR 11-12 月报：24,3 Mt（已核对，Yes，大概率已被人交过）。** 《Informe Especial Mensual sobre Cultivos N° 200》2026-11-12："se estima la 2da producción más importante de Argentina con 24,3 Mt y el 2do mejor rinde promedio para el país con 36 qq/ha"；播种 6,95 M ha，不收 209.500 ha；10 月到 11 月 +500.000 t；已收 13%。<https://www.bcr.com.ar/sites/default/files/2026-11/informe_especial_200_2026_11_12_.pdf>，副本在 `sources/`。西语新闻已广泛转载（dolarhoy 11-18 等），不建议单独交。BCR 下一期（N° 201）按去年节奏（2025-12-11）大概在 12-10 前后，赶不上截止。
3. **基准率（已核对，No 方向）。** 12 月上调 1/10。和事实 1 方向相反；一个市场只押一个方向，所以只作为事实 1 的 Limitation 写进去。如果主会话决定押 No，这条可以单独成稿（CSV 已备好）。
4. **BCBA（没读到）。** bolsadecereales.com 对我们的 User-Agent 返回 403，WebFetch 也是 403，按规矩没有绕。搜索摘要里 BCBA 的数互相矛盾（21,3 Mt 是 5 月的首次估计），没有可用的 11 月数。BCBA 的周报 PAS 每周四出，下一期 12-03。
5. **SAGyP 周报 11-26（已下载，没解析完）。** `sources/sagyp_semanal_2026-11-26.pdf` 第 28 页有各 Delegación 的小麦收获进度表，pdftotext 出来的列是乱的，时间不够。

### 概率

我的估计：Yes 约 0.50（市场 0.40）。两股力量：一边是 USDA 12 月对阿根廷 10 年只上调过 1 次，而且 2021、2024 年当地估计比 USDA 高 1–2 Mt 时也没动（**这句里 2021、2024 当地估计的数是记忆，未核对**）；另一边是 2025 年同一位 USDA 分析员在 11 月、12 月、1 月连续上调，今年官方面积比 USDA 引用的高 4.8%，BCR 和 SAGyP 都比 USDA 高 1.3–1.7 Mt 且布宜诺斯艾利斯省还没开收。方向取 Yes，把握不高；评审应重点审"方向是否站得住"。

### 监视（给主会话）

- **SAGyP 周报**，每周四：<https://www.magyp.gob.ar/sitio/areas/estimaciones/estimaciones/informes/>，文件名规律 `.../260000_2026/261200_Diciembre/261203_Informe Semanal al 03_12_2026.pdf`（按 11 月的命名推测）。看 "AVANCE DE LA COSECHA DE TRIGO" 全国收获进度和单产。curl 能直接取。SAGyP 下一期月报 12-17，在截止之后。
- **BCBA PAS**，12-03（周四）约 18–19 UTC：小麦产量估计有没有上调。站点挡机器人，要用浏览器看。
- **USDA GAIN** 阿根廷 Grain and Feed Update：没查。

---

## 选定提交

| 市场 | 草稿 | 项目（最多 3） | 方向 |
|---|---|---|---|
| 阿根廷 | `submissions/20261128_wasde-wheat-ar/note.txt`（约 2,600 字符） | note + SAGyP PDF 链接（`links.txt`）+ `argentina_wheat_area_inputs.csv` | Yes |
| 澳大利亚 | `submissions/20261128_wasde-wheat-au/note.txt`（2,344 字符） | note + WASDE-677 文本链接 + `wasde_dec_vs_nov_2016-2025.csv` | Yes |
| 澳大利亚（待 12-01） | `submissions/20261128_wasde-wheat-au/note_template_abares_dec.txt` | 模板 | 看 ABARES |

两份草稿都还没过评审。

## 没核对或没做完的（评审请重查）

- ABARES 9 月版 29.9 Mt：只有搜索摘要，没开原页。两份 note 都没用这个数；模板里用了，发之前要核对。
- WASDE-677 的发布日 2026-11-10：来自 ESMIS 发布页的路径 `/2026-11-10`，文本文件本身只写 "November 2026"。
- 回测只有 2016–2025 十年。
- SAGyP PDF 的页码"p.3"是按页脚数字写的。
- 阿根廷 note 里的西班牙语引文保留了重音符号（UTF-8）；提交接口如果不收非 ASCII 字符，改用附件里的英文译文。

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

## 阿根廷草稿评审第 1 轮（2026-11-28 01:05 UTC，evidence-reviewer，Opus）：DROP，6.5 分（D1 5.5, D2 6.5, D3 7.5, D4 6, D5 8）

- G1 小错：SAGyP 月报 TRIGO 表在 PDF 第 2 页，note 和 CSV 写成 p.3（2025 那份也是第 2 页）。"built on the pre-revision area" 是推断，WAP 只引了 6.6。
- DROP 理由：Infocampo 2026-11-23 已报道 SAGyP 首估 24.7 Mt、面积 6.6→6.92 Mha；开市后 6 小时内已被领 3 次。在已报道数据上做 USDA 面积换算 = 德国/瑞士 CPI、中国 PPI 那类 duplicate 模式，预计 duplicate 约 60%。
- 评审方向判断：Yes 约 55%（按 2025 年 USDA 跟进比例 0.942，6.92×0.942×3.59 ≈ 23.4 Mt）。
- 替代：SAGyP 12-03 周报第 28 页"AVANCE DE LA COSECHA DE TRIGO"各 Delegación 收获进度和单产（开市后才出、媒体未报）；USDA GAIN 阿根廷 Grain and Feed Update 12 月新版。出来后核心事实换成新记录，本稿面积换算作辅助。
