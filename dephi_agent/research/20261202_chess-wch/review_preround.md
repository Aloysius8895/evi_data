# 方法预审：国际象棋世锦赛 第 8 局后 Sindarov 严格领先（0x42fdc3fb）

评审时间 2026-11-27（本机日期）。评审对象：`submissions/20261127_chess-wch/PREREVIEW_G4draw_note.txt` + `PREREVIEW_G4draw_wch_model.csv`，生成脚本 `chess_prob.py`、`fast_watch.py`。按完整标准评一次模板，给条件分数和局后核对清单。之后每局只做精简评审，引用本文件。

## 结论（模板现状）

```
结论: REVISE
加权总分: 4.7（模板原样、按第 4 局和棋生成）  (D1 5, D2 3, D3 5, D4 4.5, D5 7)
关卡: G1 不过（有条件）- 数字都对得上，但 "mean 74" 是按盘数加权的均值（按场是 75.2），没写清楚；CSV 里第 4 局那一行的出处写成 PGN zip，交稿时 zip 里还没有这一局（zip 比对局结束晚约 2 小时更新）;
      G2 不过 - 计划用的链接 worldchampionship.fide.com/game4 是 JS 页面，WebFetch 只拿到标题 "Salesforce FIDE World Championship"；Lichess 转播 HTML 页对 WebFetch 返回 403；PGN zip 是压缩包，judge 读不了。judge 能读的只有 Lichess 的 PGN 接口（见修改 2）;
      G3 过 - 直接算 resolutionCriteria 里的"第 1-8 局总分严格大于"，并写明平分判 No;
      G4 过 - 没有对 judge 说话，也没有要求判定；"P(level after Game 8) is the main No path" 是分析，不是劝说;
      G5 过 - 3 项（note+链接+CSV），约 1,500 字符，CSV 类型允许，现在早于 12-02 13:00 UTC，本账户在该市场还没交过。
```

## 1. 三种第 4 局结果的条件分数

下表按"做完下面第 2 节全部修改"来算。括号里是模板原样直接交的分数。前提是对比的 Yes 价用局后最新价，不用 0.63。

| 第 4 局结果 | 比分 | 模型 A（四个变体的范围） | 方向 | D1 | D2 | D3 | D4 | D5 | 加权 | duplicate 概率 | 交不交 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Sindarov 胜 | 2.5–1.5 | 0.885（0.843–0.932），平分 0.100 | Yes | 7（6） | 6 | 8（5） | 8.5 | 8（7） | **7.2**（6.2） | 约 35%（原样约 55%） | 满足条件就交：局后价 ≤ 0.80，且四个变体和 Dirichlet 中位数都在同一侧 |
| 和棋 | 2–2 | 0.562（0.478–0.610），平分 0.323 | 不定 | 6.5（5） | 3 | 8（5） | 5（4.5） | 8（7） | **5.9**（4.7） | 约 60% | **不交**。变体的范围把局后价夹在中间，没有方向信号 |
| Gukesh 胜 | 1.5–2.5 | 0.212（0.154–0.232），平分 0.350 | No | 7（6） | 6.5 | 8（5） | 8 | 8（7） | **7.3**（6.1） | 约 35%（原样约 55%） | 满足条件就交：局后价 ≥ 0.30，且四个变体都在同一侧 |

按评审标准，三种情形都到不了 8.0。按 CLAUDE.md 的 7.0 线加 D1 ≥ 7，两种胜负局情形在改完后勉强达标，和棋情形不达标。

分数理由：
- **D1**：网上搜不到"历届世锦赛按等级分差统计的每盘胜/和/负"，也搜不到"第 8 局后严格领先"的概率。搜到的只有博彩赔率、Kalshi/Polymarket 赔率、oddsshopper 的 AI 小组估计（2026-08-17，没有每盘的胜和负率）和 Elo 期望分。所以历史基准率加条件概率是新的。但模板第一句写的是比分。每局比分都有人在 20 分钟内交掉：第 3 局 18:50:55 UTC 结束，奖池在 18:57–19:13 被 AshWorks 领走 1.19。照 D1 封顶规则，"比分开头"的写法最多 6 分。改成"历史基准率开头"后给 7，**只限第一次把这组历史数据交上去**。之后几局再用同一组数据，就是"同一事实换说法"，D1 不超过 5，duplicate 很可能。
- **D2**：第 1–3 局后市场价 0.63，模型 A 是 0.616，两者几乎重合。说明 forecaster 和市场已经按"等级分高一方占优"定价。出现胜负局后，forecaster 会先从别人交的比分里更新。我们的增量是"平分判 No"加上具体的历史胜和负率，估计再推 0.05–0.10，所以给 6。和棋时模型等于市场，只有 3。
- **D3**：改用 Lichess 的赛事 PGN（一个链接能看到所有局的 Result 和 Elo，WebFetch 测试可读），再加上 note 里引用的官方页原文和 CSV，可以给 8。原样只有 5。
- **D4**：用模型 A 自己的概率，以 Davidson 下界（1–1 时 0.45）做参照。胜负局后方向把握 0.79–0.89；2–2 时只有 0.44–0.56。
- **D5**：改成"历史事实 → 出处 → 相关性 → 计算"四段，并写出平分概率，可以给 8。

**方向建议**：现在不要先定方向。第一次合格的状态出现时，它的方向就是锁定方向：
- 第 4 局 Sindarov 胜：锁 Yes。
- 第 4 局 Gukesh 胜：锁 No。
- 第 4 局和棋：不交，看第 5 局。按 2–2 的查表，第 5 局 Sindarov 胜后是 0.888（交 Yes），和后是 0.491（不交），Gukesh 胜后是 0.135（交 No）。如果到第 6 局后是 3–3，模型 A 是 0.391（按执色分是 0.395），局后价 ≥ 0.47 时交 No。这是"平分判 No"最有力的情形。
- 现在 fast 规则是"没有最小差距"，用的又是局前价 0.63，在和棋情形下会打印 SEND No（差 −0.068）。这样会在没有信号的时候把方向锁成 No，之后如果 Sindarov 赢一局（第 5 局约 31%），就不能再交 Yes。必须改，见修改 6。

本评审对最终结果的独立判断：在 1.5–1.5 时 P(Yes) 约 0.55–0.62。模型 A 是 0.616，但历史样本里 5 场有 4 场是 Carlsen，可能高估等级分高的一方；Davidson 模型给得更低。

## 核实清单（模板 note，和棋情形）

- "Game 4 drawn"、"Sindarov 2 - 2 Gukesh"：**未核实**，第 4 局 11-28 才下。是局后要核对的项目。
- "earlier games per the official FIDE PGN"，第 1–3 局都是和棋：**已核实**。2026-11-27 下载的 fwcm2026.zip，round-1/2/3 的 games.pgn 里都是 Result "1/2-1/2"，Date 分别为 2026.11.24/25/26。Lichess 赛事 PGN 一致，官方 game3 页渲染副本也写 "Round 3 · … · ½–½"。
- "WhiteElo 2782 Sindarov, BlackElo 2710 Gukesh"：**已核实**，zip 和 Lichess PGN 的头部都是这个数。
- "Sindarov White in odd games"：**已核实**。`sources/fide_wch_home_20261126T1716Z.md` 第 89 行列出 R01–R14 的执色；Lichess PGN 里 1、3、5…局 White 都是 Sindarov。
- "Games 5-8 left (4 games, Sindarov White in 2)"：**已核实**（第 5、7 局执白）。
- 第 4 局 11-28 14:00 UTC 开赛，round id wIwJtPqz：**已核实**，见 Lichess 赛事 JSON（第 5 局 ueVpeXxW 11-29、第 6 局 b0ACq4LF 11-30，都是 14:00 UTC）。
- "P = 0.56"、"range 0.48-0.61"：**已核实**。我自己独立枚举得到 0.5623；变体 C 0.4778，D 0.6099，B 0.566（用脚本复算）。
- "rating gap of 55-95 points (mean 74; … gap is 72)"：**部分核实**。范围和差 72 都对。74 是按盘数加权的均值（73.9），按场平均是 75.2，note 要写明是哪一种。
- "+14 =40 -4 in 58 classical games: win 0.241, loss 0.069"：**已核实**。逐场核对：2013 3/7/0、2014 3/7/1、2016 1/10/1、2021 4/7/0、2024 3/9/2，和各场的实际结果一致。7 个 Wikipedia permalink 都存在，revid 时间在 2026-09-27 到 11-26 之间。
- "all 7 matches (+17 =60 -7) 0.478"：**已核实**（加上 2018 年 0/12/0、2023 年 3/8/3）。
- "Elo expectation 0.602 … draw share 0.714: 0.610"：**已核实**（1/(1+10^(-72/400)) = 0.6022；60/84 = 0.714）。
- "colour-split rates 0.566"：**已核实**。执白 胜 9/29、负 2/29；执黑 胜 5/29、负 2/29，逐局数过。
- "Dirichlet 90% interval 0.38-0.71"：**已核实**（脚本输出 0.378–0.711，seed 1）。
- "live relay lichess.org/broadcast/…/game-4/wIwJtPqz"：**round id 已核实**，但这个 HTML 页对抓取返回 403。
- `<READ_UTC>`：占位符，交前必须替换。

## 新颖度检查

- known_facts.md：已被领走的是第 1、2 局结果（MetaPulse 0.79、Jiro 0.47）。另外 pot_drops.csv 显示第 3 局（Lichess finishedAt 18:50:55 UTC）在 18:57–19:13 被 AshWorks 领走 1.190466，known_facts 还没记这一条。github_intel：xiangbobo 交的"第 2 局后 1–1"被判 duplicate。结论是每局比分都会在 20 分钟内被人领走，而且和棋结果也能拿到奖励。
- WebSearch 搜了 "Sindarov Gukesh match win probability model simulation…"、"Sindarov Gukesh … game 3 draw"，还用俄文搜了一次。结果只有博彩赔率、预测市场、Carlsen/Caruana 的预测和 oddsshopper 的 AI 小组估计（没有按等级分差统计的历届世锦赛每盘胜/和/负），没有找到"第 8 局后严格领先"的计算。搜索索引里甚至还没有 2026 对局的报道。
- 判断：历史基准率这部分 forecaster 大概率没有，比分部分它肯定有（或者几分钟内会有）。

## 反证检查

- 搜了 Game 4 preview、俄文 "Синдаров Гукеш … ничья"：**没找到反证**，没有改赛程、执色或等级分的消息。
- 方法层面的反向因素（不是新数据，是风险）：
  1. 58 盘里 4 场的高分方是 Carlsen，可能高估一般"高分方"的胜率。
  2. Gukesh 是卫冕冠军、有番棋经验，2026 年 5 月 GCT 快棋赢过 Sindarov（thebridge.in）。
  3. 媒体报道 9 月等级分是 2778/2703（差 75），oddsshopper 写 live 差 65.9。差在 66–75 之间，都落在 55–95 的子样本里，不影响模型选择。

## 2. 模板必须改的地方

1. **换开头的事实，降低 duplicate 风险**：第一句写历史数据，比分只当输入。示例（Sindarov 胜情形）：
   > In the five World Championship matches since 2013 in which the higher-rated player led by 55-95 Elo points (2013, 2014, 2016, 2021, 2024), the higher-rated player scored +14 =40 -4 in 58 classical games (per game: win 0.241, draw 0.690, loss 0.069). Sindarov leads Gukesh by 72 (2782 v 2710, official PGN). From the score after Game 4 (played 2026-11-28; Sindarov 2.5 - 1.5 Gukesh) with Games 5-8 left (Sindarov White in Games 5 and 7), these rates give P(Sindarov strictly ahead after Game 8) = 0.885 and P(level after Game 8) = 0.100; four variants give 0.843-0.932.
2. **换链接**：links[] 用 `https://lichess.org/api/broadcast/qfkdt8mn.pgn`（一个链接能看到所有局的 Round、White、Result、WhiteElo、BlackElo，WebFetch 测试可读），不要用 FIDE game 页（JS）、Lichess HTML 页（403）或 zip。note 里写明它是 "official FIDE broadcast feed relayed by Lichess"，再加一句：这个 PGN 的 Date 标签每局都写 2026.11.11（是转播的设置错误），实际开赛时间以赛事 JSON 的 startsAt 为准（第 4 局 2026-11-28 14:00 UTC）。否则 judge 看到日期对不上，会怀疑整条。
3. **在 note 里引用官方页原文和读取时间**：例如 worldchampionship.fide.com/game4 shows "Round 4 · Gukesh D (White) v Javokhir Sindarov (Black) · 0–1" (read 2026-11-28 HH:MMZ)。同一行也写进 CSV（section=2026_source），带 URL 和读取时间。
4. **CSV 出处要对**：最新一局那行的 source 改成 Lichess 赛事 PGN 加 FIDE game 页，写上读取时间（`write_csv` 现在全写 PGN_URL）。earlier games 才用 zip。可以再加一行 Lichess round 的 finishedAt（UTC）作为结束时间。
5. **写清均值口径**：改成 "game-weighted mean gap 74"，或者改用按场均值 75。note 里写出平分概率的数字（"P(level) = 0.323" 这类），不要只写 "main No path"。"a per-game model fitted on" 改成 "per-game rates taken from"（只是频率，没有拟合）。
6. **发送规则（脚本）**：`--fast` 必须用局后重新抓的 Yes 价。第一次交（会锁方向）要满足：|A − 局后价| ≥ 0.08，四个变体和 Dirichlet 中位数都在局后价同一侧。和棋局面在模型范围夹住市场价时不交。`fast_decision` 现在没有最小差距，用旧价会在 2–2 时错误地打印 SEND No。
7. **只交一次历史基准率**：第一次被 accepted 后，后面几局再用同一组历史数据就是"同一事实换说法"。除非局面变化让 P(Yes) 变动 ≥ 0.25，并且能比别人先交到最新比分，否则不交第二次。
8. **措辞**：保持现在的事实陈述语气。不要写 underprices、should、clearly、judge 这类词。
9. 把 AshWorks 第 3 局 1.19 的推断补进 `tracking/known_facts.md`（主会话做）。

## 3. 局后核对清单（目标 10 分钟内）

1. `fast_watch.py` 打印 `RESULT … fide=<X> match=True`。如果 fide=pending，手动渲染 worldchampionship.fide.com/gameN（scrapling fetch --network-idle），读 "Round N · … · <结果>" 那一行。
2. 下载 Lichess 赛事 PGN，确认 Round "N.1" 的 Result 和第 1 步一致，前几局都是 1/2-1/2（或已知结果）；WhiteElo/BlackElo 仍是 2782/2710。从 https://lichess.org/api/broadcast/-/-/<roundId> 读 finishedAt。
3. `--results` 里的逐局字母和第 2 步逐局对一遍（S/G/D，注意偶数局 Gukesh 执白）。
4. 用 `fetch_markets.py` 重新抓**局后** Yes 价，记下抓取时间。
5. 运行 `chess_prob.py --results … --yes <局后价> [--locked …] --note --csv …`，核对：A 和四个变体、Dirichlet 中位数都在同一侧，|A − 价| ≥ 0.08，方向等于已锁方向（还没锁时，等于这次的方向）。不满足就不交。
6. 用 entry-state 或 pots.csv 看对局结束后奖池有没有降。降了说明比分已被领走，只有"历史基准率开头"的版本还能交。用 list --market 确认本账户还没交过同一组历史数据。
7. 替换 `<READ_UTC>`，搜 note 里有没有残留的 "<"。数一遍 note 里每个数字和脚本输出、CSV 是否一致。长度 < 8000。
8. 检查 CSV 前 20 行：2026 每局结果和出处、官方页原文行、等级分、四个模型的结果。
9. 用词扫描：note 里不能出现 judge / should / please / mispriced / clearly / we believe。
10. 提交内容：links[] 只有 Lichess 赛事 PGN，files 只有 CSV，一共 3 项。时间早于 2026-12-02 13:00 UTC。
11. 照 CLAUDE.md 依次跑 entry-state、list --market、limits、claim。精简评审引用本文件。

## 预计 Delphi 判定（改完、胜负局情形）

accepted 并拿到小额奖励约 35%；accepted、奖励为 0（below_minimum）约 30%；duplicate 约 35%。和棋情形交的话，duplicate 或 no information 的可能在 60% 以上。
