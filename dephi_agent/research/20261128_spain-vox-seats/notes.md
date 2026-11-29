# 西班牙大选 Vox ≥ 60 席

研究时间：2026-11-26 约 08:10–09:10 UTC（本机时间 UTC+8，服务器 Date 头核对过）。原始资料在 `sources/`，文件名带读取日期。

## 市场信息（从 markets/latest.json 抄）

- 问题：Will Vox win ≥60 of 350 Congress seats in Spain's Nov 29, 2026 general election, per Interior Ministry provisional results?
- 地址：0x55b0fabfcdf6125415854cc193ecd8cdc75bc382
- 类别 / tier：local_language / A
- 证据截止 (evidenceCutoffAt, UTC)：2026-11-28T06:00:00Z；closesAt 2026-11-29T06:00:00Z
- 当前 yes 赔率：0.482591
- 裁决来源 (dataSources)：https://infoelectoral.interior.gob.es/en/inicio 、reuters.com、apnews.com
- 裁决标准原文：

> Resolution criteria:
> - "Yes, ≥60 seats": Wins if Vox is credited with 60 or more seats in the Congress of Deputies in the Spanish Interior Ministry's provisional results for the November 29, 2026 general election, published strictly after 2026-11-24T09:17:34.169Z and at or before 2026-11-29T14:00:00.000Z.
> - "No, <60 seats": Wins if Vox is credited with fewer than 60 seats in the Congress of Deputies in the Spanish Interior Ministry's provisional results for the November 29, 2026 general election, published strictly after 2026-11-24T09:17:34.169Z and at or before 2026-11-29T14:00:00.000Z.
>
> Clarifications:
> - The seat count used is the Vox total shown in the Interior Ministry's provisional count (escrutinio provisional) at the time of settlement, not the later official count (escrutinio general) published by the Central Electoral Board.
> - If the Ministry's provisional results have not been published, or Vox's seat total is not yet reported, by 2026-11-29T14:00:00.000Z, neither outcome's condition is met within the settlement window.

## 提交前检查（本 agent 按指示没有运行任何 `npm run evidence` 命令）

- [ ] `entry-state`：任务说明称 judgment pot 已花掉约三分之二，提交前要再查一次
- [ ] `list --market`
- [ ] `limits`
- [ ] `claim --market 0x55b0… --note "final-week within-pollster Vox seat trend + past-election comparison"`

## 背景事实（已核实）

- 大选真实存在：首相府 2026-10-05 声明 "Pedro Sánchez announces the calling of general elections for November 29th"（https://www.lamoncloa.gob.es/lang/en/presidente/news/Paginas/2026/20261005-institutional-statement.aspx ，仅看到搜索结果标题，未打开全文）。
- 民调禁发期：LOREG 第 69.7 条，El Periódico 2026-11-25 文章原文引用："durante los **cinco días anteriores al de la votación** queda prohibida la publicación y difusión o reproducción de sondeos electorales por cualquier medio de comunicación"。选举日 11-29（周日），所以禁发期是 11-24 至 11-28，**最后合法发布日是 11-23（周一）**。来源：https://www.elperiodico.com/es/politica/20261125/encuesta-prohibida-elecciones-generales-espana-136676282 （发布 2026-11-25，读取 2026-11-26，副本 `sources/gesop_adelaide_2_pub20261125_retrieved20261126.md`）。
- 历史正式结果（中央选举委员会 JEC 在 BOE 上的决议，escrutinio general，读取 2026-11-26，PDF 在 `sources/`）：
  - 2019-04-28：BOE-A-2019-8070（2019-05-30 发布），"Total estatal" 行 Vox 2.688.092 票、24 席。
  - 2019-11-10：BOE-A-2019-17344（2019-12-02 发布），Vox 3.656.979 票、52 席。
  - 2023-07-23：BOE-A-2023-18907（2023-09-01 发布），"Total estatal. 350 8.160.837 137 6.600.383 102 3.057.000 33 …"，Vox 3.057.000 票、33 席。
  - infoelectoral.interior.gob.es 对 WebFetch 返回 403，所以没有从内政部站点直接读取，这里用的是 BOE 上的正式结果。
- 民调行来自 Wikipedia 汇编（每行引用民调机构原文）。为了能引用固定版本，用永久链接：
  - 2026：revision 1387903135（2026-11-25T23:12Z），https://en.wikipedia.org/w/index.php?oldid=1387903135 ；原始 wikitext `sources/wiki_polling_2026_raw_20261126.txt`，解析结果 `sources/wiki_polls_2026_parsed.csv`
  - 2019 年 4 月 oldid=1386310074；2019 年 11 月 oldid=1385331535；2023 年 oldid=1387431081（wikitext 和解析 CSV 都在 `sources/`）

## 候选事实（按新颖度 × 影响排序）

### 1.（选定）最后一个合法周，所有能追踪的民调机构都在下调 Vox 席位；附历史对照 → 方向 No

- 事实：发布日 11-14～16 和 11-22～23 两个时间窗都有 Vox 席位预测的 10 家机构，**10 家全部下调**，按区间中点算，变化 −2 到 −10 席，中位数 −6.5，均值 −6.3。10 家里 9 家的 Vox 得票率也在下降（NC Report 持平 19.0%）。
- 22 家机构 11-14～23 发布的最后一次预测：中位数 61.0，均值 61.2，15 家 ≥ 60。范围 48.5（SW Demoscopia）到 80（Hamalgama）。已排除政党委托的民调（PP 内部、Vox/The Objective）和第三方对 CIS 的重估。CIS 官方 11 月晴雨表（Estudio 3587，2026-11-23）只给 Vox 15.6%，没有席位，不纳入。
- 历史对照（时间窗相同：最后合法日前 9～7 天发布的第一版，对比最后合法日或前一天发布的最后一版）：
  - 2019-11：8/8 上调（均值 +6.3）；最后合法中位数 42.8，正式结果 52（+9.2，和趋势同向）
  - 2023：12/12 下调（均值 −4.5）；中位数 34.0，正式结果 33（−1.0，同向）
  - 2019-04：7 家里 6 家上调（其中 2 家只上调 0.5 席），1 家下调（均值 +2.9）；中位数 28.5，正式结果 24（−4.5，反向）
- 另算：各次大选最后合法民调中位数的误差为 +4.5（2019-04）、−9.2（2019-11）、+1.0（2023）。直接套到 2026 年的 61.0 上分别得到 56.5、70.2、60.0，不指向任何一边，所以 note 里没有用这个算法。
- 为什么 forecaster 大概率没有：西语媒体报道过"Vox pierde terreno en la recta final"（El Periódico 11-23 标题）和"Vox retrocede"（CIS），定性方向**已有报道**。但没看到有人把同一机构前后两版逐家对比、算出"10/10 下调、中位数 −6.5 席"，也没看到把同一方法放到前三次大选上做对照。新颖度中等，属于"在一手数据上做计算"。
- 风险：数据经 Wikipedia 汇编，不是逐家打开原文核对的。已抽查 1 家：Electomanía 原文（https://electomania.es/tracking-electopanel-23-nov-la-prohibicion-de-publicar-sondeos-entra-en-vigor-con-pp-y-psoe-en-empate-tecnico-y-un-vox-en-descenso/ ，2026-11-23 发布，读取 2026-11-26，副本 `sources/electomania_tracking_23nov_retrieved20261126.md`）原文："Vox cede tres décimas hasta el 17,9%… En escaños, ElectoPanel otorga **130 al PP, 122 al PSOE y 55 a Vox**"，样本 "9.456 cuestionarios"，和 Wikipedia 一致。同一篇还写道："Vox baja del 19,0% al 17,9% y de 65 a 55 escaños"（从 11-13 第一版算起）。按原文，Electomanía 的降幅是 −10，比我表 A 用的 Wikipedia 11-14 那行（18.8%、62，算出 −7）更大。不影响"10/10 下调"，但表 A 这一行和原文的起点不同，提交前要统一口径或在 note 里注明。La Voz de Galicia 对 WebFetch 不可访问。提交前最好再核 El Mundo、El País 两家。

### 2.（备选）GESOP 禁发期每日追踪民调（在澳大利亚 The Adelaide Review 发布）→ 方向 No

- 事实（Wikipedia rev 1387903135 转录）：
  - GESOP/The Adelaide Review，调查 11-20～23，n=902，发布 11-24："Vox y Frente Amplio suben en detrimento de PP y PSOE"，Vox 18.3%，59–63 席
  - GESOP/The Adelaide Review，调查 11-21～24，n=902，发布 11-25："El PP frena la fuga de voto a Vox y el PSOE sigue atrapando apoyos de Frente Amplio"，Vox 17.2%，**55–60 席**
  - GESOP 最后一版合法民调（Prensa Ibérica，调查 11-18～21，n=905，11-23 发布）：17.5%，56–63 席
- El Periódico 原文（2026-11-25）："Cada día se publicará una nueva entrega del 'tracking' hasta el sábado… A la muestra del 'tracking' se han ido sumando nuevas entrevistas telefónicas diarias, a razón de entre 300 y 400 cada día, hasta llegar a las 3.000 entrevistas el sábado." 也就是说 11-26、27、28 还会各有一版。
- GESOP 禁发期追踪的历史表现：2023 年最后一版合法民调 44/48（中点 46）→ 禁发期最后一版（7 月 22 日发布）35/39（中点 37），正式结果 33；2019-11 最后合法 49/53 → 禁发期 54/60 → 47/53（中点 50），正式结果 52。前三次大选里，禁发期追踪相对本机构最后合法民调的移动方向，都和最终结果相对合法民调中位数的偏离方向一致（2019-04 的 Electomanía 38→35 而结果 24，2019-11 上升而结果 52，2023 下降而结果 33）。样本只有 3 次。
- 新颖度高：西班牙媒体依法不能转载，英语新闻也很少提。但 **judge 很可能核实不了**：`encuestas.adelaidereview.com.au` 对 curl、Scrapling、WebFetch（美国出口）一律 302 跳到 El Periódico 文章，文章正文没有数字；Wayback 暂时离线、也查不到存档。我尝试带 El Periódico referer 再请求一次，被权限系统拒绝，没有再绕。目前能读到数字的只有 Wikipedia 的转录。另外，pot 已花掉三分之二，第一版 GESOP 禁发期民调可能已经被别人交过。
- 如果要用：等 11-27 那版（截止前最后一版），用 Wikipedia 新 revision 作为可读记录，再加 PNG 截图（要显示 URL 和日期）。

### 3.（不建议作为证据，建议发 feedback）结算窗口早于投票结束

- 裁决标准要求临时结果在 2026-11-29T14:00Z 前发布，否则 "neither outcome's condition is met"。按我对西班牙选举日程的了解，投票站当地时间 20:00 关闭（半岛 = 19:00 UTC，加那利 = 20:00 UTC），内政部临时计票在关票后才发布。**这一条我没有打开一手来源核实**（LOREG 关于投票结束时间的条文和内政部发布时间都还没读），所以只作为待核实的线索。如果属实，这个市场在结算窗口内两个条件都不会满足，是市场设计问题，适合按 feedback.md 发 feedback，不适合作为 Yes/No 证据。

### 4.（没做）D'Hondt 分省模拟

- 想用 2023 年 52 个选区结果做比例摆动，算出 Vox 拿 60 席需要的全国得票率。infoelectoral 下载区对自动请求返回 403，BOE-A-2023-18907 里有分选区表（74 页），可以解析，但 60 分钟内没做完。粗看 2026 年民调：17.2%～18.4% 对应 55～64 席，阈值 60 大约在 17.5%～18% 附近（这是从各家民调的得票率和席位对照估的，不是我自己的模拟）。

## 选定提交

- Note：`dephi_agent/submissions/20261126_spain-vox-seats/note.txt`（英文，约 4.1k 字符，四段）
- 附件：`dephi_agent/submissions/20261126_spain-vox-seats/vox_final_week_poll_trend.csv`（表 A：10 家前后对比；表 B：22 家最后合法预测和原文 URL；表 C：前三次大选对照和 BOE 链接）
- 链接：Wikipedia 永久链接 oldid=1387903135
- 合计 3 项（note + 1 个链接 + 1 个 CSV）

## 我的概率

Vox ≥ 60 席：约 0.38。理由：最后合法民调中位数 61，但最后一周平均每家下调约 6 席，GESOP 禁发期第二版降到 55–60。历史上最后民调的误差有 ±5～9 席，两个方向都出现过，所以不往更低压。

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

教训：
