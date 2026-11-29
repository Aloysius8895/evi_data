# 瑞士战争物资法修正案公投（2026-11-29）

研究日期 2026-11-26（UTC），单 agent 约 60 分钟。所有读取日期均为 2026-11-26。

## 市场信息（从 markets/latest.json 抄）

- 问题：Will Swiss voters approve the 19 Dec 2025 amendment to the War Materiel Act in the federal vote of Nov 29, 2026?
- 地址：0x191257a08df3a827a9a02fa54926ed9507b4497a
- 类别 / tier：votes_government / A，wave 1
- 证据截止 (evidenceCutoffAt, UTC)：2026-11-28T06:00:00Z；closesAt 2026-11-29T06:00:00Z
- 当前 yes 赔率：0.54932（Polymarket 约 0.49，只作背景，不是证据）
- 裁决来源 (dataSources)：admin.ch votes 页面、seco.admin.ch/en/referendum-wma、opendata.swiss、srf.ch/news、swissinfo.ch
- 裁决标准原文：

> - "Yes": Wins if the amendment of 19 December 2025 to the Federal Act on War Material (LFMG) receives a majority of valid votes cast in the Swiss federal popular vote held on 29 November 2026, with the official result confirmed strictly after 2026-11-24T09:17:34.020Z and at or before 2026-11-29T14:00:00.000Z.
> - "No": Wins if the amendment … does not receive a majority of valid votes cast … with the official result confirmed strictly after 2026-11-24T09:17:34.020Z and at or before 2026-11-29T14:00:00.000Z.
> Clarifications: The result is determined by the share of valid popular votes (not a double majority of voters and cantons, as this is an optional referendum subject only to a popular majority).

要点：
- 只看全国有效票的 Yes 是否过半，不需要州多数。swissvotes 数据集里这项（anr 693）的 rechtsform = 2，即任择性公投，和裁决标准的说明一致。来源：swissvotes.ch dataset，读取 2026-11-26，`sources/swissvotes_dataset_retr20261126.csv`。
- 时间窗：结果须在 2026-11-29 14:00 UTC（瑞士时间 15:00 CET）前"official result confirmed"。投票站 12:00 CET 关闭，联邦办公厅的全国临时结果通常要到下午晚些时候才齐。这个时间窗会不会导致"两边都不满足"，我**没有研究**，留作未核实的风险点。它不偏向 Yes 或 No，所以不影响方向。

## 提交前检查（本 agent 按指示没有运行任何 `npm run evidence` 命令）

- [ ] `entry-state --market 0x191257a08df3a827a9a02fa54926ed9507b4497a`
- [ ] `list --market 0x191257…`
- [ ] `limits`
- [ ] `claim --market 0x191257… --note "gfs.bern W2 vs official result shift, 29 optional referendums 2020-2026"`

## 已确认的基础事实（多数已被广泛报道，forecaster 大概率已有）

1. **gfs.bern / SRG 第二波**：Ja 49%（不变），Nein 46%（+5），未决定 5%（−5）。实地调查 2026-11-04 至 11-11，样本 13,527，±2.8 个百分点，2026-11-18 发布。原文："Aktuell würden 49 Prozent bestimmt oder eher zustimmen (unverändert), während 46 Prozent die Vorlage ablehnen (+5 ppt.)."
   - 来源：https://www.gfsbern.ch/de/news/2-srg-trendumfrage-zur-eidg-abstimmung-vom-29-november-2026/ （副本 `sources/gfsbern_W2_20261129_retr20261126.md`）
   - 详细报告（cockpit）：https://cockpit.gfsbern.ch/de/cockpit/trend_w2_29112026-2/ （副本 `sources/gfsbern_cockpit_W2_20261129_retr20261126.md`）。其中较少被报道的细节：
     - "35 Prozent sind bestimmt dagegen (+9 ppt.), während 33 Prozent bestimmt dafür sind (+4 ppt.)"，即坚定反对多于坚定支持。
     - 各党支持者：FDP 79% Ja、SVP 66%、Mitte 66%、GLP 54%（−6）。反对方面 Grüne 77% Nein、SP 75% Nein。无党派 53% Nein（+11）。
     - "Eine klare Konsolidierung zugunsten der Behördenvorlage ist bislang nicht erkennbar."
     - 投票意愿 52%，高于长期平均 47.3%。原文："Überdurchschnittlich mobilisiert sind insbesondere ältere Stimmberechtigte sowie Sympathisant:innen der Grünen, der SP, der FDP und der GLP."
2. **gfs.bern 第一波**：49 / 41 / 10，实地调查 2026-10-05 至 10-18，样本 14,874，2026-10-23 发布。来源：SRF https://www.srf.ch/news/erste-srg-umfrage-beim-kriegsmaterialgesetz-ist-noch-alles-offen ；gfs.bern 页面副本 `sources/gfsbern_W1_20261129_retr20261126.md`。
3. **Tamedia/20 Minuten（LeeWas）**：
   - 第一波 44 Ja / 47 Nein / 9 未决定，2026-10-07/08 调查，样本 11,239，±1.6，2026-10-14 发布。来源：blue News https://www.bluewin.ch/de/news/schweiz/umfrage-ausgang-bei-abstimmung-zu-kriegsmaterialgesetz-noch-offen-li.3634866
   - 文中称"zweite Abstimmungsumfrage"的一波：49 Ja / 48 Nein / 3 未决定，2026-11-18 发布。原文："Derzeit würden 49 Prozent der Bevölkerung die Vorlage annehmen, 48 Prozent lehnen sie ab." 各党支持者：FDP 75% Ja，SP 76% Nein，Grüne 86% Nein。文章没有给出实地调查日期。来源：https://www.20min.ch/story/abstimmungsumfrage-feuerwerksverbot-vorn-mehrwertsteuer-erhoehung-unter-druck-103669037
4. **YouGov 第二波（最后一波）**：Ja 42 / Nein 37，约五分之一未决定（只读了搜索摘要，原文未打开核实）。https://yougov.com/de-de/artikel/56001-fairness-initiative-bricht-ein-kriegsmaterialgesetz-bleibt-offen-wie-will-die-schweiz-am-29-november-abstimmen
5. **议会表决和党派建议（Parolen）**，来源 swissvotes 数据集（anr 693）：
   - 国民院 122:68，联邦院 31:11。公投签名 58,767 个有效。发起方："SP, Grüne, EVP, PdA, GSoA, verschiedene Hilfswerke u.a."
   - 建议 Ja：FDP、SVP、Mitte、GLP、EDU、economiesuisse、SGV、SAV，以及 Allianz Sicherheit Schweiz、Schweizerische Offiziersgesellschaft、Schweizer Schiesssportverband、Swissmem。
   - 建议 Nein：SP、Grüne、EVP、PdA、GSoA。SBV 代码 3（Stimmfreigabe）；Travail.Suisse 代码 5（含义没查 codebook）。
   - 偏离母党的：pdev-glp_NE = 5，pdev-jglp_CH = 2（青年 GLP 建议 Nein）。
   - 按 2023 年国民院选举得票折算，ja-lager 为 65.02%，nein-lager 为 30.72%。
6. **竞选预算（EFK 申报）**：据 SRF 报道，Ja 方约 300 万瑞郎，Nein 方 58 万瑞郎。原文标题："Ja-Kampagne zum Kriegsmaterialgesetz mit drei Millionen Budget"。我只读了搜索摘要，原文未打开；EFK 应用 https://politikfinanzierung.efk.admin.ch/app/de/campaign-financings 是 JS 页面，详情没有抓到。已被 SRF 报道，不新。

## 候选事实（按新颖度 × 影响排序）

### 1.（选定）gfs.bern 第二波到正式结果的历史偏差：29 次任择性公投（2020-09 至 2026-06）

- **事实**：2020-09-27 到 2026-06-14 共有 29 次联邦任择性公投（rechtsform 2），这是该区间的全部样本。计算口径：正式 Yes 得票率减去 gfs.bern 第二波的两方 Yes 份额，即 Yes/(Yes+No)。结果：平均 −4.45 个百分点，中位数 −4.26，标准差 3.87，范围 −12.29 到 +1.40。
- 本次第二波 49/46，两方份额 51.58%。加上平均偏差，预测 47.13%，±1 个标准差区间为 43.26–50.99。正态近似下 P(Yes>50) ≈ 0.23。按经验计数，偏差好于 −1.58（足以让本次过半）的只有 8/29。
- 二波领先方与最终胜方一致：26/29。
- 只看两方份额在 45–56 的 12 个接近案例：平均 −3.44，标准差 4.13。
- **反方向的事实（必须一起看）**：最近两次都是正偏差。个人所得税单独申报（2026-03-08）+0.09。民役法（Zivildienstgesetz，2026-06-14）+1.40：二波 48/46/6，最终 52.46% 通过。它和本案最像，都是军队相关、由左翼发起公投、二波几乎打平。2020 年战斗机采购：二波 56/40，最终 50.13%，偏差 −8.20。
- **数据来源**：
  - 二波数字：gfs.bern cockpit 详细报告（每次投票一页，副本 `sources/gfsbern_w2_history/ck_*.md`）。2020-09-27 的四项用 SRF 对同一 gfs.bern 调查的报道（2020-09-16 发布，实地调查 2020-09-02 至 09-10）：
    - 战斗机：https://www.srf.ch/news/kampfjetbeschaffung/umfrage-zu-den-abstimmungen-stabiles-ja-fuer-neue-kampfjets
    - 狩猎法：https://www.srf.ch/news/jagdgesetz/umfrage-zu-den-abstimmungen-knapper-nein-trend-jagdgesetz-droht-abschuss-an-der-urne
    - 儿童扣除：https://www.srf.ch/news/kinderabzuege/umfrage-zu-den-abstimmungen-kehrtwende-bei-den-kinderabzuegen-neu-ist-eine-mehrheit-dagegen
    - 陪产假：https://www.srf.ch/news/vaterschaftsurlaub/umfrage-zu-den-abstimmungen-deutliches-ja-zum-vaterschaftsurlaub
  - 正式结果：BFS 开放数据 `https://ogd-static.voteinfo-app.ch/v1/ogd/sd-t-17-02-<YYYYMMDD>-eidgAbstimmung.json` 的 `jaStimmenInProzent`，副本在 `sources/bfs_ogd/`。29 个值和 swissvotes 的 `volkja-proz` 逐一核对，0 处不符。
- **数据表和脚本**：`sources/gfsbern_W2_vs_result_2020-2026.csv`、`calc_w2_vs_result.py`、`mk_sub_csv.py`。
- **方向**：No。
- **为什么 forecaster 大概率没有**：媒体只报了"49/46、偏 Ja 的僵局"和 gfs.bern 的一句定性话："Wenn eine Behördenvorlage das Ja nicht ausbauen kann, wird es schwierig"。watson 2026-11-18 的分析文章也没有做历史偏差计算。把 29 次二波数字逐页从 gfs.bern cockpit 抄出来，再和 BFS 结果对齐，要花功夫，算是"在官方数据上做计算"。
- **弱点（要坦白）**：
  1. 这是一个基准率计算，不是新消息。
  2. 2026 年两次正偏差可能说明 gfs.bern 的方法或加权有变化。我没查到方法变更的直接证据，样本也只有 2 个。
  3. 2020 年四项的二波数字来自 SRF 转述，不是 gfs.bern 原页。SRF 另一篇文章给战斗机的数字是 58/39，那是第一波（2020-08-03 至 08-17 调查，见 https://www.srf.ch/news/abstimmungsumfrage-die-umfrageergebnisse-zu-den-fuenf-eidgenoessischen-vorlagen ）。
  4. 如果评审认为"民调基准率"已经在市场上（市场证据多），可能判 accepted no reward。

### 2.（备选）坚定反对 35% > 坚定支持 33%

- 来源：gfs.bern cockpit，2026-11-18。
- 历史上有同样记录的两个案例（同一来源，副本在 `sources/gfsbern_w2_history/`）：
  - 媒体法案 2022：bestimmt dagegen 35 / bestimmt dafür 28，结果 45.42%，未通过。
  - 预扣税法 2022：31 / 29，结果 47.99%，未通过。
- 但很多报告没有给出坚定支持/反对的拆分，样本太少，做不成系统统计。方向 No；新颖度中等，影响小。

### 3.（备选，未做完）LeeWas/Tamedia 最后一波和正式结果的历史偏差

- 本次 49/48/3，两方份额 50.5%。LeeWas 的历史误差可能比 gfs 小。如果它没有系统性偏 Ja，这一项会削弱候选 1。
- 需要从 tamedia.ch 的 PDF 报告逐次抄数字，时间不够，没做。下一步优先做这个，可作为第二次提交，或用来校正自己的概率。

### 其他线索（未核实，未用）

- 苏黎世市、日内瓦等地的邮寄投票参与率（行为数据）。gfs 报告说左翼动员强，高参与率可能偏 No。没时间抓。
- EFK 预算原始记录（JS 页面，需要点击进入详情）。
- 法语区、意大利语区的地方报纸后期报道：没查。

## 选定提交

- 草稿：`dephi_agent/submissions/20261126_swiss-war-material/note.txt`（英文，约 4,070 字符，四段）
- 附件：`dephi_agent/submissions/20261126_swiss-war-material/gfsbern_w2_vs_result.csv`（29 行、每行来源 URL、汇总计算）
- 链接：gfs.bern 2026-11-18 第二波页面（note 里已写明）
- 合计：note + CSV + 1 个链接 = 3 项

## 我的概率

P(Yes) ≈ 0.40。理由：
- gfs 的历史偏差模型给出约 0.23。
- 但最近两次 gfs 的偏差是正的，其中民役法几乎就是同类案例。
- Tamedia 49/48 的两方份额是 50.5%。
- 高参与率加左翼动员，略偏 No。
- 综合看，No 略占优，但不确定性很大。

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

教训：

## 冷门来源第二轮（2026-11-27）

研究 agent，2026-11-27 05:20–06:10 UTC。原始副本在 `sources/round2_20261127/`（文件名带 `retr20261127`）。脚本：`calc_foeg_tonality.py`、`calc_leewas_last_vs_result.py`（用法：在 `sources/` 下 `python -I -X utf8 ../<脚本> <参数>`，参数见脚本头部 `sys.argv`）。没有运行任何 `npm run evidence`。

### A. fög 媒体调性（选为草稿，方向 No，但自评低于 7.0）

- **事实**：苏黎世大学 fög《Abstimmungsmonitor November 2026 – Zwischenbericht》（封面日期 18.11.2026；新闻页日期 17.11.2026；PDF 服务器 Last-Modified 2026-11-17 21:46:54 GMT；读取 2026-11-27 05:24 UTC）给本案的媒体调性指数 **−1**，162 篇报道。原文（p.3）："Beim Kriegsmaterialgesetz halten sich Zustimmung und Ablehnung die Waage ( –1) – ein Hinweis darauf, dass es bei dieser Behördenvorlage mehr Kritik gibt als sonst." 同一报告：德语区媒体 −9、法语区 +15（p.4）；AHV 加税 +5，Fairness −14，Feuerwerk −5。
  - PDF：https://www.foeg.uzh.ch/dam/jcr:e8ca7528-b6fb-4e9a-a866-fe3ed2273e9d/Abstimmungsmonitor_ZB_November_2026.pdf （副本 `foeg_Abstimmungsmonitor_ZB_November_2026_retr20261127.pdf`，文本 `foeg_ZB_November_2026_text_retr20261127.txt`）
  - 新闻页：https://www.foeg.uzh.ch/de/news/2026/abstimmungsmonitor-november-2026.html （副本 `foeg_news_..._retr20261127.html`）。robots.txt 允许全部抓取。
- **图 1 历史数据**：图 1 列出 2018-09 以来 74 个联邦议题的调性和报道量（"Erfasst wurden jeweils 9 Wochen im Abstimmungskampf"）。从 PDF 文本层按图中顺序解析（`foeg_ZB_Nov2026_fig1_parsed_retr20261127.tsv`）。核对：本次四项 +5/−1/−14/−5 与正文一致，报道量 219/162/117/111 与正文一致；往期中期报告给出 Zivildienstgesetz +4（ZB Juni 2026，https://www.foeg.uzh.ch/dam/jcr:5f0d97c3-df5a-4aef-9b15-a6f63c6953d4/Abstimmungsmonitor_ZB_Juni_2026.pdf ，读取 2026-11-27）、Individualbesteuerung +9、Bargeld 反提案 +16（ZB März 2026，https://www.foeg.uzh.ch/dam/jcr:167600dc-0a50-4a5e-806f-3155221478f1/Abstimmungsmonitor_ZB_M%C3%A4rz_2026.pdf ），与图 1 一致。**结论：图 1 的历史值是中期报告口径，和本次 −1 可比。** swissvotes 数据集的 `mediaton-tot` 是终期报告口径（报道量约为图 1 的 1.4 倍，数值也不同，例如 Zivildienst −2、Jagd +2），不能混用。
- **计算**（`sources/round2_20261127/foeg_tonality_vs_result_calc_20261127.csv`）：图 1 里 33 次任择性公投（rechtsform 2）：
  - 调性 ≤ 0：10 次，通过 3 次（Versichertenüberwachung 2018 −12 → 64.72；PMT 2021 −5 → 56.58；Filmgesetz 2022 −7 → 58.42），平均 Yes 46.42%。
  - 调性 > 0：23 次，通过 19 次，平均 57.13%。
  - 调性 −3…+3：5 次（Stempel −1、BVG 0、Autobahn −3、Untermiete −1、Eigenbedarf −1），**0 次通过**。
  - 全部 37 个官方议题（含强制公投、反提案）：≤ 0 有 11 次，通过 4 次。
  - OLS：Yes = 50.88 + 0.271 × 调性，r 0.37，残差 SD 9.27；代入 −1 → 50.61%。
  - **关键弱点**：29 次同时有 gfs.bern 第二波的公投里，调性和"二波→结果偏差"无关（r = −0.04）；Yes ~ gfs 二波 + 调性 的回归里调性系数 −0.007。也就是说，调性的信息基本已经被民调吸收，对已经有民调的 forecaster 增量很小。最像的单例：Mietrecht Untermiete 2024，gfs 二波两方 51.55、调性 −1，结果 48.42% 未通过（本案 51.58、−1）。
- **新颖度**：搜了德语/英语（"Abstimmungsmonitor Kriegsmaterialgesetz Tonalität"等），没有找到任何媒体转述这份报告的 KMG 数字；基准率计算没人做过。原始记录在开市（11-24）前发布。
- **草稿**：`dephi_agent/submissions/20261127_swiss-war-material/note.txt`（2,325 字符）+ 附件 `foeg_tonality_optional_referendums_2018-2026.csv` + 链接（fög PDF），共 3 项。
- **自评**（按 evidence-reviewer 标准）：G1 过（所有数字可在 PDF/CSV/swissvotes 找到）；G2 过（PDF 直链，CSV 每行带来源）；G3 过；G4 过；G5 过（3 项，截止前）。D1 7.5、D2 4、D3 7、D4 6、D5 8 → **加权 6.5，低于 7.0 线**。D2 低的原因就是上面的 r = −0.04。**建议不交**，除非评审给的 D2 明显高于我。
- **方向锁定提醒**：本账户在这个市场还没交过。一旦交这条（No），后面两次也只能交 No。

### B. LeeWas/Tamedia 最后一波 → 正式结果（笔记第 3 项，做完了；方向不稳，不交）

- 数据来源：LeeWas 每份报告第 6 节"Wie genau sind Abstimmungsumfragen in der Schweiz?"自带的表 23/24（2014-02 至 2025-11 每次投票的 LeeWas 最后一波 Ja %、SRG Ja %、结果），取自 2026-06-14 那期第 2 波报告 https://mailing-ircockpit.eqs.com/crm-mailing/2524c584-5a4b-1015-a54b-673d05d60f5f/1532b9c9-632f-437c-be8a-da5e9798096c/d0000131-1f31-4136-8fe0-8bdcadf3e998/Bericht_Welle_2_14062026.pdf （读取 2026-11-27；副本和表格文本在 `sources/round2_20261127/`）。2026 年两次：Individualbesteuerung 53 Ja / 44 Nein（2026-03-08 报告 Tabelle 49，https://mailing-ircockpit.eqs.com/crm-mailing/2524c584-5a4b-1015-a54b-673d05d60f5f/600da2fa-7ea8-4254-92db-b123a019d043/b02115dd-2e60-45e3-9328-e780cf94cd3c/Bericht_Welle_2_08032026.pdf ），Zivildienstgesetz 48/48/4（2026-06-14 报告）。LeeWas 自己写的平均绝对误差 5.8 点（SRG 6.2，"Stand Februar 2026"）。表里没有 BVG 2024。
- 计算（结果 − LeeWas 原始 Ja %，任择性公投；`leewas_last_vs_result_calc_20261127.csv`）：
  - 2014–2026 全部 42 次：平均 +0.81，中位数 +1.81，SD 6.83 → 本次 49 + 0.81 = 49.81（硬币）。
  - 2020-09 起 28 次（与 gfs 同窗口）：平均 −1.09 → 47.91（偏 No）。
  - 2022 起 17 次：平均 +2.62，12/17 次 > +1 → 51.62（偏 Yes）。
  - LeeWas Ja 在 47–51 的 5 次只过 1 次（Zivildienst）。
- 结论：方向取决于窗口选择，没有方法变更的记录可以支撑选哪个窗口；不交。注意：本次 Nov 2026 的 LeeWas 完整报告 PDF 在 EQS 上的链接搜不到，没读到原文（49/48 只来自 20min 文章）。

### C. YouGov 自己的情景规则回测（只拿到 3 个样本，不交）

- YouGov 2026-11-17 文章的情景 1（一半未决定按已决定比例、一半全投 No）给 47.5%。用同一规则套 YouGov 过去最后一波（文本里有数字的）：
  - Liegenschaftssteuern 2025-09（49/40/11，文章 52999）→ 情景 1 52.0，结果 57.73（+5.7）。
  - E-ID 2025-09（55/36/9）→ 57.7，结果 50.39（−7.3）。
  - Zivildienstgesetz 2026-06（37/49/14，文章 54885，"in beiden Fällen ein Scheitern an der Urne das wahrscheinlichere Resultat"）→ 40.0，结果 52.46（**+12.4**）。
  - 2026-03 的 Individualbesteuerung 数字在图表里（文本没有），2024 年的文章没找到。
- 样本太少、正负都有，不交。但 Zivildienst（最像的案例）YouGov 偏 No 12 个点这一点值得主会话知道。来源副本 `yougov_artikel_*_text_retr20261127.txt`。

### D. 提前投票率、EFK 预算

- 投票率：按要求没有重抓，复用 `research/20261128_swiss-turnout/`：苏黎世 J-3 42.3%、巴塞尔 J-3 39.27%，合成指数和 9 月几乎一样（9 月全国 47.07%）。这些只说明投票率，没有找到把它和 Ja/Nein 比例连起来的可靠历史关系，没做成证据。
- EFK 预算：页面是 JS 应用；尝试直接调用它背后的接口被权限系统拒绝，已停止。SRF 已报道 300 万对 58 万，不新。

### 本轮结论

- 能交的只有 A（fög），自评 6.5 < 7.0，建议不交。B、C 方向不稳或样本太少。
- 我的概率不变：P(Yes) ≈ 0.45（gfs 校准偏 No；LeeWas 全样本硬币；Zivildienst 类比偏 Yes；fög 调性偏 No 但和民调重复）。

## 第二轮评审结论（2026-11-27 07:xx UTC）：DROP

- 草稿：fög 媒体调性 −1 加"调性 ≤0 的任择性公投 10 次只过 3 次"（`submissions/20261127_swiss-war-material/note.txt`）。
- 独立评审：DROP，加权 6.5（D1 7、D2 4、D3 8、D4 6.5、D5 7.5）。数字全部核对无误。
- 原因：D2 太低。在已知 gfs 民调的条件下，调性系数几乎为 0（29 次公投回归：Yes% = −3.26 + 0.980·gfs − 0.0066·调性；r = −0.04），forecaster 已有的三份民调基本吸收了这个信号。改措辞救不回来。预计判定：accepted 零奖励约 55%，duplicate 25–30%。
- 评审建议的后续（都没做，理由附后）：
  1. fög 终版报告（预告"Ende November"）如果在 11-28 06:00 UTC 前发布，算新读数；但要先证明调性变化在民调之外有增量，按上面的回归大概率没有。
  2. 邮寄投票率和左右翼倾向投票的连线：没有可靠历史，且可能和投票率市场已交的那条撞。
  3. 把名额留给有一手数据发布的市场。
- 决定：本市场不再投入（主会话，2026-11-27）。研究 agent 估计 P(Yes) ≈ 0.45，评审估计 ≈ 0.42。
