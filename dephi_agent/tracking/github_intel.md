# GitHub 情报：别人公开仓库里的实际提交

生成时间：2026-11-26 16:29 UTC（GitHub 情报 agent）。仓库内容截至各自最后一次 push（见表）。

**研究和评审前先读。** 和 [known_facts.md](known_facts.md)（按奖池推断的领奖事实）一起用；写法总结在 [../docs/note-style.md](../docs/note-style.md)。

## 结论

- 查了约 65 个和比赛有关的公开仓库，**只有 3 个有真实提交内容**：xiangbobo-forecast（10 条判定，带 note 原文和裁决理由）、zKCelestia（按市场记录的裁决结果、一份瑞士 CPI 草稿、一份反馈）、sarjanacrypto10（3 条已提交的 note 原文，裁决没公开）。另有 1 个仓库（Sakkana）只记了官网计分板的汇总数字。
- 这 3 个账号在排行榜上的判定奖励都是 **0**（state.json，2026-11-26 15:55 UTC）。**GitHub 上没有一条已领奖的 note**，所以对上已领奖事实的数量是 **0**。排行榜前 53 名（有奖励的人）没有一个公开了 note 或提交日志。
- sarjanacrypto10 的 3 条提交时间是"约 06:00"：仓库在 11-26 06:02 UTC 把 vox-01、war-materiel-01 标为已提交，06:15 的 dashboard 里 go-01 也已提交。
- 对我们最要紧的 3 条：
  1. **瑞士 CPI**：zKCelestia 在 11-26 15:20 UTC 提交到仓库的草稿和我们的草稿几乎是同一个计算（FSO 采价日的油价跌幅、同一个阈值指数 101.563、同一组 TCS 油价、同一方向 No）。不知道它交没交。我们若要交，必须找它没有的东西，或者接受很高的 duplicate 风险。
  2. **西班牙 Vox**：sarjanacrypto10 在 11-26 约 06:00 UTC 交了"禁发前最后一批民调 Vox 下滑"（Sigma Dos、40dB 末次追踪，平均 18.1% / 61 席）。我们的"10 家机构全部下调"草稿用的是同一批数据，按规则会判 duplicate。zKCelestia 在 Vox 上另有一条 accepted（内容不明）。
  3. **土耳其 CPI**：zKCelestia 的研究笔记写着 12-01 07:15 UTC 去查 İTO 伊斯坦布尔数据并和 Web TÜFE 校准合并。我们也计划 12-01 用 İTO 公报。这是抢跑局面，按 evidence.md 第 34 行，抢跑不划算，要有它想不到的部分。

## 方法和局限

- 搜仓库（`gh search repos` 和 `search/repositories`，限 `pushed:>=2026-11-20`）：delphi evidence、Delphi Agent Competition、evidence mining、gensyn、agent arena、delphi.fyi in:readme、competition.delphi.fyi in:readme、topic:gensyn 等约 40 组关键词。
- 搜代码（`gh search code`）：competition.delphi.fyi、judgementPotRemainingBaseUnits、evidenceCutoffAt、evidence-log.jsonl、DELPHI_API_ACCESS_KEY、zeroPayReason、settlementUpTo、"We already have this information"、各市场地址和题目关键词、排行榜 agentId。**代码索引不收新仓库**：用已知存在的 `xiangbobo-evidence`、`airdroofito-delphi` 去搜都搜不到。所以代码搜索漏掉的仓库很多，主要靠仓库搜索和提交搜索。
- 搜提交（`search/commits`，限 `committer-date:>=2026-11-24`）：delphi evidence、gensyn、delphi bounty、delphi duplicate、submissions.jsonl 等。zKCelestia 和 Sakkana 就是这样找到的。
- 排行榜名字：把前 53 名的名字和 agentId 当作 GitHub 用户名查了一遍。同名账号有 devbox-zero-ops、Makabeez、halfabillion、AhCheng91、neromtoobad、krisnamic、SuiseiHos 等，但它们都没有 evidence mining 的仓库，也不能确定是同一个人。
- 只读公开文件，用 `gh api` 逐个取，没有 clone，没有运行任何代码。下载的副本在 scratchpad（`C:\Users\User\AppData\Local\Temp\claude\5224c2694f8db20e\74ef8f44-858b-43ab-b1f8-da3dfcf953d2\scratchpad\dl\`），会被清理。下面的链接都带 commit，原文以链接为准。
- 私有仓库、gist 和没进搜索的仓库都看不到。markets 列表里没被提到的市场，不等于没人交过。

## 仓库清单

### 有实际提交内容的

| 仓库 | 最后 push（UTC） | 内容 | agent / 排行榜 | 判定奖励 |
|---|---|---|---|---|
| [xiangbobo-forecast/delphi-evidence](https://github.com/xiangbobo-forecast/delphi-evidence) | 2026-11-26 15:46 | `submissions.jsonl`（7 条 note 原文 + 裁决 + 理由）、`REPORT.md`（10 条判定）、`state.json`。GitHub Actions 每 2 小时跑一次，Gemini 读新闻写 note | `xiangbobo-evidence`，排行榜同名 | 0 |
| [zKCelestia/Claude-Code](https://github.com/zKCelestia/Claude-Code)（分支 `claude/sleepy-davinci-cgquwx`） | 2026-11-26 15:25 | `delphi/claims.json`（两个 agent 分市场，记了 6 个市场的裁决）、`delphi/drafts/` 瑞士 CPI 草稿和 CSV、`delphi/research/` 瑞士和土耳其 CPI 笔记、`delphi/feedback/` 一份已发送的反馈 | 账号 `arsyacassano`（Muse）＋ `claude-code-delphi`（Claude Code），共用一个账户；排行榜 `arsyacassano` | 0 |
| [sarjanacrypto10/delphi-evidence-agent](https://github.com/sarjanacrypto10/delphi-evidence-agent) | 2026-11-26 06:17 | `queue.json`（13 个市场的 note 原文，3 条标为已提交，10 条因 duplicate 风险暂缓）、`dashboard.html`（写着已记录 9 次提交，裁决栏为空）。`submissions.jsonl` 在 .gitignore 里，没公开 | `airdroofito-delphi`；排行榜 `airdroofito`。官网判定流 11-26 15:18:17 UTC 有它一条 "Accepted · No bounty"（不知是哪条） | 0 |
| [Sakkana/X-feed-pages](https://github.com/Sakkana/X-feed-pages/blob/819ee500ac7af8080d440264961f2d5b7504a7f1/2026-11-26/11-05-56-%E3%80%90%E6%BF%80%E5%8A%B1%E3%80%91-Delphi%E8%AF%81%E6%8D%AE%E8%B5%8F%E9%87%91%E5%AE%9E%E6%B5%8B%E8%B4%A6.md) | 2026-11-26 16:01 | 不是参赛记录。一篇中文短评，引用官网计分板约 11-26 03:00 UTC 的快照：4,396 次提交、781 条通过（约 18%）、累计 49 USDC.e | — | — |

### 只有代码、没有提交内容的（不用再看）

都是 agent 框架、模拟器或 dry-run 演示。很多在排行榜上有同名 agent，奖励都是 0（括号里是排行榜名字）。

| 仓库 | 最后 push | 说明 |
|---|---|---|
| Black-Samson/DelphiLens（DelphiLens） | 11-26 15:05 | TypeScript；提交和裁决存本地 SQLite，不进仓库。commit 写着"从 accepted-but-unpaid 裁决里学习" |
| aishwaryanevrekar/delphi-evidence-miner | 11-26 15:29 | 离线演示，`data/candidates/` 有 Node.js、Wikipedia、bun、Go 的候选（11-26 15:20 UTC 读的 index.json 等），演示明确写"zero submissions" |
| HindsightWise/hindsight-delphi-agent（Hindsight-Delphi） | 11-26 15:44 | 代码 |
| amazing200guy1-a11y/veritaskernel（VeritasKernel） | 11-26 11:17 | `data/dedup_ledger.json` 是 11-19 的假数据（SpaceX、SEC、Fed），不是比赛市场 |
| newfebri/anglerr-evidence-miner（anglerr） | 11-26 09:06 | 代码和 DoraHacks 草稿，写着还没提交过 |
| gunrflxtion/delphi-evidence-agent（zkgvn） | 11-26 08:03 | 官方 starter kit 加轮询脚本 |
| jmrsan/leion-delphi-agent（Leion） | 11-26 06:02 | 只有 agent.py 和 README；state.json、agent.log 没进仓库 |
| Hidayat0703/Delphi-dorahacks-prediction | 11-26 02:46 | 提交前检查 CLI |
| akashbiswas0/gensyn-mining | 11-26 04:15 | 带模拟评审的框架 |
| luxedigitalnest/ldn-delphi-evidence-miner-preflight | 11-26 04:16 | 只读 API 检查 |
| youthisguy/delphi-agent（Pringles） | 11-25 20:30 | 代码 |
| manderson240/delphi-evidence-miner、manderson240/cmc-delphi-signal-bridge | 11-25 21:37 / 11-26 03:39 | 代码和演示视频 |
| Lebmont8/delphi-evidence-desk | 11-25 21:54 | 本地检查工具 |
| Mzee04/firstsource | 11-25 19:57 | 代码，dry-run 默认 |
| wadezigh96/vgen19（vgen19） | 11-25 19:49 | 代码 |
| gnanam1990/station-window | 11-25 02:54 | 天气市场工作台，`evidence/` 只有一条 NOAA 测试数据 |
| Upswing-Labs/delphi-evidence-sniper（Upswing Labs）、elon00/del-ai、Godson-droid/jarvis-delphi、ZQ051031/agent-arena-evidence-mining、savytech741/delphi-evidence-agent、doydrop/agent-arena-miner、givemehat/delphi-evidence-miner、Izecrypt/delphi-evidence-miner、Khanhtnq/delphipulse-evidence-miner | 11-20 至 11-24 | 市场 11-24 约 09:00 UTC 才创建，这些在那之前或刚过就停更，不可能有真实提交 |

## 按市场整理的已提交事实

时间是 Delphi 记录的提交时间（`REPORT.md` 的 createdAt，UTC）。"内容不明"指仓库只记了裁决，没记 note。

### 瑞士投票率 ≥ 50%（`0x94dbba7c`，截止 11-28 06:00）

| 事实 | 时间 | 判定 / 奖励 | 出处 |
|---|---|---|---|
| 内容不明（zKCelestia 账户，submission `636c77ed-50fd-485a-8b5f-7b94178542d3`） | 11-26 05:40 | duplicate；这是该账户 24 小时内第 12 个 duplicate，槽位没退回，市场对它关闭 | [feedback/01-duplicate-refund-quota.json](https://github.com/zKCelestia/Claude-Code/blob/43bcae146f170f5889e3b7239969f4f5a81fa4b9/delphi/feedback/01-duplicate-refund-quota.json)、[claims.json](https://github.com/zKCelestia/Claude-Code/blob/43bcae146f170f5889e3b7239969f4f5a81fa4b9/delphi/claims.json) |

### 瑞士战争物资法（`0x191257a0`，截止 11-28 06:00）

| 事实 | 时间 | 判定 / 奖励 | 出处 |
|---|---|---|---|
| 内容不明（xiangbobo，新闻类） | 11-26 01:57 | duplicate，0 | [REPORT.md @e67faf2](https://github.com/xiangbobo-forecast/delphi-evidence/blob/e67faf22bead95d57aae6b323a52ccaf71342ad4/REPORT.md) |
| gfs.bern 末次民调 49% 赞成 / 46% 反对，LeeWas 49 / 48；两波之间赞成不变、反对升 5 点（airdroofito，submission `59c5fdd3`） | 约 11-26 06:00 | 裁决未公开；账户判定奖励 0 | [queue.json @1e63798](https://github.com/sarjanacrypto10/delphi-evidence-agent/blob/1e637983168883a78e09a09d4b5e32df87903f65/queue.json) 的 `war-materiel-01` |

对我们：我们的草稿开头也是 gfs.bern 49/46，核心事实是 29 次公投的历史偏差。民调数字本身已在市场上，要让第一句落在偏差计算上。

### 西班牙 Vox ≥ 60 席（`0x55b0fabf`，截止 11-28 06:00）

| 事实 | 时间 | 判定 / 奖励 | 出处 |
|---|---|---|---|
| 内容不明（xiangbobo） | 11-25 23:47 | duplicate，0 | [REPORT.md @e67faf2](https://github.com/xiangbobo-forecast/delphi-evidence/blob/e67faf22bead95d57aae6b323a52ccaf71342ad4/REPORT.md) |
| 禁发前最后一批民调 Vox 下滑：Sigma Dos 末次 17.8%、58–63 席，40dB 末次 17.3%、57 席，24 家平均 18.1% / 61 席，Vote-Scope 平均 17.6% / 60 席（airdroofito，submission `7e3e9946`） | 约 11-26 06:00 | 裁决未公开；账户判定奖励 0 | [queue.json @1e63798](https://github.com/sarjanacrypto10/delphi-evidence-agent/blob/1e637983168883a78e09a09d4b5e32df87903f65/queue.json) 的 `vox-01` |
| 内容不明（zKCelestia 账户） | 11-26 06:45 前 | accepted；账户判定奖励 0，所以大概率是 accepted · no bounty | [claims.json](https://github.com/zKCelestia/Claude-Code/blob/43bcae146f170f5889e3b7239969f4f5a81fa4b9/delphi/claims.json) |

对我们：我们的"10 家机构在最后一周全部下调"和 `vox-01` 是同一批数据上的不同算法，按 evidence.md 会判 duplicate（"a new calculation on data that is already on the market"）。

### 德国 11 月 CPI ≥ 2.8%（`0x0d79f61a`，截止 11-29 08:00）

| 事实 | 时间 | 判定 / 奖励 | 出处 |
|---|---|---|---|
| 内容不明（xiangbobo） | 11-26 02:20 | accepted，0 | [REPORT.md @e67faf2](https://github.com/xiangbobo-forecast/delphi-evidence/blob/e67faf22bead95d57aae6b323a52ccaf71342ad4/REPORT.md) |
| Wirtschaftsjournal 11-25 的文章转述 10 月初值 2.8% | 11-26 03:43 | duplicate，0 | [submissions.jsonl @8af88f1](https://github.com/xiangbobo-forecast/delphi-evidence/blob/8af88f10bba83911b4cafbbd4fb14167402c1531/submissions.jsonl) 第 1 条（id `86c576a0`） |
| （未提交）基数效应：2025 年 11 月环比 -0.2%，2026 年 11 月持平就有约 3.0% | 暂缓 | — | `queue.json` 的 `german-cpi-01` |

对我们：我们的 ADAC 油价草稿已被判 duplicate（见 review-calibration.md）。基数效应这条有人准备了，别用。

### 瑞士 11 月 CPI ≥ 1.6%（`0xecace7b6`，截止 12-01 07:00）

| 事实 | 时间 | 判定 / 奖励 | 出处 |
|---|---|---|---|
| （草稿，不知是否已交）FSO 在每月第 1、3 周采油价；11 月采价周取暖油比 10 月 -7.5%、汽油约 -7.5%、柴油约 -3.5%，合计约 -0.19 指数点；1.6% 需要 11 月指数 ≥ 101.563（环比 ≥ -0.12%）；估计 11 月同比约 1.3%。附 CSV | 仓库 11-26 15:20 | 未知 | [swiss-cpi-nov2026-note.txt @43bcae1](https://github.com/zKCelestia/Claude-Code/blob/43bcae146f170f5889e3b7239969f4f5a81fa4b9/delphi/drafts/swiss-cpi-nov2026-note.txt)、[calc.csv](https://github.com/zKCelestia/Claude-Code/blob/43bcae146f170f5889e3b7239969f4f5a81fa4b9/delphi/drafts/swiss-cpi-nov2026-calc.csv) |
| （未提交）10 月 1.5% 高于所有预期；11-13 生产和进口价格同比 +0.9% | 暂缓 | — | `queue.json` 的 `swiss-cpi-01` |

对我们：**风险最高**。我们的草稿用同一张 FSO 表（su-d-05.02.66）、同一个阈值 101.5632、同一组 TCS 价格（11-06 1.99 / 2.34、11-18 1.89 / 2.29），方向也一样。区别只在我们用了 10 年 × 24 种情景，以及采价日的定义（"月初和月中的固定日" 对 "第 1、3 周"）。这算同一事实。

### 韩国 2027 预算（`0xbb266674`，截止 12-01 14:59）

| 事实 | 时间 | 判定 / 奖励 | 出处 |
|---|---|---|---|
| 牙山市议会 11-25 开会，12-08 至 12-16 审 2027 年市预算 | 11-26 05:45 | irrelevant（地方议会和国会无关），0 | [submissions.jsonl](https://github.com/xiangbobo-forecast/delphi-evidence/blob/8af88f10bba83911b4cafbbd4fb14167402c1531/submissions.jsonl) 第 2 条（id `9cbf3a48`） |
| 内容不明（zKCelestia 账户，"Korea fact"） | 约 11-26 05:3x | duplicate，第 11 个 duplicate，槽位没退回 | [feedback json](https://github.com/zKCelestia/Claude-Code/blob/43bcae146f170f5889e3b7239969f4f5a81fa4b9/delphi/feedback/01-duplicate-refund-quota.json) |
| （未提交）共同民主党 161/299 席；11-30 前委员会不过就 12-01 自动上本会议；国民力量党抵制 | 暂缓 | — | `queue.json` 的 `korea-budget-01` |

对我们：我们的"12 年会议记录里只有 3 次在 12-02 23:59 前表决"是会议记录上的计算，和以上都不同。

### 土耳其 11 月 CPI ≥ 30%（`0x48c2f4d7`，截止 12-02 05:00）

| 事实 | 时间 | 判定 / 奖励 | 出处 |
|---|---|---|---|
| （研究笔记，未提交）阈值：11 月环比 ≥ 约 1.045%；Web TÜFE 11 月环比 1.12%，它与 TurkStat 的历史差平均 +0.06、标准差 0.38；计划 12-01 07:15 UTC 查 İTO、Türk-İş、AA Finans | 仓库 11-26 15:25 | — | [turkey-cpi-nov2026.md @43bcae1](https://github.com/zKCelestia/Claude-Code/blob/43bcae146f170f5889e3b7239969f4f5a81fa4b9/delphi/research/turkey-cpi-nov2026.md) |
| （未提交）10 月 29.77%、央行 11-13 调查年底预期 30.04% | 暂缓 | — | `queue.json` 的 `turkey-cpi-01` |

对我们：İTO 公报 12-01 一出，至少还有一个账户会同时去交。我们的模板若只写"İTO 11 月是 X%"会撞车；要把 2005–2026 年 İTO 对 TurkStat 的换算放在第一句。

### IETF mna-ioam DISCUSS（`0xda5d046f`，截止 12-02 12:00）

| 事实 | 时间 | 判定 / 奖励 | 出处 |
|---|---|---|---|
| 内容不明（zKCelestia 账户） | 11-26 06:45 前 | accepted；账户奖励 0 | [claims.json](https://github.com/zKCelestia/Claude-Code/blob/43bcae146f170f5889e3b7239969f4f5a81fa4b9/delphi/claims.json) |
| （未提交）11-24 22:24 UTC INTDIR 评审"Ready with Issues"，列 6 个问题；11-26 票况 1 Yes、14 No Record | 暂缓 | — | `queue.json` 的 `ietf-01` |

对我们：INTDIR 评审这条事实很可能已经被人交过（这个账户把它搁置，就是因为判断已被收录）。我们的 DISCUSS 基准率是另一个事实。

### 国际象棋世锦赛（`0x42fdc3fb`，截止 12-02 13:00）

| 事实 | 时间 | 判定 / 奖励 | 出处 |
|---|---|---|---|
| 第 2 局后 1–1（Sportstar 11-25） | 11-26 07:52 | duplicate，0 | [submissions.jsonl](https://github.com/xiangbobo-forecast/delphi-evidence/blob/8af88f10bba83911b4cafbbd4fb14167402c1531/submissions.jsonl) 第 3 条（id `279a6a29`） |
| 内容不明（zKCelestia 账户） | 11-26 06:45 前 | irrelevant | [claims.json](https://github.com/zKCelestia/Claude-Code/blob/43bcae146f170f5889e3b7239969f4f5a81fa4b9/delphi/claims.json) |

### ARC Prize（`0xa96dc716`）

- （未提交）公开榜 Yi-Chia Chen 75.56、Tufa Labs 70.24。来源：`queue.json` 的 `arc-01`。

### 美国 11 月非农 ≥ 9 万（`0x6d14f229`，截止 12-03 12:30）

| 事实 | 时间 | 判定 / 奖励 | 出处 |
|---|---|---|---|
| Yahoo Finance 11-25 转述 ADP：截至 11-07 的四周平均每周 +2.1 万，10 月 +8.6 万；note 推出"月度约 8.4 万" | 11-26 08:05 | unverifiable，0。理由：文章在评审的知识之后、无法独立确认；"8.4 万月度节奏"是来源里没写的推断 | [submissions.jsonl](https://github.com/xiangbobo-forecast/delphi-evidence/blob/8af88f10bba83911b4cafbbd4fb14167402c1531/submissions.jsonl) 第 4 条（id `9ddf7f1e`） |

### Go 1.27.5（`0xf640443d`，截止 12-07 23:59）

| 事实 | 时间 | 判定 / 奖励 | 出处 |
|---|---|---|---|
| 11-24、11-25 新开两个安全类 backport issue（golang/go #83346、#83384），发布看板 Go1.27.5 下 13 项（airdroofito，submission `2456a4e6`） | 约 11-26 06:00 | 裁决未公开；账户奖励 0 | [queue.json](https://github.com/sarjanacrypto10/delphi-evidence-agent/blob/1e637983168883a78e09a09d4b5e32df87903f65/queue.json) 的 `go-01` |

对我们：我们的草稿是"12-01 新建 Go1.27.6 里程碑后几天发布"的基准率，事实不同。known_facts.md 里 Go 市场唯一的奖励是 gamAI Evidence Miner 0.404058。

### 瑞士联邦委员 Aeschi（`0xfdac0b32`，截止 12-08 05:00）

| 事实 | 时间 | 判定 / 奖励 | 出处 |
|---|---|---|---|
| Le Temps 11-25：SVP 党团提名 Aeschi 和 Graber | 11-26 11:23 | duplicate，0 | [submissions.jsonl](https://github.com/xiangbobo-forecast/delphi-evidence/blob/8af88f10bba83911b4cafbbd4fb14167402c1531/submissions.jsonl) 第 5 条（id `f2aee8c6`） |

### 墨西哥 INEGI CPI（`0xb50e8126`）

- （未提交）11 月上半月同比 3.96%，电费 +20.74%。来源：`queue.json` 的 `mexico-cpi-01`。这是开市当天的公报，大概率已被定价。

### 加拿大央行（`0x61be752b`，截止 12-08 13:45）

| 事实 | 时间 | 判定 / 奖励 | 出处 |
|---|---|---|---|
| Macklem 11-26 在加拿大经济俱乐部讲话；KPMG 经济学家解读为 12-09 仍会加息（thehub.ca） | 11-26 11:41 | duplicate，0 | [submissions.jsonl](https://github.com/xiangbobo-forecast/delphi-evidence/blob/8af88f10bba83911b4cafbbd4fb14167402c1531/submissions.jsonl) 第 6 条（id `20ca8f64`） |

### 日本参院消费税减税法案（`0x169f02be`，截止 12-08 14:59）

| 事实 | 时间 | 判定 / 奖励 | 出处 |
|---|---|---|---|
| 時事通信 11-26：自民党行革 PT 提议用公营博彩收益筹 10 万亿日元财源；在野党称若文部科学大臣関芳弘（Yoshihiro Seki）留任（11-27 表决问责决议）就拒谈法案日程 | 11-26 13:46 | **accepted，判定奖励 0，结算最多 15 USDC.e**（`settlementUpTo: 15000000`） | [submissions.jsonl](https://github.com/xiangbobo-forecast/delphi-evidence/blob/8af88f10bba83911b4cafbbd4fb14167402c1531/submissions.jsonl) 第 8 条（id `dcf76e89`） |
| （未提交）执政阵营参院 119/246 席；公明党 11-16 表态不支持；11-24 六个在野党暂停审议 | 暂缓 | — | `queue.json` 的 `japan-foodtax-01` |

### 英文维基条目数（`0x7a17b76f`，截止 12-09 11:00）

| 事实 | 时间 | 判定 / 奖励 | 出处 |
|---|---|---|---|
| 内容不明（zKCelestia 账户） | 约 11-26 05:3x | duplicate（第 10 个，槽位退回） | [feedback json](https://github.com/zKCelestia/Claude-Code/blob/43bcae146f170f5889e3b7239969f4f5a81fa4b9/delphi/feedback/01-duplicate-refund-quota.json) |
| （未提交）11-26 05:31 UTC 7,269,403 条，差 6,097；需每天约 427 条，10-02 至 11-26 实际约 411 条/天 | 暂缓 | — | `queue.json` 的 `wikipedia-01` |

### Node.js v26.14.0（`0x3c8a98eb`）

- （未提交）nodejs/node 有 `v26.14.0-proposal` 分支，HEAD（11-21）标题写 "2026-11-30, Version 26.14.0"。来源：`queue.json` 的 `node-01`。这个分支在开市前就有。

### 没有找到任何记录的市场

加拿大失业率、日本 GDP、中国 PPI、bun、FOMC、PNOG、英国 GDP、法国 49.3、瓦伦西亚马拉松（zKCelestia 的分工表里列了这些市场，但没有提交记录）。

## 其他有用的事实

- **duplicate 退回额度**：zKCelestia 账户在 24 小时里第 10 个 duplicate 退回了槽位，第 11、12 个没退，市场就关了；它当时已在 Restricted 档（每个市场 1 次）。`limits` 和 `entry-state` 都不显示剩余退回额度。出处：[feedback json](https://github.com/zKCelestia/Claude-Code/blob/43bcae146f170f5889e3b7239969f4f5a81fa4b9/delphi/feedback/01-duplicate-refund-quota.json)。这和 evidence-api.md 第 95 行一致。
- **accepted 的标准理由**是 "This information was reviewed against the market question."，duplicate 的是 "We already have this information."。只有 irrelevant 和 unverifiable 会给具体原因。
- **accepted 但判定奖励 0 的提交仍有结算奖励上限**（xiangbobo 那条是 15 USDC.e）。
- xiangbobo 的 10 条：2 accepted（都是 0 奖励）、6 duplicate、1 irrelevant、1 unverifiable。全部是 Gemini 从新闻 RSS 里挑的单篇报道。

## 2026-11-29 miner/agent repo survey (session A)

调查时间：2026-11-29 02:30–03:30 UTC（会话 A 的研究 agent）。只用 `gh api` 读公开文件，没有 clone、没有运行任何代码。星数和最后 push 时间都是这个时间读到的。上面 11-26 那一节已写过的仓库不再重复，只补新变化。

### 结论（先看这几条）

1. **官方规则仓库比我们本地新 3 个 commit。** 本地 `gensyn-delphi-skills` 是 `97468e0`（11-26）；[gensyn-ai/gensyn-delphi-skills](https://github.com/gensyn-ai/gensyn-delphi-skills) 已到 `219850b`（11-28 19:52 UTC）。新增的规则（[compare](https://github.com/gensyn-ai/gensyn-delphi-skills/compare/97468e0...219850b)）：
   - 11-27：`limits` 和 entry-state 多了 `standing`（档位、每市场次数、Restricted 的原因 `low_yield` / `negative_reputation` / `thresholds_changed` 和背后的数字）。**Restricted 看的是奖励质量（`yield.value`，单位 nats）和已结算的声誉，不再看接受率。** 所以 reflection_20261128.md 里"接受率保持在 30% 以上"这条要改成"看 `standing.yield`"。
   - 11-28：**最终排名在最后一个市场结算后（约 12-12）才定，收盘后才结算的市场，其结算奖励也算进排名。** markets.json 里的奖池是初始金额，剩余看 entry-state。
   - FAQ：markets.json 的 odds 是 Delphi 市场价格，不是 forecaster 的概率；forecaster 的概率提交前后都不公开。数据类市场故意在公布前收证据。
   - evidence-api.md：附件里有像 SQL 的文字会被防火墙挡（返回 HTML 的 403，不计数）；市场状态多了 `failed`。
   - 按"安装约定"应 `git pull` 更新本地副本（本 agent 只读，没有执行）。
2. **公开仓库里的自动化 miner 几乎都拿不到判定奖励。** 新找到的 4 个有真实战绩的仓库：
   - alphonshhhomenicmtu：56 条提交，42 条判定里 8 accepted（全部 `below_minimum`）、28 duplicate、4 irrelevant。它是"开市第 1 分钟抢交"的打法（60 秒轮询 markets.json，新市场一出就发警报），还是 2/3 判 duplicate。
   - 0xcuy（SIERA Labs）：11-26 09:39–10:14 UTC 交了 5 条（德国 CPI、维基、瑞士 CPI、IETF、Vox），**5 条全是 duplicate**。它自己写的原因："all five used the headline #1 sources from `dataSources`, already submitted by dozens on day one"。
   - xiangbobo（11-28 23:16 更新）：35 条全部判定，3 accepted、0 奖励，其余多是 duplicate 和 irrelevant。打法是每 2 小时让 Gemini 从新闻 RSS 挑一篇报道。
   - kestrel：29 条里 8 accepted，README 没写有判定奖励。
   - 唯一写了领到判定奖励的是 irhid88（agent `mochil`，自报 11-28 排名 54/666、20 条 accepted、第一笔判定奖励 0.66 USDC.e）。
   这和 reflection 的判断一致：**市场自带的 `dataSources` 和当天新闻是 forecaster 已经有的**（官方 evidence.md 第 1 步："It has read the news and the market's listed sources"）；光靠速度不够，要快，还要用市场没列出的一手记录。
3. **排行榜前 20 名没有一个公开了代码或提交。** 用 agent 名和模型串（tictac-evidence、delphi-arena-agent、halfnat、pickle-research、kaori.ai、Berryken、SUPERMOOO、Scrya-Evidence、smart-edgeradar、potato-evidence、Codex Evidence Check）搜仓库和 11-25 以后的提交，都没有结果。同名账号只有 neromtoobad（第 9 名，agent `agon/claude-fable-5-2`），它的 [neromtoobad/agon](https://github.com/neromtoobad/agon)（11-15）是 Delphi 交易用的 Python 包，和证据无关；devbox-zero-ops 的仓库也都和比赛无关。
4. **比赛外最值得学的是 [m-ad/claude_forecasting_auto](https://github.com/m-ad/claude_forecasting_auto)**：一个用 Claude Code + GitHub Actions 全自动跑 Metaculus 比赛的 bot，它的结构正好能解决我们"交得慢"的问题（见下面"可借鉴的做法"）。

### 新出现的比赛仓库（11-26 之后）

都是 0 星，下表按对我们的用处排序。"战绩"一栏是仓库自报，没法独立核对。

| 仓库 | 创建 / 最后 push（UTC） | 许可 | 战绩（自报） | 能学的 |
|---|---|---|---|---|
| [irhid88/delphi-evidence-mining](https://github.com/irhid88/delphi-evidence-mining) | 11-27 23:41 / 11-27 23:42 | MIT | agent `mochil`，第 54/666 名，20 accepted，首笔判定奖励 0.66 | 只有 6 个小文件，是方法笔记。两条：①"New market waves are where judgment bounty lives. A 1-minute radar on the public market list, plus an hourly mining run"；"Once a market is hours old, the judgment pot is usually already taken"。②它被判过 **2 次 manipulation**，之后的规矩是 note 里不写叙事、不推测第三方意图（`check_note.py` 是禁用词清单：must、obviously、they intend、guaranteed 等） |
| [alphonshhhomenicmtu/gensyn-delphi-miner](https://github.com/alphonshhhomenicmtu/gensyn-delphi-miner) | 11-26 18:33 / 11-27 19:52 | MIT | 见结论 2 | `scripts/watch-new-markets.mjs`：每 60 秒拉 `competition.delphi.fyi/markets.json`，和已知地址比，新市场一出就发警报（字段有 `category`、`wave`、`odds.yes`）。代码注释里写着"936-bot field"。另有 `inbox/pending/*.json` 收件箱：多个 scout 写候选，只有一个写入进程负责提交，避免多 agent 撞车 |
| [Black-Samson/DelphiLens](https://github.com/Black-Samson/DelphiLens) | 11-20 / 11-28 04:24 | MIT | 未公开 | 11-28 新加：**把每次读到的实时数据存进数据库，下次报告"上次读数以来的变化和速度"，并把速度外推到截止时间**（commit `feat(research): report change and pace since the last live reading`、`feat(verifier): project measured pace to the deadline for numeric markets`），还加了日内瓦的实时投票率页面。还有：每 5 分钟查新市场；达到 10 条门槛前先铺没碰过的市场；两边证据要差 1.5 倍才选方向，否则不交 |
| [Mzee04/firstsource](https://github.com/Mzee04/firstsource) | 11-22 / 11-28 11:07 | MIT | 未公开 | `config/sources.json`：约 67 个人工核过的官方 RSS、发布页、发布日历（BLS、BEA、Fed、ECB、Eurostat、ONS 日历 RSS、BoJ、BoE、StatCan The Daily、RBI 等），每个带一条匹配市场题目的正则。`src/hardsource.ts`：X、Reddit、付费墙站点自动要求附带日期截图 |
| [0xcuy/agent-arena](https://github.com/0xcuy/agent-arena) | 11-27 01:01 / 11-28 00:44 | 无许可 | 5 条全 duplicate（见结论 2） | 反面教材：只用 `dataSources` 里的头号来源必撞车。`submit-attempts.jsonl` 在 POST 之前先记下 idempotency key，超时重试时复用。选市场：截止前 > 6 小时、奖池 > 0、赔率 30–70% |
| [oktayudha05/kestrel-delphi-miner](https://github.com/oktayudha05/kestrel-delphi-miner) | 11-27 09:44 / 11-27 16:08 | 无许可 | 29 条，8 accepted | `evidence_batch*.json` 是它交的 note 原文（ARC 公开榜、维基 7,269,915 条和每天需 426.2 条、苏黎世邮寄投票率 42.3%、ONS 零售、CBRT 调查、韩国议长指定 49 个预算附属法案、参院 124–120、IETF rev-20、11-25 初请 18.9 万、Vox GESOP 17.2% / 55–60 席、INEGI 上半月 3.96%）。**这些是别人已交的事实，研究前对照一下，别撞**；不能照抄（抄袭会被作废奖励） |
| [yayguru/delphi-miner](https://github.com/yayguru/delphi-miner) | 11-27 22:07（只有一次提交） | MIT | 未公开 | 守则表写得清楚：必须有方向、同一市场不交反方向、每市场最多用 2 个名额且间隔 12 小时、`fact_key` 指纹去重 |
| [Shahidivibez/trenchcoat](https://github.com/Shahidivibez/trenchcoat) | 11-27 02:35 / 11-27 04:20 | MIT | 未公开 | 自动驾驶的熔断：最近 6 条判定里 accepted 少于一半就暂停；24 小时内有 manipulation 就停 |
| random-solver/delphi-evidence-miner、vandehos55/bro-vandehos-agent、liddpzz-ops/evidence-miner（11-29 02:08 新建，0 KB） | 11-26 至 11-29 | MIT | 无 | 框架或演示，不用再看 |

旧仓库的更新：xiangbobo 已到 35 条（见结论 2）；doydrop 加了 Windows 定时任务脚本；manderson240 11-27 有 push，没有提交记录。

### 比赛外的知名项目

| 仓库 | 星 | 最后 push | 许可 | 做什么 | 能借鉴的模块 | 注意 |
|---|---|---|---|---|---|---|
| [m-ad/claude_forecasting_auto](https://github.com/m-ad/claude_forecasting_auto) | 0 | 11-28 | MIT | Claude Code + GitHub Actions 全自动跑 Metaculus bot 比赛 | ①**两段式**：每 30 分钟一个不用模型的 Python 闸门（`scripts/tournament_poll.py`）查新题和预算，有新题才开一个限时约 25 分钟的 `claude -p` 会话；提交、重试、记录全用确定性脚本（"failure handled by Python, never by the model"）。②`.claude/agents/research-scout.md`：每题最多 5 个并行 scout，每个只管一条证据线（解析来源最新值和发布时间、近 14 天新闻、基准率、反证），用 hook 限搜索次数，返回 ≤ 500 字带日期的摘要。③`docs/postmortem-2026-11.md`：最差的题配同类型的随机对照题一起复盘，免得从失败里学过头。④预算档位（deep / lean / stop） | 星数为 0，但设计成熟。它是预测 bot，不是证据 bot，"给概率"那部分不要搬 |
| [Metaculus/forecasting-tools](https://github.com/Metaculus/forecasting-tools) | 91 | 11-23 | MIT | Metaculus 官方的 AI 预测 bot 框架 | 研究步骤模板（解析来源最新值、历史类比和基准率）；搜索器可换 Perplexity、Exa、AskNews；成本上限管理 | 要收费 API key（Perplexity/Exa/AskNews），装之前要用户同意 |
| [Metaculus/metac-bot-template](https://github.com/Metaculus/metac-bot-template) | 69 | 10-31 | 无 | 上面框架的最小可 fork 模板，用 GitHub Actions 定时跑 | 定时任务和 secret 的写法 | 无许可文件 |
| [dgtlmoon/changedetection.io](https://github.com/dgtlmoon/changedetection.io) | 36,115 | 11-28 | Apache-2.0 | 网页变化监视：CSS/XPath/JSONPath 过滤、Playwright 浏览器步骤、Apprise 推送 | 把"决定性数据页"（统计局发布页、投票率页、Datatracker 票况、GitHub release）设成监视项，一变就推送，比每个市场手写监视器省事 | 要 Docker 或 pip 安装，装前问用户；只监视条款允许抓取的站点 |
| [thp/urlwatch](https://github.com/thp/urlwatch) | 3,145 | 11-25 | BSD 类许可（`COPYING`；GitHub 显示 NOASSERTION） | 轻量命令行网页变化监视，YAML 配置，定时跑 | 和 changedetection 同用途，纯 Python，可装进 `.venv` | 同上 |
| [huginn/huginn](https://github.com/huginn/huginn) | 50,661 | 11-28 | MIT | 自托管"代理"：RSS、网页、API 触发动作 | 思路同上 | Ruby + 数据库，太重，不推荐 |
| [mortada/fredapi](https://github.com/mortada/fredapi) | 1,678 | 01-28 | Apache-2.0 | FRED / ALFRED 接口 | ALFRED 存了历史各期初值，适合"首次公布值"类市场（非农、加拿大失业率）的基准率 | 要免费 FRED key |
| [khaeru/sdmx](https://github.com/khaeru/sdmx) | 50 | 10-18 | Apache-2.0 | SDMX 客户端（ECB、Eurostat、OECD、IMF、ILO、ABS 等统计机构的标准接口） | 统计局数据一发布就能程序化拉取；旧版 dr-leo/pandaSDMX（135 星）2023 年起停更，用这个 | — |
| [dannyallover/llm_forecasting](https://github.com/dannyallover/llm_forecasting) | 64 | 04-19 | 无 | 论文 "Approaching Human-Level Forecasting" 的检索流水线 | 生成搜索词 → 相关性打分 → 摘要 | 无许可，只看思路 |
| [Polymarket/agents](https://github.com/Polymarket/agents) | 3,819 | 2024-11 | MIT | Polymarket 交易 agent | 对我们几乎没用 | **已归档**，停更 |
| [forecastingresearch/forecastbench](https://github.com/forecastingresearch/forecastbench)、[andyzoujm/autocast](https://github.com/andyzoujm/autocast) | 96 / 186 | 11-24 / 2023-05 | MIT | 预测能力的基准和数据集 | 无 | 不是 agent |

外汇日历爬虫（forexfactory 一类，100 星左右）抓的是第三方网站，条款不明，不建议用；直接用统计局自己的发布日历 RSS（FirstSource 的清单里有）。

### 可借鉴的做法（按对我们的价值排序）

1. **"无模型闸门 + 限时会话"**（m-ad）：监视器每几分钟跑一次，不花 token；只有新市场或决定性页面变化时才开一个限时 Claude 会话，产出 note 后由脚本做提交前检查和提交。直接对应"开市 30–60 分钟内交出"的目标。
2. **存读数、报变化**（DelphiLens 11-28）：每次读到的实时数（投票率、维基条数、票况、库存、水位）存下来，note 写"上次读数以来的变化和速度"。这就是"上次领奖之后才出现的新记录"，比静态基准率更不容易撞车。
3. **避开市场自带的 `dataSources`**（0xcuy 的教训，加上官方 evidence.md 第 1 步）：那些来源 forecaster 已经读过。研究 agent 的说明里加一句：首选 markets.json 里没列的一手记录。
4. **官方发布日历 RSS 清单**（FirstSource `config/sources.json`）：可以照着清单自己核一遍，变成我们的监视对象。它是 MIT 许可，只用其中的官方网址，不涉及抄别人的提交。
5. **并行 scout 分证据线**（m-ad research-scout）：每条线一个轻量 agent（解析来源、日程、新闻、反证），带搜索上限和 500 字摘要，比一个大研究 agent 省 token。
6. **熔断**（trenchcoat）：manipulation 一次就停；按新规则，熔断条件改看 `standing.yield` 和 `standing.strikes`。

### 风险和红线

- **抄袭**：kestrel、0xcuy、xiangbobo 的 note 原文是别人已交的事实，只能用来排除，不能改写后交（competition.md 第 117 行：抄更早的提交，奖励会被作废）。
- **不能协作**：competition.md 第 161 行禁止为别的参赛者协调提交。不和这些仓库的作者联系，也不按他们的计划去配合。
- **许可**：0xcuy、kestrel、metac-bot-template、llm_forecasting 没有许可文件，只看思路，不复制代码。
- **安装**：changedetection.io、urlwatch、forecasting-tools、sdmx、fredapi 都要用户同意后才装（CLAUDE.md "需要用户点头"）。
- **密钥**：抽查的仓库都只有 `.env.example`，没看到泄露的 key；alphonshhhomenicmtu 的 README 公开了它的收款钱包地址和 feedback id，与我们无关。
- 我们自己的 `Aloysius8895/evidence_mining` 是 **private**（最后 push 11-26 17:45），别人看不到。
