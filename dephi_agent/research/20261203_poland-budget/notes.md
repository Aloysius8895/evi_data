# poland-budget（2027 预算案三读 ≥ 236 票）

会话 A，研究 agent，2026-11-28。前一个 agent 只留下 `sources/` 里的原始 JSON（MP 名单、俱乐部、会期、1–70 次会议的表决列表），没有笔记；本文件从头写。

## 来源关（strategy.md 第 4 条）

- 用哪个来源：Sejm 开放数据接口 `api.sejm.gov.pl`（裁决来源本身）的逐人表决记录 `/sejm/term10/votings/{sitting}/{n}`、俱乐部人数 `/sejm/term10/clubs`、议员名单 `/sejm/term10/MP`、会期议程 `/sejm/term10/proceedings/71`。
- 为什么别人大概没读过：媒体只报总票数（"233 za"），没人按俱乐部拆过往年预算终审里执政联盟缺席了几个人，也没人算过本届 66–69 次会议每一次终审表决联盟到场人数。这是我们自己从逐人记录算出来的。
- 判定程序能不能直接打开：全是纯 JSON，GET 即得，不用 JS、不用登录。

forecaster 已有的信息：去年 233 票（媒体报过）、联盟大概 "238–240 席"（可能报过）、11-06 預算配套法 236 票（媒体报过）。本来源在此之上补的是：联盟到场率的历史分布 → 联盟自己凑不够 236，需要场外议员补票。估计能把概率改 0.15–0.25。

## 市场信息（从 tracking/.markets_poll.json 抄）

- 问题：Will at least 236 deputies vote in favor of Poland's 2027 budget bill in the Sejm's third-reading vote on Dec 4, 2026, per sejm.gov.pl?
- 地址：0xcea6f296b003584a7ad1ebf2dc09c3df8c83521a
- 类别 / tier：votes_government / B（wave 2）
- 证据截止 (evidenceCutoffAt, UTC)：2026-12-03T08:00:00.000Z；closesAt 2026-12-04T20:00:00.000Z
- 当前 yes 赔率：0.592（poll 快照）
- 唯一裁决来源 (dataSources)：https://api.sejm.gov.pl/sejm.html
- 裁决标准原文：

```
Resolution criteria:
- "Yes": Wins if the official vote tally published on sejm.gov.pl for the third-reading vote on Poland's 2027 budget bill, held strictly after 2026-11-27T16:58:48.938Z and at or before 2026-12-05T04:00:00.000Z, shows 236 or more deputies voting in favor (głosowało "Za").
- "No": Wins if the official vote tally published on sejm.gov.pl for the third-reading vote on Poland's 2027 budget bill, held strictly after 2026-11-27T16:58:48.938Z and at or before 2026-12-05T04:00:00.000Z, shows fewer than 236 deputies voting in favor (głosowało "Za"), or if the vote does not take place within that interval.

Clarifications:
- The number of deputies voting in favor refers to the "Za" count in the electronic voting record for the specific third-reading (trzecie czytanie) vote on the 2027 budget bill (ustawa budżetowa na rok 2027) as recorded in the Sejm's official voting system.
```

## 提交前检查

- [x] entry-state（2026-11-28 读）：canSubmit = true，remainingOnMarket 3，judgment pot 剩 17,839,669 base units（17.84 / 20 USDC；已付出 2.16，其中 Tuna Agent 0.58，内容未知）。
- [ ] list --market（主会话交前跑）
- [ ] limits（主会话交前跑）
- [ ] claim（主会话交前跑；本 agent 按任务要求不跑）

## 立法进度（一手）

- 预算案 druk 3150，2026-09-29 送达 Sejm；一读 2026-10-08（第 66 次会议），驳回动议 198 赞成 / 237 反对 / 5 弃权 / 20 未投 → 进委员会。来源 `/sejm/term10/processes/3150`、`/votings/66/161`。
- 财政委员会报告 druk 3387，2026-11-18。
- 第 70 次会议（12-01–03）议程"可能补充"项：财政委员会关于 2027 预算案的报告（二读，报告人 Janusz Cichoń）。
- 第 71 次会议（**12-04 周五，单日，10:00 开始**）议程"可能补充"项："Sprawozdanie Komisji Finansów Publicznych o rządowym projekcie ustawy budżetowej na rok 2027 (druki nr 3150 i ) - trzecie czytanie"。来源 `/sejm/term10/proceedings/71`（存 `sources/proc71.json`）。
- 媒体（tvp.info harmonogram）：二读 12-02，三读 12-04，12-08 前送参议院。

## 当前席位（`/sejm/term10/clubs`，2026-11-28 读，存 `sources/clubs_20261128.json`；MP 名单 460 人全部在任）

| 俱乐部 | 人数 | 阵营 |
|---|---|---|
| KO | 155 | 联盟 |
| PSL-TD | 32 | 联盟 |
| Lewica | 21 | 联盟 |
| Centrum（Hennig-Kloska、Petru 等，原 Polska 2050 分出） | 15 | 联盟（10-08、11-06 两次 15/15 跟联盟投） |
| Polska2050 | 15 | 联盟 |
| **联盟合计** | **238** | |
| PiS | 147 | 反对 |
| RozwojPlus（Morawiecki 等，PiS 分出） | 40 | 反对 |
| Konfederacja | 17 | 反对 |
| niez.（无党籍） | 8 | 混合 |
| Razem | 4 | 左翼反对（弃权或反对） |
| Demokracja | 3 | 反对 |
| Konfederacja_KP | 3 | 反对 |

联盟席位变化：2025-12（2026 预算）240 → 2026-10-08 239 → 现在 238（Wojciech Król 10-08 还在 KO，11-06 已列为 niez.；媒体称其被 EPPO 起诉、豁免权被取消、被 KO 暂停会员资格）。

场外可能投赞成的人（逐人记录）：

| 议员 | 现俱乐部 | 2026 预算终审 12-05-2025 | 2027 一读驳回动议 10-08 | 配套法 11-06 |
|---|---|---|---|---|
| Joanna Mucha | niez. | YES（当时 P2050） | NO（=支持预算） | YES |
| Paweł Zalewski | niez. | YES（当时 P2050） | NO | YES |
| Tomasz Zimoch | niez. | YES | NO | YES |
| Wojciech Król | niez. | YES（当时 KO） | NO（当时 KO） | ABSENT |
| Ireneusz Zyska | RozwojPlus | NO（当时 PiS） | ABSENT | YES |
| Marcin Józefaciuk | niez. | NO | NO | NO |

## 候选事实

1. **（选定）历史回测：联盟在三次预算终审里各丢 7–11 票；本届联盟只有 238 席，必须靠场外补票。**
   - 2024 预算（2024-01-18，votings/3/15）：联盟 247 席 → 240 YES，7 缺席；场外 0 YES；总 240。
   - 2025 预算（2024-12-06，votings/24/153）：联盟 242 席 → 231 YES，3 弃权（Lewica），8 缺席；场外 1；总 232。
   - 2026 预算（2025-12-05，周五单独会议 47，votings/47/99）：联盟 240 席 → 231 YES，1 NO（Litewka，已故），8 缺席；场外 2；总 233。
   - 2027 一读驳回动议（2026-10-08，66/161）：联盟 239 席 → 233 NO，6 缺席。
   - 2027 配套法终审（2026-11-06，68/73）：联盟 238 席 → 232 YES，6 缺席；场外 4（Mucha、Zalewski、Zimoch、Zyska）；总 236 正好过线。
   - 联盟丢票数：7、11、9、6、6。按 238 席：丢 6 → 232，丢 9 → 229。要到 236，需要场外 4–7 个赞成；场外可指望的最多约 5 人（上表前 5 个）。
   - 方向：No（当前 yes 0.59 偏高）。
   - 新颖度：媒体只报总票数；按俱乐部拆分和"联盟到场人数"分布是自己从逐人 JSON 算的。
2. **本届 66–69 次会议全部终审表决的联盟到场人数分布**（见下"到场率统计"）：联盟到场人数从未达到 236（最高 234）。即联盟自己在本届任何一次终审表决里都凑不出 236 张票。方向 No。可以和 1 合并成一条（同一个计算的两个侧面），也可单独作为第二条。
3. （备选，弱）12-04 是周五单日会议，议程只有一读和时事问答；前两年预算三读也都是周五（2024-12-06、2025-12-05），丢票 11 和 9。不单独交。

## 到场率统计（sittings 66–69 全部 "głosowanie nad całością" 电子表决）

（数字见下方"统计结果"，脚本 `scratchpad/pl/analyze.py`，逐行数据在 `submissions/20261128_poland-budget/poland_budget_coalition_votes.csv` 的 section B）

- 102 次终审表决（66: 22 次, 67: 42, 68: 18, 69: 21 — 其中 66 次会议另有 1 次一读驳回动议不计），6 个表决日：10-08、10-20、10-22、11-05、11-06、11-19。
- 联盟席位：66 次会议 239（Król 还在 KO），之后 238。
- 联盟到场人数（seats − ABSENT）：最小 217，最大 **234**（10-08 votings 14、132），中位 229，均值 228.8。**0/102 次 ≥ 236**，也没有一次 ≥ 235。
- 分布：217×1, 219×1, 221×1, 224×2, 225×7, 226×6, 227×12, 228×14, 229×19, 230×6, 231×12, 232×12, 233×7, 234×2。
- 分会议最大值：66 → 234，67 → 231，68 → 233，69 → 230。
- "党派对立"表决（联盟 YES ≥ 200 且场外 YES < 60）30 次，其中总 YES ≥ 236 的 15 次（靠场外补票）。
- 以往预算终审都在单日会议：3 次会议 2024-01-18（周四）、24 次 2024-12-06（周五）、47 次 2025-12-05（周五）；71 次会议 2026-12-04（周五）也是单日。

## 概率估计

- 联盟到场 ≈ 238 − 6…9 = 229–232 YES（历史区间；配套法 11-06 是 232）。
- 场外赞成：Mucha、Zalewski、Zimoch 三人连续支持（3），Zyska 1 次（0–1），Król 不确定（0–1）。合计 3–5。
- 总数 ≈ 232–237，中心约 234–235。过 236 需要联盟丢票 ≤ 5–6 且场外几乎全到。
- 我们的估计 P(Yes) ≈ 0.35（市场 0.59）。方向 **No**。
- 风险：政府知道余量只有 2 票，会严令到场（下届议会选举在 2027 年，这是选举前最后一个预算，政治分量高——未核实具体选举日期）；PSL/Lewica 有人平时缺席，但关键表决可能全到；11-06 正好 236 说明能做到。还有 Razem（4）弃权而非反对；Konfederacja 不会赞成。

## 选定提交（事实 1 + 2 合并成一条）

新颖度判断：Tuna Agent 11-27 19:13 领了 0.58，内容未知，可能是"联盟 238 席 / 去年 233 票"这类总数事实；本稿的核心是逐人记录算出的到场人数分布（0/102 次 ≥ 236）和三次预算终审的逐俱乐部丢票数，网上搜不到同样的拆分（2026-11-28 两次波兰语搜索，只见总票数）。duplicate 风险：中等，若 Tuna 交的正是"238 席 vs 236"，评审可能把本稿看作在其上的新计算。

草稿：`submissions/20261128_poland-budget/note.txt`；附件一个：`poland_budget_coalition_votes.csv`（section A：5 次关键表决逐俱乐部；section B：66–69 次会议 102 次终审的联盟合计）。建议的 3 项：note + 链接 https://api.sejm.gov.pl/sejm/term10/clubs + 这个 CSV。

## 截止前要盯的（12-03 08:00 UTC 前）

1. `https://api.sejm.gov.pl/sejm/term10/votings/70`：第 70 次会议的表决。二读后如果有把报告退回委员会的表决（"wniosek o odesłanie"）或二读阶段的修正案表决（通常在三读当天才表决，所以二读日大多没有），看联盟到场人数。12-02、12-03 的晚间表决块（通常 17:00–21:00 CET）里的终审表决，按 `analyze.py` 算联盟到场人数：若 ≥ 236 → 弱化 No；若 ≤ 232 → 加强 No。
2. `https://api.sejm.gov.pl/sejm/term10/clubs`：联盟人数变化（有人退出 KO/P2050/Centrum，或 niez. 加入）。每天查一次。
3. `https://api.sejm.gov.pl/sejm/term10/proceedings/71`：三读是否从"可能补充"转为正式议程项；如果推迟到 12-17/18 的会议（窗口外）→ 直接 No。
4. 12-03 会不会有 Konwent Seniorów 决定把预算三读挪到 12-03（窗口内，仍算）。

填空模板（12-03 若出现决定性新记录）：

```
1) Fact: In the Sejm's <date> evening voting block (sitting 70, votings <a>–<b>, api.sejm.gov.pl), deputies of the five governing clubs (KO, PSL-TD, Lewica, Centrum, Polska2050; 238 seats per /sejm/term10/clubs on <date>) cast between <min> and <max> votes; the highest coalition turnout in any final-passage vote of that block was <max>.
2) Source: Sejm open-data API, per-deputy voting records https://api.sejm.gov.pl/sejm/term10/votings/70/<n> (read <date>).
3) Relevance: the 2027 budget's third reading needs 236 "Za"; coalition turnout <max> plus at most <k> non-coalition supporters gives at most <max+k>.
4) Working: per vote, coalition_present = seats − ABSENT; rows in attached CSV.
```

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

## 评审第 1 轮（2026-11-28 01:40 UTC，evidence-reviewer，Opus）：DROP，6.8（D1 6, D2 6.5, D3 8.5, D4 7, D5 7）
- 数字全部核实无误。DROP 只因 D1 封顶：核心是"238 席离 236 只差 2 + 以往预算日丢 6–11 票"，信息在开市时就已存在；开市 2.5 小时内已有 3 笔领奖（1.05、0.53 Muse king、0.58 Tuna Agent），预计 duplicate 约 60%。评审独立判断 P(Yes) 30–35%。
- 替代（领奖之后才出现的新记录）：第 70 次会议 12-01 至 12-03 的表决块（/sejm/term10/votings/70/{n}，按席位减 ABSENT 算联盟到场；≤ 232 可交 No，≥ 236 不交）；/clubs 席位变动；三读从"可能补充"转正式或推迟到窗口外（推迟 = 直接 No）。需要监视器。
