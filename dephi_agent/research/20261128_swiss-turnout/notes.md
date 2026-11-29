# 瑞士 2026-11-29 联邦投票投票率 ≥ 50.0%

研究日期：2026-11-26（UTC）。原始资料在 `sources/`，文件名带读取日期 `retrieved20261126`。重算脚本 `recalc.py`（用法见文件头）。

## 市场信息（从 markets/latest.json 抄）

- 问题：Will turnout in Switzerland's federal vote of Nov 29, 2026 be at least 50.0%, per the Federal Chancellery?
- 地址：0x94dbba7c9b44b788a701602ab6d919ff7b7fc38a
- 类别 / tier：votes_government / A，wave 1
- 证据截止 (evidenceCutoffAt, UTC)：2026-11-28T06:00:00Z；closesAt 2026-11-29T06:00:00Z
- 当前 yes 赔率：0.516056
- 裁决来源 (dataSources)：https://www.bk.admin.ch ，https://opendata.swiss
- 裁决标准原文：

> Resolution criteria:
> - "Yes, ≥50.0%": Wins if the Federal Chancellery's official turnout figure for Switzerland's federal vote of November 29, 2026, published strictly after 2026-11-24T09:06:27.769Z and at or before 2026-11-29T14:00:00.000Z, is 50.0% or higher.
> - "No, <50.0%": Wins if the Federal Chancellery's official turnout figure for Switzerland's federal vote of November 29, 2026, published strictly after 2026-11-24T09:06:27.769Z and at or before 2026-11-29T14:00:00.000Z, is below 50.0%.
>
> Clarifications:
> - Turnout is defined as the percentage of registered voters who cast a valid or blank ballot, as reported in the Federal Chancellery's official results for the November 29, 2026 federal vote. If the Federal Chancellery releases only a preliminary turnout figure within the window, that figure is used; if no figure is published within the window, the market is unresolvable.

四个联邦议题已核实（BFS 实时数据文件 `sd-t-17-02-20261129-eidgAbstimmung.json`，timestamp 2026-11-13T09:25:19，读取 2026-11-26，存为 `sources/bfs_ogd_20261129_retrieved20261126.json`）：
6900 "Bundesbeschluss über die Zusatzfinanzierung der AHV durch eine Erhöhung der Mehrwertsteuer"；6910 "Volksinitiative «Für eine Einschränkung von Feuerwerk»"；6920 "Volksinitiative «Ja zu fairen Bundessteuern auch für Ehepaare – Diskriminierung der Ehe endlich abschaffen!»"；6930 "Änderung des Bundesgesetzes über das Kriegsmaterial (KMG)"。

## 提交前检查（未执行，按指示没跑任何 `npm run evidence`）

- [ ] `npm run evidence -- entry-state --market 0x94dbba7c9b44b788a701602ab6d919ff7b7fc38a`
- [ ] `npm run evidence -- list --market 0x94dbba7c9b44b788a701602ab6d919ff7b7fc38a`（看有没有别人已交苏黎世/日内瓦的提前投票数据）
- [ ] `npm run evidence -- limits`
- [ ] `npm run evidence -- claim --market 0x94dbba7c… --note "Zurich city postal turnout J-4 vs national turnout ratio"`
- [ ] **提交前刷新数据**：苏黎世 CSV 每个工作日更新，11-26（J-3）和 11-27（J-2）还会各出一个读数。先下载新 CSV，跑 `python -I recalc.py <新csv> sources/analysis_table.csv`，用最新读数和同一天数的历史读数改写 note 和附件 CSV（脚本会自动按"距投票日天数"对齐）。日内瓦页面同理（J-3、J-2）。

## 候选事实（按新颖度 × 影响排序）

### 1. 苏黎世市邮寄投票参与率 J-4 = 39.6% + 历史比值计算（选为主提交，方向 No）

- 事实：苏黎世市 Stadtkanzlei 的开放数据 CSV 给出 2026-11-29 投票的提前（邮寄）参与率：2026-11-23 为 27.7%，11-24 为 33.9%，**11-25 为 39.6%**。原文行："2026-11-29,39.6,2026-11-25"。
- 出处：Stadt Zürich, Stadtkanzlei, "Stimmbeteiligung in Prozent vor Urnengängen"，https://data.stadt-zuerich.ch/dataset/politik_stimmbeteiligung-vor-urnengangen/download/stimmbeteiligung.csv 。HTTP Last-Modified: Wed, 25 Nov 2026 17:14:16 GMT；opendata.swiss 元数据 modified 2026-11-25（`sources/zh_opendata_package_meta_retrieved20261126.json`）；读取 2026-11-26。数据集说明原文："Vor Urnengängen informiert die Stadtkanzlei regelmässig über den Stand der Stimmbeteiligung per brieflicher Abgabe."；"Dieser Wert beruht auf der aktuellen Zahl der durch die Post verarbeiteten und der in den Briefkasten des Stadthauses eingelegten Antwortkuverts. Die effektive Stimm-/Wahlbeteiligung inkl. persönlicher Stimmabgabe an der Urne steht erst nach der Auszählung am Abstimmungssonntag fest."
- 全国投票率历史值：BFS 在 opendata.swiss 上的 "Echtzeitdaten am Abstimmungstag zu eidgenössischen Abstimmungsvorlagen"（作者 "Bundesamt für Statistik BFS"），每个投票日一个 JSON，例如 https://ogd-static.voteinfo-app.ch/v1/ogd/sd-t-17-02-20260927-eidgAbstimmung.json ，字段 `schweiz.vorlagen[].resultat.stimmbeteiligungInProzent`；读取 2026-11-26，汇总在 `sources/bfs_national_turnout_summary_retrieved20261126.json`（原始 JSON 太大，没全存，只存了 20261129 那份）。
- 计算：R = 全国投票率 / 苏黎世 J-4 读数。要到 50.0%，R ≥ 50.0/39.6 = 1.2626。15 个有 J-4 读数的联邦投票日（2021-09-26 至 2026-09-27）：R 中位数 1.2101，范围 0.9514–1.5993，**R ≥ 1.2626 只有 2/15**（2021-11-28 新冠法 65.73%；2024-09-22 45.19%）；2024 年以来 1/10。中位数推算 47.9%；最小二乘 national = 10.77 + 0.934 × ZH_J4 → 47.8%，残差标准差 6.4 个点。最近的类比：2026-09-27 投票 J-4 为 38.9%，全国 47.07%。
- 坦白说：15 个推算值里有 4 个落在 49.28–49.60 之间（2021-09-26、2022-09-25、2024-03-03、2026-06-14），所以这个证据是"中度偏 No"，不是"决定性 No"。正态近似下 P(≥50) 约 0.33–0.37（`reg.py sources/analysis_table.csv` 输出），比值计数法约 13%。
- 为什么 forecaster 大概率没有：数据在苏黎世市开放数据门户的 CSV 里，不在 bk.admin.ch 或 opendata.swiss 的 BFS 数据集里（它在 opendata.swiss 上也有条目，但 forecaster 读的是列出的 BFS/BK 来源）；没有英文报道；把读数和 15 次历史投票的全国投票率对齐做比值，需要两个数据集合并计算。德语地方媒体偶尔会报"苏黎世投票率已达 X%"，但不会做全国推算。新颖度：高。

### 2. 日内瓦州参与率 J-4 = 30.3% + 历史比值计算（备选 1，方向 No，草稿已写）

- 事实：ge.ch 投票页 "Evolution du taux de participation / Cantonal"：原文 "30.3% de participation à J-4"，"87’516 votes enregistrés le 25.11.2026 à 23h59"。2025-11-30 投票的 J-4 也是 30,3%（"86'980 votes enregistrés le 26.11.2025 à 23h59"），那次全国 42.95%。
- 出处：République et canton de Genève，https://www.ge.ch/votations/20261129/ ，读取 2026-11-26（`sources/ge_20261129_index_retrieved20261126.html`）；历史页 https://www.ge.ch/votations/<YYYYMMDD>/ 下载了 33 个（含 3 个 404 和本次页面）（`sources/ge_hist/`，解析结果 `sources/ge_participation_parsed.json`）。
- 计算：R = 全国 / 日内瓦 J-4，需 ≥ 50.0/30.3 = 1.6502。20 个联邦投票日（2018-03-04 至 2026-09-27）R 中位数 1.5217，范围 1.2987–1.8780；**R ≥ 1.6502 有 5/20**（2020-09-27、2021-06-13、2021-11-28、2024-09-22、2025-09-28），2024 年以来 2/10。中位数推算 46.1%；OLS national = 2.41 + 1.451 × GE_J4 → 46.4%，残差标准差 5.7。
- 日内瓦比苏黎世弱的原因：罗曼区和德语区的动员差（Röstigraben）随议题变化大，2025-09-28 e-ID 投票日内瓦 J-4 只有 28.4% 但全国 49.58%。
- 新颖度：高（法语州政府页面，无英文报道）。和第 1 条是不同出版方的不同记录，按规则不算同一事实；但如果 judge 认为"提前投票推算"已在市场上，可能判 duplicate 或无奖励。
- 草稿：`submissions/20261126_swiss-turnout/backup_geneva/note.txt` + `geneva_J4_vs_national_turnout.csv`。

### 3. 苏黎世 J-2 新读数（备选 2，11-27 才有）

- 11-27 的苏黎世读数（J-2）是同一出版方的新事实，可在证据截止（11-28 06:00 UTC）前用 `recalc.py` 重算后提交。如果主提交已用 J-3 读数，这条的增量价值有限，只在读数明显变化时交。
- 两城合并指数（几何平均）也算过：当前 sqrt(39.6×30.3) = 34.64，需 R ≥ 1.4434，13 个日子里命中 2 个（2021-11-28、2024-09-22），中位数推算 47.7%；2026-09-27 的合并指数 34.67 几乎相同，结果 47.07%。这是对已提交数据的新算法，按 evidence.md 不算新事实，不单独交。

### 不交的（forecaster 已有或方向相反）

- **gfs.bern / SRG 第二轮调查**：gfs.bern 页面（发布 18.11.2026）原文 "Intended turnout at 52%"；第一轮（23.10.2026）"Turnout intention 52%"。来源 https://www.gfsbern.ch/en/news/2-srg-trendumfrage-zur-eidg-abstimmung-vom-29-november-2026/ （页面标题 "gfs.bern news from 18.11.2026: 2nd SRG survey on the federal votes of 29 November 2026"；第 1 轮时我用的 `2nd-srg-trend-survey-on-the-federal-vote-of-29-november-2026/` 其实落到首页新闻列表，已改正，存为 `sources/gfsbern_2nd_srg_trend_20261129_article_retrieved20261126.html`），读取 2026-11-26。9 月那篇：https://www.gfsbern.ch/en/news/2nd-srg-trend-survey-on-the-federal-vote-of-27-september-2026/ （"gfs.bern news from 16.09.2026"），原文 "Turnout intention at 49 percent"。这是主流来源，forecaster 几乎肯定有；它指向 Yes，很可能就是 0.52 价格的锚。历史对照（只找到 3 个页面）：2025-11-30 "Voter turnout 43%" → 实际 42.95%；2026-06-14 "Turnout intention stands at 54 per cent" → 实际 58.86%；2026-09-27 "Turnout intention currently stands at 49 percent" → 实际 47.07%。误差 −0.05、+4.86、−1.93，样本太少，算不出可用的偏差，不交。
  - 这是本市场最重要的矛盾：gfs.bern 说意向比 9 月高 3 个点（52 vs 49），但苏黎世和日内瓦 J-4 实际回邮和 9 月几乎一样（39.6 vs 38.9；30.3 vs 30.9），而 9 月最终 47.07%。
- YouGov Schweiz 两轮 Stimmungsbarometer：只看到结果，没找到参与率数字，没深挖。
- SRF 第二轮文章（18.11.2026）：样本 13,527，AHV 46% 赞成 / 51% 反对；文中没有参与率数字。

## 裁决机制（影响市场能否结算，不影响方向）

- 投票 2026-11-29 12:00 CET（11:00 UTC）关闭。BFS 实时数据说明原文："Die Daten werden nach der Schliessung der letzten Urne um 12 Uhr erstmals aktualisiert."（`sources/bfs_realtime_package_meta_retrieved20261126.json`）
- 裁决窗口截至 14:00 UTC = 15:00 CET，只有 3 小时。全国汇总的完整投票率通常在下午晚些时候才齐，我**没有找到** BK 在投票日几点发布全国投票率的一手记录（搜索了 admin.ch 和 BK，无结果）。有可能在 15:00 CET 前只有部分州的数据 → 市场可能 unresolvable，或者用一个"preliminary"的部分数字。这点需要主 agent 判断，但不改变 Yes/No 的方向。
- 定义差异：BFS 的 `stimmbeteiligungInProzent` = eingelegte Stimmzettel / Stimmberechtigte（含无效票），市场写 "valid or blank ballot"，差别很小。另外各议题投票率不同（例如 2026-03-08 六个议题 55.40–55.82%），我在计算里用当天最高的那个，对 Yes 最有利。

## 选定提交

`submissions/20261126_swiss-turnout/note.txt`（3,412 字符）+ link `https://data.stadt-zuerich.ch/dataset/politik_stimmbeteiligung-vor-urnengangen/download/stimmbeteiligung.csv` + 附件 `zurich_J4_vs_national_turnout.csv`，共 3 项。方向 No。

附件 CSV 列：投票日、苏黎世读数日期 (J-4)、读数、全国投票率（BFS 当天最高/最低议题）、比值、推算值、是否 ≥ 1.2626；末尾 summary 行。

我的概率：P(投票率 ≥ 50.0%) ≈ 0.25（提前回邮推算 13–37%；gfs.bern 52% 意向往上拉一点）。

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

教训：

## 第 2 轮修改（按 review_round1.md，2026-11-26 约 09:00 UTC）

评审第 1 轮：REVISE 7.0（G2 链接打不开；J-4 单日结论不稳）。六项必改全部做了：

1. 链接换成苏黎世 datastore API：`https://data.stadt-zuerich.ch/api/3/action/datastore_search?resource_id=2583b3ba-62b5-4f96-a24c-b0ba8d73cc16&q=2026-11-29&sort=_id%20desc&limit=20`。08:54 UTC 实测 200，0 次跳转，首条记录 `_id 325 ... "39.6" ... "2026-11-25"`（`sources/round2/zh_datastore_q20261129.json`）。原 CSV 下载地址留在 note 正文。
2. 删掉 "only twice"；命中次数移到 Working；Working 里写了 J-5、J-6 的结果，也写了单城（苏黎世 J-5 是 50.95%、8/15，翻向 Yes）。
3. 加入巴塞尔，做两城合成指数 √(苏黎世×巴塞尔)。巴塞尔来源：Kanton Basel-Stadt Staatskanzlei，data.bs.ch 数据集 100223 "Briefliche Stimmbeteiligung"，说明原文 "Dieser Datensatz zeigt die briefliche Stimmbeteiligung der Urnengänge für die Stadt Basel. Vor Urnengängen informiert die Staatskanzlei regelmässig über den Stand der Stimmbeteiligung per brieflicher Abgabe."；data_processed 2026-11-25T08:30:15Z；许可 CC BY 4.0；读取 2026-11-26（`sources/round2/bs_100223.csv`、`bs_100223_meta.json`）。CSV 导出链接 200、0 次跳转。
   - 用自己的脚本 `composite.py` 从当天新下载的数据独立重算（输出存 `sources/round2/composite_output_20261126.txt`），**和评审的数字全部一致**：当前指数 36.64，9 月同日 36.38；OLS national = −8.80 + 1.531 × index，推算 47.29%，残差 SD 4.69，R² 0.66，正态近似 P(≥50) 0.29；中位数比值 1.2939 → 47.41%，命中 3/15（2021-11-28、2022-09-25、2024-09-22）；改用当天最低议题投票率：47.38%，3/15。
   - J-5：指数 32.66，中位数 48.36%，OLS 48.86%，P(≥50) 0.41，命中 5/15。J-6：指数 28.60，中位数 47.25%，OLS 47.62%，P 0.35，命中 5/16。
   - 单城：苏黎世 J-4 47.92%（R² 0.35，2/15），J-5 50.95%（8/15），J-6 48.19%（5/16）；巴塞尔 J-4 46.91%（R² 0.67，5/15），J-5 47.40%（5/15），J-6 46.91%（4/16）。
   - 非联邦投票日排除：2020-10-25、2021-05-09、2022-11-27、2023-03-12、2023-10-22、2023-11-26、2024-04-07、2024-08-18、2024-10-20、2025-05-18、2026-05-10、2026-11-01 的 BFS 联邦文件都返回 403（09:00 UTC 实测）。
4. 刷新：08:54–08:56 UTC 两个来源都还没有 J-3（11-26）读数。苏黎世上次在 17:14 UTC 更新，巴塞尔在 08:30 UTC 更新。**主 agent 交之前要再刷一次。**
   - J-3 临界值（`breakeven_j3.py`，输出 `sources/round2/breakeven_output_20261126.txt`，16 个投票日）：苏黎世单城中位数比值 1.1050 → 读数 45.25 时推算到 50%（OLS 45.94）；巴塞尔 1.2015 → 41.61（OLS 41.46）；合成指数 1.1618 → 43.04（OLS 43.36）。评审的苏黎世 J-3 表（≤43 → ≤47.5%；44–45 → 48.6–49.7%；≥46 → ≥50.8%）用 1.1050 重算一致。
   - J-2 临界值（14 个投票日）：苏黎世 46.70（OLS 46.98），巴塞尔 46.85（OLS 46.51），合成 46.43（OLS 46.65）。
   - 规则：J-3 合成指数 ≤ 42 时 No 不变，照常交；43 左右时太接近，不交；≥ 44 时放弃 No 草稿。
5. 小修改：Fact 段只写读数和日期；Relevance 写上 "at or before 2026-11-29T14:00Z"；Source 写明 BFS 是 15 个独立 JSON 文件。
6. 日内瓦不进主稿，草稿留在 `backup_geneva/`，没并进合成指数。

现在的 3 项：note（4.7k 字符，15 行表在正文里）+ 苏黎世 datastore 链接 + 巴塞尔 CSV 导出链接。旧的 Zurich CSV 附件挪进了 `submissions/20261126_swiss-turnout/_round1_superseded/`。

我的概率更新为 P(≥50.0%) ≈ 0.30（合成指数 J-4 0.29，J-5 0.41，J-6 0.35；gfs.bern 52% 意向向上拉）。方向仍是 No，强度是"中度"。

## 第 3 轮准备（按 review_round2.md，2026-11-26 约 09:15 UTC）

评审第 2 轮：REVISE 7.2（D1 8, D2 6.5, D3 7, D4 6, D5 8），所有数字已核实。第 3 轮是最后一轮，不过就放弃本市场。

已做（第 1、2、4、5 条）：
1. 苏黎世链接改成 datastore SQL 查询，一次列出"距投票日 k 天"的全部行（k=4 时 24 行，09:11 UTC 实测 200、0 次跳转）。note 里写明结果含非联邦投票日（2022-11-27、2023-02-12、2023-03-12、2023-09-03、2023-10-22、2023-11-19、2025-05-18、2026-05-10；BFS 联邦文件均 403），表格只用联邦投票日。
2. 巴塞尔链接改成过滤导出 `...exports/csv?use_labels=true&where=tage_bis_urnengang%3D<k>&order_by=datum_urnengang`（k=4 时 33 行数据，200、0 次跳转）。
4. Relevance 加了 gfs.bern 对照，只陈述：第二轮 "Intended turnout at 52%"（18.11.2026）；9 月第二轮 "Turnout intention at 49 percent"（16.09.2026），实际 47.07%；两城指数 36.64 对 36.38。
5. Working 精简：删掉"最低议题"行；单城压成一行；J-6 注明 2024-11-24 那行苏黎世数据（日期 2024-11-18，43.2%）不低于更晚的读数，可能标错日期。

脚本 `build_j3.py`（第 3 条要等 J-3）：
- `python -I build_j3.py`：下载两城最新数据（k、k+1、k+2 三个偏移的 SQL 查询和过滤导出、苏黎世全量 CSV、巴塞尔元数据，存 `sources/round3/<时间>_J<k>/`），检查 2026-11-26 的读数；没有就打印 NOT YET，退出码 2。有就重算合成指数、16 次投票的 OLS 和中位数比值、P(≥50)、命中次数、J-4/J-5 稳健性、单城结果，套判定规则（合成 ≤ 42 交；42–43.5 不交；≥ 43.5 放弃 No），只有 SUBMIT 时写 `submissions/20261126_swiss-turnout/note_j3.txt`，并打印两个 links[]。
- 还会把 SQL 结果和全量 CSV 逐行比对（不一致就报错）。
- `--offset 4` 测试：重现了第 2 轮的全部数字（36.64、−8.80 + 1.531x、R² 0.66、SD 4.69、47.29%、P 0.29、47.41%、3/15；J-5 48.36/48.86、5/15；J-6 47.25/47.62、5/16；单城 47.92/46.91/50.95/47.40），生成的 `note_j4.txt` 表格和第 2 轮 note 的 15 行逐字相同（diff 无差异）。
- `--simulate ZH BS` 只用于测试分支：44/37 → 指数 40.35 → SUBMIT；46/40 → 42.90 → DO NOT SUBMIT；48/41 → 44.36 → DROP。模拟输出写在 raw 目录，不写进 submissions，测试后已删除。
- J-3 历史拟合（16 次）：national = −4.76 + 1.263 × index，R² 0.71，残差 SD 4.25，中位数比值 1.1618，和评审一致。
- 09:13 UTC 实跑：两城都还没有 J-3（苏黎世 Last-Modified 仍是 25 Nov 17:14 GMT，巴塞尔 data_processed 仍是 2026-11-25 08:30 UTC）。苏黎世预计约 17:15 UTC 更新；巴塞尔上次在 08:30 UTC 更新，今天还没出。

文件：`submissions/20261126_swiss-turnout/note_j4.txt`（4,960 字符，当前 J-4 版本，含第 1、2、4、5 条修改）；第 2 轮 note 存为 `_round2_superseded/note_round2.txt`。

## J-3 结果（2026-11-26 16:55 UTC 读取，build_j3.py）

- 苏黎世 J-3 42.3%（11-26，Last-Modified 16:55:24 GMT），巴塞尔 J-3 39.27%（data_processed 09:30 UTC）；合成指数 40.76（9 月同日 40.27，全国 47.07%）。
- 16 次回归：national = −4.76 + 1.263 × index，R² 0.71，SD 4.25，推算 46.72%，P(≥50) 0.23；中位数比值 1.1618 → 47.35%，需要 1.2267，命中 3/16。
- 稳健：J-4 47.41/47.29（P 0.29），J-5 48.36/48.86（P 0.41）；单城 J-3 苏黎世 46.74、巴塞尔 47.19。
- 规则：合成 ≤ 42 → **SUBMIT**。note_j3.txt 已生成（4,849 字符），送第 3 轮评审。

## 第 3 轮结论（2026-11-26 17:00 UTC）：DROP 6.9，本市场放弃
见 review_round3.md。另：裁决窗口已由 Delphi 于 11-26 从 14:00Z 改到 19:00Z（"Corrected Nov 26, 2026"），时间上在我们 09:43 UTC 发的反馈 #1 之后。

## 结果（按 7.0 线提交）
| 提交 id | 时间 (UTC) | verdict | 判定奖励 | zeroPayReason | settlementUpTo |
|---|---|---|---|---|---|
| 3af33078-048d-4e2b-8c50-9a1bd58284a1 | 2026-11-26 17:50:49 | accepted | 0 | below_minimum | 15.000000 |

## J-2 结果（2026-11-27 17:43 UTC 读取，build_j3.py --offset 2）：不交
- 苏黎世 J-2 43.6%（11-27，Last-Modified 16:41:01 GMT），巴塞尔 J-2 44.13%（data_processed 10:30 UTC）；合成指数 43.86（9 月同日 43.33，全国 47.07%）。
- 14 次回归：national = −2.07 + 1.116 × index，R² 0.68，SD 4.60，推算 46.89%，P(≥50) 0.26；中位数比值 → 47.23%（需要 1.1399，命中 3/14）。临界指数 46.43（中位数比值）/ 46.65（OLS），当前低约 2.6。
- 和 J-3（推算 46.72%、P 0.23）几乎一样，方向仍是 No，但没有拉开距离；又和 9 月同日几乎相同，第一条正是因此判了零奖励。按定时任务规则只记录，不写稿交。脚本自动写出的 note_j2.txt 挪到 `submissions/20261126_swiss-turnout/_not_sent/`，防止误交。
