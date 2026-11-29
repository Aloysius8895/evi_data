# 瑞士 11 月 CPI (LIK) 同比 ≥ 1.6%

研究日期 2026-11-26（UTC），研究 agent 撰写。所有数字都来自下面"来源"表里本次实际打开过的文件，副本在 `sources/`。计算脚本：`parse_heizoel24.py`（把 HeizOel24 每日报价抽成 CSV）、`build_model.py`（全部计算）。脚本输出：`build_model_output.txt` 和 `submissions/20261126_swiss-cpi/swiss_cpi_nov2026_working.csv`。

复现：
```
cd dephi_agent/research/20261201_swiss-cpi
python -I parse_heizoel24.py sources/heizoel24_articles_retrieved20261126 sources/heizoel24_ch_daily_quotes_retrieved20261126.csv
python -I build_model.py
```

## 市场信息（从 markets/latest.json 抄，快照 2026-11-26 15:18 UTC）

- 问题：Will Swiss FSO report Nov 2026 CPI YoY inflation ≥1.6% in its Dec 2 release?
- 地址：0xecace7b63b2e044dd339e7512cf4360713a8e156
- 类别 / tier：official_statistics / A（wave 1）
- 证据截止 (evidenceCutoffAt, UTC)：2026-12-01T07:00:00Z；closesAt 2026-12-02T07:00:00Z
- 当前 yes 赔率：0.477553
- 奖池：快照 judgement 20000000、settlement 30000000；任务说明给的是判定奖池还剩 17.26 / 20（2026-11-26 15:20 UTC），已有人拿过一次判定奖励
- 裁决来源 (dataSources)：https://www.bfs.admin.ch/bfs/en/home/statistics/prices/consumer-price-index.html ；https://www.bfs.admin.ch/en/press-releases
- 裁决标准原文：

> Resolution criteria:
> - "Yes": Wins if the Swiss Federal Statistical Office (FSO) December 2, 2026 press release, published strictly after 2026-11-24T09:07:58.326Z and at or before 2026-12-02T15:00:00.000Z, reports a November 2026 CPI year-on-year (YoY) inflation figure of 1.6% or higher.
> - "No": Wins if the Swiss Federal Statistical Office (FSO) December 2, 2026 press release, published strictly after 2026-11-24T09:07:58.326Z and at or before 2026-12-02T15:00:00.000Z, reports a November 2026 CPI year-on-year (YoY) inflation figure below 1.6%.
>
> Clarifications:
> - The YoY inflation figure is the percentage change in the Swiss National Consumer Price Index for November 2026 compared with November 2025, as stated in the FSO's official press release for that month.

要点：看的是 LIK（不是 HVPI）的同比，新闻稿里一位小数。未取整 1.55% 显示为 1.6%。

注意：BFS 网站 2026 年 10 月底改版。dataSources 里的 bfs.admin.ch 旧地址现在跳到语言选择页；数据和新闻稿在 statistik.admin.ch（门户）和 bfs.admin.ch/de/newnsb/...（新闻稿）。

## 提交前检查（留给主 agent，本 agent 没有运行 `npm run evidence`）

- [ ] `npm run evidence -- entry-state --market 0xecace7b63b2e044dd339e7512cf4360713a8e156`：canSubmit = true，judgment pot 还有剩
- [ ] `npm run evidence -- list --market 0xecace7b63b2e044dd339e7512cf4360713a8e156`：本账户剩几次，没发过同一事实
- [ ] `npm run evidence -- limits`
- [ ] `npm run evidence -- claim --market 0xecace7b63b2e044dd339e7512cf4360713a8e156 --note "Nov 2026 LIK threshold m/m -0.117% vs petroleum prices on FSO collection days + 2026-basket analogs"`

## 核实过的基础事实

1. **10 月数据**（BFS 新闻稿 2026-0059，2026-11-03 08:30 发布；PDF 原文）："Der Landesindex der Konsumentenpreise (LIK) stieg im Oktober 2026 im Vergleich zum Vormonat um 0,2% und erreichte den Stand von 101,7 Punkten (Dezember 2025 = 100). Gegenüber dem entsprechenden Vorjahresmonat betrug die Teuerung +1,5%." 环比上涨"unter anderem auf die höheren Preise für Heizöl, Benzin und Diesel"。核心通胀 1 同比 +0.5%。Erdölprodukte 权重 2,099，指数 139,4，环比 +6,4%，同比 +40,3%。Wohnungsmiete 权重 18,877，指数 101,4，同比 +1,6%。
2. **未取整指数**（BFS 明细表 su-d-05.02.66，4 位小数）：2025-10 100.2230，2025-11 100.0130，2026-10 101.6823。10 月未取整同比 **1.4561%**（公布 1.5%）。2024-11 到 2026-10 共 24 个月，"未取整同比四舍五入到一位小数"和公布值 24/24 一致，说明公布同比就是用这套指数算的。
3. **门槛**：11 月指数 ≥ 100.0130 × 1.0155 = **101.5632**，即 11 月环比 ≥ **−0.117%**。2025 年 11 月环比 −0.2095%；今年照搬，同比 1.456%，显示 1.5%。
4. **油品有效权重**（2026 权重 × 10 月指数 / 总指数）：取暖油 0.757%，汽油 1.426%，柴油 0.695%，合计 **2.878%**（用 2025 年 10 月指数算是 2.08%）。校验：0.02099×139.4324 + 0.97901×100.8729 = 101.6823 ✓。
5. **BFS 油品采价日**（Methodische Grundlagen LIK Dez 2020=100，2022，第 15 页）："Die Preise der Erdölprodukte (Benzin und Heizöl) werden aufgrund ihrer starken Schwankungen zweimal monatlich (fixer Tag zu Beginn und in der Mitte des Monats) erfasst." 附录 1："Heizöl 2x pro Monat"、"Treibstoff 2x pro Monat"。其他商品在每月前两周采价。（Basel-Stadt 的 LIK 简介说"1. und 3. Woche"，那份 PDF 现在 404，没能读原件，所以以 BFS 原文为准。）
6. **TCS 全国平均油价**（表"Entwicklung des durchschnittlichen Benzinpreises im 2026"，读取 2026-11-26）：BF95 / BF98 / 柴油
   - 03.09 2.01/2.12/2.26；19.09 2.14/2.25/2.46
   - 04.10 2.13/2.24/2.43；23.10 2.13/2.24/2.42
   - 06.11 1.99/2.10/2.34；11.11 1.94/2.05/2.32；18.11 1.89/2.00/2.29；24.11 1.83/1.94/2.23
   - AWP（cash.ch 2026-11-06 17:44）："Innert Wochenfrist ist der vom TCS ermittelte Durchschnittspreis für Bleifrei 95 damit um 12 Rappen oder knapp 6 Prozent gesunken"；柴油 "nur um 6 Rappen auf 2,34 Franken gesunken"；Brent 周五 "gut 97 US-Dollar"，一周前 118 美元。
   - BFS 自己的平均价格（su-d-05.02.91）：10 月 BF95 2.12、柴油 2.41；9 月 2.02 / 2.27；8 月 1.95 / 2.18。和 TCS 同月读数差 1–2 Rp（9 月差得多，因为 TCS 19.09 那次在 BFS 月中采价日之后跳涨）。
7. **HeizOel24 每日瑞士取暖油报价**（CHF/100 l，3,000 l，全国平均，含税；每篇市场新闻里的表格，文章发布时的快照）：10-01 169.40，10-02 162.59，10-05 166.13，10-12 171.87，10-13 172.45，10-14 176.94，10-15 172.91，10-16 170.82；11-02 172.81，11-03 172.42，11-04 173.54，11-12 157.60，11-13 156.91，11-16 155.51；之后继续跌：11-18 144.03，11-26 137.73。网站 robots.txt 禁止 ChartHandler/JsonHandler 接口，本次没碰；只读了允许访问的新闻文章页（85 篇，2026-07-31 到 11-26）。
8. **房租**：Wohnungsmiete（房租指数 + 新加入的自住房推算租金）季度变化：2025-11 +0.224%，2026-02 +0.466%，2026-05 +0.461%，2026-08 +0.430%。BWO 2026-09-01："Der hypothekarische Referenzzinssatz beträgt 1,25 Prozent und verbleibt damit auf demselben Stand"，自 2025-09-02 起不变，下次公布 2026-12-01。2025 年 11 月房租涨得少，是因为 2025-09 参考利率从 1.50% 降到 1.25% 后的降租；今年没有新的降租理由，所以 11 月房租很可能比去年涨得多（对 Yes 有利，约 +0.04 个百分点）。

## 计算（build_model.py）

- **11 月油价对 10 月**（按 BFS"月初 + 月中"两个采价日）：
  - 汽油：月初那天在"06.11 前一周的水平 2.11"和"06.11 的 1.99"之间；月中那天在 18.11 的 1.89 和 11.11 的 1.94 之间；10 月基数取 TCS 两次读数均值 2.130。结果 −4.93%（最有利 Yes）、−6.92%（中间）、−8.92%（最不利）。
  - 柴油：同样方法，−2.68% / −3.61% / −4.54%（基数 2.425）。
  - 取暖油：15 种取日规则（月初第 1–3 个工作日 × 月中"12–16 日当天或之后第一个工作日"），用 HeizOel24 报价复算 BFS 9 月 +8.20%、10 月 +9.81% 的取暖油环比。拟合最好的 4 条规则（均方根误差 1.4–1.7 个百分点）给出 11 月 −3.2% 到 −4.1%；15 条全部的范围 −1.33% 到 −5.20%。
- **油品对 11 月环比的拉动**：−0.099（最有利 Yes）/ −0.151（中间）/ −0.198（最不利）个百分点。剩下 97.1% 的篮子 11 月环比要 ≥ −0.019% / +0.035% / +0.083%。
- **用 2026 年篮子重跑历年 11 月**：314 个末级项目，每项取第 Y 年 10→11 月的变化（没有历史的项目用上一级汇总），按 2026 年 10 月份额加权；油品换成上面的 3 种情景；房租取历史值或 +0.22% / +0.45% / +0.70%；趋势调整做和不做两种（减去"该年剔除油品同比 − 2026 年 0.63%"的 1/12）。
  - 2016–2025 共 10 年 × 3 × 4 × 2 = 240 个变体：11 月同比 1.02%–1.60%，**5/240** ≥ 1.55%（都在"油价跌得最少 + 房租 +0.70%"那一角：2017、2021 各 2 个，2022 1 个）。
  - 中间情景 + 房租 +0.45%：1.20%–1.49%（趋势调整后 1.12%–1.50%），0/10。
  - 不换油品（油品用历史变化，2026 权重）：2016–2025 有 3/10 年达到 −0.117%（2017、2021、2022）。也就是说，没有 11 月油价下跌这条信息，单看季节规律 Yes 大约三成。
  - **不利结果**：2008–2015 的类比年 192 个变体里 105 个 ≥ 1.55%（同比 1.15%–1.84%）。原因主要是旅游项：那 8 年 11 月出境包价游 −0.3% 到 +2.4%、酒店 −0.2% 到 −3.3%；2016–2025 每一年都是包价游 −8.5% 到 −2.0%、酒店 −7.1% 到 −3.8%。BFS 方法文件（2022）只说现行包价游样本"stützt sich auf die beliebtesten Reiseziele der Schweizerinnen und Schweizer (2015)"，我没找到更明确的方法断点说明，只能说数据上有明显分界。
  - **燃气敏感性**：11 月燃气若涨 5%（份额 0.563%），2016–2025 变体里 17/240 ≥ 1.55%；涨 10%，26/240，最高 1.65%。瑞士燃气价格历史上多在 1/4/7/10 月调，11 月只有 2021（+1.7%）和 2022（+2.1%）动过；2026 年 10 月 +2.4%。欧洲批发气价今年大涨（法国 11-01 参考价 +6.6%），这是 Yes 方向最主要的上行风险，但没找到瑞士燃气公司 11 月调价的公告。
- 其他已知风险：门诊医生服务 10 月 −2.98%（新 TARDOC 价格统计方法，BSS 方法报告 2026-10-22），11 月是否再调整不清楚（权重 2.784%）。

## 我的概率

P(≥1.6%) ≈ **8%**（区间 4%–20%）。2016–2025 类比几乎全部落在 1.6% 以下；上行风险来自：燃气 11 月大幅调价、房租涨幅超过 +0.7%、BFS 油品采价日比我假设的更早（例如 11-02 之前的价格）、医疗或旅游项出现异常。如果把 2008–2015 也算作同等可信的类比，概率会到 20% 以上。

## 候选事实

1. **【选定】门槛 −0.117% + BFS 采价日的油价 + 2026 篮子重跑历年 11 月** → No。
   - 事实和日期：BFS 10 月明细表（2026-11-03）、BFS 方法文件（2022）、TCS 表（最新一行 2026-11-24）、HeizOel24 每日报价（到 2026-11-26）、AWP 2026-11-06。
   - 为什么 forecaster 大概率没有：用德、法、英文搜了"瑞士 11 月通胀预测""Teuerung November 2026 Prognose""inflation Suisse novembre 2026"，没找到任何机构或媒体对 11 月 LIK 的具体预测，也没有人把油价下跌换算成 LIK 门槛。未取整同比 1.456%、−0.117% 门槛、油品 2.88% 有效份额、"月初 + 月中采价"、HeizOel24 取暖油日价、2016 年后 11 月旅游项的季节规律，这些都只在 BFS 原始表格和小众网站里。
   - 新颖度风险（坦白说）：**瑞士油价 11 月下跌本身是公开新闻**（AWP/cash.ch 06.11、Keystone-SDA 多家转发 TCS 数字）。奖池已被领过 2.74，那份证据可能正是"油价下跌"。德国 CPI 的教训是：核心数据如果是人人能看到的新闻，计算再多也可能判 duplicate。本 note 的核心是 BFS 明细表的门槛和 2026 篮子类比（别人不会去读的原始记录），油价只是其中一个输入，但 duplicate 风险仍估计 30–40%。
2. 【备选，同向 No，不单独交】只交"10 月同比未取整 1.456%，照搬去年 11 月环比得 1.5%"：基数效应，forecaster 用取整数字也能估个大概，价值低。
3. 【备选，同向 No，不单独交】HeizOel24 取暖油采价日下跌 −1% 到 −5%：只影响 −0.01 到 −0.04 个百分点，单独不够。
4. 【不提交，反方向】房租今年季度涨 0.43–0.47%（去年 11 月 0.22%）、欧洲气价上涨、10 月实际值高于共识（1.5% 对 1.3%）、Raiffeisen（2026-11-09）说 SNB 可能 12 月开始退出零利率。
5. 【不可用】BWO 12-01 公布的参考利率（不影响 11 月指数，而且可能在证据截止之后）；巴塞尔、苏黎世城市指数（和 LIK 同日或之后发布）。

## 选定提交

- 草稿：`submissions/20261126_swiss-cpi/note.txt`（英文，4,394 字符，四段：Fact / Source / Relevance and direction / Working）。
- 3 项：
  1. note
  2. 链接：https://www.tcs.ch/de/camping-reisen/reiseinformationen/wissenswertes/fahrkosten-gebuehren/benzinpreise-schweiz.php （HTTP 200 无跳转；WebFetch 能读出 10、11 月各行）。备选：BFS 明细表 https://dam-api.bfs.admin.ch/hub/api/dam/assets/36970582/master （HTTP 200 无跳转，xlsx 5.6 MB，judge 可能读不了，所以数字放进 CSV 和 note）。
  3. 附件：`submissions/20261126_swiss-cpi/swiss_cpi_nov2026_working.csv`（62 KB）：来源 URL、门槛和取整校验、油品份额、BFS 平均价格、TCS 读数、取暖油取日规则和拟合、油品拉动、432 个类比变体、汇总、单项历史、燃气敏感性、HeizOel24 每日报价及每篇文章 URL。
- note 里引用的 URL 都用 curl 查过（2026-11-26）：BFS 两个 dam-api 链接 200；TCS 200；cash.ch 200；HeizOel24 文章（带 slug 的完整地址）200，不带 slug 的短地址会 301 跳转，所以 note 里用完整地址。

## 来源（读取日期都是 2026-11-26）

| 来源 | 发布 | 链接 | 本地副本 |
|---|---|---|---|
| BFS 新闻稿 LIK 2026 年 10 月（PDF） | 2026-11-03 | https://dam-api.bfs.admin.ch/hub/api/dam/assets/36894294/master | sources/bfs_lik_oct2026_press_release_2026-0059-d_retrieved20261126.pdf（文字版 _text.txt） |
| BFS 新闻稿网页 | 2026-11-03 | https://www.bfs.admin.ch/de/newnsb/UA8hylpLYO6i | sources/bfs_newnsb_UA8hylpLYO6i_de_retrieved20261126.html |
| statistik.admin.ch 10 月 LIK 页面（附件列表） | 2026-11-03 | https://statistik.admin.ch/de/news/2026-0059 | sources/statistik_admin_news_2026-0059_retrieved20261126.html |
| BFS LIK 明细表 su-d-05.02.66（指数、环比、同比、权重，1982-12 起） | 2026-11-03 | https://dam-api.bfs.admin.ch/hub/api/dam/assets/36970582/master | sources/bfs_su-d-05.02.66_lik_detail_index_retrieved20261126.xlsx |
| BFS LIK 2026 权重表 su-d-05.02.11 | 2026-11-03 | https://dam-api.bfs.admin.ch/hub/api/dam/assets/36970576/master | sources/bfs_su-d-05.02.11_lik_weights_retrieved20261126.xlsx |
| BFS LIK 能源平均价格 su-d-05.02.91 | 2026-11-03 | https://dam-api.bfs.admin.ch/hub/api/dam/assets/36970598/master | sources/bfs_su-d-05.02.91_energy_avg_prices_retrieved20261126.xlsx |
| BFS LIK Methodische Grundlagen（Dez 2020=100） | 2022 | https://dam-api.bfs.admin.ch/hub/api/dam/assets/20984927/master | sources/bfs_lik_methodische_grundlagen_2022_853-2000_retrieved20261126.pdf |
| TCS 2026 年平均油价表 | 最新一行 2026-11-24 | https://www.tcs.ch/de/camping-reisen/reiseinformationen/wissenswertes/fahrkosten-gebuehren/benzinpreise-schweiz.php | sources/tcs_benzinpreise-schweiz_retrieved20261126.html |
| AWP / cash.ch "Benzinpreis in der Schweiz sinkt wieder unter 2 Franken" | 2026-11-06 17:44 | https://www.cash.ch/news/benzinpreis-in-der-schweiz-sinkt-wieder-unter-2-franken-983271 | sources/cash_awp_benzinpreis_unter_2_franken_20261106_retrieved20261126.html |
| HeizOel24 市场新闻（每工作日一篇，含瑞士取暖油报价表） | 2026-07-31 到 11-26 | 例如 https://www.heizoel24.ch/news/artikel/005392-oelpreise-geben-vor-putin-treffen-nach-12-11-2026 ；全部 URL 在 CSV | sources/heizoel24_articles_retrieved20261126/（85 篇）、sources/heizoel24_ch_daily_quotes_retrieved20261126.csv |
| BWO 参考利率新闻稿 | 2026-09-01 | https://www.admin.ch/de/newnsb/Ozmbl-Ca5Ee4 | sources/bwo_referenzzinssatz_20260901_retrieved20261126.html |
| BWO 参考利率新闻稿 | 2026-03-02 | https://www.admin.ch/de/newnsb/R0jrFaoqLAtgPEOHaRvTI | 只核对，没存 |
| Raiffeisen Check conjoncturel（新颖度/背景，不是证据） | 2026-11-09 | https://allnews.ch/sites/default/files/20261109_Raiffeisen_check-conjoncturel-11-2026.pdf | sources/raiffeisen_check_conjoncturel_11-2026_retrieved20261126.pdf |
| BSS 方法报告：门诊医生服务价格统计（背景） | 2026-10-22 | https://dam-api.bfs.admin.ch/hub/api/dam/assets/36971145/master | 只在 scratchpad |

## 新颖度和反证检查（本 agent 做的，评审还会独立再做）

- 新颖度：英文 "Swiss CPI November 2026 preview/forecast"、德文 "Teuerung November 2026 Prognose / Ökonomen erwarten"、法文 "inflation Suisse novembre 2026 prévision"：没有找到 11 月具体预测；能找到的是 10 月实际值、SNB 9 月预测（媒体转述 Q4 约 1.2%，未在 SNB 原文核实）、Raiffeisen/UBS/KOF 的全年预测（2026 年均 0.3%–0.7%）。
- 反证：搜了"瑞士 11 月燃气涨价""Energie 360 / SIG 11 月调价"，没找到瑞士公告（只有德国、法国的）；没找到瑞士 11 月油价上涨的报道；TCS 和 HeizOel24 的 11 月数据都是下跌。没找到 BFS 改变油品采价日的说明。

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

教训（提交后补）：

## 结果（按 7.0 线提交）
| 提交 id | 时间 (UTC) | verdict | 奖励 |
|---|---|---|---|
| 34dea37b-6432-43f0-8fe8-1db7b03ab8ad | 2026-11-26 17:51:21 | duplicate（"We already have this information."） | 0（名额退回） |
教训：和德国 CPI 一样，"油价下跌 + 门槛换算"这一类第二次被判重复。以后 CPI 类市场的油价事实一律视为已交。

## 存量扫描（2026-11-28 22:30 UTC，会话 A 快速通道）：没有新记录
上次领奖 2026-11-26 15:27 UTC 之后没有出现影响 11 月 LIK 价格的瑞士一手记录（BWO 参考利率 12-01 出、KOF 11-30、PMI 12-01 07:30 都在截止后或不是价格记录；燃气只查到德国涨价）。方向判断不变：P(≥1.6%) 约 8–20%，市场 0.46。不交。

## Volume-mode draft (2026-11-29, subagent)
Draft submissions/20261129_swiss-cpi-vol/note.txt (No): threshold m/m -0.1171% from su-d-05.02.66 + Nov m/m history (3/10 of 2016-2025 reach it). Not submitted.
