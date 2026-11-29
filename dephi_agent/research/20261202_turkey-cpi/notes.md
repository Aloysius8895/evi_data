# 土耳其 2026 年 11 月 CPI 同比 ≥ 30.00%

研究日期：2026-11-26（UTC）。原始资料在 `sources/`，文件名带读取日期 `retrieved20261126`。计算脚本 `cpi_model.py`（用法见文件头），完整输出 `analysis_output_20261126.txt`，派生表 `nov_history.csv`、`monthly_pairs.csv`、`ito_decision_grid.csv`（每个模型的正态和经验 P，加发送规则结论）。12 月 1 日用的填充脚本 `fill_note.py`。预审意见 `review_preround.md`。

## 市场信息（从 markets/latest.json 抄）

- 问题：Will TurkStat report Turkey's annual CPI inflation for November 2026 at 30.00% or higher on Dec 3, 2026?
- 地址：0x48c2f4d761be00f8d9342a7de34d54673c506631
- 类别 / tier：official_statistics / A，wave 1
- 证据截止 (evidenceCutoffAt, UTC)：2026-12-02T05:00:00Z；closesAt 2026-12-03T05:00:00Z
- 当前 yes 赔率：0.608348（快照）；judgment pot 剩 18.58 / 20（主 agent 提供）
- 裁决来源 (dataSources)：https://veriportali.tuik.gov.tr/en/ ，https://www.tcmb.gov.tr/wps/wcm/connect/EN/TCMB+EN/Main+Menu/Statistics/Inflation+Data/Consumer+Prices
- 裁决标准原文：

> Resolution criteria:
> - "Yes, 30.00% or higher": Wins if TurkStat's official November 2026 annual CPI inflation figure, published strictly after 2026-11-24T09:08:08.483Z and at or before 2026-12-03T13:00:00.000Z, is 30.00% or higher.
> - "No, below 30.00%": Wins if TurkStat's official November 2026 annual CPI inflation figure, published strictly after 2026-11-24T09:08:08.483Z and at or before 2026-12-03T13:00:00.000Z, is strictly below 30.00%.
>
> Clarifications:
> - The figure used is TurkStat's official year-over-year (annual) CPI change for November 2026, as released in TurkStat's Consumer Price Index press release on or around December 3, 2026.

TÜİK 公布时间：2026-12-03 10:00（土耳其时间，= 07:00 UTC），在窗口内（Uzmanpara/Milliyet 2026-11-19 17:44："3 Aralık 2026 Perşembe günü saat 10:00'da açıklanacak"，即"将于 2026 年 12 月 3 日周四 10:00 公布"）。

## 提交前检查（未执行，按指示没跑任何 `npm run evidence`）

- [ ] `npm run evidence -- entry-state --market 0x48c2f4d761be00f8d9342a7de34d54673c506631`
- [ ] `npm run evidence -- list --market 0x48c2f4d761be00f8d9342a7de34d54673c506631`：**重点看有没有人已经交了 İTO 11 月读数或"盈亏平衡 1.04%"的计算**
- [ ] `npm run evidence -- limits`
- [ ] `npm run evidence -- claim --market 0x48c2… --note "ITO Nov-2026 Istanbul CPI mapped to TurkStat Nov m/m vs 1.045% break-even"`

## 来源清单

| # | 内容 | 链接 | 发布 | 读取 | 本地副本 |
|---|---|---|---|---|---|
| S1 | TCMB 列出的 TÜİK CPI 同比/环比，01-2005 至 10-2026（市场自带来源之一） | https://www.tcmb.gov.tr/wps/wcm/connect/EN/TCMB+EN/Main+Menu/Statistics/Inflation+Data/Consumer+Prices | 2026-11-03 更新到 10 月 | 2026-11-26 | `sources/tcmb_consumer_prices_en_retrieved20261126.html` |
| S2 | TCMB《October Price Developments》 | https://www.tcmb.gov.tr/wps/wcm/connect/7e9a7146-8c69-492f-8834-15ee5098fd12/mpriceoctober26.pdf?MOD=AJPERES | 2026-11-04 | 2026-11-26 | `sources/tcmb_aylik_fiyat_gelismeleri_ekim2026_retrieved20261126.pdf` |
| S3 | İTO 统计门户首页（2023=100 İstanbul TÜFE 最新月头条） | https://ististatistik.ito.org.tr/index.php | 2026-11-01（10 月数据） | 2026-11-26 | `sources/ito_ististatistik_index_retrieved20261126.html` |
| S4 | İTO 门户：2023=100 指数环比表（POST `view/rapor03/index.php`，`IndeksId=1&Yil=2016`） | https://ististatistik.ito.org.tr/index.php（页面内"Aylık Değişim Oranları"） | 同上 | 2026-11-26 | `sources/ito_portal_rapor03_ist_tufe2023_aylik_retrieved20261126.html`；指数水平 `..._rapor01_ist_tufe2023_endeks_...html` |
| S5 | İTO 门户：1995=100 Ücretliler Geçinme 环比表（`IndeksId=3&Yil=1996`） | https://ististatistik.ito.org.tr/index4.php | 同上 | 2026-11-26 | `sources/ito_portal_rapor03_gecinme1995_aylik_retrieved20261126.html` |
| S6 | İTO 公告：换基期、1995 指数何时停发 | https://ististatistik.ito.org.tr/index4.php | 未注明日期 | 2026-11-26 | `sources/ito_ististatistik_index4_duyuru_retrieved20261126.html` |
| S7 | İTO 2026 年 10 月新闻公报（PDF，落款 01.11.2026） | https://ististatistik.ito.org.tr/public/files/bulten.pdf（**每月覆盖**） | 2026-11-01 | 2026-11-26 | `sources/ito_ististatistik_bulten_retrieved20261126.pdf` |
| S8 | İTO《Fiyat İndeksleri Kitabı Ekim 2026》 | https://ito.org.tr/documents/ekim-2026-fiyat-ndeksleri-kitabi.pdf | 2026-11 | 2026-11-26 | `sources/ito_fiyat_indeksleri_kitabi_ekim2026_retrieved20261126.pdf` |
| S9 | TCMB Survey of Market Participants, November 2026 | https://www.tcmb.gov.tr/wps/wcm/connect/7d0b1e66-2858-4b82-80fe-78592a41945f/SMP_Report.pdf?MOD=AJPERES | 调查 2026-11-09 至 11；发布日见下 | 2026-11-26 | `sources/tcmb_smp_report_nov2026_retrieved20261126.pdf` |
| S10 | Timeturk：1 Kasım ÖTV 涨价 | https://www.timeturk.com/akaryakita-otv-zammi-geldi-2-kasim-benzin-ve-mazot-fiyatlari | 2026-11-02 08:56 | 2026-11-26 | 未存（WebFetch 摘要） |
| S11 | Timeturk：6 Kasım 汽油降价 | https://www.timeturk.com/6-kasim-2026-akaryakit-fiyatlari-benzin-7460-tl-mazot-10056-tl | 2026-11-06 07:51 | 2026-11-26 | 未存（WebFetch 摘要） |
| S12 | BloombergHT / Politikam：İTO 10 月数据见报时间 | https://www.bloomberght.com/istanbulun-yillik-enflasyonu-ekim-ayinda-yuzde-32-47-oldu-3793000 ；https://www.politikam.com/ito-ekim-2026-enflasyonu-istanbul-en-cok-neye-zam-geldi | 2026-11-01 13:30 / 13:07 | 2026-11-26 | 未存 |

TÜİK 自己的 veriportali 是纯 JS 单页应用，SDMX 接口 `nsiws.tuik.gov.tr` 返回 401，没拿到指数水平。下面的盈亏平衡计算只用公布的两位小数比率，并给出舍入区间；用 S1 的 12 个月环比连乘得 29.76%，公布值 29.77%，误差 0.01 pt，说明这样算可靠。

## 关键数据（全部来自上表来源）

- TÜİK 2026 年 10 月：同比 29.77%，环比 2.58%（S1、S2）。9 月同比 29.73%。2025 年 11 月环比 0.87%，同比 31.07%（S1）。
- S2 原文（英文版）："Energy prices increased by 4.92% in October, and annual energy inflation went up by 5.26 points to 51.37% … rising prices of fuel (6.38%), bottled gas (8.25%) and solid fuel (17.13%)"；"the underlying consumer inflation remained nearly flat in October … Standing at 1.8% in terms of three-month averages"。
- İTO 2026 年 10 月（S3、S7）："2026 Ekim ayında İstanbul'da perakende fiyat hareketlerinin göstergesi olan İTO İstanbul Tüketici Fiyat İndeksi aylık artışı % 2,47 olarak gerçekleşmiştir"（"2026 年 10 月，反映伊斯坦布尔零售价格变动的 İTO 伊斯坦布尔消费者价格指数月度涨幅为 2.47%"）；同比 32.47%。旧的 1995=100 指数 10 月环比 2.62%（S5、S8）。
- İTO 换指数（S6）原文："1995 bazlı Ücretliler Geçinme İndeksinin yenilenmesi nedeniyle, 1 Şubat 2025 itibari ile "2023 bazlı İstanbul Tüketici Fiyat İndeksi" açıklanmaya başlamıştı. Bundan sonraki süreçte 1995 bazlı Ücretliler Geçinme İndeksinin kamuoyu ile paylaşılması, 1 Ocak 2027 itibari ile sonlandırılacak"（"因 1995 基期的工薪阶层生活费指数更新，自 2025 年 2 月 1 日起开始公布 2023 基期伊斯坦布尔消费者价格指数；1995 基期指数自 2027 年 1 月 1 日起停止对外公布"）。所以 12 月 1 日两个指数都会发。
- TCMB 11 月市场参与者调查（S9，调查日期 2026-11-09 至 11，70 位参与者）：**本月（11 月）CPI 环比预期 1.09%**，下月 0.84%，2026 年末同比 30.04%，12 个月后 24.04%；图 3 隐含路径 "Nov 26 30.1, Dec 26 30.0"。注意：endeks24 报道里写的"11 月预期 1.09 → 1.18"与 TCMB 原件不符，以原件 1.09 为准。发布日期：foreks 转载 Ziraat 分析的日期是 13-11-26，PDF 本身只写调查日期。

## Phase 1 计算结果

### 1. 盈亏平衡（脚本第 1 段）

11 月同比 = 1.2977 × (1+m) / 1.0087 − 1。TÜİK 两位小数四舍五入，29.995% 即印 30.00%，所以 m ≥ 1.29995 × 1.0087 / 1.2977 − 1 = **1.045%**（输入舍入区间 1.036%–1.054%）。

| 11 月环比 | 隐含同比 |
|---|---|
| 0.90% | 29.81% |
| 1.00% | 29.94% |
| 1.04% | 29.99% |
| 1.05% | 30.00% |
| 1.09%（TCMB 调查） | 30.05% |
| 1.20% | 30.19% |
| 1.50% | 30.58% |

TÜİK 若公布环比 1.04% 或 1.05%，是刀刃，取决于未公开的指数水平。

### 2. 历年 11 月环比（S1）

2005–2025 年 21 个 11 月中，环比 ≥ 1.04% 的有 11 年，中位数 1.27%；2016–2025 年 6/10，中位数 1.87%；2021–2025 年 4/5，中位数 2.88%。但通胀水平不同期不可比；更有用的是"11 月 − 10 月"：2005–2025 年中位数约 −0.9 pt（2025：−1.68，2024：−0.64，2023：−0.15）。2026 年 10 月是 2.58%，按这个差减下来约 1.6%，高于平衡点；但 10 月的高读数主要来自能源（燃油 +6.38%）和生鲜（+6.04%），11 月汽油降价（见候选 3），所以这个外推偏高，不作为证据。

### 3. İTO 与 TÜİK 的关系（同月，公布比率；`monthly_pairs.csv`）

| 模型 | n | 截距 a | 斜率 b | 残差 SD | R² | 达到 1.045% 需要的 İTO 读数 |
|---|---|---|---|---|---|---|
| 11 月，1995 指数，2005–2025 | 21 | 0.004 | 0.854 | 0.50 | 0.84 | 1.22% |
| 11 月差值（TÜİK−İTO1995），2005–2025 | 21 | 均值 −0.20 | 1 | 0.52 | – | 1.25% |
| 11 月，1995 指数，去掉 2018、2021（汇率危机） | 19 | 0.112 | 0.843 | 0.40 | 0.84 | 1.11% |
| 11 月差值，去掉 2018、2021 | 19 | 均值 −0.10 | 1 | 0.42 | – | 1.14% |
| 11 月，1995 指数，2016–2025 | 10 | −0.212 | 0.901 | 0.58 | 0.88 | 1.40% |
| 11 月差值，2016–2025 | 10 | 均值 −0.41 | 1 | 0.57 | – | 1.46% |
| 所有月份，1995 指数，2005-01..2026-10 | 262 | 0.187 | 0.770 | 0.87 | 0.77 | 1.11% |
| **所有月份，2023 指数（现头条），2024-01..2026-10** | 34 | 0.072 | 0.867 | 0.53 | 0.84 | **1.12%** |
| **所有月份差值（TÜİK−İTO2023）** | 34 | 均值 −0.32 | 1 | 0.55 | – | **1.36%** |
| 11 月差值，2023 指数（2024：−0.83，2025：−0.32） | 2 | 均值 −0.58 | 1 | – | – | 1.62%（样本太少，只作参考） |
| **所有月份，2023 指数，只用 2026-01..2026-10**（预审第 4 条加） | 10 | −0.074 | 0.974 | 0.52 | 0.84 | **1.15%** |
| **同上，差值版** | 10 | 均值 −0.14 | 1 | 0.49 | – | **1.19%** |

样本外检验（预审第 4 条；定义同评审的 `oos.py`：对 2025-07 至 2026-10 每个月，用 2024-01 到上个月的全部月份拟合 2a，预测当月，n=16）：回归 RMSE 0.459，平均误差（实际−预测）+0.086；差值版 RMSE 0.466，平均误差 +0.183。差值版在近期偏向 No（预测偏低），这也是加 2026 样本模型的原因。TÜİK 换成 2025=100 基期这件事，一手文件里只有 CBRT 表头 "Consumer Price Index (2025=100) (TURKSTAT)"，没有生效日期，所以 note 里不写"换基期"，只写"Jan to Oct 2026 only"。

结论：**İTO 头条（2023=100）11 月读数的盈亏平衡在 1.1%–1.4% 之间**（只看两个 11 月是 1.6%）；1995 指数在 1.1%–1.5%。近年 TÜİK 系统性低于 İTO（2024 年起差值均值 −0.32，2026 年 1–10 月均值约 −0.14），所以越近的样本平衡点越高。残差 SD 约 0.4–0.6 pt：İTO 读数要离平衡点 0.5 pt 以上，结论才稳。

决策表（`ito_decision_grid.csv`，正态近似 P(yes)，2023 指数两个模型 / 1995 指数 11 月 6 个模型的范围）：

| İTO 11 月 | P(yes) 2023 指数 | P(yes) 1995 指数 11 月模型 |
|---|---|---|
| 0.6% | 0.08–0.20 | 0.07–0.14 |
| 0.8% | 0.15–0.30 | 0.12–0.26 |
| 1.0% | 0.26–0.42 | 0.21–0.41 |
| 1.2% | 0.38–0.55 | 0.33–0.58 |
| 1.4% | 0.53–0.68 | 0.46–0.73 |
| 1.6% | 0.67–0.78 | 0.60–0.86 |
| 1.8% | 0.79–0.87 | 0.73–0.94 |
| 2.0% | 0.88–0.93 | 0.83–0.98 |

**发送规则（预审第 7 条，已写进 `cpi_model.decide()`，全部用经验概率；规则只看 2023 指数的 4 个模型：2a 回归、2a 差值、2026 回归、2026 差值）**：
- No：İTO2023 ≤ 0.8，且 4 个模型经验 P(yes) 全部 ≤ 0.30。
- Yes：İTO2023 ≥ 2.0，且 4 个模型全部 ≥ 0.70；1.8 ≤ İTO2023 < 2.0 时要求全部 ≥ 0.80。
- 其余一律不发。

按规则跑出的网格（`analysis_output_20261126.txt` 末段，经验 P：2a 回归 / 2a 差值 / 2026 回归 / 2026 差值）：0.8 → 0.29/0.15/0.20/0.20 发 No；0.9 → 0.29/0.24/0.50/0.40 不发；1.3 → 0.56/0.35/0.70/0.60 不发；1.8 → 0.91/0.74/0.80/0.80 不发（2a 差值 < 0.80）；1.9 → 0.91/0.82/0.90/0.80 发 Yes；2.0 → 0.94/0.88/0.90/0.90 发 Yes。**实际可发区间：İTO2023 ≤ 0.8 发 No，≥ 1.9 发 Yes。** 1995 指数不进规则、不进 note（预审第 3 条：当天没有可直接打开的文件显示它的 11 月读数，门户表格只能 POST），只在控制台作参考。

稳健性说明：(1) 2023 指数只有 34 个月、两个 11 月，季节性没有被单独估计；(2) 1995 指数在 2026 年和 2023 指数走势分化（6 月 0.44 vs 1.14，9 月 1.43 vs 2.11），两个都看；(3) 去掉 2018/2021 后残差 SD 从 0.50 降到 0.40，平衡点从 1.22 降到 1.11，方向不变。

## 其他线索

- **TCMB 调查（S9）**：11 月环比预期 1.09%，比平衡点 1.045% 只高 0.05 pt，隐含 30.05%。Forecaster 很可能已经有这个（TCMB 图 3 直接画了 "30.1"），不单独交。
- **燃油消费税（S10）**：Timeturk 2026-11-02 08:56："1 Kasım Pazar gününden itibaren … benzine 4,15 TL, mazota 3,60 TL zam geldi"（"自 11 月 1 日周日起，汽油每升涨 4.15 里拉，柴油涨 3.60 里拉"），伊斯坦布尔欧洲区新价 "Benzin: 80.40 TL"、"Mazot: 100.50 TL"。搜索摘要（未打开原文）称 12 月 1 日起 ÖTV 再上调。这在 TCMB 调查（11 月 9–11 日）之前，已被预期吸收。
- **汽油降价（S11）**：Timeturk 2026-11-06 07:51："Gece yarısından itibaren benzinin litre fiyatına 6,08 lira indirim yapıldı"（"自午夜起汽油每升降价 6.08 里拉"），伊斯坦布尔欧洲区 "Benzin: 74.60 TL"、"Motorin: 100.560 TL"，柴油 "belirgin bir değişiklik olmadı"（"无明显变化"）。另据搜索摘要（dunya.com 12 Kasım 页面 403，**未核实**）11 月 12 日汽油再降约 3.40 里拉至 71.20 里拉，这在调查之后。
- **Türk-İş 11 月食品数据**：截至 2026-11-26 尚未发布（通常月末最后几天）。
- **AA Finans 11 月预期调查**：通常 12 月 1 日前后发布，forecaster 会看到。
- **天然气、电价、烟草**：没找到 11 月的官方调价（搜索未见 BOTAŞ/EPDK 11 月公告），不能断言"没有"，只是没找到。
- **媒体新颖度**：土耳其语搜索"kasım 2026 yıllık enflasyon yüzde 30 baz etkisi"等，没找到有人公开算出"11 月环比需 ≥ 1.045%"或 İTO→TÜİK 的映射。媒体惯例是 İTO 公布当天写"İstanbul'da kasım enflasyonu belli oldu, gözler TÜİK'e çevrildi"（"伊斯坦布尔 11 月通胀出炉，目光转向 TÜİK"），只报数字不换算。TCMB 自己的调查图已经给出"11 月同比 30.1"，所以"基数效应+共识≈30%"这个结论本身不新。
- 媒体错误记录：BloombergHT 2026-11-01 稿称 9 月 İTO 为 1.66%/34.96%，与 İTO 门户（9 月 2.11%/33.55%）不符，1.66/34.96 实际是 8 月数。引用时只用 İTO 门户。

## 候选事实（排序）

1. **İTO 2026 年 11 月读数 + 映射到 TÜİK（Phase 2，12 月 1 日后）**。方向待定。新颖度：İTO 数字本身当天就会见报，forecaster 可能读到；我们的增量是"读数对应 TÜİK 环比多少、离 1.045% 多远"，这需要 21 年的配对数据，媒体没做过。风险：别的 agent 可能在 12 月 1 日抢先交 İTO 读数，按规则"在已上市数据上做新计算"算重复。**所以 İTO 一公布就要交**，并先 `list --market`。
2. **盈亏平衡 1.045% vs TCMB 调查 1.09%（现在就能交）**。方向弱 Yes（隐含 30.05%）。新颖度低：TCMB 图 3 已写 30.1，forecaster 多半有；离线太近，判定价值小。不建议单独交。
3. **11 月汽油价格先涨后跌，月均低于 10 月（No 方向，待补算）**。要量化，需要 10 月和 11 月每日泵价的一手档案（EPDK 或 Opet/PO 价格档案；`api.opet.com.tr` 本次连不上）和 2025=100 篮子里燃油的权重。新颖度中等：每日油价新闻人人可见，但换算成 CPI 贡献的人少。时间不够没做完；只有在 İTO 读数模糊时才值得补。

## Phase 2 计划（2026-12-01）

1. 时间：İTO 在每月 1 日发布，周末也发（10 月数据在 2026-11-01 周日发布，公报落款 01.11.2026；BloombergHT 13:30、Politikam 13:07 土耳其时间已见报，即约 10:00 UTC）。11 月数据预计 **2026-12-01（周二）约 09:00–11:00 UTC**，距截止（12-02 05:00 UTC）约 18 小时。
2. 要抓的东西（存到 `sources/`，文件名带 `retrieved20261201`）：
   - `https://ististatistik.ito.org.tr/index.php`：确认头条写着 "Kasım 2026"、"Aylık Değişim Oranı %"。
   - `https://ististatistik.ito.org.tr/public/files/bulten.pdf`：落款应为 01.12.2026。
   - 1995 指数：`curl -s -X POST -d "IndeksId=3&Yil=1996" https://ististatistik.ito.org.tr/view/rapor03/index.php`；2023 指数：同一地址 `IndeksId=1&Yil=2016`。
3. 运行填充脚本（预审第 9 条）。数字照公报原样输入（逗号或点都行）：
   ```
   python -I "c:\maven\Trading\Evidence Mining\dephi_agent\research\20261202_turkey-cpi\fill_note.py" --ito2023 <X> --ito2023-yoy <Y> --bulletin "<sources\ito_bulten_kasim2026_retrieved20261201.pdf>" --read-utc "2026-12-01 HH:MM" --tcmb-fresh "<新抓的 CBRT 页面 html>" --ito-table-fresh "<新抓的 rapor03 IndeksId=1 html>" [--ito1995 <Z>]
   ```
   脚本会：从公报 PDF 原样抽出月度句和同比句，核对落款 01.12.2026 和 "2026 KASIM"，核对输入数字与公报一致；可选地核对 CBRT 表和 İTO 历史没被修订；检查读取时间早于截止；跑 4 个规则模型并套用发送规则。只有规则说 SEND 且全部检查通过，才写出 `submissions/20261126_turkey-cpi/note_final.txt`（约 3,900 字符）和重排后的 `turkstat_vs_ito_monthly_2005_2026.csv`；否则打印 `DO NOT SEND` 和原因，不写任何文件。
4. 只交 3 项（预审第 1 条）：note_final.txt 的文本、`links[] = https://ististatistik.ito.org.tr/public/files/bulten.pdf`、CSV。其他 URL 只在正文里出现。
5. 发送前按 `review_preround.md` 末尾的"12 月 1 日发送前检查清单"逐条做（entry-state、list、claim、核对公报和 index.php 头条已切到 Kasım 2026、核对 CBRT 页面、扫一眼新闻但不写进 note、`result --wait`）。规则说不发时，可以考虑补算候选 3。

脚本测试（2026-11-26，用 10 月真实公报改写成模拟的 11 月公报，输出写在 scratchpad，测完已删除）：
- 真实 10 月 PDF 的解析测试（`--parse-only --expect-month Ekim --expect-date 01.11.2026`）：两句都抽到，数字 2.47 / 32.47 正确。
- 0.60：4 个模型经验 P 0.15/0.09/0.10/0.00，**SEND NO**，note 3,878 字符，CSV 263 行。
- 1.30：0.56/0.35/0.70/0.60，**DO NOT SEND**（模糊区间）。
- 2.20：1.00/0.97/1.00/1.00，**SEND YES**，note 3,880 字符。
- 输入 0.70 但公报写 0.60：DO NOT SEND（数字不符）。读取时间 2026-12-02 06:00：DO NOT SEND（晚于截止）。

CSV 重排（预审第 5、6 条）：第 1 行是 2026-11 的 İTO 读数；接着 2024-01 至 2026-10（`used_in_model` = "2a" 或 "2a, 2026"）；然后 2005–2023 年的 11 月（2024、2025 年的 11 月已在上一段，没有重复写）；最后是其余月份（"none"）。列名里写了 TCMB 表的列名，以及 İTO 表格的土耳其语标题和菜单位置。

## 我的概率（İTO 公布前）

P(≥30.00%) ≈ 0.55。依据：调查 1.09% 只比平衡点高 0.05 pt；TCMB 称 10 月基础通胀三个月均值 1.8%（季调）；10 月 TÜİK 2.58% 高于 AA Finans 预期 2.2%（两个方向都有偏差）；调查后汽油又降价（未完全核实），略偏 No。İTO 读数出来后按决策表更新。

## 选定提交

尚未选定。预审（`review_preround.md`）结论为 REVISE，要求 9 处修改，已全部完成（2026-11-26）：
1. 定死 3 项；2. note 原文引用公报两句加英译和读取时间；3. 1995 指数移出 note；4. 加 2026 样本模型和样本外 RMSE；5. CSV 重排、加 `used_in_model`；6. CSV 列名写清来源；7. 统一用经验概率的发送规则；8. Working 只留 2a 回归、2a 差值和 2026 模型，"rose" 改为 "changed"；9. 填充脚本 `fill_note.py`。

`submissions/20261126_turkey-cpi/note.txt` 现在只是参考模板，不用手填。真正要交的 `note_final.txt` 和 CSV 由 `fill_note.py` 在 12 月 1 日生成。旧顺序的 CSV 已删除，防止误附。

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

教训：

## Türk-İş 厨房通胀（2026-11-27 预备）

研究时间 2026-11-27 05:20–06:00 UTC（研究 agent，按 `engineering/research` 的做法：只用一手记录，带引用）。没跑任何 `npm run evidence`，没读 `.env`，没动 `turkis_watch.py`。

**结论先说**：Türk-İş 11 月读数几乎不可能单独决定方向。在 −1% 到 +5% 的整个网格里一个可发格子都没有；要 **≤ −2.30% 才 SEND NO，≥ 6.25% 才 SEND YES**。2022 年以来 58 个月里没有一个月 ≤ −2.30，19% 的月份 ≥ 6.25，但历年 11 月最高是 4.98。自评约 6.0 分，低于 7.0 线（见下面"自评"），所以就算脚本说 SEND，也要先过独立评审，大概率是 DROP。

### 文件

| 文件 | 内容 |
|---|---|
| `turkis_history_fetch.py` | 抓 2020-01..2026-10 共 82 篇 Türk-İş 文章页（每次间隔 3.5 s，UA `evidence-mining-agent/0.1`），存 `sources/turkis_history/turkis_<年-月>_retrieved20261127.html`，索引 `sources/turkis_history/index.csv`（含 `article:published_time`）。82 篇全部 200。 |
| `tcmb_pricedev_fetch.py` | 从 TCMB《Aylık Fiyat Gelişmeleri》目录页（存为 `sources/tuik_food_history/tcmb_aylik_fiyat_gelismeleri_index_retrieved20261127.html`）下载 2020-01..2026-10 共 82 份月报 PDF，存 `sources/tuik_food_history/tcmb_afiyat_<年-月>_retrieved20261127.pdf`，索引 `tcmb_pdf_index.csv`。 |
| `parse_tcmb_food.py` | 从月报表 1"TÜFE ve Alt Kalemler (% Değişim)"抽 TÜİK 食品（Gıda ve alkolsüz içecekler）和总指数环比，输出 `sources/tuik_food_history/tuik_food_monthly.csv`。 |
| `turkis_model.py` | 模型、回测、决策网格。输出 `analysis_turkis_20261127.txt`、`turkis_decision_grid.csv`（−1..+5，步长 0.05，121 行）、`turkis_paired_history.csv`（82 行）。 |
| `fill_turkis.py` | 读数一到就跑；打印 SEND YES / SEND NO / DO NOT SEND；发的情况下写 note 和 CSV。试跑记录 `dryrun_turkis_20261127.txt`。 |

### 来源（读取时间均为 2026-11-27 UTC）

| # | 内容 | 链接 | 读取 |
|---|---|---|---|
| K1 | Türk-İş 每月"Açlık ve Yoksulluk Sınırı"文章，2020-01..2026-10 | 每行链接见 `sources/turkis_history/index.csv`，例如 https://www.turkis.org.tr/turk-is-ekim-2026-aclik-ve-yoksulluk-siniri/ | 05:25–05:32 |
| K2 | 月率数值：沿用 `second/turkis_food_monthly.csv`（11-26 从 WordPress REST 导出的原文抽取）；REST 漏掉的 2023-02、03、04 和 2024-03 四个月，这次从 K1 页面原文补上（6.32、1.76、5.67、3.29，和公报里的 açlık sınırı 水平值相除一致）。两种来源重叠的月份逐月比对，0 处不符。2020-01、02、06 仍缺（页面没写月率） | 同上 | — |
| K3 | TCMB《Aylık Fiyat Gelişmeleri》目录和 82 份月报（每月一份，复述 TÜİK 当月公报，即首发值；TÜİK 的 CPI 不修订） | https://www.tcmb.gov.tr/wps/wcm/connect/TR/TCMB+TR/Main+Menu/Yayinlar/Raporlar/Aylik+Fiyat+Gelismeleri/ ；每份 PDF 的链接在 `sources/tuik_food_history/tcmb_pdf_index.csv` 和配对 CSV 每一行 | 05:25–05:42 |
| K4 | 财政部《Update on Turkish Economy》2026-02-03（复述 TÜİK 2026 年 1 月 CPI）："The contributions of these main expenditure groups to the monthly change were 1.61 percentage point for food and non-alcoholic beverages"，食品环比 6.59% | https://ms.hmb.gov.tr/uploads/sites/2/2026/02/Consumer-Price-Index-January-2026-8f378316a845e63d.pdf ，副本 `sources/tuik_food_history/hmb_update_cpi_jan2026_retrieved20261127.pdf` | 05:50 |
| K5 | TCMB 11 月市场参与者调查：11 月 CPI 环比预期 1.09%（已有，见上面 S9） | 见 S9 | 11-26 |

TÜİK 自己的 veriportali 是 JS 页面，EVDS 要 key，都没用。食品权重：媒体（BloombergHT、Sabah 等 2026-02-03）报 TÜİK 新篮子食品权重 24.44%；我们只用自己读过的 K4 推：1.61 / 6.59 = **0.2443**（1 月是 2025=100 新篮子第一个月，贡献 / 环比 = 权重），和 24.44% 一致。

### 抽取和核对

- PDF 字体丢土耳其字母，表格的数字有时印在标签上下 1–4 行。所以每个月的食品环比要交叉核对才收：(1) 当月报告表 1 里第 3 个数等于正文"gıda ve alkolsüz içecekler yıllık enflasyonu … yüzde X"的那一行；(2) 次年同月报告表 1 的"上年同月"两列；(3) 正文句子"… fiyatları aylık bazda yüzde X"；(4) 都不够时用链式恒等式 (1+A_t) = (1+A_{t−1})(1+m_t)/(1+m_{t−12})，误差 < 0.06 pt。82 个月全部通过（多数是 (1)=(2)；2023-06、2024-06、2024-11 和 2025-11..2026-08 靠链式检查，误差都 ≤ 0.01 pt）。
- 表 1 的总指数环比和 CBRT Consumer Prices 页面（`monthly_pairs.csv`）逐月比，0 处不符。
- 例：2026-10 TÜİK 食品 3.50%（月报原文"Gıda ve alkolsüz içecekler fiyatları aylık bazda yüzde 3,50 oranında artmış"），2025-11 食品 −0.69%。

### 配对数据摘要（`turkis_paired_history.csv`，每行带三个来源链接）

共配对 **79 个月**（2020-01..2026-10，缺 2020-01、02、06），主模型用 2022-01 起的 **58 个月**（2022 年 1 月 Türk-İş 换了营养篮子）。

| 11 月 | Türk-İş | TÜİK 食品 | TÜİK 总指数 |
|---|---|---|---|
| 2020 | 1.39 | 4.16 | 2.30 |
| 2021 | 3.18 | 3.92 | 3.51 |
| 2022 | 4.87 | 5.75 | 2.88 |
| 2023 | 2.49 | 2.78 | 3.28 |
| 2024 | 0.64 | 5.10 | 2.24 |
| 2025 | 4.98 | −0.69 | 0.87 |
| 2026-10（参考） | 0.59 | 3.50 | 2.58 |

2026 年 1–10 月（Türk-İş / TÜİK 食品）：3.58/6.59，3.65/6.90，1.32/1.79，5.47/3.70，1.70/−0.48，1.66/0.16，3.30/1.61，1.21/0.22，1.10/−0.20，0.59/3.50。

### 模型和回测（`analysis_turkis_20261127.txt`）

(a) Türk-İş → TÜİK 食品：

| 模型 | n | 式子 | 残差 SD | R² |
|---|---|---|---|---|
| 单变量，2020-01..2026-10（去掉 2021-12） | 78 | 1.520 + 0.442·TK | 2.48 | 0.19 |
| 单变量，2022-01..2026-10 | 58 | 1.857 + 0.411·TK（t 3.33） | 2.72 | 0.17 |
| 单变量，2024-01.. | 34 | 1.379 + 0.398·TK | 2.25 | 0.11 |
| 只用 11 月，2020–2025 | 6 | 5.070 − 0.536·TK | 2.33 | 0.17（斜率为负） |
| **主模型：TK + 上月 TÜİK 食品，2022-01..** | 58 | **1.271 + 0.266·TK + 0.313·F(t−1)**（t 2.11 / 2.86） | **2.56** | 0.27 |

- 时间错位：Türk-İş 第 t 月和 TÜİK 食品第 t−1 月的相关 0.46，比和第 t 月（0.41）还高；和两个月平均是 0.55。Türk-İş 部分落后于 TÜİK。10 月 TÜİK 食品 11-03 已公布，TCMB 调查（11-09 至 11）已经知道，所以决策用"控制 F(t−1) 之后"的 TK 系数 0.266。
- 滚动样本外（2024-01..2026-10，n=34，每月只用之前的数据，从 2022-01 起拟合）：主模型 RMSE 2.20；只用 TK 2.42；只用上月 TÜİK 食品 2.34；历史均值 2.78。TK 有一点增量（2.34 → 2.20），但很小。

(b) 换到总指数：H = 1.09 + 0.2443 × 0.266 × (读数 − 参考值) + u。Türk-İş 每高 1 pt，总指数估计只高 0.065 pt。
- 参考值（调查隐含的"正常"读数，原始记录里没有，用两个）：最近 12 个月中位数 1.68%；2022–2025 年 11 月中位数 3.68%。对应盈亏平衡读数 0.99% / 2.99%。
- u ~ 正态，SD 取 0.35 / 0.45 / 0.55 pt（调查的单月误差没有一手记录，取区间；食品意外本来就包含在调查误差里，给定读数后的 SD 不会更大，直接用这个 SD 偏保守）。
- 共 6 个变体（2 个参考值 × 3 个 SD），P(yes) 取最小和最大。

### 发送规则（写在 `turkis_model.decide()` 和 `fill_turkis.py`）

- 6 个变体的 P(yes) **全部 ≤ 0.35** → SEND NO；**全部 ≥ 0.65** → SEND YES；否则 DO NOT SEND。
- 方向必须和本市场已锁定的方向一致：脚本查 `gensyn-delphi-skills/evidence-log.jsonl` 里本市场地址的 note（读"points to Yes/No"）、`submissions/20261126_turkey-cpi/note_final.txt` 是否存在、本笔记"## 结果"表有没有提交 id；有提交但读不出方向时一律 DO NOT SEND，要手动加 `--locked yes|no`。目前没有任何提交。
- 还要：读数和保存页面的头条、正文句子一致；页面是 KASIM 2026；当前时间早于 2026-12-02 05:00 UTC。
- 网格结果：−1..+5 全部 DO NOT SEND；格外扫描得 **SEND NO ≤ −2.30%，SEND YES ≥ 6.25%**。网格上的点（P 最小–最大）：−1.00 → 0.23–0.41；0.60 → 0.33–0.48；1.00 → 0.36–0.50；2.00 → 0.43–0.58；3.00 → 0.50–0.65；4.00 → 0.55–0.71；5.00 → 0.59–0.77。

### 试跑（2026-11-27，输出写在 scratchpad，没写进 `submissions/`；完整记录 `dryrun_turkis_20261127.txt`）

| 输入 | 结果 |
|---|---|
| 10 月真实读数 0,59（真实页面，`--month-label Ekim`，published 2026-10-30T06:58:22Z） | DO NOT SEND，P 0.33–0.48；页面头条和正文都核对为 0.59 |
| 假设 11 月 −2,50 | SEND NO，P 0.15–0.34，note 2,387 字符 |
| 假设 11 月 2,00 | DO NOT SEND，P 0.43–0.58 |
| 假设 11 月 7,00 | SEND YES，P 0.68–0.87，note 2,385 字符 |
| 读数 0,60 配 10 月页面 | DO NOT SEND（和页面 0.59 不符） |
| 10 月页面当作 11 月 | DO NOT SEND（不是 KASIM 2026） |
| `--now 2026-12-02T05:30Z` | DO NOT SEND（过了截止） |
| `--locked no` 配 YES 读数 | DO NOT SEND（方向冲突） |

用法（读数一到，watcher 已把页面存进 `sources/turkis_kasim2026_retr*.html`）：
```
python -I "c:\maven\Trading\Evidence Mining\dephi_agent\research\20261202_turkey-cpi\fill_turkis.py" --reading=<x> --published <页面 article:published_time>
```
负数必须写成 `--reading=-0,40`（带等号）。发的情况下写 `submissions/20261202_turkey-cpi/note_turkis.txt` 和 `turkstat_food_vs_turkis_2020_2026.csv`（第一行是 11 月读数，其余按时间倒序）；3 项 = note + `links[]` Türk-İş 11 月文章 + CSV。

### 自评（按 evidence-reviewer 标准，典型"可发"情形：读数 7.0，SEND YES）

- D1 新颖度 6：Türk-İş 月率当天就上 Foreks 快讯和多家主流媒体（见 `notes2_second_fact.md`），核心数据是人人看得到的新闻；新的只是"映射到 TÜİK、离 1.045% 多远"的计算。奖池若已低于 20，按规则封顶 6。
- D2 影响力 4–5：R² 0.27，读数每 1 pt 只动总指数 0.065 pt；7.0 的读数只把 P 推到 0.68–0.87，而且 2025 年 11 月 Türk-İş 4.98、TÜİK 食品 −0.69 就是反例。
- D3 可核实性 8：Türk-İş 页面是普通 HTML，CSV 每行带链接。
- D4 方向把握 5：11 月样本的斜率为负（n=6）。
- D5 清晰度 7。
- 加权 ≈ 0.35×6 + 0.25×4.5 + 0.2×8 + 0.1×5 + 0.1×7 ≈ **6.0**，D1 < 7。**达不到 7.0 和 D1 ≥ 7，12-09 的后备线（7.0）也不够。**

### 可能挡住快速发送的事

1. 分数：上面自评过不了线，按流程会 DROP。
2. 方向锁：Türk-İş（预计 11-30）比 İTO（12-01）早。先交 Türk-İş 会锁定本市场方向，İTO 那条（预审 8.2–8.35）如果方向相反就不能交了。**建议：Türk-İş 不单独交，只把读数当作 İTO 发布前的参考。**
3. 读数大概率落在不可发区间：−2.30 以下 2022 年后从没出现；≥ 6.25 在 2022 年后 19% 的月份出现过，但历年 11 月没超过 4.98。
4. 技术：`fill_turkis.py` 要 numpy（本机 anaconda 的 `python` 有）；页面文案如果改了（头条不写"MUTFAK ENFLASYONU AYLIK %"），页面核对会失败并 DO NOT SEND，这时人工看页面，再用 `--page` 或 `--no-page-check`。

## 存量扫描（2026-11-28 22:35 UTC，会话 A 快速通道）：没有新记录
上次领奖 2026-11-26 15:27 UTC 之后没有够分量的新一手记录。盈亏平衡：11 月环比约 ≥ 1.045%（区间 1.036–1.054%）年率才到 30.00%（按 10 月年率 29.77%、2025 年 11 月环比 0.87% 推）。CBRT 市场参与者调查 11 月预期 1.09%（11-13 发布，太旧）。Türk-İş 11 月公报还没出；没找到 11 月烟草、电价上调。等 12-01 İTO 和 Türk-İş 模板。
