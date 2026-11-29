# 土耳其 11 月 CPI：第二个事实（和 İTO 那条不同）

研究时间：2026-11-26 16:50–17:40 UTC。市场、盈亏平衡（TÜİK 11 月环比 ≥ 1.045% 才印 30.00%）和 İTO 发送规则见 `notes.md`，这里不重复。原始资料在 `sources/second/`，脚本和输出在 `second/`。按指示没跑任何 `npm run evidence`。

## 结论

**选的事实：Türk-İş 11 月"Açlık ve Yoksulluk Sınırı"公报里的安卡拉月度食品涨幅（"mutfak enflasyonu aylık"）。** 但它很弱，**默认不交**。只有 İTO 那条已经发出、并且 Türk-İş 读数把估计往同一方向推的时候，才考虑作为第二条交，而且预计评审过不了 8.0（理由在"新颖度"和"预计评审"两节）。

原因有三条：
1. 样本外没有增益：在 İTO 2023 指数（现在的头条，也是 İTO 那条 note 用的指数）之上加 Türk-İş，滚动样本外 RMSE 从 0.444 变成 0.455，略差（2025-01 至 2026-10，n=22）。
2. 当月就会上通讯社：Foreks 2026-10-30 有快讯"YENİLEME- TÜRK-İŞ: Ankara'da mutfak enflasyonu ekimde aylık yüzde 0,59 oldu"（"更新：Türk-İş：安卡拉 10 月厨房通胀月率 0.59%"），Sözcü、BloombergHT、CNN Türk、Evrensel 也每月报。按评审的"D1 封顶"，核心数据是通讯社稿，D1 最多 6，达不到 PASS 要求的 D1 ≥ 7。
3. 和 TÜİK 的单月关系很松：2026 年 10 月 Türk-İş 0.59%，TÜİK 总指数 2.58%；2025 年 11 月 Türk-İş 4.98%，TÜİK 0.87%。

## 来源

| # | 内容 | 链接 | 发布 (UTC) | 读取 (UTC) | 本地副本 |
|---|---|---|---|---|---|
| T1 | Türk-İş 2026 年 10 月公报 | https://www.turkis.org.tr/turk-is-ekim-2026-aclik-ve-yoksulluk-siniri/ | 2026-10-30 06:58:22（页面 `article:published_time`） | 2026-11-26 16:49 | `sources/second/turkis_ekim2026_post_retrieved20261126.html` |
| T2 | Türk-İş "Açlık & Yoksulluk" 分类（id 500，155 篇，2014-01 起） | https://www.turkis.org.tr/category/aclik-yoksulluk/ ；RSS `.../feed/` | 每月 | 2026-11-26 16:49 | `sources/second/turkis_cat_aclik_retrieved20261126.html` |
| T3 | 同一分类的全部文章（WordPress REST API，2 次请求） | `https://www.turkis.org.tr/wp-json/wp/v2/posts?categories=500&per_page=100&page=1`（page=2 同） | 同上 | 2026-11-26 16:51 | `sources/second/turkis_wpapi_cat500_p{1,2}_retrieved20261126.json` |
| T4 | TÜİK 月度环比、İTO 2023/1995 指数环比 | 沿用 `monthly_pairs.csv`（来自 CBRT 页面和 İTO 门户，见 `notes.md` S1、S4、S5） | — | 2026-11-26 | `monthly_pairs.csv` |

网站条款：robots.txt 对 `User-agent: *` 写 "Content-Signal: search=yes,ai-train=no,use=reference" 和 "Allow: /"，没对 ai-input 表态；只禁训练爬虫。我们只读、不训练，共 5 次请求，每次间隔几秒。

T1 原文（10 月）：
- "MUTFAK ENFLASYONU AYLIK %0,59 ON İKİ AYLIK %33,83 YILLIK ORTALAMA %39,26 OLARAK HESAPLANDI."（"厨房通胀月率 0.59%，12 个月 33.83%，年均 39.26%。"）
- "Ankara'da yaşayan dört kişilik bir ailenin "gıda için" yapması gereken asgari harcama tutarındaki artış, bir önceki aya göre yüzde 0,59 oranında gerçekleşmiştir."（"安卡拉四口之家必需的最低食品支出比上月增长 0.59%。"）

## 发布时间

RSS 里 2026 年各月的发布时间（UTC）：1-30 08:23，2-27 06:23，3-31 10:46，4-30 08:14，6-01 08:06（5 月数据），6-30 10:03，7-30 07:01，8-31 07:00，9-30 06:59，10-30 06:58。往年 11 月：2025-11-28 09:10，2024-11-29 09:22，2023-11-29 06:10，2022-11-30 12:38。

**11 月数据预计 2026-11-30（周一）07:00 UTC 前后**，也可能是 11-27（周五）。地址按惯例是 `https://www.turkis.org.tr/turk-is-kasim-2026-aclik-ve-yoksulluk-siniri/`，以 RSS `https://www.turkis.org.tr/category/aclik-yoksulluk/feed/` 为准。截至 2026-11-26 17:00 UTC 还没发。比 İTO（12-01）早一天。

## 数据处理

`second/parse_turkis.py`（用法见文件头）从 T3 抽每月"mutfak enflasyonu aylık"原文数字，输出 `second/turkis_food_monthly.csv`（每行带原句和链接）。155 篇里 106 个月能和 TÜİK 配对（2015-06 至 2026-10）；49 篇没写月率（2014–2016 年初、2018 年 3–10 月、2019 年几个月、2023 年 2–4 月、2024 年 3 月），没有用水平值自己算来补。核对：用公报里的"açlık sınırı"水平值相除，2023-05 至 2026-10 每个月都和公布的月率一致（2026-02 差 0.01，是舍入）。

注意：2022 年 1 月起 Türk-İş 换了新的营养篮子（"yeni beslenme kalıbı"，见 2022-01 公报），所以主模型只用 2024 年以后。

## 计算结果（`second/joint_model.py`，输出 `second/joint_model_output_20261126.txt`）

| 模型 | n | 式子 | 残差 SD |
|---|---|---|---|
| İTO2023 单独，2024-01..2026-10 | 33 | TÜİK = 0.041 + 0.870·İTO | 0.521 |
| **J1：İTO2023 + Türk-İş，2024-01..2026-10** | 33 | TÜİK = −0.230 + 0.815·İTO + 0.150·TK | 0.435（TK 的 t = 3.80） |
| Türk-İş 单独，2024-01..2026-10 | 33 | TÜİK = 1.773 + 0.290·TK | 1.187（r = 0.45） |
| İTO2023 单独，2026 年 | 10 | TÜİK = −0.074 + 0.974·İTO | 0.520 |
| **J2：İTO2023 + Türk-İş，2026 年** | 10 | TÜİK = −0.078 + 0.862·İTO + 0.125·TK | 0.530（没变好） |
| İTO1995 单独，2015-06..2026-10 | 106 | TÜİK = 0.058 + 0.860·İTO95 | 0.935 |
| J3：İTO1995 + Türk-İş | 106 | TÜİK = −0.038 + 0.728·İTO95 + 0.149·TK | 0.854（t = 4.65） |

样本外（滚动，每个月只用之前的月份拟合）：
- İTO2023，2025-01..2026-10（n=22）：İTO 单独 RMSE 0.444，加 TK 0.455，**加了反而略差**。2026 年 8、9、10 月 TK 低（1.21、1.10、0.59），TÜİK 却比 İTO 单独预测高，加 TK 后误差更大。
- İTO1995（`second/oos_long.py`）：从 2019 起 1.269 → 1.221；从 2022 起 1.199 → 1.081；从 2025 起 0.709 → 0.675。在较弱的旧指数上有小幅增益。

J1 的 11 月残差：2024 年 −0.13，2025 年 −0.61（TK 4.98 时高估）。

Türk-İş 2024-01..2026-10 月率：均值 2.90%，中位数 2.64%，最小 0.05%，最大 8.03%。J1 里 Türk-İş 比"中性值"每低 1 pt，估计降 0.15 pt；中性值（J1 和 İTO 单独两式相等的点）≈ (0.271 + 0.055·İTO)/0.150，İTO = 1 时约 2.2%。

**单独用 Türk-İş 毫无决定力**：截距 1.77，任何正常读数都给出 > 1.045 的估计；残差 SD 1.19。所以不在 İTO 出来前单独交。

## 和 İTO 那条的方向配合规则（已写进 `joint_model.decide()`）

前提：İTO 那条按 `cpi_model.decide()` 的规则发（实际可发区间：İTO2023 ≤ 0.8 发 No，≥ 1.9 发 Yes）。第二条只在第一条之后发，方向必须相同。

| İTO2023 11 月读数 | İTO 那条 | Türk-İş 第二条 |
|---|---|---|
| ≤ 0.8 | 发 No | J1、J2 的经验 P(yes) 都 ≤ 0.30，**并且** TK 把 J1 估计比 İTO 单独再往下推 ≥ 0.10 pt 时，才可以发 No。网格上大致是：İTO 0.4–0.6 时 TK ≤ 1.0；İTO 0.8 时 TK ≤ 0.5 |
| 0.8–1.9 | 不发 | **不发**。样本外没增益，不能拿它单独定这个市场的方向（2025-11 TK 4.98 而 TÜİK 0.87，按它会押错） |
| ≥ 1.9 | 发 Yes | J1、J2 都 ≥ 0.70，**并且** TK 把估计往上推 ≥ 0.10 pt 时可以发 Yes。网格上要 TK ≥ 约 3.5–4.0 |
| 任意 | — | TK 推的方向和 İTO 那条相反：不发（不能把一个反向事实写成支持我们方向的证据） |

网格（J1 P / J2 P，"NO"/"YES" 表示可发）见输出文件末段。

即使落在可发格子里，也要先过独立评审；按下面的预判，多半是 DROP。

## 新颖度和预计评审

- Türk-İş 月率当天上 Foreks 快讯和多家主流土耳其媒体（见上面结论第 2 条；搜索"Türk-İş mutfak enflasyonu ekim 2026"第一页就有 Foreks、Sözcü、borsagundem、24saatgazetesi）。到 12-01 İTO 出来时，它已经是一天前的新闻。zKCelestia 的公开笔记（`tracking/github_intel.md`）也写了"12-01 07:15 UTC 查 İTO、Türk-İş、AA Finans"。
- 我们的增量只有"在 İTO 之上的 Türk-İş 系数"这个计算，规则说"在已上市数据上做新计算"不算新事实。
- 预判：D1 ≤ 6（封顶），D2 约 4（样本外无增益，只是给已交的 İTO 那条加一点），D3 7，D4 7，D5 7 → 加权约 5.8。**过不了 8.0，也过不了 12-03 的 7.5 放宽线。**
- 没搜到有人公开算过 Türk-İş 和 TÜİK 总指数的映射。

## 看过但没选的方向

1. **11 月燃油价格**（`notes.md` 候选 3）：一手档案没打开（Opet API 本次没再试；EPDK 没找到日度档案）。zKCelestia 笔记引 birgun.net 11-25：柴油 11-20 降 6.50 里拉，汽油 11-21 降 2.90 里拉（未核实）。不选的原因：油价是每天的新闻，正是德国 CPI（ADAC 油价）被判 duplicate 的同一类；而且伊斯坦布尔油价已经在 İTO 指数里。
2. **Web TÜFE**（webtufe.com 的网络抓取 CPI）：zKCelestia 笔记写 11 月环比 1.12%（11-24 版），与 TÜİK 的差均值约 +0.06、SD 约 0.38，隐含 TÜİK 约 1.03–1.06%，正好在平衡点上，没有方向。它已出现在别的账户的公开笔记里，撞车风险高。我们没打开 webtufe.com 核实。
3. **TZOB 农产品价格、其他城市商会指数**：TZOB 月报通常在次月初发、也被广泛报道；其他城市指数和 İTO 高度相关，增量不大。本次没深挖。

## 如果要发（11-30 Türk-İş 出来后）

1. 抓 RSS 确认新文章，存 `sources/second/turkis_kasim2026_post_retrieved<日期>.html`，记下 `article:published_time`。
2. 用 `parse_turkis.py` 的同样规则读出 TK（或者重新调一次 REST API 第 1 页再跑脚本），原句和英译填进 note。
3. 12-01 İTO 出来、İTO 那条按规则发完后：
   `python -I "c:\maven\Trading\Evidence Mining\dephi_agent\research\20261202_turkey-cpi\second\joint_model.py" "<...>\second\turkis_food_monthly.csv" "<...>\monthly_pairs.csv" --turkis <TK> --ito2023 <İTO> --write-csv "c:\maven\Trading\Evidence Mining\dephi_agent\submissions\20261127_turkey-cpi-2\turkstat_ito_turkis_monthly_2024_2026.csv"`
   输出 `NO (2nd note)` 或 `YES (2nd note)` 才继续；`DO NOT SEND` 就停。
4. 按输出把 `submissions/20261127_turkey-cpi-2/note.txt` 的 `{...}` 填完（J1、I1、PJ1、J2、PJ2、SHIFT、DIRECTION），删掉所有花括号。3 项：note、`links[]` = Türk-İş 11 月文章、CSV。
5. 交给全新的 evidence-reviewer 评审；交之前照常跑 entry-state、list、limits、claim。

## 结果

（未提交）
