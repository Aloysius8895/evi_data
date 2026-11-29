# UCL 联赛阶段：RB Leipzig 第 6 轮后是否前 24

会话 B（chill-miner-2）研究，2026-11-28 01:40–02:30 UTC。两个 UCL 市场（Leipzig、Porto）共用本目录的数据和脚本；Porto 的笔记见 [../20261207_ucl-porto/notes.md](../20261207_ucl-porto/notes.md)。

## 市场信息（从 market.json 抄）

- 问题：Will RB Leipzig be ranked 24th or higher in the Champions League league-phase table on UEFA.com after all matchday 6 matches (Dec 8–9, 2026)?
- 地址：0xee8036ac40090b83b329b8753eb3e55d603f6b45
- 类别 / tier：niche_communities / B，wave 2
- 证据截止：2026-12-07T17:45:00Z；收盘 2026-12-09T23:30Z
- 当前 yes 赔率：0.520
- 裁决来源：https://www.uefa.com/uefachampionsleague/standings/
- 裁决标准原文：

> - "Yes, 24th or higher": Wins if RB Leipzig's position in the official UEFA Champions League 2026/27 league-phase standings table on UEFA.com is 24th or above, as published after all Matchday 6 matches (scheduled 8–9 December 2026) have been completed, with the standings reflecting results strictly after 2026-11-27T16:23:54.813Z and at or before 2026-12-10T07:30:00.000Z.
> - "No, 25th or lower": … 25th or below …
> - Clarifications: RB Leipzig's rank is their numeric position (1 = top) in the 36-team … table on UEFA.com once all Matchday 6 results are incorporated. If tiebreakers leave Leipzig sharing a rank with another club, the shared rank number is used. "24th or higher" means a rank of 1–24 (inclusive) …

- 判定奖池：11-27 17:11–17:29 被 0x24aiai 领走 0.397（剩 19.60 / 20，tracking/pot_drops.csv）。只有 2%，多半是"当前排名/赛程"这种基础事实。

## 来源关（strategy.md 第 4 条）

1. 用哪个来源：UEFA 自己的数据接口（standings.uefa.com、match.uefa.com，就是 UEFA.com 积分榜页面背后的 JSON），ClubElo 每日评分页（clubelo.com），UEFA.com 11-25 的同分规则说明文。
2. 为什么别人大概没读过：积分榜本身人人都看；**同分规则（MD1–7 只用前 5 条，再平就并列）**和**按 Elo 模拟出的条件概率**需要自己算。但这些输入都在开市前公开，按我们的标准 D1 封顶 6。
3. 判定程序能不能打开：UEFA 接口是纯 JSON（能）；clubelo.com 是静态 HTML（能）；uefa.com 新闻页要 JS，附文字摘要。

forecaster 已有：当前积分榜、MD6 对阵、主流媒体伤病新闻。我们的模型能改的：赔率 0.52 → 模型 0.43（差约 0.09）。

## 关键数据（全部来自已读的原始记录）

### 第 5 轮后积分榜（UEFA standings API，读取 2026-11-28 01:40 UTC，status OFFICIAL；sources/uefa_standings_api_20261128T0140Z.json）

MD5 在 11-24/25 踢完（最后一场终场 2026-11-25 21:56 UTC），**早于开市**。开市到证据截止之间**没有任何 UCL 比赛**；MD6 在截止之后。

| 名次 | 球队 | 分 | 净胜 | 进球 | 客场进球 | MD6 对手 |
|---|---|---|---|---|---|---|
| 17 | Stuttgart | 7 | +1 | 7 | 3 | 主 Lille |
| 18 | Atleti | 7 | +1 | 6 | 2 | 客 PSV |
| 19 | Man Utd | 7 | 0 | 10 | 3 | 主 **Leipzig** |
| 20 | Bodø/Glimt | 7 | -4 | 5 | 3 | 客 Lens |
| 21 | LASK | 6 | 0 | 10 | 3 | 主 Fenerbahçe |
| 22 | Porto | 6 | 0 | 7 | 3 | 客 Liverpool |
| 23 | **Leipzig** | 6 | **-4** | 8 | 2 | 客 Man Utd |
| 24 | Villarreal | 6 | -5 | 9 | 6 | 主 Sabah |
| 25 | Roma | 5 | +2 | 12 | 5 | 主 Sporting |
| 26 | Shakhtar | 4 | -1 | 4 | 1 | 客 S. Bratislava |
| 27 | Viking | 4 | -3 | 9 | 2 | 主 Feyenoord |
| 28 | Napoli | 4 | -5 | 8 | 4 | 主 Club Brugge |
| 29 | Lille | 4 | -5 | 6 | 0 | 客 Stuttgart |
| 30 | PSV | 4 | -5 | 4 | 2 | 主 Atleti |
| 31–36 | AEK 3, Feyenoord 3, Sabah 3, Lens 3, Slavia 1, Bratislava 0 | | | | | |

前 16 名都 ≥ 8 分。脚本从 90 场已完成比赛重算的表与接口逐行一致（0 处不符）。

### MD6 时间（UEFA matches API）

- Man Utd v Leipzig：2026-12-08 20:00 UTC（Old Trafford）。matchId 2049647。
- Liverpool v Porto：2026-12-09 20:00 UTC。matchId 2049652。
- 其余 16 场 12-08/09 17:45 和 20:00 UTC。全部在证据截止 12-07 17:45 之后。

### 同分规则

UEFA.com 2026-11-25 文章（sources/uefa_tiebreak_explainer_read_20261128T0150Z.txt）：MD1–7 期间同分按 净胜球 → 进球 → 客场进球 → 胜场 → 客场胜场；再平就"equal ranking"。规程 Article 18.01 的对手积分等后 5 条只在联赛阶段全部结束后才用。所以第 6 轮后的表**会出现并列名次**，而本市场写明并列取共享名次（对 Yes 有利）。

### 必然结论（不用模型，纯计数）

- **Leipzig 赢 → 9 分，必进前 24**：能到 ≥ 9 分的其他队最多 22 个（现 ≥ 8 分的 16 个 + Stuttgart、Atleti、Bodø、LASK、Porto、Villarreal；Man Utd 输了只有 7）。最差第 23。
- **Leipzig 输 → 6 分，净胜 ≤ -5**：现在 ≥ 7 分的已有 20 队，再加上 LASK/Porto/Villarreal/Roma 和 5 支 4 分队里赢球的，只要有 4 队超过它就掉到 25 以下。

### 模拟（ucl_md6_sim.py，ClubElo 2026-11-27 评分，页面生成 2026-11-28 00:59:19）

方法：每场 Elo 胜率 We = 1/(1+10^(-(主−客+HFA)/400))，HFA 65；比分用两个独立 Poisson，总进球 = 本赛季联赛阶段场均 3.756，主客差调到 P(胜)+½P(平)=We；按上面 5 条规则排名，全平并列；20 万次。

| | Leipzig | Porto |
|---|---|---|
| Elo | 1846 | 1847 |
| MD6 对手 Elo | Man Utd 1847（主） | Liverpool 1950（主） |
| 本队胜 / 平 / 负 | 0.302 / 0.209 / 0.489 | 0.185 / 0.183 / 0.633 |
| P(前 24 \| 胜) | 1.000 | 1.000 |
| P(前 24 \| 平) | **0.545** | **0.964** |
| P(前 24 \| 负) | 0.022 | 0.127 |
| **P(前 24)** | **0.426** | **0.441** |
| 市场 yes | 0.520 | 0.510 |

第 24 名的分数：7 分 80.5%，6 分 18.9%，8 分 0.6%。

稳健性（各 4–5 万次）：

| 设定 | Leipzig | Porto |
|---|---|---|
| HFA 40 | 0.466 | 0.481 |
| HFA 90 | 0.384 | 0.401 |
| 场均进球 3.0 | 0.431 | 0.453 |
| 场均进球 3.3 | 0.426 | 0.448 |
| 换随机种子 | 0.429 | 0.440 |
| 两队 Elo +50 | 0.489 | 0.492 |
| 两队 Elo −50 | 0.360 | 0.394 |
| Man Utd、Liverpool Elo −30（伤病） | 0.467 | 0.472 |

所有设定都低于市场价 0.51–0.52。**要到 0.52，Leipzig 的相对实力要比 ClubElo 高出 50 分以上。**

Leipzig 和 Porto 的差别：平局时 Leipzig 净胜 -4，会和 Shakhtar/Viking/Napoli/Lille/PSV 中赢球的 4 分队（升到 7 分）比净胜球，平局只有 55%；Porto 净胜 0，平局 96%。

### 方法回测（历史赛季，同一脚本 --history，用 UEFA matches API 的 2024/25、2025/26 全部赛果）

| 赛季 | MD5 后第 24 名分数 | MD6 后第 24 名分数 | MD6 后第 25 名 |
|---|---|---|---|
| 2024/25 | 6 | 8 | 7 |
| 2025/26 | 6 | 7 | 6 |

2025/26 MD5 后 6 分的 5 队：MD6 赢的 3 队（Marseille、Juventus、Monaco）升到 16/17/19；输的 2 队（Pafos、Union SG）掉到 26/27。2024/25 MD5 后 7 分、MD6 平的 Dinamo Zagreb 8 分正好第 24。和模型"24 名线多半是 7 分、6 分输球基本出局"一致。

### 停赛（cards_md1_5.py，match.uefa.com 每场 events，MD1–5）

Leipzig、Porto、Man Utd、Liverpool 没有人累计 3 张黄牌；Man Utd 的 Leny Yoro MD2 直红（MD3 已停）。差一张就停赛的：El Aynaoui（Leipzig）、Pablo Rosario（Porto）、Mac Allister（Liverpool）；Porto 主帅 Farioli 2 黄。没有可用的停赛事实。注意 uefa.com/disciplinary/* 在 robots.txt 里禁止，没读。

## 候选事实（方向 No）

| # | 事实 | 时间 | 方向 | D1 估计 | 说明 |
|---|---|---|---|---|---|
| L1 | 条件概率表：赢必进、平 55%、输 2%；总体 0.43 | 输入都在开市前（MD5 11-25，Elo 11-27） | No | **6（封顶）** | "已有数据上的新计算"。0x24aiai 已领的 0.40 可能就是排名/赛程 |
| L2 | 同分规则：MD6 后只用前 5 条，Leipzig 净胜 -4 是平局时的软肋 | UEFA 文 11-25 | No | 6 | 开市前公开 |
| L3 | Freiburg v Leipzig 结果（11-29 14:30 UTC 开球） | 开市后 | 输/平 → No | 6–7 | 主流比分；Elo 变动约 ±10–15，P 变动约 ±0.02，D2 弱 |
| L4 | Leipzig 伤病：Lukeba 膝挫伤（11-27 前后发布会） | 开市前后 | No（弱） | 5 | 12-02 可能回归，影响 MD6 很小 |
| L5 | Man Utd 伤病：Bruno 生病、Maguire 待测、Baleba 到 1 月、Sesko 到 2027 | 11-27/28 | **Yes**（和我们方向相反） | 5–6 | 主流报道；不用 |
| L6 | 12-07 赛前发布会（Man Utd 在 Carrington、Leipzig 在出发前）公布的缺阵名单 | 12-07，可能早于 17:45 截止 | 视内容 | 7 | 第一手、开市后；要看发布时间是否在截止前 |
| L7 | 更新后的 ClubElo（12-06 周末后）重跑模拟 | 12-06/07 | 视结果 | 6–7 | 输入是开市后的新评分，但仍属"计算" |

**结论：现在没有 D1 ≥ 7 且能明显改概率的事实，不写稿。** 方向定 **No**，概率 **0.43**（区间 0.36–0.49）。

## 监视清单

所有 URL 都已验证可读（2026-11-28）：

- 积分榜接口：https://standings.uefa.com/v1/standings?competitionId=1&seasonYear=2027
- 赛程赛果接口：https://match.uefa.com/v5/matches?competitionId=1&seasonYear=2027&phase=TOURNAMENT&order=ASC&offset=0&limit=200
- MD6 阵容/缺阵：https://match.uefa.com/v5/matches/2049647/lineups（现在 lineupStatus NOT_AVAILABLE）
- ClubElo：https://clubelo.com/（每天约 01:00 UTC 重建；api.clubelo.com 端口 80 连不上）

| 时间 (UTC) | 事件 | 指向 |
|---|---|---|
| 11-28（周六） | Man Utd v Brentford | Man Utd 输/伤 → Yes；赢 → No |
| 11-29 14:30 | Freiburg v Leipzig（约 16:25 终场） | Leipzig 输 → No |
| 11-29 | Everton v Liverpool | 见 Porto 笔记 |
| 12-02（周三） | DFB-Pokal Leverkusen v Leipzig | 伤病 |
| 12-05 14:30 | Leipzig v Mainz | 同上 |
| 12-07 上午–下午 | Man Utd、Leipzig 赛前发布会；UEFA 赛前资料 | 主力缺阵：Leipzig 缺 → No；Man Utd 缺 → Yes |
| 12-07 17:45 | **证据截止** | |
| 12-08 20:00 | Man Utd v Leipzig（约 21:55 终场） | Leipzig 赢 → Yes 确定；输 → 基本 No；平 → 看 Shakhtar、Viking、Napoli、Lille、PSV 是否赢 |

### 重跑方法

```
cd dephi_agent/research/20261207_ucl-leipzig
python -I ucl_md6_sim.py --fetch --n 200000          # 抓最新 UEFA + ClubElo 再算
python -I ucl_md6_sim.py --elo-adj "RB Leipzig=-25"  # 例：主力缺阵手动降分
python -I cards_md1_5.py                              # 重算黄牌
```

输出 sim_md6_output.csv（每队 Elo、分数、P(前 24)、P(前 8)）。

### 若 L6/L7 出现，note 骨架（英文，未评审）

```
UEFA's league-phase table after matchday 5 (standings.uefa.com, status OFFICIAL, read <time> UTC) has Leipzig 23rd on 6 points, goal difference -4; 24th is Villarreal on 6 (-5), 25th Roma on 5. <NEW FACT with timestamp>. Leipzig play Man Utd away on 2026-12-08 20:00 UTC.
Source: <primary record link>, published <time>; UEFA standings API; ClubElo ratings of <date>.
Relevance: the Yes condition is rank 1–24 after all matchday 6 matches; <fact> lowers Leipzig's chance of avoiding defeat, which points toward No.
Working: counting points, a win (9 pts) keeps Leipzig 24th or higher in every outcome; with a loss (6 pts) Leipzig stayed in the top 24 in 2.2% of 200,000 simulated matchday-6 rounds, with a draw in 54.5%. Simulation: ClubElo win expectancy, home advantage 65, Poisson scores, UEFA matchday 1–7 tie-break order. Rows in the attached CSV.
```

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
| — | — | 未交 | | | |

## 2026-11-29 coverage (session B agent)

- P(Yes) = 0.43，**SKIP**（模拟 0.426，稳健性区间 0.36–0.49，全部落在 0.40–0.60 附近，没有一边 ≥ 60%）。
- 核心记录不变：UEFA standings API（11-28 01:40 UTC）Leipzig 第 23、6 分、净胜 -4；MD6 客场 Man Utd（12-08 20:00 UTC）。11-29 05:45 UTC 时 Freiburg v Leipzig（14:30 UTC）还没踢，开市后没有新的 UCL 赛果。
- 结论：赢必进、平 55%、输 2%，结果几乎由 MD6 本场决定，截止前拿不到能把概率推出 0.40–0.60 的事实。
