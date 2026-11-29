# Rosemont—La Petite-Patrie 补选：Pierre Céré（NDP）能否当选

会话 B 研究 agent，2026-11-28。六场补选的共用资料（候选人表、2025 结果、补选摆动、提前投票、监视清单）在 [../20261207_ca-byelec-liberal4/notes.md](../20261207_ca-byelec-liberal4/notes.md)，原始文件在那边的 `sources/`。

## 市场信息（抄自 market.json）

- 问题：Will Pierre Céré (NDP) win the Dec 7, 2026 by-election in Rosemont–La Petite-Patrie, per Elections Canada?
- 地址：0x15c403b726a5a713b1879268dd0191b7c2ae3cbf
- 类别 / tier：votes_government / A，wave 2
- 证据截止：2026-12-07T02:30:00Z
- 当前 yes 赔率：0.411
- dataSources：https://enr.elections.ca/ElectoralDistricts.aspx?lang=e ；https://www.elections.ca/content.aspx?section=res&dir=rep%2Foff&document=index&lang=e
- 裁决标准原文：
  > "Yes": Wins if Elections Canada's official results for the December 7, 2026 by-election in Rosemont–La Petite-Patrie confirm that Pierre Céré (NDP) received the highest number of valid votes and was declared elected, with those results reported strictly after 2026-11-27T16:20:22.164Z and at or before 2026-12-08T10:00:00.000Z. "No": Wins if Elections Canada's official results ... are available within the same window and confirm that Pierre Céré (NDP) did not receive the highest number of valid votes and was not declared elected.
- 判定奖池：19.42 / 20（被领 1 次，0.58，2026-11-27 18:05–18:22Z 之间）

## 选区事实（EC，读取 2026-11-28 01:21Z）

- 候选人（EC 名单 2026-11-18）：Pierre Céré（NDP）、Alexandre Curzi（BQ）、Jean-Sébastien Vallée（LPC）、Osmar Llanos Martinez（CPC）、Yahia Ghzala（GPC）、Ingénieur Hu（Centrist）、François Tessier（Rhino）、Philippe Tessier（No Affiliation）。`sources/ec_candidates_24065_20261128T0121Z.html`
- 2025 大选：NDP Boulerice 24,358（41.0%）、LPC Vallée 18,757（31.6%）、BQ 10,864（18.3%）、CPC 4,073（6.9%）、GPC 1,368（2.3%）；有效票 59,420；投票率 72.3%（Wikipedia 引）。NDP 领先 5,601 票。
- 空缺：Boulerice 4-27 退出 NDP 党团争取 QS 的 Gouin 提名，8-26 辞职（EC 空缺新闻稿 aug2726b），10-05 以 QS 身份当选 Gouin 省议员（Noovo 直播摘要，Noovo 禁抓，只当线索）。
- 候选人背景（Wikipedia / Est Média Montréal 11-23）：Céré 7-16 获提名，前 Conseil national des chômeurs 发言人，2015 年曾参选 PQ 党魁；Curzi 6-18 由 Blanchet 推出，UDA 总干事；Vallée 10-22 宣布再战；CPC 11-04 才定人。NDP 党魁 Avi Lewis 来区里助选过。

## 分析

- 2025 的 NDP 41% 里有 Boulerice 14 年的个人票，这次没有现任。
- 2026 年魁北克两场补选（Terrebonne、Chicoutimi）NDP 对 LPC 的差距分别变动 −11.7、−20.6；套到本区（NDP +9.4）得 NDP −2.3、LPC −11.2，都是 LPC 赢。
- 2026 年多伦多进步派选区（U—R、BEY）NDP 大涨，NDP 对 LPC 差距变动 +8.7、+30.6；本区也是城市进步派选区，套上去 NDP 赢。所以模式之间分歧很大，取决于本区更像"魁北克"还是"城市进步派"。
- BQ 的 Curzi 有知名度，10-05 PQ 在魁省赢得少数政府，主权派可能回流 BQ（2025 只有 18.3%），三方混战。
- 线索（不进 note）：338Canada 的 Fournier 说 NDP 和 LPC 接近（CBC 摘要）；Vote-Scope 旧模型（标注"writ not yet issued"）给 LPC 37.6%、BQ 23.7%、NDP 23.0%。没有任何科学的选区民调。
- GE45 本区提前投票所：NDP 41.0、LPC 33.8；非提前 NDP 41.0、LPC 30.5（`../20261207_ca-byelec-liberal4/ge45_advance_by_riding.csv`）。

**我的估计：Céré 当选 0.37，LPC 0.40，BQ 0.23。方向：No（Céré 不当选），Yes ≈ 0.37**（市场 0.41，差距小）。

## 候选事实

| # | 事实 | 时间 | 方向 | D1 | 处理 |
|---|---|---|---|---|---|
| 1 | 2026 魁北克补选摆动套到本区 → LPC 领先 | 开市前数据 | No | 6（封顶） | 不交 |
| 2 | 10-05 魁省大选 Gouin / Rosemont 省选区结果（Élections Québec 官方，允许抓） | 开市前（10 月） | 视 QS/PQ 份额，方向不确定 | 6 | 没下载，D1 封顶；需要时再取 |
| 3 | 12-01 EC 提前投票估计数（本区 GE45 基数 19,674） | 开市后 | 弱 | 7 | 监视 |
| 4 | 开市后的选区民调（Léger、Mainstreet、Segma） | 尚无 | NDP 领先 → Yes | 8 | 监视 |

本轮没有草稿。

## 监视

见 liberal4 笔记第 6 节。本区专属：EC 候选人页 https://www.elections.ca/Scripts/vis/candidates?L=e&ED=24065&EV=66&EV_TYPE=6&PROV=QC&PROVID=24&QID=-1&PAGEID=17 ；Léger 魁北克民调 https://leger360.com/ （允许 ClaudeBot）。Le Devoir、La Presse、Radio-Canada、Noovo 的 robots.txt 禁止 anthropic-ai，不抓，只看搜索摘要。

## 提交前检查

- [ ] entry-state / list / limits / claim（本 agent 没跑）

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

## 2026-11-29 coverage (session B agent)

- 05:41–05:50 UTC 重读 EC：候选人名单（11-18 发布，Céré 在、Boulerice 不在）、GE45 过往结果页（NDP 24,358 / 59,420 = 40.99%，LPC 31.57%，差 9.43 点）、8-27 空缺新闻稿。EC 新闻稿列表最新仍是 nov2526；特别选票 CSV 仍是 11-26 23:59。搜索没有新的选区民调。
- P(Yes) = 0.37，方向 No（P(No) 0.63 ≥ 0.60）。
- 核心记录：EC 确认候选人名单（2026-11-18 发布），2025 赢家 Boulerice 不在选票上，2025 LPC 候选人 Vallée 再战；计算部分用 2026 魁北克两场补选摆动（Terrebonne、Chicoutimi）套到本区，两种都 LPC 领先。
- 草稿：`submissions/20261129_ca-byelec-rosemont/note_cov.txt`（未提交）。
