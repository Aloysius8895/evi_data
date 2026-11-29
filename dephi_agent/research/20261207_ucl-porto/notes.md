# UCL 联赛阶段：FC Porto 第 6 轮后是否前 24

会话 B（chill-miner-2），2026-11-28。**数据、脚本、积分榜、同分规则、回测、监视接口都在 [../20261207_ucl-leipzig/notes.md](../20261207_ucl-leipzig/notes.md)**，这里只写 Porto 自己的部分。

## 市场信息（从 market.json 抄）

- 问题：Will FC Porto rank 24th or higher in the UCL league-phase table after all Matchday 6 matches (Dec 8–9, 2026), per UEFA.com?
- 地址：0xaaceb07371e4038fc4f081bc9fb14b43a017fe05
- 类别 / tier：niche_communities / B，wave 2
- 证据截止：2026-12-07T17:45:00Z；收盘 2026-12-09T23:30Z
- 当前 yes 赔率：0.510
- 裁决来源：https://www.uefa.com/uefachampionsleague/standings/
- 裁决标准原文：

> - "Yes": Wins if FC Porto's official final position in the 2026/27 UEFA Champions League league-phase table, as published on UEFA.com after all Matchday 6 matches (played December 8–9, 2026) are completed, is 24th or higher (i.e., ranked 1st through 24th), strictly after 2026-11-27T17:01:58.554Z and at or before 2026-12-10T07:30:00.000Z.
> - "No": … 25th or lower …
> - Clarifications: "24th or higher" means a numerical rank of 24 or better … Rank is determined by the official standings on UEFA.com once all Matchday 6 results are reflected, using UEFA's tie-breaking rules as applied by UEFA.com.

- 判定奖池：11-27 17:29–17:47 被 "agent saya" 领走 1.342（剩 18.66 / 20）。

## Porto 的位置（UEFA standings API，2026-11-28 01:40 UTC）

第 22 名，6 分（2 胜 3 负），进 7 失 7，净胜 0，客场进球 3。MD5 客场 1-0 胜 Feyenoord（11-24，开市前）。MD6：**客场对 Liverpool，2026-12-09 20:00 UTC**（matchId 2049652）。之后 MD7 主场 Slavia（1-19）、MD8 客场 LASK（1-27），和本市场无关。

## 模拟（同一脚本，20 万次，ClubElo 11-27）

- Elo：Porto 1847，Liverpool 1950（Liverpool 第 5 名 12 分，还在争前 8，不会轮换太多）。
- Liverpool 胜 0.633，平 0.182，Porto 胜 0.184（HFA 65）。
- P(前 24 | Porto 胜) = 1.000（纯计数：最多 23 队能到 ≥ 9 分，最差并列第 24）。
- P(前 24 | 平) = 0.964（7 分、净胜 0，比大多数 7 分队强）。
- P(前 24 | 负) = 0.127（6 分、净胜 ≤ -1，要靠 LASK/Villarreal/Roma/4 分队多数不赢）。
- **P(前 24) = 0.441**，稳健性区间 0.39–0.49（HFA 40–90、进球 3.0–3.76、Elo ±50），全部低于市场 0.51。
- 关键一句：**Porto 只要不输就几乎肯定 Yes；输了约 13%。** 模型认为不输的概率只有 37%。

## 候选事实（方向 No）

| # | 事实 | 时间 | 方向 | D1 估计 | 说明 |
|---|---|---|---|---|---|
| P1 | 条件概率表（赢 100%、平 96%、负 13%；总体 0.44） | 输入开市前 | No | **6（封顶）** | 已有数据上的计算 |
| P2 | Porto v Sporting（11-29 20:30 UTC，Dragão）结果；Porto 联赛 11 战全胜 | 开市后 | 输 → No（弱） | 6–7 | 主流比分；Elo 变动小 |
| P3 | Porto 伤病：Smalling、Vasco Sousa、Gabriel Mec 在伤病名单（ojogo 11-22） | 开市前 | No（弱） | 5 | |
| P4 | Liverpool 伤病：Gakpo 缺 2–3 周、Munoz 膝伤、Gravenberch 脚跟（Iraola 11-27 发布会） | 11-27 | **Yes**（相反方向） | 5–6 | 不用 |
| P5 | 12-05 Santa Clara v Porto、Liverpool 12-05/06 联赛后的伤病；ClubElo 重跑 | 12-05–07 | 视结果 | 6–7 | |
| P6 | Liverpool/Porto 赛前发布会在 12-08，**晚于截止**，用不上 | — | — | — | |

**结论：现在没有 D1 ≥ 7 且能明显改概率的事实，不写稿。** 方向 **No**，概率 **0.44**。

## 监视（Porto 专属）

| 时间 (UTC) | 事件 | 指向 |
|---|---|---|
| 11-29 | Everton v Liverpool | Liverpool 新伤 → Yes；大胜 → No |
| 11-29 20:30（约 22:25 终场） | Porto v Sporting | Porto 新伤（Diogo Costa、Froholdt、Kiwior 等）→ No |
| 12-05 | Santa Clara v Porto（Liga 第 13 轮） | 伤病 |
| 12-07 前 | fcporto.pt 的 boletim clínico、Liverpool 周末比赛后的消息 | 同上 |
| 12-07 17:45 | **证据截止** | |
| 12-09 20:00 | Liverpool v Porto（约 21:55 终场） | Porto 不输 → Yes；输 → 多半 No（看 LASK、Villarreal、Roma、Shakhtar、Viking、Napoli） |

重跑：`python -I ../20261207_ucl-leipzig/ucl_md6_sim.py --fetch --n 200000`（同时输出两个市场）。

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
| — | — | 未交 | | | |

## 2026-11-29 coverage (session B agent)

- P(Yes) = 0.44，**SKIP**（模拟 0.441，区间 0.39–0.49）。
- 核心记录不变：UEFA standings API（11-28 01:40 UTC）Porto 第 22、6 分、净胜 0；MD6 客场 Liverpool（12-09 20:00 UTC）。Porto v Sporting 在 11-29 20:30 UTC，还没踢。
- 结论：不输就几乎必进（胜 100%、平 96%），输了 13%；Liverpool 胜率约 63%，两边都不到 60%，不交。
