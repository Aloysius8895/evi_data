# 英文维基条目数 ≥ 7,275,500（12-10 12:00 UTC）

研究人：研究 subagent，2026-11-26（本机日期显示 11-27，API 服务器时间为 11-26 16:49 UTC，下文全部用 UTC）。

## 市场信息（从 markets/latest.json 抄，快照 20261126T1518Z）

- 问题：Will English Wikipedia siteinfo API show ≥7,275,500 articles at 12:00 UTC on Dec 10, 2026?
- 地址：0x7a17b76f7f1cda20e8bc5a88166c4732e6db39f5
- 类别 / tier：niche_communities / B，wave 1
- 证据截止 (evidenceCutoffAt, UTC)：2026-12-09T11:00:00Z；closesAt 2026-12-10T11:00:00Z
- 当前 yes 赔率：0.618848
- 奖池：judgement 20 / settlement 30（latest.json 写的是满额；任务说明里判定奖池剩约 19.35）
- dataSources：
  - https://en.wikipedia.org/w/api.php?action=query&meta=siteinfo&siprop=statistics&format=json
  - https://www.mediawiki.org/wiki/API:Siteinfo
  - https://en.wikipedia.org/wiki/Special:Statistics
- 裁决标准原文（resolutionCriteria）：

> Resolution criteria:
> - "Yes, ≥7,275,500 articles": Wins if the `articles` field returned by the English Wikipedia siteinfo API (`https://en.wikipedia.org/w/api.php?action=query&meta=siteinfo&siprop=statistics&format=json`) is greater than or equal to 7,275,500 when queried at 2026-12-10T12:00:00Z, provided that query time falls strictly after 2026-11-24T09:56:34Z and at or before 2026-12-10T19:00:00Z.
> - "No, fewer than 7,275,500": Wins if the `articles` field returned by the same API is less than 7,275,500 when queried at 2026-12-10T12:00:00Z, provided that query time falls strictly after 2026-11-24T09:56:34Z and at or before 2026-12-10T19:00:00Z.
>
> Clarifications:
> - The article count is the value of `query.statistics.articles` in the JSON response from `https://en.wikipedia.org/w/api.php?action=query&meta=siteinfo&siprop=statistics&format=json`; this counts only content pages in the main namespace that contain at least one internal wikilink and are not redirects, as defined by MediaWiki's article-count methodology.

## 提交前检查（本 agent 不跑 npm 命令，交给主会话）

- [ ] entry-state
- [ ] list --market
- [ ] limits
- [ ] claim

## 别人已交或准备交的（tracking/）

- zKCelestia 约 11-26 05:3x 交过一条，判 duplicate（说明在它之前已有一条被接受的同类事实，判定奖池 20 → 约 19.35）。
- sarjanacrypto10 暂缓的 `wikipedia-01`：11-26 05:31 UTC 7,269,403 条，差 6,097，需约 427/天；10-02 至 11-26 实际约 411/天。
- 推断：已被接受的那条多半是"当前条目数 + 需要的日增速 / 近期日增速"。所以"现在差多少、近 N 周平均多少"这一类不能再交。

## 数据和方法

（见下文，脚本 `wiki_count.py`、`flows.py`）

### 读取记录（UTC）

- siteinfo API：11-26 16:49 7,269,594；17:08 7,269,600；17:22 7,269,607（`sources/siteinfo_log.csv`、`sources/siteinfo_20261126T1649Z.json`）。
- 历史条目数：Wayback Machine 存的 Main Page，页面里 `{{NUMBEROFARTICLES}}` 的数字，时间用页面自带的 parser-cache 时间（"Cached time: …"，不是抓取时间；缓存 ttl 72000 s，所以必须用 parse 时间）。2026-07-01～07-22、2026-10-01～11-25 逐日；2023/2024/2025 的 10-26～12-14 逐日；2016～2022 只取 10-29/30、11-26/27、12-10/11。每行带 capture URL：`sources/mainpage_counts*.csv`。
- 删除日志：`deletions.py` 翻页读 `list=logevents&leaction=delete/delete&lenamespace=0`，2026-10-01～11-26，`sources/deletions_daily.csv`；10-18～23 每条 Expired LLMPROD 删除的明细：`sources/deletions_llmprod_2026-10-18_23.csv`。
- 进出流：`flows.py`（recentchanges 新建非重定向、move log 进出主空间、删除、恢复），10-28～11-25，`sources/flows_daily.csv`。只作参考：删除日志分不出删的是条目还是重定向，粗算净流量对不上实际增量，不进 note。
- 机器人审批：Wikipedia:Bots/Requests for approval（11-26 读）当前 open/trial 的 7 个任务（AFLTablesBot、DwAlphaBot 2、Blippy1998Bot 2、VulpesBot 6、FengPurgeBot、ZackBot 15、VWF bot 11）都不建条目。没有批量建条目的机器人。

### 核心发现：10-20～22 一次性批量删除

- 管理员 Explicit 在 2026-10-20 00:35 到 10-22 14:43 删了 2,619 个主空间页面，摘要都是 "Expired LLMPROD, concern was Presumptive removal of LLM-generated content, see Wikipedia:AI noticeboard/Carigval.97"（其中 526 条写的是 "2026-10-11 Carigval.97"）。按天：10-20 1,018、10-21 1,118、10-22 483。
- 同期条目数：10-19 01:30 7,255,035 → 10-20 01:10 7,255,119 → 10-21 00:33 7,254,716 → 10-22 00:04 7,254,034 → 10-23 01:01 7,253,923。10-01～11-26 整段只有这三天在下降。
- 对得上：没有这批时 3 天应涨约 1,350（450/天），实际 −1,196，差约 2,550，接近 2,619。
- 案件页 `Wikipedia:AI noticeboard/Carigval.97` 横幅 `llmprod=completed`（11-24 08:48 最后改动）。
- 新闻检索（"Wikipedia LLMPROD mass deletion October 2026"）没找到任何报道；只找到 LLMPROD 政策本身的报道。所以 forecaster 大概率不知道这批删除，而 sarjanacrypto10 那类"10-02 至 11-26 约 411/天"的平均数正好被它拉低。

### 增速

| 区间 | 日均 |
|---|---|
| 10-02 00:00 → 10-19 01:30 | 490.7 |
| 10-02 00:00 → 11-26 17:22（含批量删除） | 411.7 |
| 10-23 01:01 → 11-26 17:22（批量删除之后） | 452.2 |
| 最近 28 天 | 457.1 |
| 最近 14 天 | 448.0 |
| 最近 7 天（感恩节周，11-24 还有 133 条 LLMPROD 删除） | 419.9 |
| 需要（到 12-10 12:00） | 427.8 |

10-23 之后的 14 天滑动窗口：21 个，均值 468.1，标准差 25.1，最低 425、最高 501。

### 季节性（备用的第二条事实，同方向）

"从 11-26 同一时刻到 12-10 12:00 的日均"除以"之前 28 天日均"：2016 1.07、2017 1.06、2018 1.02、2019 0.94、2020 1.10、2021 1.21、2022 0.98、2023 0.60、2024 0.90、2025 1.06。今年需要的比值是 427.8 / 457.1 = 0.936。10 年里 2 年低于它：2023（12-01→12-02 一天掉 2,255，当天删除日志只有 262 条，原因没查到，可能是统计重算或批量改重定向）、2024（0.90）。

### 概率

`python -I wiki_count.py forecast`：以最近 28 天日均 × 10 个年份的季节比值为中心、日均标准差 25 的正态，平均得 P(Yes) ≈ 0.76。我的判断：0.70～0.75（扣掉再来一次批量删除的风险）。市场 0.62，方向 Yes。

### 风险

- 再来一批大规模 LLMPROD：60 个 AI noticeboard 案件页的 llmprod 字段还没写 completed。但 LLMPROD 标签挂满期限（政策页和二手报道说 5 天，政策页原文这一句我没读到）才删，所以批量删除之前 `Category:AI-generated content proposed for deletion` 会先涨。11-26 17:22 只有 110 页。
- 2023-12-02 那种原因不明的一天 −2,255 的跳变。
- 差距很小：按 452/天，12-10 12:00 预计只比门槛多约 337 条，不到一天的量。

## 发送规则（脚本 `wiki_count.py forecast` 最后一段会打印）

- CAT:LLMPROD ≥ 1,000 页：不交 Yes 那条，重算，考虑 No。
- P ≥ 0.65 且 批量删除后日均 − 需要日均 ≥ 10：交 Yes 那条。交之前重跑 `forecast` 和 `build_attachment.py`，把 note 里的最新读数、需要日均、批量删除后日均、预测值换成新数。
- P ≤ 0.40：Yes 那条不成立，换成写缺口的 No。
- 中间：不交，24 小时后再跑。
- 2026-11-26 17:22 跑的结果：P = 0.76，452.2 − 427.8 = 24.4，结论是交 Yes。越早交越好：这批删除是 10 月的旧事，别人迟早会注意到。

## 选定提交

- note：`submissions/20261127_wikipedia/note.txt`（1,758 字符）
- 链接：`submissions/20261127_wikipedia/links.txt`（删除日志 API，HTTP 200，没有跳转）
- 附件：`submissions/20261127_wikipedia/wikipedia_count_deletions.csv`（176 行，带 source 列）
- 状态：等独立评审。

## 放弃的事实

- "当前数 + 需要日均 + 近期日均"：已经有人交过（zKCelestia 判 duplicate），不能再交。
- 进出流分解：口径对不上（删除里含重定向），不够硬。
- 机器人审批：没有建条目的任务，属于"没有变化"。

## 评审第 1 轮之后（REVISE 7.6，见 review_round1.md），2026-11-26 17:41 UTC 刷新

### 按"必须修改"做的
1. 口径：重新翻删除日志（`deletions.py` 现在两种写法 `AI noticeboard/` 和 `AI_noticeboard/` 都能匹配），窗口 10-20 00:35～10-22 14:43 内摘要提到 Carigval.97 的 Expired LLMPROD 删除一共 **2,622** 条：2,618 条只提 Carigval.97，3 条同时提 Pristino（10-20 00:42:31，Bettina Horst、Gabriel Osorio、Iván Poduje），1 条同时提 ElNavegante23（10-22 14:43:46，Andrés Molina Magofke）。评审写的"2,619 单独 + 3"差 1 条，差在 ElNavegante23 那条。note 和 CSV 都改成 2,622 并写明拆分。窗口外另有 1 条（10-19 12:29，1924 Chilean parliamentary election）。
2. CSV 新加 `batch_entry` 一节，2,622 行，每行是时间、标题、提到的案件、管理员、logid、这一页的删除日志 API URL。去掉了本地路径作出处。链接换成能一次复查的 API 查询（leuser=Explicit，10-20 00:35～10-22 14:44），HTTP 200，没有跳转。
3. Working 加了反事实一行：(7,269,613 − 7,246,663 + 2,622) / 55.74 = 458.8/天。
4. Relevance 写了待删的情况：insource 搜索结果，`llmprod=ongoing` 60 个案件页，`llmprod=pending` 0 个（评审写的是 10 个，允许空格再搜一次也是 0），`completed` 180 个；分类 110 页。
5. 读数全部刷新到 17:41 UTC。

note 2,109 字符；CSV 2,802 行、658 KB（附件类型 CSV）。

### 刷新后的读数（`sources/forecast_20261126T1741Z.txt` 等）
- siteinfo 7,269,613（17:41:42Z）；差 5,887；剩 13.76 天；需要 427.8/天。
- 批量删除之后 452.2/天（+24.5），最近 28 天 457.1，14 天 448.0，**7 天 419.8（−7.9）**。
- 分类 110 页；10-23 以后计数没有下降；11-24～26 每天的 LLMPROD 删除都不到 500（133、3、31）。
- P(Yes) = 0.76（模型）。

### 新的发送规则（主会话按评审定，已写进 `wiki_count.py` 的 `rule()`）
- 下面任意一条成立就不交 Yes：分类 ≥ 300 页（比基线 110 高出 200 以内也算在里面）；10-23 以后 siteinfo 或 Main Page 计数出现下降；最近 3 天里有哪天 Expired LLMPROD 删除 > 500 条。
- 交 Yes 要同时满足：P ≥ 0.65，批量删除后增速 − 需要增速 ≥ +10/天，**最近 7 天增速 − 需要增速 ≥ +30/天**。
- P ≤ 0.40：改写缺口的 No。
- 其余情况：不交，24 小时后重跑（先跑 `deletions.py`，再跑 `wiki_count.py forecast`、`build_attachment.py`，然后照新数字改 note）。

### 结论（17:41 UTC）：**现在不交**
最近 7 天 419.8/天，比需要的 427.8 还低 7.9，差 +30 的门槛 37.9/天。其他各项都满足。最近 7 天正好碰上感恩节那一周，11-24 还有 133 条 LLMPROD 删除。每天重跑一次：要是 12 月初周增速回到约 458/天以上（需要增速也会跟着变），就按新数字刷新 note 再交。注意：这条门槛很严，要靠 7 天增速明显回升才可能满足，所以这条也可能一直交不出去。

## 冷门一手来源扫描（会话B 2026-11-27）

扫描时间 2026-11-27 05:52–06:00 UTC。siteinfo 此刻 7,269,853（05:52:51Z），差 5,647，剩 13.26 天，需要 426.0/天。enwiki API 对连续请求回过两次 HTTP 429，监视脚本请求间隔至少 2 秒、带 User-Agent。

| 来源网址 | curl 结果和时间 | 能给出什么事实、对准哪条裁决标准 | 为什么别人大概没读过 | 何时有数据（"进行中"时段） | 监视建议 | 预计 D1 |
|---|---|---|---|---|---|---|
| https://en.wikipedia.org/w/api.php?action=query&list=categorymembers&cmtitle=Category:AI-generated_content_proposed_for_deletion&cmprop=title\|timestamp&cmsort=timestamp&cmlimit=500&format=json | 200 JSON，05:57 UTC | 待删的 LLMPROD 页数和每页挂标签的时间。政策页（Wikipedia:Presumptive removal of AI-generated content，rev 2026-11-06）写 "If the tag has not been removed within 5 days, an uninvolved administrator will check ... and, if so, delete the article"，所以挂标签日 +5 天就是删除日。05:53 读：187 个成员（186 主空间），按挂标签日：11-14 1、11-23 24、11-24 7、11-25 39、**11-26 116**。案件：EdwinAlden.1995 112、Keizers 33、Cube1ber 10、其余 31。对准 `query.statistics.articles`（删条目直接减计数），方向 No（压低余量） | 分类页不在任何新闻里；要按挂标签时间排序再对照政策的 5 天期限才看得出"几号删多少" | 现在到 12-09；EdwinAlden.1995 这批约 12-01 到期 | 每 6 小时读一次这个 URL（单次请求），记成员数和按日分布。信号：成员数 ≥ 300，或单日新挂 ≥ 300（10 月 Carigval.97 那种量）。`wiki_count.py` 已经读 categoryinfo 总数，建议补"按挂标签日分布" | **现在 5**：11-15～11-26 的 Expired LLMPROD 删除本来就有约 45/天（`sources/deletions_daily.csv` 12 天合计 540），186 页 5 天内删完约 37/天，在正常流量里，已含在 452/天的增速里。只有出现几百页的批量才到 7 |
| https://en.wikipedia.org/w/api.php?action=query&prop=revisions&rvprop=content&rvslots=main&titles=Wikipedia:AI_noticeboard/EdwinAlden.1995&format=json | 200 JSON，05:5x UTC | 案件横幅 `cleanup=ongoing \|llmprod=ongoing \|conduct=siteblock`，最后改动 2026-11-26T17:15:27Z。用户贡献 API（`list=usercontribs&ucuser=EdwinAlden.1995&ucnamespace=0&ucshow=new`）：建过 160 个主空间页，146 个还是非重定向条目，112 个已挂 LLMPROD，**34 个还没挂**。可以算"这个案件最多还会删多少" | 案件子页面只有 AI 清理项目的人看 | 进行中：案件 `llmprod=ongoing` 期间 | 每天读一次 `list=search&srnamespace=4&srsearch=insource:"llmprod=ongoing"` 的命中数（上次 60 个）和新开案件；某个案件用户建过 ≥ 500 条现存条目、且被 siteblock 时，是大批量的前兆 | 4（量小） |
| https://en.wikipedia.org/w/api.php?action=query&list=categorymembers&cmtitle=Category:Open_Wikipedia_bot_requests_for_approval&cmprop=title\|timestamp&cmsort=timestamp&cmdir=desc&cmlimit=50&format=json | 200 JSON，05:59 UTC | 新开的机器人审批。11-15 以后新开 2 个：LarawagArchiveBot（11-15，归档自己的讨论页）、Plaga med Bot（11-20，换 Commons 图片），都不建条目、不删条目 | BRFA 子页面 | 随时 | 每天一次；标题或 "Function overview" 含 create/stub/article creation 才算信号 | 2（没有变化） |
| https://en.wikipedia.org/w/api.php?action=query&prop=categoryinfo&titles=Category:All_articles_proposed_for_deletion\|Category:Articles_for_deletion\|Category:Candidates_for_speedy_deletion&format=json | 200 JSON，05:52 UTC | 普通 PROD 368、AfD 分类 700（含讨论页）、CSD 54 | 少有人看 | 随时 | 每天一次只记数；没有基线，单次读数说明不了什么 | 3 |

### 查过、放弃的
- `list=search` 搜项目页 "mass deletion / mass redirect / mass creation"（按最后编辑排序）：最近 15 条都是删除分类、ANI 存档、AINB 存档，没有进行中的批量删除或批量改重定向提案。
- Pending AfC 4,057 篇、今天新提交 104 篇：草稿接受后才进主空间，流量已在增速里，单次读数没有新信息。
- siteinfo `jobs` 字段 0：没有积压的计数任务，只说明"没有变化"。
- 结论：**现在没有能交的冷门事实**。LLMPROD 待删 186 页在正常流量范围内，不写草稿。

## 每日重跑 2026-11-27 18:37 UTC（会话B）

- 条目数 **7,270,089**，缺口 5,411，剩 12.72 天，需要 **425.3/天**。
- 增速：近 7 天 419.0（−6.3，比需要低）；近 14 天 450.3；近 28 天 460.5；批量删除结束（10-23 01:01Z）后 452.4（+27.1）。按批量后增速推算 12-10 为 7,275,845，过线约 345 条。
- CAT:LLMPROD 186（< 300）。删除日志（`deletions.py 2026-10-01 2026-11-28`）：11-25 3 条、11-26 31 条、11-27（至 18:37Z）0 条，近 3 天都没有 > 500；11-24 有 G-Lignum 案 112 条。批量删除后没有条目数下降。
- 季节类比 P(Yes) = **0.79**。
- rule()：第 5 条不满足（近 7 天增速比需要低 6.3/天，要求高 ≥ 30）→ 不送评审，24 小时后重跑。方向仍偏 Yes，近 7 天放缓要盯。

## 会话B 2026-11-28 18:40 UTC 每日重跑

- siteinfo 7,270,594（18:37Z），缺口 4,906，剩 11.72 天，需要 418.5/天。
- 速度：近 7 天 433.0/天，近 14 天 454.9，近 28 天 466.4，批量删除后 453.8。按批量删除后的速度推算到 7,275,915。
- P(Yes) = 0.84。
- 检查：
  - 条目数下降 0 次。
  - 删除日志（`deletions.py 2026-10-01 2026-11-29`）：11-26 31 条、11-27 0 条、11-28 6 条，近 3 天没有单日 > 500。
  - **CAT:LLMPROD 291**（上次 186，离 300 停 Yes 线只差 9）。
  - 批量删除后速度领先 +35.4/天（过）。
  - **近 7 天领先只有 +14.5/天（要 ≥ +30，不过）**。
- 结论：不交，24 小时后重跑。分类页一旦到 300，就停止 Yes（规则 3）。
- 注：deletions.py 要带日期参数，定时任务里没写，这次补跑了。

## 会话B 2026-11-28 22:20 UTC：已交（11-29 覆盖优先新规则）

- 核心记录：siteinfo 7,270,670（22:18Z），需要 417.4/天，近 7 天 435.3，近 28 天 467.2。note `submissions/20261127_wikipedia/note_v2.txt` + CSV。
- **我的独立把握：Yes 约 0.70**（模型 0.84。下调的原因：分类页 292 接近 300，近 7 天只领先 +14.5/天，10-26 曾有单日 212 条删除）。
- FRESH（最后一次领奖 11-27 15:32）。id 8884b7f8-6718-485d-89b7-ab91efddb386 → **accepted，奖励 0（below_minimum），结算最多 15**。方向锁定 Yes。
