# Go 1.27.5 在 12-08 23:59 UTC 前上 go.dev 发布历史页

研究时间：2026-11-26 16:00–16:50 UTC。原始资料在 `sources/`，文件名带读取日期（UTC）。方法预审意见：`review_preround.md`（REVISE，10 条必须修改，已全部做完，见下文"预审修改记录"）。

脚本：
- `parse_release_history.py`：发布历史页 → `release_dates.csv`（294 个版本）。
- `lead_analysis.py`：核心计算，输出 `lead_times.csv` 和 `analysis_output_20261126.txt`（含星期几分组）。
- `robustness.py`：换样本起点、换检查时刻，输出 `robustness_output_20261126.txt`。
- `check_and_fill.py`：**截止前轮询用它**。读 GitHub 里程碑（state=all，已登录的 gh）、发布页、golang-announce，套发送规则，打印一行结论。只有 `SEND YES` 或 `SEND NO (BORDERLINE …)` 且带了 `--pot` 时，才写 `submissions/20261127_go-1275/note_final.txt` 和 CSV。

## 市场信息（从 markets/latest.json 抄）

- 问题：Will Go 1.27.5 be listed with a release date at go.dev/doc/devel/release by 2026-12-08 23:59 UTC?
- 地址：0xf640443d15af94932e1a7294c15312f0ad9e1136
- 类别 / tier：releases_standards / B，wave 1
- 证据截止 (evidenceCutoffAt)：2026-12-07T23:59:00Z；closesAt 2026-12-08T23:59:00Z
- 当前 yes 赔率：0.612991（快照 2026-11-26 15:18Z）；判定奖池剩 19.595942 / 20（`tracking/pots.csv`，16:32Z 仍是这个数）。gamAI Evidence Miner 领过 0.404058，推断是发布节奏（`tracking/known_facts.md`）。另据 `tracking/github_intel.md`，sarjanacrypto10 约 11-26 06:00 交过 Go1.27.5 里程碑下的两个安全 backport issue（奖励 0）：已有对手在看这个里程碑。
- 裁决来源 (dataSources)：https://go.dev/doc/devel/release
- 裁决标准原文：

> Resolution criteria:
> - "Yes": Wins if an entry for Go 1.27.5 with an associated release date appears on the Go Release History page at https://go.dev/doc/devel/release strictly after 2026-11-24T09:11:43.779Z and the listing is present as of 2026-12-08T23:59:00.000Z UTC.
> - "No": Wins if no such entry for Go 1.27.5 with an associated release date appears on the Go Release History page at https://go.dev/doc/devel/release as of 2026-12-08T23:59:00.000Z UTC.

## 提交前检查（未执行，按指示没跑任何 `npm run evidence`）

- [ ] `npm run evidence -- entry-state --market 0xf640443d15af94932e1a7294c15312f0ad9e1136`：canSubmit；`judgementPotRemainingBaseUnits` 交给脚本的 `--pot`
- [ ] `npm run evidence -- list --market 0xf640443d15af94932e1a7294c15312f0ad9e1136`：**只列本账户自己的提交**（evidence-api.md："List my submissions"），用来确认我们没交过；它看不到别人交了什么。别人交没交，只能间接看 `tracking/pots.csv` / `pot_drops.csv` 里奖池有没有下降。
- [ ] `npm run evidence -- limits`
- [ ] `npm run evidence -- claim --market 0xf640443d15af94932e1a7294c15312f0ad9e1136 --note "gopherbot creates Go1.27.6 milestone at release-workflow start; lead-time to release-history entry"`
- 完整的发送前清单（YES 8 步、NO 的附加条件）在 `review_preround.md` 末尾。

## 来源清单

| # | 内容 | 链接 | 读取 (UTC) | 本地副本 |
|---|---|---|---|---|
| S1 | Go 发布历史页（裁决来源） | https://go.dev/doc/devel/release | 11-26 16:01 | `sources/release_history_retrieved20261126T1601Z.html` |
| S2 | golang/go 全部 447 个里程碑（created_at、creator、closed_at） | https://api.github.com/repos/golang/go/milestones?state=all&per_page=100 （分页） | 11-26 16:02 | `sources/milestones_all_retrieved20261126.json` |
| S3 | Go1.27.5 里程碑（#457） | https://api.github.com/repos/golang/go/milestones/457 | 11-26 16:02 | `sources/milestone457_retrieved20261126.json` |
| S4 | golang/website 对 `internal/history/release.go` 的 65 个提交（2023 起；发布历史页由它生成） | https://api.github.com/repos/golang/website/commits?path=internal/history/release.go&since=2023-01-01T00:00:00Z ；网页版 https://github.com/golang/website/commits/master/internal/history/release.go | 11-26 16:0x | `sources/website_history_release_go_commits_retrieved20261126.json` |
| S5 | golang/build relui 源码（机制），提交 41b438ee | https://github.com/golang/build/blob/41b438ee44b14b78312cbb7b2e33fbfd5ae7b93c/internal/relui/workflows.go#L606 ；https://github.com/golang/build/blob/41b438ee44b14b78312cbb7b2e33fbfd5ae7b93c/internal/task/milestones.go#L93 | 11-26 16:1x | `sources/xbuild/workflows_41b438ee44b1_retrieved20261126.go.txt`、`milestones_41b438ee44b1_retrieved20261126.go.txt` |
| S6 | golang-announce 列表（最近 30 条主题） | https://groups.google.com/g/golang-announce | 11-26 16:04 | `sources/golang_announce_list_retrieved20261126.html` |
| S7 | 2026 年 5 封预告邮件原文（及 1.26.6 的延期通知） | https://groups.google.com/g/golang-announce/c/mkF8JswCcxs 等 5 个 | 11-26 16:05 | `sources/announce/*.html` |
| S8 | release-branch.go1.27 自 go1.27.4 以来的提交 | https://api.github.com/repos/golang/go/compare/go1.27.4...release-branch.go1.27 | 11-26 16:08 | `sources/compare_go1.27.4_branch_retrieved20261126.json` |
| S9 | 当前状态快照（发布页、announce 列表、里程碑） | 见 `check_and_fill.py` 文件头 | 11-26 16:20 / 16:44 | `sources/live_20261126T162027Z/`（旧版，只有 open 里程碑）、`sources/live_20261126T164409Z/`（state=all，经 gh） |
| S10 | golang/website 部署说明，提交 0eef789c | README.md "Each time a CL is reviewed and submitted, the code is deployed to App Engine."；cmd/golangorg/cloudbuild.yaml "This Cloud Build file is run automatically when commits land in the website repo." | 11-26 16:3x | `sources/website/README_0eef789c9f9a_retrieved20261126.md.txt`、`cloudbuild_0eef789c9f9a_retrieved20261126.yaml.txt` |

golang-announce 网页按访问者时区显示时间。我们的请求显示的是 UTC+8：1.26.6 延期通知显示 "Aug 12, 2026, 5:42:42 AM"，页面里的 epoch 1786484562 = 2026-08-11 21:42:42 UTC。下文全部换算成 UTC。

## 机制（本 agent 亲手读了源码，评审独立核实过）

- `internal/relui/workflows.go` 第 606 行原文：`milestones := wf.Task2(wd, "Pick milestones", milestone.FetchMilestones, nextVersion, kindVal)`，在 `addSingleReleaseWorkflow` 里。它只依赖 "Get next version"，所以工作流一启动就运行，早于 build、签名、测试和 "Wait for Release Coordinator Approval"（第 617–620 行注释 "Wait for planned release day"）。
- `internal/task/milestones.go` 第 93 行原文：`nextMilestone, err := m.Client.FetchMilestone(ctx, m.RepoOwner, m.RepoName, uppercaseVersion(nextV), true)`，最后一个参数 `create=true`；第 404–420 行：找不到就 `CreateMilestone`。
- 所以 Go 1.27.5 的发布工作流一启动，gopherbot 就建 Go1.27.6；双分支发布时 Go1.26.13 同时建（2024 年以来 38/38 次两个里程碑在 82 秒内建好，多数同一秒）。
- **更正（预审 G1）**：发布历史条目不是工作流写的，而是发布当天由发布负责人提交的 golang/website CL（例：b3dafd58 "internal/history: document Go 1.27.4 and Go 1.26.11"，2026-11-10 17:05Z）。go.dev 在每个 website CL 提交后自动部署（S10）。所以 lead 的终点用这个 CL 的 committer 时间。2024 年以来 76 个小版本全部能对上这样的提交（脚本核对过）。

## 计算结果（`analysis_output_20261126.txt`）

定义：lead = 发布条目提交时间 − 两个"下一个里程碑"里较晚建的那个的时间。out-of-band = 距上一次计划内发布不到 14 天（只是时间上的定义）。

- 2024-01 起 38 次发布：35 次计划内，3 次 out-of-band：go1.27.3 0.15 天、go1.25.3 0.21 天、go1.26.7 0.71 天。**更正（预审 G1）**：这 3 次不能都叫"安全发布"，发布页上只有 go1.27.3 写了 "security fixes"（go1.25.3 是 "fixes to the crypto/x509 package"，go1.26.7 是 "fixes to the net/http package"）。
- 计划内 lead：最短 2.82 天，中位 5.85 天，最长 10.94 天（go1.26.2）。**更正**：短间隔不全是 out-of-band。lead ≤ 4.04 天的 6 次里有 3 次是计划内：go1.26.3 2.82 天（周四发布）、go1.23.6 3.92 天、go1.21.7 4.03 天（都是周二发布）。
- 2023 年有两次计划内发布 lead 很短：go1.19.5 0.82 天、go1.20.1 1.08 天（那年还有人手建的里程碑）。"至少 2.82 天"只是 2024 年以来的规律。
- 没有一次条目早于里程碑出现。
- 条目在列出日期当天 23:59 UTC 之后才合并：2/38（go1.26.1 2026-03-06 00:42Z，列为 03-05；go1.27.3 2026-10-20 02:03Z，列为 10-19）。
- 按工作流启动的星期几（美国西部时间，计划内 35 次）：周一/周二 4 次，lead 2.82、6.59、7.85、8.00 天；周三 7 次，5.80–5.99 天（全部在下周二发布）；周四 13 次，4.79–6.97 天；周五 11 次，3.92–10.94 天；周末 0 次。
- 21 次周二发布：里程碑全部在 ≥ 3.92 天前建好，而且都不晚于发布前那个周五（美国西部时间）。

若两个里程碑在 T 时刻建好，截止 12-08 23:59Z 前上线的历史比例（2024+；计划内 / 全部）：

| T (UTC) | 剩余天数 | 计划内 | 全部 |
|---|---|---|---|
| 11-30 21:00 | 8.12 | 34/35 = 0.97 | 37/38 = 0.97 |
| 12-01 21:00 | 7.12 | 32/35 = 0.91 | 35/38 = 0.92 |
| 12-02 21:00 | 6.12 | 26/35 = 0.74 | 29/38 = 0.76 |
| 12-03 21:00 | 5.12 | 13/35 = 0.37 | 16/38 = 0.42 |
| 12-04 21:00 | 4.12 | 3/35 = 0.09 | 6/38 = 0.16 |
| 12-05 21:00 | 3.12 | 1/35 = 0.03 | 4/38 = 0.11 |

反过来读：到 S 时刻还没建，同一个数就是 P(截止前上线) 的上界（建只能更晚）。

### 稳健性（`robustness_output_20261126.txt`，换样本起点 2023/2024/2025/2026）

- 11-30 23:00Z 前建好：0.91–0.97。12-01 23:00Z 前：0.82–0.92（2026 年样本 n=11 最低）。
- 12-04 23:00Z 仍未建：上界 0.09–0.23（0.23 来自 2026 年全部 13 次里的 2 次 out-of-band 发布）。12-05 12:00Z：0.03–0.23。
- 2023 年样本有人手建的里程碑（dmitshur、thanm、neild）和一次提前 20 天的 gopherbot 单独创建（Go1.21.6，2023-11-15，配对的 Go1.20.13 是 11-29 才建），所以主样本从 2024 年起算，并要求两个里程碑配对出现。
- 1.27.1 是 9 月的计划内发布，但离 08-19 的 out-of-band 只有 13 天；脚本按"距上一次计划内发布"判断，所以没被误分。

## 当前状态（2026-11-26 16:44 UTC，美国感恩节上午）

- 发布页没有 go1.27.5；golang-announce 最新一条是 1.27.4 发布通知（11-10），没有 1.27.5 预告。
- state=all 里没有 Go1.27.6 / Go1.26.13；open 的是 Go1.27.5 #457（14 open / 18 closed）和 Go1.26.12 #456（12 / 17），都是 11-02 20:36:21Z 建。#457 里没有 release-blocker 标签。
- release-branch.go1.27 自 go1.27.4 有 11 个提交（11-19 21:16Z 到 11-24 23:07Z，最后一个是 "lib/fips140: re-seal v1.26.0"）。#457 里有 3 个带 Security 标签、还是 CherryPickCandidate 的公开问题（83346、83384 开于 11-24/25，83034 开于 11-12）。
- 对比：2024 年和 2025 年 12 月的发布，工作流都是感恩节前就启动了（2024-11-27 20:27Z、2025-11-26 02:01Z），所以今年 12-01 发布的可能性小；更可能是 12-03、12-08 或 12-10。

## 预告邮件历史（S7，UTC）

| 版本 | 下一个里程碑建好 | 预告发出 | 预告写的日期 | 条目上线 |
|---|---|---|---|---|
| 1.26.3 | 05-04 20:36 | 05-04 21:01 | 周四 05-07 | 05-07 16:20 |
| 1.26.5 | 07-01 21:23 | 07-01 21:41 | 周二 07-07 | 07-07 19:19 |
| 1.26.6 | 08-06 21:24 | 08-07 20:41 | 周二 08-11 → 08-11 21:42 发延期通知，08-12 16:34 改为周四 08-13 | 08-13 17:58 |
| 1.27.2 | 10-02 19:18 | 10-05 22:16 | 周四 10-08 | 10-08 15:40 |
| 1.27.4 | 11-02 20:36 | 11-05 22:12 | 周二 11-10 | 11-10 17:05 |

1.26.4（06-02）和 1.27.1（09-01）没有预告（列表里找不到；后者没有安全修复）。里程碑每次都在预告之前或同时出现：领先 18 分钟到 3.1 天。有两次只早约 20 分钟，所以要每 10 分钟查一次，信号出现后 3 小时内交。

## 候选事实

1. **（选定）gopherbot 建 Go1.27.6/Go1.26.13 的时间 + 历史 lead 分布**。一手记录（GitHub API、x/build 源码、x/website 提交历史），没有媒体写过，也不是裁决来源上的数据，和 gamAI 推断的"发布节奏"不是同一份数据。方向和能不能交取决于什么时候建（见发送规则）。现在还不能交。
2. 现在就交"还没建 + 2024/2025 感恩节前就建了"：方向不清，又接近"没有变化"，不交。
3. 预告邮件本身：出现后人人可见，会被抢；出现预告后两个方向都不交。
4. 用发布历史页算节奏（每月第几天发布）：这是裁决来源上的数据，gamAI 很可能交过，按规则算 duplicate，不交。

## 预审修改记录（review_preround.md 的 10 条，2026-11-26 全部完成）

1. YES 只在 T ≤ 2026-11-30T23:59Z（剩余 ≥ 8.00 天）时发；12-01 建改为 WAIT。YES note 加了按星期几分组的一句（T 在周一/周二时是 "All 4 planned starts on a US-Pacific Monday or Tuesday went live within 8.00 d."；周五/周六/周日按当天分组计算）。
2. 删掉了 NO_CREATED_LATE 分支：12-01 以后建好一律 WAIT，不写 note。
3. NO（未建）：最早 2026-12-05T01:00Z；用 state=all 查；正文写 "Each of the 21 Tuesday releases since 2024 had its milestones created >= 3.92 days earlier (by the preceding Friday)"；Against 写 2023 年 0.82 / 1.08 天；out-of-band 不再称为安全发布，并列出 3 次计划内短间隔。主会话决定：NO 情形评审分 7.7，不到 8.0，脚本输出写成 `SEND NO (BORDERLINE 7.7 — main session decides)`，由主会话按后备检查点决定。
4. 时效硬规则写进脚本：YES 要求 now − T ≤ 3 小时、announce 页没有 "1.27.5"、奖池不低于 T 之前最后一次 `tracking/pots.csv` 快照（目前 19.595942），且 T 之后没有更低的快照；`--pot` 低于基线也不发。NO 的奖池基线取 2026-12-04T17:00Z 之前最后一次快照；`--yes-price` 低于 0.35 不发。
5. 删掉了 `--allow-pre`：announce 页出现任何 "1.27.5"，两个方向都 DO NOT SEND。
6. GitHub 改用已登录的 gh（`C:\Users\User\tools\gh\bin\gh.exe api ... --paginate`），gh 不可用时退回匿名 urllib 并打印 WARNING。轮询节奏见下。
7. 改正 G1 说法：note 里写 "The history entry is added by a release-day CL to golang/website (e.g. b3dafd58, 2026-11-10 17:05Z), and go.dev redeploys on each submitted CL."（部署说法已在 S10 核实）。
8. note 第一句写工作流已启动（里程碑编号和 T）＋ k/n；逐字引用第 606 行和第 93 行（脚本运行时从 S5 副本读这两行，内容不对就不发）；两个永久链接；全文 ≤ 1,500 字符（脚本强制）。测出来最长 1,474（YES，周一建、4 位编号）/ 1,472（NO）。
9. CSV：第一行是当次读到的记录（record_type=this_read：两个新里程碑、created_at、creator、API URL、读取时间、W；NO 时写"absent from state=all list"）；历史 38 行从新到旧；加了 `lead_le_window`、`creation_weekday_us_pacific`（还有 `creation_us_pacific`、`release_weekday`）。
10. 本笔记已同步改正 out-of-band 说法和 `list --market` 的假设（只看得到本账户）。

## 发送规则（`check_and_fill.py`，常量在文件头）

前置：发布页、announce 列表、里程碑都通过解析自检；现在早于 12-07 23:29Z；发布页没有 go1.27.5，#457 仍 open，announce 页没有 "1.27.5"（否则 `DO NOT SEND … check by hand`，两个方向都不发）。

| 情形 | 输出 |
|---|---|
| 两个里程碑都在，gopherbot、10 分钟内配对，T ≤ 11-30 23:59Z，now − T ≤ 3 h，奖池没降 | 无 `--pot`：`SEND YES CANDIDATE …`；带 `--pot` 且 ≥ 基线：`SEND YES`，写 note 和 CSV |
| 同上但 now − T > 3 h | `DO NOT SEND … stale … check by hand` |
| T > 11-30 23:59Z（12-01 到 12-07 建） | `WAIT: … no rule sends on this market any more; stop polling, check by hand`，不写 note |
| 只有一个里程碑，或不是 gopherbot 配对 | `DO NOT SEND … check by hand` |
| 都不存在，now < 12-05 01:00Z | `WAIT: next milestones not created yet …`（例行，继续轮询） |
| 都不存在，now ≥ 12-05 01:00Z，奖池没降（基线 12-04 17:00Z 前的快照），`--yes-price` 未给或 ≥ 0.35 | 无 `--pot`：`SEND NO (BORDERLINE 7.7 — main session decides) CANDIDATE …`；带 `--pot`：`SEND NO (BORDERLINE 7.7 — main session decides)`，写 note 和 CSV |
| 奖池低于基线 / T 之后 pots.csv 有更低的快照 | `DO NOT SEND … check by hand` |
| 抓取失败（网络） | `WAIT: fetch failed …; retry next poll` |

例行 WAIT 的原始快照每个 UTC 日只留第一份（每份约 2 MB），其他结论的快照全部保留。

### 离线测试（2026-11-26，输入和输出都在 scratchpad，测完已删）

| 情形 | 结果 |
|---|---|
| 11-28 12:00Z 建，now − T = 1 h，`--pot 19595942` | SEND YES，note 1,452 字符，CSV 1+38 行 |
| 同上不带 `--pot` | SEND YES CANDIDATE（不写文件） |
| 11-30 22:00Z 建，now − T = 4 h | DO NOT SEND（stale） |
| 12-01 19:00Z 建 | WAIT（no rule sends any more） |
| 12-04 20:00Z 建，12-05 01:30Z 查 | WAIT，不写 NO note |
| 12-05 01:30Z 仍未建，`--pot 19.595942 --yes-price 0.55` | SEND NO (BORDERLINE 7.7 — main session decides)，note 1,472 字符 |
| 12-05 00:30Z 仍未建 | WAIT |
| `--yes-price 0.30` | DO NOT SEND |
| 出现 1.27.5 预告（已建 / 未建两种） | 两种都 DO NOT SEND (either direction) |
| `--pot 19.0`（YES）、`--pot 18.5`（NO） | DO NOT SEND（低于基线 19.595942） |
| pots.csv 在 T 后 30 分钟降到 14.70 | DO NOT SEND |
| 长度：周五/周六/周日/周一建、4 位里程碑编号 | 1,451–1,474 字符，都 ≤ 1,500 |
| 轮询循环：例行 WAIT 到时结束；SEND YES CANDIDATE 退出并打印；预告（check by hand）退出 | 都按预期 |

## 轮询节奏和后台循环命令

节奏（主会话决定）：11-27（周五）和 11-30（周一）的 14:00–24:00Z 每 10 分钟；其余时间每小时；12-05 00:00–02:00Z 也每 10 分钟，保证 NO 检查窗口 01:00–02:00Z 至少查到几次；到 12-05 02:00Z 结束。

后台循环（主会话用 Bash `run_in_background` 跑，在 `dephi_agent/` 下运行）。输出里出现以 `SEND` 开头的行、`check by hand` 或 Python 报错（`Traceback`）时，打印完整输出并退出；每次结论追加到 `research/20261207_go-1275/poll.log`：

```bash
cd "c:/maven/Trading/Evidence Mining/dephi_agent" && END=$(date -u -d 2026-12-05T02:00:00Z +%s) && while [ "$(date -u +%s)" -lt "$END" ]; do OUT=$(python -I research/20261207_go-1275/check_and_fill.py 2>&1); DEC=$(printf '%s\n' "$OUT" | grep -E '^(SEND|WAIT|DO NOT)' | head -1); echo "$(date -u +%FT%TZ) ${DEC:-NO DECISION LINE}" >> research/20261207_go-1275/poll.log; if printf '%s\n' "$OUT" | grep -qE '^SEND|check by hand|Traceback'; then printf '%s\n' "$OUT"; exit 0; fi; D=$(date -u +%F); H=$(date -u +%H); if { [ "$D" = 2026-11-27 ] || [ "$D" = 2026-11-30 ]; } && [ "$H" -ge 14 ]; then S=600; elif [ "$D" = 2026-12-05 ]; then S=600; else S=3600; fi; sleep $S; done; echo "poll loop ended at $(date -u +%FT%TZ) (2026-12-05 02:00Z reached)"
```

循环退出后：
- `SEND YES CANDIDATE`：马上 `entry-state`，再跑 `python -I research/20261207_go-1275/check_and_fill.py --pot <judgementPotRemainingBaseUnits>`。出现 `SEND YES` 就按 `review_preround.md` 末尾的 8 步清单交（note_final.txt、它打印的 API 链接、CSV 共 3 项），全部要在 T 之后 3 小时内完成。
- `SEND NO (BORDERLINE 7.7 — main session decides) CANDIDATE`：主会话按后备检查点决定交不交；要交就 `entry-state`，记下 Yes 价，再跑 `--pot <…> --yes-price <…>`。
- `check by hand`：读输出里的原因；预告、已发布、12-01 以后才建，都表示这个市场不再交。
- `Traceback`：脚本出错，修好再开循环。

## 示例 note（时间是假设的，真正要交的由脚本按当时数据生成）

YES，假设 Go1.27.6 #1459 / Go1.26.13 #1458 在 2026-11-30 23:30Z 建、12-01 00:30Z 读（1,474 字符）：

```
Fact: The Go 1.27.5 release workflow started at 2026-11-30 23:30 UTC: gopherbot created milestones Go1.27.6 (#1459) and Go1.26.13 (#1458) (read 2026-12-01 00:30 UTC). Since 2024, 34 of 35 planned Go minor releases went live on go.dev/doc/devel/release within 8.02 days of that step, the time left to 2026-12-08 23:59 UTC.

Source: https://api.github.com/repos/golang/go/milestones/1459. golang/build workflows.go L606: `milestones := wf.Task2(wd, "Pick milestones", milestone.FetchMilestones, nextVersion, kindVal)` (https://github.com/golang/build/blob/41b438ee44b14b78312cbb7b2e33fbfd5ae7b93c/internal/relui/workflows.go#L606); milestones.go L93: `nextMilestone, err := m.Client.FetchMilestone(ctx, m.RepoOwner, m.RepoName, uppercaseVersion(nextV), true)` (https://github.com/golang/build/blob/41b438ee44b14b78312cbb7b2e33fbfd5ae7b93c/internal/task/milestones.go#L93). The history entry is added by a release-day CL to golang/website (e.g. b3dafd58, 2026-11-10 17:05Z), and go.dev redeploys on each submitted CL.

Relevance and direction: Yes needs a dated Go 1.27.5 entry on that page by 2026-12-08 23:59 UTC. Points to Yes.

Working: lead = entry commit minus later milestone creation; planned since 2024 2.82-10.94 d (median 5.85); <= 8.02 d: planned 34/35, all 37/38. All 4 planned starts on a US-Pacific Monday or Tuesday went live within 8.00 d. Against: 2/38 entries landed after 23:59 UTC of their listed date; Go 1.26.6 slipped 08-11 to 08-13. Rows: attached CSV.
```

NO，假设 2026-12-05 01:30Z 读（1,472 字符）：

```
Fact: At 2026-12-05 01:30 UTC (Fri 17:30 US-Pacific) the GitHub API has no Go1.27.6 or Go1.26.13 milestone, so the step that creates them when the Go 1.27.5 release workflow starts has not run; golang-announce and go.dev/doc/devel/release show no Go 1.27.5. Each of the 21 Tuesday releases since 2024 had its milestones created >= 3.92 days earlier (by the preceding Friday); 2026-12-08, a Tuesday, is 3.94 days away.

Source: https://api.github.com/repos/golang/go/milestones?state=all&per_page=100. golang/build workflows.go L606: `milestones := wf.Task2(wd, "Pick milestones", milestone.FetchMilestones, nextVersion, kindVal)` (https://github.com/golang/build/blob/41b438ee44b14b78312cbb7b2e33fbfd5ae7b93c/internal/relui/workflows.go#L606); milestones.go L93: `nextMilestone, err := m.Client.FetchMilestone(ctx, m.RepoOwner, m.RepoName, uppercaseVersion(nextV), true)` (https://github.com/golang/build/blob/41b438ee44b14b78312cbb7b2e33fbfd5ae7b93c/internal/task/milestones.go#L93).

Relevance and direction: Yes needs a dated Go 1.27.5 entry on go.dev/doc/devel/release by 2026-12-08 23:59 UTC. Points to No.

Working: lead = website entry commit minus later milestone creation; since 2024, <= 3.94 d: planned 2/35, all 5/38. Shortest planned (d): go1.26.3 2.82, go1.23.6 3.92, go1.21.7 4.03; out-of-band: go1.27.3 0.15, go1.25.3 0.21, go1.26.7 0.71. Against: in 2023 2 planned releases went live 0.82 and 1.08 d after creation (go1.19.5, go1.20.1). Rows: attached CSV.
```

## 我的概率

P(Yes) ≈ 0.60（评审独立估计也是 0.60，市场 0.61）。评审的条件估计：11-30 或更早建 ≈ 0.92–0.97；12-02 建 ≈ 0.85；12-01 或 12-03 建 ≈ 0.6–0.7；12-04 建 ≈ 0.3；12-05 02:00Z 仍未建 ≈ 0.07–0.12。

## 风险

- 发布可能在 12-08 当天但晚于 23:59Z 才上线（2/38 次条目在列出日期之后的 UTC 凌晨合并），或预告后延期（2026 年 5 次预告里 1 次延期 2 天）。都在 lead 样本里，YES note 也写了。
- 周一/周二启动的工作流 lead 可以到 8 天（4 次：2.82、6.59、7.85、8.00），这就是 YES 截到 11-30 的原因。
- 2023 年有 0.82、1.08 天的计划内 lead，NO 的"至少 2.82 天"只是 2024 年以来的规律，NO note 的 Against 写了。
- 里程碑被别的途径提前建（2023 年 Go1.21.6 就是）：要求两个里程碑配对出现来防。
- 已有对手在看 Go1.27.5 里程碑（github_intel.md），预告可能在里程碑后 20 分钟就到：只在信号出现后 3 小时内、预告之前交。
- golang-announce 是 JS 页面；解析自检不过就不发（check by hand）。
- 很可能整个市场最后落在 WAIT（12-01 以后才建），那就不交。

## 选定提交

还没生成。`submissions/20261127_go-1275/` 目前是空的（旧的示例草稿已删，防止误交）。真正要交的是脚本在 SEND 时写出的 `note_final.txt`、它打印的那个 API 链接、`go_minor_release_milestone_leads_2024_2026.csv`，共 3 项。

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

教训：

## 公开安全修复 CVE-2026-97053 回移（2026-11-27）

研究时间：2026-11-27 05:26–05:45 UTC（研究 agent，用 `engineering/research` 的做法：只读一手记录）。没跑任何 `npm run evidence`，没动 `check_and_fill.py` 和 CL 监视器。原始副本在 `sources/cve_20261127T0526Z/`（文件名带读取时间），历史查询在其下 `history/`。

### 核实结果（逐条对线索）

| 线索里的说法 | 核实 | 原文出处（读取 UTC） |
|---|---|---|
| master CL 865947 11-25 16:03 合并 | 对：submitted 2026-11-25 16:03:17 | https://go-review.googlesource.com/changes/865947/detail （05:26）`gerrit_865947_detail_retrieved20261127T0526Z.json` |
| 865947 提交信息 "For CVE-2026-97053 / For #83349 / Fixes #83384" | **不对**：master 上写的是 "Fixes CVE-2026-97053 / Fixes #83349"；"For CVE-2026-97053 / For #83349 / Fixes #83384" 是 1.27 回传 CL 865664 的提交信息 | 同上；`gerrit_865664_detail_retrieved20261127T0526Z.json` |
| 1.27 回传 865664 11-25 18:28 拿 Code-Review+2 | 对：Nicholas Husin 18:28:30 CR+2（18:28:44 另一账户 +1） | https://go-review.googlesource.com/changes/865664/detail |
| TryBot 失败、状态 NEW | 对：LUCI-TryBot-Result −1，18:26:08（go1.27-linux-386）和 18:38:41（go1.27-linux-386_debian13）两次失败；05:35 和 05:38 复查仍是 NEW，updated 停在 11-25 18:38:46 | `gerrit_865664_detail_recheck_retrieved20261127T0535Z.json` |
| 1.26 回传 867325 | 对：11-25 17:45 建，CR+2 18:28:33，TryBot 第二次 +1（18:35:58），仍 NEW。另有一个 1.27 的 867622 已 ABANDONED | `gerrit_867325_detail_…`、`gerrit_q_cve-2026-97053_…` |
| #83349 带 Security、release-blocker | 对，neild 11-24 18:59:57 打的标签；里程碑 Go1.28；11-25 16:04 关闭。正文原话："As such, we're calling this PUBLIC track and CVE-2026-97053." | https://api.github.com/repos/golang/go/issues/83349 `gh_issue_83349_*.json` |
| 回传 issue | #83384（1.27，里程碑 Go1.27.5）和 #83382（1.26，Go1.26.12），标签只有 Security、**CherryPickCandidate**，**没有 release-blocker**（release-blocker 只在父 issue #83349 上），还没 CherryPickApproved | `gh_issue_83384_*`、`gh_issue_83382_*` |
| 安全政策 PUBLIC → 下一次定期小版本 | 对，原文："PUBLIC track issues are labeled with Proposal-Security, discussed through the Go proposal review process fixed in public, and get backported to the next scheduled minor releases (which occur ~monthly). The release announcement includes details of these issues, but there is no pre-announcement."（注意：#83349 的标签是 Security，不是政策里写的 Proposal-Security；"PUBLIC" 来自 issue 正文） | https://go.dev/doc/security/policy （05:26）`go_security_policy_retrieved20261127T0526Z.html` 第 526–532 行 |
| release-blocker 对小版本的含义 | MinorReleases wiki 原文："At release time, any open backport issue which is not release-blocker is pushed to the next minor release milestone, and a minor release is minted with the already merged changes." 回传 issue 先 CherryPickCandidate，批准后 CherryPickApproved | https://go.dev/wiki/MinorReleases （05:26）`go_wiki_MinorReleases_retrieved20261127T0526Z.html` |
| 另：TryBot −1 挡不挡合并 | 不挡：release-branch.go1.27 自 11-20 合并的 6 个 CL 里 5 个也是 TryBot −1（855181、864568、863173、855442、865381；只有 863886 是 +1）。另有 864665（11-18 建，CR+2，TryBot −1）也还没合并 | `gerrit_q_go1.27_branch_since1120_retrieved20261127T0535Z.json` |

#83384 的 timeline 里 11-26 20:11 有一个 github-actions 交叉引用，来源是 claytono/readest-hardcover-sync PR #52 "Update dependency golang to v1.27"（Renovate 依赖更新），和比赛无关。

### 历史计算（脚本 `cve_backport_history.py` → `cve_backports_all_tracks_20261127.csv`；`cve_backport_summary.py` → `cve_backports_public_summary_20261127.csv`，同一份也在 `submissions/20261127_go-1275/go_public_cve_backports_2023_2026.csv`）

数据：Gerrit 8 次查询 `branch:release-branch.go1.N message:CVE status:merged`（N=20…27，05:27 UTC），2 次 master CL 查询，GitHub 113 个 issue 的标签和 73 个回传 issue 的 timeline（gh，已登录）。发布时间用 `lead_times.csv` 的发布历史条目提交时间。

口径：
- 只算分支 .0 之后合并的回传（.0 之前合并的进 .0，不是小版本），2023 年起，共 249 个带 CVE 的回传 CL。
- "私密通道（推断）"= 建 CL 到合并不到 6 小时、且在该分支发布当天：169 个。其余 80 个算"公开合并"（2023-02-27 到 2026-10-02，40 组 CVE，进了 35 个分支版本）。这是按 Gerrit 行为推断的分类，不是 Go 团队给的标签。
- 回传算进"合并时间之后该分支的第一个版本"。

结果：
- (a) Code-Review+2 → 合并：80 个，中位 0.065 天，66/80 在 1 天内，超过 1 天的 14 个（1.16–12.94 天）。865664 到 05:35 已等 1.46 天，在这 14 个的范围里，不算反常。
- (b) 回传合并 → 发布条目：全部 80 个 0.22–35.76 天，中位 6.98 天（受合并时处在周期哪个位置影响很大）。只看"上一个计划内发布之后 ≥ 17 天才合并、进了计划内发布"的 58 个（1.27.4 是 11-10 17:05，05:35 时是第 16.52 天）：0.83–13.06 天，中位 7.74 天。
- (c) 如果 865664 在 T 合并，58 个里"合并到上线 ≤ 剩余天数"的比例（括号里是 14 个发布日期里至少一个回传满足的个数）：

| T (UTC) | 剩余天数 W | 58 个回传 | 14 个发布日期 |
|---|---|---|---|
| 11-27 12:00 | 11.50 | 52/58 | 13/14 |
| 11-28 21:00 | 10.12 | 52/58 | 13/14 |
| 11-30 21:00 | 8.12 | 51/58 | 13/14 |
| 12-01 21:00 | 7.12 | 28/58 | 10/14 |
| 12-02 21:00 | 6.12 | 20/58 | 6/14 |
| 12-03 21:00 | 5.12 | 9/58 | 3/14 |

- (d) 公开回传的合并和发布工作流启动（gopherbot 建下一个里程碑）的关系：26 个分支版本里 24 个是先合并、后建里程碑，间隔 0.02–6.21 天，多数 ≤ 1 天；例外是 go1.24.13/go1.25.7（里程碑 01-29 先建，回传 02-03 才合并）。也就是说 865664 合并，往往就是本笔记"里程碑信号"提前约一天的前兆。
- (e) "公开 CVE 修复没进下一个计划内版本"：80 个回传里，以 master 合并或回传 issue 挂里程碑（取早的）为起点，下一个版本没带上它的有 11 个；起点离下一个版本 ≥ 6 天的 70 个里，65 个进了下一个版本；≥ 9 天的 32 个全部进了。没赶上的都是起点离发布 ≤ 8.04 天的。
- (f) **发布不等待未合并的公开回传**：9 个回传 issue（5 组 CVE：CVE-2025-22871、CVE-2025-61732、CVE-2025-68119、CVE-2026-42504、CVE-2026-56853）被改挂到下一个里程碑，对应的计划内发布（go1.23.7、go1.24.1、go1.24.12、go1.25.6、go1.25.10、go1.26.3、go1.25.12、go1.26.5）照常发布；9 次改挂里 8 次在发布当天（发布条目前后几分钟到二十分钟）。**更正我起草时的一个说法**：其中 79229/79230 的 release-blocker 标签是 05-27 才加的，晚于 05-07 的改挂；77103 的 release-blocker 在 01-07 就有，但它 01-15 先被关闭、01-28（发布后 13 天）才改挂。所以"带 release-blocker 的回传也被推迟"这件事**没有干净的例子**，note 里不写。
- 按 wiki 规则，#83384 没有 release-blocker，到发布时还没合并就会被推到 Go1.27.6，1.27.5 照常发。

### 对 P(Go 1.27.5 在截止前上线) 的影响

- 这条事实回答的是"1.27.5 里会不会有这个 CVE"，不是"1.27.5 哪天发"。政策只说进"下一次定期小版本"，不定日期；历史上发布不等未合并的公开回传（上面 f）。所以它最多去掉一个很小的"为安全修复推迟"的尾部风险，并保证 12 月这次有安全内容可发（2024 年以来每个月都有计划内发布，这一点本来就几乎确定）。
- 我的估计：P(Yes) 从 0.60 到约 0.61，基本不变。
- 日程：2026-12-01 是周二（每月第一个周二），12-03 周四，12-08 周二，都在窗口里。2024 年以来 35 次计划内发布有 30 次在当月 8 号或更早；2024、2025 年 12 月分别是 12-03、12-02。但截至 05:35 仍没有 Go1.27.6 里程碑（gh 查 state=all 最新 5 个里程碑：#457 Go1.27.5 18 开 / 18 关，#456 Go1.26.12 16 / 17），按本笔记前面的分析 12-01 发布可能性小。
- 865664 合并本身是一个**提前约一天**的信号（d）：合并在 11-30 21:00 前，58 个可比回传里 51 个在剩余 8.12 天内上线。

### 新颖度（tracking 文件）

- known_facts.md：本市场唯一奖励 gamAI Evidence Miner 0.404058，推断是发布节奏；和本事实不同。
- github_intel.md：airdroofito（sarjanacrypto10 仓库 `go-01`，submission `2456a4e6`，约 11-26 06:00）已经交过"Go1.27.5 里程碑下 11-24、11-25 新开两个安全类 backport issue #83346、#83384"，裁决未公开、账户奖励 0。**#83384 这个安全回传 issue 本身已被交过**。我们多出来的是 Gerrit CL 状态、PUBLIC 原话、政策和 wiki 规则、以及 80 个回传的历史计算。核心事实（有一个安全回传在等 1.27.5）有约一半可能被判 duplicate。
- 奖池 19.595942 / 20 说明 airdroofito 那条没拿判定奖励（或被判 duplicate / 零奖励），说明"有安全回传在等"本身对判定程序价值不大。

### 草稿和自评

- 草稿：`submissions/20261127_go-1275/note_cve.txt`（2,676 字符，英文四段）；附件 `go_public_cve_backports_2023_2026.csv`（80 行，每行带 `source` 列：Gerrit detail 链接和回传 issue timeline 链接）；链接用 `https://go-review.googlesource.com/changes/865664/detail`。共 3 项。
- 按 evidence-reviewer.md 自评（不是独立评审）：
  - G1 过（数字逐个对过原始 JSON；改掉了 release-blocker 那句错话）；G2 过（Gerrit REST 和 GitHub API 都是 200 JSON，免登录）；G3 过（指向 1.27.5 和发布历史页）；G4 过（没有对 judge 说话）；G5 过（3 项、< 8,000 字符、早于截止、方向 Yes 和本账户在本市场的方案一致）。
  - D1 6（#83384 已被 airdroofito 交过；历史计算是新的）；D2 3.5（不改发布日期，只去掉很小的推迟风险）；D3 8；D4 6（P(Yes)≈0.61）；D5 6.5（偏长，几个子事实）。
  - 加权 = 0.35×6 + 0.25×3.5 + 0.20×8 + 0.10×6 + 0.10×6.5 = **5.8**。**不过线**（要求 ≥ 7.0 且 D1 ≥ 7）。建议现在不交，也不必送评审。
- 865664 合并后的版本（建议，主会话决定）：第一句改成 "CL 865664 merged into release-branch.go1.27 at <T>"，计算段用上面 (c)(d) 两行。粗估：T ≤ 11-30 21:00 且 Go1.27.6 里程碑还没建时，D1 约 7.5（Gerrit 合并事件，没人读）、D2 约 5.5、D3 8、D4 7、D5 7，加权约 7.0，压线；而且它和"里程碑信号"是同一个发布工作流的两个时间点，里程碑一建就被覆盖。现有 CL 监视器（`cve_cl_watch.log`）已经在看 865664 的 status，合并时可以按这个模板写，交之前照常送独立评审。
