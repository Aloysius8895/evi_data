# Brantford—Brant South 补选：Kevin Davis（CPC）能否当选

会话 B 研究 agent，2026-11-28。共用资料（六区候选人、2025 结果、补选摆动、提前投票、监视清单）在 [../20261207_ca-byelec-liberal4/notes.md](../20261207_ca-byelec-liberal4/notes.md)，原始文件在那边的 `sources/`。

## 市场信息（抄自 market.json）

- 问题：Will Kevin Davis (Conservative) win the Brantford–Brant South federal by-election on Dec 7, 2026, per Elections Canada?
- 地址：0xda797f5fc37731b07b798635d33018e495968ce1
- 类别 / tier：votes_government / A，wave 2
- 证据截止：2026-12-07T02:30:00Z
- 当前 yes 赔率：0.485
- dataSources：https://enr.elections.ca/ElectoralDistricts.aspx?lang=e ；https://www.elections.ca/content.aspx?section=res&dir=rep%2Foff&document=index&lang=e
- 裁决标准原文：
  > "Yes": Wins if Elections Canada's official results for the December 7, 2026 Brantford–Brant South federal by-election, declared or validated strictly after 2026-11-27T16:21:24.162Z and at or before 2026-12-08T10:00:00.000Z, show Kevin Davis of the Conservative Party of Canada as the elected candidate. "No": ... show any candidate other than Kevin Davis ...
- 判定奖池：19.54 / 20（被领 1 次，0.46，2026-11-27 19:30–19:47Z 之间）

## 选区事实（EC，读取 2026-11-28 01:21Z）

- 候选人（EC 名单 2026-11-18）：Kevin Davis（CPC）、Joy O'Donnell（LPC）、Dave Carrol（Independent）、Brad Ward（NDP）、Kathryn Kissinger（GPC）、Anthony Tarrant（PPC）、Dirk Byers（CHP）、Leslie Bory（Ind.）、Mike Clancy（Ind.）。`sources/ec_candidates_35015_20261128T0121Z.html`
- 2025 大选（旧名 Brantford—Brant South—Six Nations；S.C. 2026 c.20 改名，2026-09-16 生效，边界不变）：CPC Brock 34,501（52.4%）、LPC O'Donnell 27,032（41.1%）、NDP 2,410（3.7%）、GPC 1,110（1.7%）、PPC 392（0.6%）；CPC 领先 11.3 点。
- 2025 提前投票所：LPC 45.2 / CPC 49.7；非提前：LPC 38.6 / CPC 54.1。提前投票 24,732 票，占 37.6%（`../20261207_ca-byelec-liberal4/ge45_advance_by_riding.csv`）。
- 特别选票包（截至 11-26 23:59）：本区内 649（六区最多），海外 101，共 774，已寄回 515。

## 分析

- 2026 年 6 场补选 CPC−LPC 差距的变动：Terrebonne −24.5、SSW −19.9、U—R −11.4、Chicoutimi −42.0、BEY +3.9、NVC −3.4。逐一套到本区（CPC +11.3）：−13.2、−8.6、−0.1、−30.7、+15.2、+7.9 → **6 种情形里 CPC 保住 2 种**（都是 NDP 或绿党大涨、两大党同跌的选区，本区 NDP/绿党很弱，不太像）。只看安大略三场：+2.2（平均）。
- 全国均匀摆动：GE45 全国 LPC−CPC +2.5 → 现在约 +12（Polling Forecast 11-26 平均 44.5 / 32.4），差距移动约 9.6 点，套上去 CPC +1.7。
- 对 CPC 不利：Carrol（被拒的 CPC 提名争取者）作为无党派分票；Davis 是党中央指定，地方有争议（CTV/CP24 摘要）；2026 补选 CPC 全线下跌。
- 对 CPC 有利：Davis 当过市长、知名度高；CPC 把六场补选的大部分开支投在这里（CTV 摘要）；近一周全国 CPC 小幅回升；补选投票率低，CPC 选民 2025 在选举日占比高。
- 线索（不进 note）：Nanos 说是 toss-up；BrantPoll 42 人自选网调 Carrol 57.1%、Davis 23.8%（不可用）；Vote-Scope 11-20 模型 LPC 77% 胜率（条款问题没抓）；Polling Forecast 11-27 有一篇 "An independent tests the Conservatives in Brantford as advance voting opens"（没读全文）。

**我的估计：Davis 0.44，O'Donnell 0.52，其余 0.04。方向：No，Yes ≈ 0.44**（市场 0.485，差距小）。

## 候选事实

| # | 事实 | 时间 | 方向 | D1 | 处理 |
|---|---|---|---|---|---|
| 1 | 2026 年 6 场补选 CPC 全跌（−4.5 到 −21.5，平均 −12.0），套到本区 6 种情形 CPC 保 2 种 | 开市前数据 | No | 6（封顶；其中 "Liberals won more than 50% in all three" 已被广泛报道） | 不交 |
| 2 | 12-01 EC 提前投票估计数（本区 GE45 基数 24,732；2026 补选比值 0.43–0.92） | 开市后 | 弱 | 7 | 监视。本区比值若明显高于其他五区，说明这里动员最强，但不知道是谁的动员 |
| 3 | 开市后的选区民调（Mainstreet、Liaison、Nanos、Pallas） | 尚无 | CPC 领先 → Yes | 8 | 监视 |
| 4 | Carrol 退选或表态支持某人 | 尚无 | 支持 Davis → Yes | 8 | 监视（Polling Forecast 新闻、EC 候选人页） |

本轮没有草稿。

## 监视

见 liberal4 笔记第 6 节。本区专属：EC 候选人页 https://www.elections.ca/Scripts/vis/candidates?L=e&ED=35015&EV=66&EV_TYPE=6&PROV=ON&PROVID=35&QID=-1&PAGEID=17 ；Polling Forecast 新闻 https://www.pollingforecast.com/ca/news （允许 ClaudeBot）。Brantford Expositor（Postmedia）robots.txt 点名禁止 ClaudeBot，不抓。

## 提交前检查

- [ ] entry-state / list / limits / claim（本 agent 没跑）

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

## 2026-11-29 coverage (session B agent)

- 05:41–05:50 UTC 重读 EC GE45 结果页（CPC 34,501 / 65,793 = 52.44%，LPC 41.09%，差 11.35 点）；EC 新闻稿、特别选票 CSV 无更新；搜索无选区民调、无退选或背书。
- P(Yes) = 0.42 → **SKIP**（在 0.40–0.60 之间）。理由：全国均匀摆动套上去 CPC 约 +1.7，2026 补选摆动套上去 6 种里 CPC 保 2 种，Carrol 分票；对面是 Davis 的市长知名度和 CPC 集中投入。两边都到不了 60%。
- 下一个信号：EC 12-01 提前投票估计数（本区 GE45 基数 24,732）；若出现开市后选区民调再评估。
