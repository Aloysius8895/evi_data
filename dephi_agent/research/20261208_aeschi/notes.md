# Aeschi 当选瑞士联邦委员（会话 B）

研究时间：2026-11-26 18:05 – 约 19:30 UTC（研究 agent，chill-miner-2）。没有提交，没有跑 `npm run evidence`。

## 市场信息（从 markets/latest.json 抄）

- 问题：Will Thomas Aeschi (SVP) be elected to the Swiss Federal Council by the Federal Assembly on Dec 9, 2026, succeeding Guy Parmelin, per parlament.ch?
- 地址：0xfdac0b329c1eeccb338d7acc0ec4b537dcfc58c2
- 类别 / tier：votes_government / A
- 证据截止 (evidenceCutoffAt, UTC)：2026-12-08T05:00:00Z（closesAt 2026-12-09T05:00Z）
- 当前 yes 赔率：0.515（快照 20261126T1803Z）
- 裁决来源 (dataSources)：parlament.ch、bk.admin.ch、reuters.com
- 裁决标准原文：
  > "Yes": Wins if Thomas Aeschi (SVP) is confirmed as elected to the Swiss Federal Council by the Federal Assembly, succeeding Guy Parmelin, in the election held on December 9, 2026, with the result announced strictly after 2026-11-24T09:57:51.224Z and at or before 2026-12-09T13:00:00.000Z.
  > "No": Wins if the Federal Assembly holds its Federal Council election on December 9, 2026, within the same window, and Thomas Aeschi is not elected to the seat vacated by Guy Parmelin.
  > Clarifications: The election session in question is the Federal Assembly's by-election on December 9, 2026, to fill the seat vacated by Guy Parmelin's departure from the Federal Council. Election results are determined by the official vote count announced by the Federal Assembly on that date.
- 判定奖池：剩 13.26 / 20（DevBox ZeroOps 6.07 @ 11-25 19:22 UTC，rendicavarella 0.67；见 tracking/known_facts.md）。

## 提交前检查（本 agent 未执行，交之前主会话要跑）

- [ ] entry-state
- [ ] list --market
- [ ] limits
- [ ] claim

## A. 联邦议会席位和过半数算术

一手来源：parlament.ch OData `MemberCouncil`（Active eq true，2026-11-26 读取），原始 JSON `sources/odata_membercouncil_active.json`，汇总 `seats_20261126.csv`。

| 党团 | 国民院 | 联邦院 | 合计 |
|---|---|---|---|
| SVP (V，含 MCG 的 Poggia) | 67 | 7 | 74 |
| SP (S) | 41 | 7 | 48 |
| Mitte/EVP (M-E) | 31 | 15 | 46 |
| FDP (RL) | 27 | 12 | 39 |
| Grüne (G) | 23 | 3 | 26 |
| GLP (GL) | 11 | 1 | 12 |
| 无党团 (Jositsch，2026-06-05 退出 SP，见 parlament.ch Fraktionen 页 "Mutationen") | 0 | 1 | 1 |
| **合计** | 200 | 46 | **246** |

规则（parlament.ch《Faktenblatt Bundesratswahlen》，Stand 01.04.2025，`sources/parlament_Faktenblatt_Bundesratswahlen-d.pdf` 第 4 页）：得票超过有效票一半即当选；空白票和无效票不计入。前两轮任何人都可得票，第三轮起不能出现新名字；第二轮起得票不足 10 票者出局，第三轮起最低票者出局。秘密投票。

计算：
- 246 人全部投有效票时，绝对多数 = floor(246/2)+1 = 124。
- SVP 74 + FDP 39 = 113，比 124 少 11。其余党团（SP、Mitte、Grüne、GLP、Jositsch）合计 133 席（54.1%）。
- 空白票会降低门槛：例如 2015 年第三轮有效票 237、绝对多数 119（见 C）。Blick FR 11-24 的设想正是"其余党团投空白票，让 SVP 74 票选出一人"。
- 局限：党团投票不绑定个人；秘密投票。

D1 自评：**5**。数据是开市前就公开的（Blick 11-24 已写"SVP 74 票"），113 vs 124 是简单加法，属于"在已有数据上换算"。

## B. 各党团听证安排和表态

| 党团 | 听证 Aeschi/Graber | 已公开的表态 | 出处（时间 UTC） | 晚于 11-25 14:00 UTC？ |
|---|---|---|---|---|
| SVP | 本党 | 11-20 提名 Aeschi（第 6 轮 37 票）和 Graber（第 7 轮 42 票）；副主席 Grüter："Die nominierten Personen bringen die Qualifikation und Führungserfahrung mit." | watson 11-20 19:38 UTC（[链接](https://www.watson.ch/schweiz/bundesrat/882045216-gruene-verweigern-anhoerung-der-svp-kandidaten-die-ersten-reaktionen)）；parlament.ch 选举页列出两人为 "Von der SVP-Fraktion vorgeschlagene Kandidaten"（`sources/parlament_ersatzwahl-br-parmelin.html`） | 否 |
| FDP | **12-01** | 党团主席 Cottier："Es handele sich eindeutig um einen Sitz der SVP"；不听证 Klopfenstein Broggini | Keystone-SDA via nau.ch 2026-11-23 17:59 UTC（`sources/media/nau_fdp_hearing_1dez_20261123.html`） | 否 |
| GLP | **12-01** | 主席 Gredig：12-01 听完两位 SVP 候选人后，再决定是否邀请绿党候选人"oder allenfalls weitere Kandidatinnen und Kandidaten"；"Wir schliessen keine Option aus." 副主席 Hässig："Es gibt immer einen Kandidat C"（20min 11-20） | nau.ch 2026-11-23 14:31 UTC（`sources/media/nau_glp_hearing_20261123.html`） | 否 |
| Mitte | **12-08**（晚于证据截止的可能性大） | 党团主席 Bürgin："Hardliner-Ticket"，希望三人名单；不听证绿党候选人。议员 Nause 不投两人 | Blick FR 2026-11-24 07:48 UTC；nau.ch 11-23 18:08 UTC | 否 |
| SP | 未公布日期 | 副主席 Hurni（11-23）："Es sei noch zu früh dafür"；联合主席 Meyer："reine Erpressung"，两人"politisch praktisch austauschbar"，绿党候选人"uns sehr sympathisch"但看不到多数（watson 11-23 16:49 UTC）；Bendahan："Le ticket UDC est un pur chantage"；SP 发起请愿 | nau.ch 11-23；watson 11-23；Blick FR 11-24 | 否 |
| Grüne | 拒绝听证 | 11-20 21:45 UTC 新闻稿 "Grüne Fraktion verzichtet auf Hearings"；11-23 推出 Klopfenstein Broggini（已列在 parlament.ch 选举页） | gruene.ch（`sources/media/gruene_mm_keine_hearings.html`） | 否 |

2026-11-26 约 19:00 UTC 检查各党官网新闻页（fdp.ch、gruene.ch、sp-ps.ch、svp.ch/news、glp.swiss、die-mitte.ch）：**11-25 14:00 UTC 之后没有任何党团就这次选举发新闻稿**（检查过的页面放在 scratchpad 的 `party/`）。RTS 专题页最新一条是 11-23。

结论：(b) 问的"开市后各党团新决定"目前**还不存在**。第一批真正的新一手记录是 12-01 FDP 和 GLP 听证后的表态。

## C. 历史先例（官方记录）

来源：parlament.ch 各届选举页（`sources/bywahl/*.html`），汇总 `precedent_svp_vacancies.csv`。

### SVP 席位的补选（2000 年以来）

| 年份 | 空缺 | SVP 正式名单 | 当选者 | 轮次 / 票数 | 是名单成员吗 |
|---|---|---|---|---|---|
| 2000 | Ogi | Fuhrer、Eberle（名单出自 Faktenblatt 第 8 页） | Samuel Schmid（SVP，不在名单上） | 第 6 轮 121 票；Fuhrer 第 1 轮领先（54），最后 28 | 否 |
| 2008 | S. Schmid（BDP 席位，SVP 夺回） | Maurer、Blocher（Blocher 在名单上这一点 parlament.ch 页面没写，未核实） | Ueli Maurer | 第 3 轮 122 比 121，对手 Hansjörg Walter（SVP，不在名单上）；第 1 轮 Walter 109 领先，Maurer 67，Blocher 54 | 是，赢 1 票 |
| 2015 | Widmer-Schlumpf（BDP） | Aeschi、Gobbi、Parmelin | Guy Parmelin | 第 3 轮 138 / 有效 237（绝对多数 119）；**Aeschi 61 → 78 → 88**，三轮都落后于 Parmelin（90 → 117 → 138） | 是 |
| 2022 | Maurer | Rösti、Vogt | Albert Rösti | 第 1 轮 131 / 有效 243（绝对多数 122）；Vogt 98 | 是 |

计算：
- 4 次 SVP 席位补选：名单成员当选 3 次（75%）；另 1 次（2008）名单外的 SVP 议员差 1 票当选。
- Aeschi 2015：第三轮得票 88/237 = 37.1%，三轮都不是第一。
- 全部补选（parlament.ch Faktenblatt 第 8 页原文）："Bei 7 der 45 Ersatzwahlen nach 1959 (16 Prozent) folgte die Vereinigte Bundesversammlung nicht der offiziellen Kandidatur"，最近一次是 2000 年 Schmid。1993 年以后 21 次补选中有 17 次是两人名单。
- 其他党的多人名单（parlament.ch 页面）：2017 年 Cassis 第 1 轮领先并当选；2023 年 Jans 第 1 轮领先并当选（名单外的 Jositsch 第 1 轮 63 票）；2025 年 Pfister 第 1 轮 122 比 Ritter 105，第 2 轮 134 当选（党内热门的 Ritter 落选）。

"提名党团偏好的候选人赢了几次"：没有官方记录写明党团偏好谁（SVP 党团对两人是平等提名）。不编造这个指标。

D1 自评：**5**。全是开市前的官方数据。Aeschi 2015 落选在每篇候选人介绍里都有（SRF、watson），20min 11-24 列过 11 次"wilde Wahl"，2008 年一票之差也常被引用。属于"在已有大量证据的市场上重述基准率"（evidence.md 列为不赚钱的类型）。

## D. 开市后的个人表态和新动向

| 事实 | 时间 (UTC) | 出处 | 方向 | D1 自评 |
|---|---|---|---|---|
| MCG 联邦院议员 Mauro Poggia（坐在 SVP 党团）在 Facebook 发帖："2023-2026: certains ont la mémoire courte. ... ne doit pas renier ses valeurs devant l'opportunité du moment."，被解读为不会背叛 SVP、不当名单外候选人（没有明确排除接受当选） | 20min FR 发布于 2026-11-25 16:58:45 UTC（`sources/media/20minfr_poggia_20261125.html`）；24 heures 前一篇报道他的名字在流传 | 主帖在 Facebook（没有抓） | 去掉一个名单外选项，对"名单内当选"略偏 Yes，但分不出 Aeschi 还是 Graber | **4**：晚于 14:00 UTC，但早于 DevBox 19:22 UTC 领奖，法语大媒体当天都报了，可能就是被领走的那条；方向也不清楚 |
| Campax 和 SP、绿党三份请愿合计超过 10 万签名（watson 11-26） | 11-26 | watson、Campax 页面 | 是民意，不是议员投票 | 2，相关性低 |
| Amaudruz 11-24 晚在 Facebook 说不退出 SVP | 11-24 晚 | 20min | 开市前 | — |
| 有没有撤回、听证取消、新候选人 | 截至 11-26 约 19:00 UTC：parlament.ch 选举页仍是 Aeschi、Graber（SVP 党团）和 Klopfenstein Broggini（绿党党团），没有变化 | `sources/parlament_ersatzwahl-br-parmelin.html` | — | — |

附注：parlament.ch 档案页把这次选举写成 "Ersatzwahl Bundesrat Guy Parmelin vom 12. Dezember 2026"，而选举页本身写"voraussichtlich am 9. Dezember 2026"。是档案页的笔误（Blick 10-23："am 9. Dezember 2026, dem zweiten Mittwoch der Wintersession"），不构成证据。

## 候选事实汇总和结论

| # | 候选 | 方向 | D1 | 结论 |
|---|---|---|---|---|
| 1 | SVP 补选先例 + Aeschi 2015 年三轮得票 | 偏 No | 5 | 不写稿：开市前数据，基准率重述 |
| 2 | 席位算术：SVP+FDP 113 < 124 | 偏 No | 5 | 不写稿：开市前数据，加法简单 |
| 3 | Poggia 11-25 Facebook 帖 | 略偏 Yes（分不出 Aeschi/Graber） | 4 | 不写稿：大媒体当天报道，可能已被领走 |
| 4 | 12-01 FDP 和 GLP 的听证 | — | 2 | 人人都知道的日程 |

**没有 D1 ≥ 7 的候选，所以没有写 `submissions/20261127_aeschi/note.txt`。** 按 CLAUDE.md，D1 被封顶 6 的稿子不交。

方向倾向（只供日后选边，不进 note）：偏 No。理由：Aeschi 要同时赢过 Graber 和任何名单外人选；非 SVP 非 FDP 的党团占 133 席；2015 年议会就选了 Parmelin 而不是 Aeschi；Mitte 主席 Bregy 之前倾向瓦莱州的候选人（即 Graber）。反方向：Aeschi 是党团首选（第一个进名单），FDP 坚持"这是 SVP 的席位"。

## Upcoming primary-source signals

时间都是 UTC。瑞士冬季会期 2026-11-30（周一）开幕，党团会议通常在会期周二。

| 日期 / 预计时间 (UTC) | 信号 | 一手来源（要监视的 URL） | 指向 Yes | 指向 No |
|---|---|---|---|---|
| 持续 | parlament.ch 选举页候选人名单变化（新增 "Von der … Fraktion vorgeschlagene" 一段，或有人撤回） | https://www.parlament.ch/de/ratsbetrieb/wahlen/ersatzwahl-br-parmelin | Graber 撤回（只剩 Aeschi 一个名单成员） | Aeschi 撤回；任何党团推出名单外 SVP 人选（Amaudruz、Gallati、Ruppen、Schnegg）或 Poggia；绿党撤下 Klopfenstein 改挺名单外 SVP 人选 |
| 12-01（周二）听证约 12:00–17:00；表态可能当晚或 12-08 | FDP-Liberale 党团听证 Aeschi 和 Graber | https://www.fdp.ch/aktuell/medienmitteilungen ；Keystone-SDA（nau.ch） | 党团推荐 Aeschi，或公开说"支持名单"并点名 Aeschi | 推荐 Graber；Stimmfreigabe 并附 Graber 更好的说法；说要考虑名单外人选 |
| 12-01（周二），同上 | GLP 党团听证，并决定是否邀请"weitere Kandidatinnen und Kandidaten" | https://glp.swiss/ （新闻页）；Keystone-SDA | 不邀请其他人，表态投名单内且偏 Aeschi | **邀请名单外 SVP 人选来听证（最强的 No 信号）**；推荐 Graber |
| 预计 12-01 前后（日期未公布） | SP 党团听证或决定 | https://www.sp-ps.ch/ ；https://www.sp-ps.ch/kampagne/krawall-ticket-stoppen/ | 决定在名单内投票且不排除 Aeschi | 决定投 Graber，或投名单外 SVP / Klopfenstein，或和 Mitte 联手挑选替代人选 |
| 12-01 至 12-07 | Mitte 党团的预先表态（正式听证 12-08） | https://die-mitte.ch/aktuelles/ | — | Bregy、Bürgin 公开偏向 Graber，或准备名单外人选 |
| 12-05、12-06 周末 | 周日报纸的议员调查（SonntagsZeitung、NZZaS、SonntagsBlick） | 只当线索；要找到党团或议员本人的一手表态再用 | 议员调查显示 Aeschi 领先 | 显示 Graber 领先或名单外人选获支持 |
| 12-08（周二） | Mitte 听证；各党团最终决定 | 同上 | — | — |
| **注意** | 12-08 的党团决定大概率在证据截止（12-08 05:00 UTC = 06:00 CET）之后，用不上 | | | |

监视做法：对 parlament.ch 选举页候选人段落、fdp.ch 新闻页、glp.swiss 首页、sp-ps.ch 首页、die-mitte.ch/aktuelles、gruene.ch/medienmitteilungen 每 30 分钟算一次哈希；12-01 13:00–21:00 UTC 每 10 分钟一次。信号到来后，按"一手记录 → 时间戳 → 方向"三项核对，走精简评审。

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
| （未提交） |  |  |  |  |  |

## 冷门一手来源扫描（会话B 2026-11-27）

扫描时间 2026-11-27 05:40–05:50 UTC（研究 agent）。没有提交，没有跑 `npm run evidence`。parlament.ch 的 robots.txt 只禁 `/_layouts/ /_vti_bin/ /_catalogs/ /publish/`；ws.parlament.ch 没有 robots.txt（404）。`scripts/watch_b_pages.py` 已经在看的选举页和六个党的全国新闻页，这里不重复。

### 来源表

| 来源网址 | curl 结果和时间 | 能给出什么事实、对准哪条裁决标准 | 为什么别人大概没读过 | 何时有数据（"进行中"时段） | 监视建议 | 预计 D1 |
|---|---|---|---|---|---|---|
| https://ws.parlament.ch/odata.svc/MemberCouncil?$filter=Language%20eq%20'DE'%20and%20DateLeaving%20ge%20datetime'2026-11-01'&$format=json | HTTP 200，15.6 KB，05:44:41Z（副本 `sources/odata_membercouncil_dateleaving_ge_20261101_20261127T0544Z.json`） | 12-09 投票时联邦议会实际有几个人（有效票和绝对多数）。现在记录的离任日期：FDP 的 Anna Giacometti **2026-11-29**、Maja Riniker **2026-12-03**（当选阿尔高州政府，继任 Adrian Schoop，据报道）；SVP 的 Lukas Reimann、Andreas Glarner 2026-12-31，Jean-Luc Addor 2027-02-28（都在 12-09 之后，不影响）。同一时间查 DateJoining ≥ 2026-11-01：**0 条**（继任者还没录入，副本 `..._datejoining_..._0543Z.json`）。对准"Aeschi 是否在 12-09 当选"：继任者 12-09 前没宣誓，FDP 少 1–2 票，绝对多数门槛降 1 | OData 接口只有做数据的人用；媒体讲席位只用 "SVP 74 票" 这类整数 | 冬季会期第一天 11-30 和 12-03 之后（新议员在国民院宣誓那天录入） | 每天 06:00 和 18:00 UTC 读 DateJoining ≥ 2026-11-01；新出现的人（Schoop、Giacometti 的继任者）及其 ParlGroupAbbreviation 算信号；12-08 05:00 UTC 前最后读一次，算出 12-09 的在任人数 | 4：只差 1–2 票，而且分不出 Aeschi 还是 Graber，方向不清 |
| https://ws.parlament.ch/odata.svc/Mutation?$filter=Language%20eq%20'DE'%20and%20LegislativePeriodNumber%20eq%2052&$format=json | HTTP 200，14.8 KB，05:43:42Z（副本 `sources/odata_mutation_lp52_20261127T0543Z.json`） | 本届换人的正式记录（离任原因、继任者、日期）。最新一条还是 2025-12-01（Berli 接 Walder），Giacometti 和 Riniker 的换人还没写进来 | 同上 | 同上 | 和上一行一起读，每天 2 次 | 4 |
| https://www.parlament.ch/de/organe/fraktionen （党团页，"Mutationen"一段） | HTTP 200，188 KB，05:44:38Z | 党团成员变动的正式说明（例如 Jositsch 退出 SP、Jauslin 转 GLP）。如果 12-09 前有议员退出或加入 SVP / FDP 党团，这里会多一条，直接改变"SVP+FDP 113 票"的算术 | 页面在机构介绍栏目里，不是新闻 | 持续；最可能在会期中 | 每 6 小时一次；"Mutationen"段落里新增一行算信号（关键词 austreten / ausgetreten / beigetreten / Fraktion） | 5–6（真出现退党团的事，大媒体也会报，但党团页的生效日期是一手的） |
| https://www.svp-zug.ch/ （Aeschi 的州党部）、https://www.udc-valais.ch/ （瓦莱州 SVP 法语区；Graber 在上瓦莱） | 都是 HTTP 200，05:42:54Z、05:42:59Z；robots 只禁 call2actions 等目录 | 州党部是否公开挺本州候选人 | 读的人少 | 不定 | **不建议监视**：两站首页的选举条目都是转载 svp.ch / udc.ch 11-20 的全国新闻稿，没有自己的表态 | 2 |
| https://www.evppev.ch/ （EVP，2 名国民院议员在 Mitte-EVP 党团）、https://www.edu-schweiz.ch/ （EDU，在 SVP 党团）、https://www.mcge.ch/ （MCG，Poggia 所在党） | 首页都是 HTTP 200（05:42:48Z、05:42:51Z、05:43:04Z），首页没有 Bundesrat/Aeschi/Graber 字样；evppev.ch/news/ 404 | 小党是否公开投票决定（EVP 的两票、EDU 一票、MCG 一票） | 小党网站几乎没人读 | 12-01 至 12-08 | 每天一次读三家首页，关键词 Bundesrat / Conseil fédéral / Aeschi / Graber / Parmelin（可加进 `watch_b_pages.py` 的 TARGETS，用现成的 SWISS 关键词） | 5：就算表态，也只涉及 1–2 票 |

### 查过但放弃的来源

- ws.parlament.ch OData `Session`：最新只到 Herbstsession 2026（ID 5215），冬季会期还没建，`Meeting` 和议程查不到。
- parlament.ch 冬季会期页 `/de/ratsbetrieb/sessionen/wintersession-2026`：404。11-18 的"Wintersession 2026 Vorschauen"新闻稿（HTTP 200）只有国民院、联邦院两份预览 PDF，联邦议会联席会议的选举程序是开市前就知道的日程，不算新事实。
- parlament.ch `/de/services/agenda`（HTTP 200）：日程靠 JS 加载，HTML 里没有条目，判定程序打不开。
- 联席会议议事规则、选举规则（Faktenblatt）：开市前公开，已在笔记 A 节用过。
- 12-08 的 Mitte 听证和各党团最终决定：多半晚于证据截止 12-08 05:00 UTC，用不上。
- mitte-oberwallis.ch、legaticinesi.ch：连接失败（HTTP 000），没再试。

### 结论

- 现在**没有 D1 ≥ 7 的冷门事实**，不写 note_cold。这个市场真正决定方向的一手记录（FDP / GLP 12-01 听证后的决定、GLP 是否邀请名单外人选）已经由 `watch_b_pages.py` 在看。
- 能补的只有两个低成本监视：OData 在任议员（算 12-09 的实际选民数）和党团页 Mutationen（有没有人退出 SVP / FDP 党团）。前者方向不清，只适合作为第二、第三条 note 的计算部分。

## 2026-11-29 coverage (session B agent)

- P(Yes) = 0.45，**SKIP**。
- 核心记录：parlament.ch 选举页（2026-11-29 05:47 UTC 重读）候选人不变：SVP 党团提名 Thomas Aeschi（ZG）和 Michael Graber（VS），绿党党团提名 Delphine Klopfenstein Broggini。11-26 以后没有新的一手党团决定；FDP/GLP 听证在 12-01。
- 理由：偏 No 的因素（SVP+FDP 113 < 124、Aeschi 2015 年三轮落败、中左党团称"Hardliner-Ticket"）和偏 Yes 的因素（党团首选、FDP"这是 SVP 的席位"、名单成员 3/4 当选）相抵，独立判断不到 60%。等 12-01 听证结果再看。
