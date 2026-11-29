# 方法预审（evidence-reviewer，2026-11-26 16:40 UTC）

有条件的评审：决定性信号（gopherbot 建 Go1.27.6 和 Go1.26.13 两个里程碑）还没出现（16:24Z 用 gh api 现查）。

结论：REVISE（方法和模板现状），现状分 7.4（D1 8, D2 7.5, D3 7, D4 6.5, D5 7）。改完必须修改后，"填好后 PASS"的只有：
- A. 两个里程碑在 11-27 到 11-30 23:59Z 之间建好，建好后 ≤ 3 小时提交。
- B.（可选，压线 8.0）12-02（周三）≤ 22:00Z 建好。主会话决定**不采用**可选规则（德国 CPI 8.1 的教训：压线的不交）。
其余情形不交。

## 关卡
- G1 不过：两份示例 note 各有说法和原始记录不符。(1) "The workflow that produces that entry has started"：发布历史条目是发布当天由发布负责人手动提交的 golang/website CL（例：b3dafd58 "document Go 1.27.4 and Go 1.26.11"），不是工作流写的。(2) NO 示例说短间隔都是 out-of-band 安全发布：发布页上只有 go1.27.3 写 "security fixes"；另外 6 次短间隔里有 3 次是计划内（go1.26.3 2.82 天、go1.23.6 3.92 天、go1.21.7 4.03 天）。
- G2 有条件过：两个 API 链接 200、无跳转、JSON；但源码链接没写进正文，CSV 没有当次读到的记录副本。
- G3 过；G4 过；G5 过（3 项，1,934 / 2,017 字符）。

## 已核实（评审重拉 447 个里程碑和 47 个 website 提交，独立重算）
- workflows.go@41b438ee 第 606 行 `milestones := wf.Task2(wd, "Pick milestones", milestone.FetchMilestones, nextVersion, kindVal)`；milestones.go 第 93 行 `FetchMilestone(..., true)`，找不到就 CreateMilestone；里程碑步骤在 build、测试、发布日审批之前。代码 10-08 后没改过。
- 35 次计划内（共 38 次）2.82–10.94 天、中位 5.85 天：一致；38/38 由 gopherbot 建，配对间隔 ≤ 82 秒；CSV 38 行 0 处不符。
- 2 次例外（go1.26.1、go1.27.3 跨日）、go1.26.6 改期（08-11 → 08-13）、5 封预告发出时间：一致。

## 新颖度
- known_facts.md：本市场唯一奖励 gamAI 0.404058（推断是发布节奏），不同数据，不算 duplicate；核心数据不是新闻，D1 封顶不适用。
- github_intel.md：sarjanacrypto10 约 11-26 06:00 在本市场交过 Go1.27.5 里程碑下的两个安全 backport issue（奖励 0）。**已有对手在盯 Go1.27.5 里程碑。**
- 信号出现后 2–3 小时内、预告之前交：D1 约 8.5；3–12 小时约 7；超过 12 小时、出现预告、或 T 之后奖池下降：D1 ≤ 6。2026 年 5 次预告里有 2 次在里程碑建好后 18–25 分钟就发了，每 1–2 小时查一次太慢。

## 反证
1. 星期结构（美国西部时间）：2024 年以来 21 次周二发布，工作流都在前一周周五或更早启动（≥ 3.92 天）；周三建 7/7 下周二发布；周五建 11 次里 3 次在下周二上线；周一/周二建 4 次间隔 2.82、6.59、7.85、8.00 天。所以 12-01（周二）晚上建有 2/4 会错过截止；12-04（周五）19:00 后建约 25–30% 是 Yes。
2. 2023 年两次计划内发布在里程碑建好后 0.82 天、1.08 天就上线，"至少 2.82 天"只是 2024 年以来的规律。
3. 上面两处说法不成立。
没找到：1.27.5 延期或预告；#457 没有 release-blocker；相关代码 10-08 后没改。

## 方向
现在不交。评审独立估计 P(Yes) ≈ 0.60（市场 0.61）。11-30 或更早建 ≈ 0.92–0.97；12-02 建 ≈ 0.85；12-01 或 12-03 建 ≈ 0.6–0.7；12-04 建 ≈ 0.3；12-05 02:00Z 仍未建 ≈ 0.07–0.12。

## 条件分（必须修改做完后）
| 信号 | 规则 | 分数 | 结论 |
|---|---|---|---|
| 11-27 到 11-29 建好，≤ 3 小时交 | SEND YES | 8.55 | PASS |
| 11-30 ≤ 23:59Z 建好，≤ 3 小时交 | SEND YES | 8.4 | PASS |
| 同上，3–6 小时后 | 不交 | 8.0 边缘 | 不交 |
| 超过 6 小时、有预告、或 T 之后奖池下降 | 不交 | ≤ 7.4 | — |
| 12-01 建 | WAIT | 7.9 | 不交 |
| 12-02 ≤ 22:00Z 建（可选规则） | — | 8.0 压线 | 主会话不采用 |
| 12-03 建 | WAIT | — | 不交 |
| 12-04 建 | 删掉 NO_CREATED_LATE | 7.0 | 不交 |
| 12-05 01:00–02:00Z 仍未建（state=all） | SEND NO | 7.7（Yes 价仍 ≥ 0.40 时约 8.0） | 边缘；按 CLAUDE.md 只有 ≥ 8.0 或后备检查点放行时才交 |

## 必须修改
1. YES 阈值改成 T ≤ 2026-11-30T23:59Z（剩余 W ≥ 8.00 天）；12-01 建改 WAIT；YES note 加 "Of the 4 US-Monday/Tuesday workflow starts since 2024, all went live within 8.00 days"。
2. 删掉 NO_CREATED_LATE 分支。
3. NO（未建）：决定性检查放在 12-05 01:00–02:00Z；用 state=all 查；正文改用 "each of the 21 Tuesday releases since 2024 had its milestones created ≥3.92 days earlier (by the preceding Friday)"；Against 段写 2023 年 0.82 / 1.08 天；改正 out-of-band 说法并列出 3 次计划内短间隔。
4. 时效硬规则写进脚本：YES 只在 now − T ≤ 3 小时、announce 页没有 "1.27.5"、entry-state 奖池不低于 T 之前最后一次快照（目前 19.595942）三条同时满足时发。
5. 删掉 --allow-pre：出现任何 1.27.5 预告，两个方向都不交。
6. 轮询：11-27（周五）和 11-30（周一）14:00–24:00Z 每 10–15 分钟查一次；GitHub 用已登录的 gh api 或 token（匿名额度和本机共用）。
7. 改正 G1 说法："The release workflow for Go 1.27.5 has started; the history entry is added by a release-day CL to golang/website (e.g. b3dafd58, 2026-11-10 17:05Z), and go.dev redeploys on each submitted CL."
8. note 正文：第一句写工作流已启动（里程碑编号和 T）＋ k/n；逐字引用第 606 行和第 93 行；写两个源码永久链接（workflows.go#L606、milestones.go#L93 @41b438ee）；全文 ≤ 1,500 字符。
9. CSV：第一行放当次读到的记录（两个新里程碑编号、created_at、creator、API URL、读取时间 UTC、W）；历史行从新到旧；加 lead_le_window、creation_weekday_us_pacific 两列。
10. notes.md 同步改正 out-of-band 说法和 list --market 那条假设。

## 发送前检查清单（YES，5–10 分钟）
1. check_and_fill.py 输出 SEND YES：两个里程碑都存在、creator 都是 gopherbot、间隔 ≤ 10 分钟；T ≤ 11-30 23:59Z；now − T ≤ 3 小时。
2. golang-announce 主题里没有 "1.27.5"；go.dev/doc/devel/release 没有 go1.27.5。出现预告就停。
3. entry-state：canSubmit true，判定奖池 ≥ 19.595942；下降了就看 tracking/pot_drops.csv，下降在 T 之后就停。
4. list --market 本账户 0 条 → limits → claim。
5. note_final.txt：第一句有里程碑编号、T、k/n；数字和脚本输出一致；没有 "{"；≤ 1,500 字符；两行源码原文和永久链接都在。
6. 打开 https://api.github.com/repos/golang/go/milestones/<Go1.27.6 编号>：200，"login": "gopherbot"，created_at = T。
7. CSV 第一行是本次记录。
8. submit（note、API URL、CSV 共 3 项）→ result --wait → 记进 notes.md。

NO 情形（12-05 01:00–02:00Z）：第 1 步查 state=all；记下当时 Yes 价，低于 0.35 不交；其余同上，链接用 open 里程碑列表 API。

评审的脚本：scratchpad 的 `gorev/indep.py`、`gorev/wd.py`、`gorev/mock/`、`gorev/out/`。
