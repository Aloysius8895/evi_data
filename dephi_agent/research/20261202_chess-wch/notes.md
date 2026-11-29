# 国际象棋世锦赛：第 8 局后 Sindarov 严格领先

研究 agent 2026-11-26 17:15–17:45 UTC（本机日期 11-27）。做法：engineering/research（只用一手来源，结论带引用）。本 agent 没有提交，也没有运行 `npm run evidence`。

## 市场信息（从 markets/latest.json 抄）

- 问题：After Game 8 (Dec 3, 2026), will Sindarov have strictly more points than Gukesh in the 2026 FIDE World Championship?
- 地址：0x42fdc3fb099766fd01289f215cd399146e1f224e
- 类别 / tier：niche_communities / B，wave 1
- 证据截止 (evidenceCutoffAt)：2026-12-02T13:00:00Z；closesAt 2026-12-03T13:00:00Z
- yes 赔率（快照）：0.631773
- 判定奖池：快照写 20；known_facts.md 推断已被领走 1.253143（MetaPulse 0.79 + Jiro 0.47，推断是第 1、2 局结果），约剩 18.75
- dataSources：https://worldchampionship.fide.com/ ；https://www.chess.com/events/2026-fide-chess-world-championship/games ；https://www.fide.com/
- 裁决标准原文：

```
Resolution criteria:
- "Yes": Wins if Sindarov's cumulative score is strictly greater than Gukesh's cumulative score in the 2026 FIDE World Championship after Game 8 has been completed, with Game 8 completed strictly after 2026-11-24T09:09:06.017Z and the result confirmed at or before 2026-12-04T03:00:00.000Z.
- "No": Wins if Sindarov's cumulative score is equal to or less than Gukesh's cumulative score in the 2026 FIDE World Championship after Game 8 has been completed, with Game 8 completed strictly after 2026-11-24T09:09:06.017Z and the result confirmed at or before 2026-12-04T03:00:00.000Z.

Clarifications:
- Cumulative score is calculated using standard FIDE match scoring: 1 point for a win, 0.5 points for a draw, and 0 points for a loss, summed across all games from Game 1 through Game 8 inclusive.

Corrected Nov 26, 2026: the end of the settlement window was moved from 2026-12-03T21:00:00.000Z to 2026-12-04T03:00:00.000Z so that it covers the time the official result is published. The on-chain metadata keeps the original text.
```

要点：**平分判 No**。

## 一手赛况（2026-11-26 17:16 UTC 读取）

| 局 | 日期 | 执白 | 结果 | 出处 |
|---|---|---|---|---|
| 1 | 11-24 | Sindarov | ½–½（38 回合） | FIDE PGN `round-1/games.pgn`，Result "1/2-1/2" |
| 2 | 11-25 | Gukesh | ½–½（20 回合，三次重复） | FIDE PGN `round-2/games.pgn` |
| 3 | 11-26 | Sindarov | **17:48 UTC 仍在下（第 36 步）**，结果待主会话补 | worldchampionship.fide.com/game3 |
| — | 11-27 | 休息日 | | |
| 4 | 11-28 | Gukesh | | |
| 5 | 11-29 | Sindarov | | |
| 6 | 11-30 | Gukesh | | |
| — | 12-01 | 休息日 | | |
| 7 | 12-02 | Sindarov | 15:00 CET = 14:00 UTC 开始，**晚于证据截止** | |
| 8 | 12-03 | Gukesh | | |

- 出处：官方 PGN https://pgnfiles.fide.com/geneva2026/fwcm2026.zip （副本 `sources/fwcm2026_read20261126T1716Z.zip`；zip 里 round-1 文件 11-24 22:29、round-2 文件 11-25 18:57 写入，说明官方 PGN 在对局结束后约 2–3 小时才更新）。官方首页文字副本 `sources/fide_wch_home_20261126T1716Z.md`（执色列表：单数局 Sindarov 执白）。赛程和开赛时间：Wikipedia 2026 页（`sources/wikipedia_wch2026.wikitext`，引 FIDE），和官方首页的执色列表一致。
- 等级分：官方 PGN 头 WhiteElo/BlackElo：Sindarov 2782，Gukesh 2710，差 72。
- 当前比分 1–1。证据截止前还能出结果的是第 3、4、5、6 局；第 6 局后只剩第 7、8 两局。

## 计算

脚本：`chess_prob.py`（`python -I`）。历史数据：`sources/wch_2013_2024_classical_games.csv`，由 `build_history_csv.py` 从 7 个 Wikipedia 比赛页的 Results 表（permalink oldid 见 CSV 每行，原始 wikitext 副本在 `sources/`）手工转录，每场总分都和页面总分核对过（2013 6½–3½、2014 6½–4½、2016 6–6、2018 6–6、2021 7½–3½、2023 7–7、2024 7½–6½）。

历史（84 盘慢棋）：执白 +16、和 60、执黑胜 8；和棋率 71.4%。

| 比赛 | 高分方 (Elo) | 低分方 | 差 | 高分方 胜/和/负 | 第 8 局后高分方 |
|---|---|---|---|---|---|
| 2013 | Carlsen 2870 | Anand 2775 | 95 | 3/7/0 | 领先 5–3 |
| 2014 | Carlsen 2863 | Anand 2792 | 71 | 3/7/1 | 领先 4½–3½ |
| 2016 | Carlsen 2853 | Karjakin 2772 | 81 | 1/10/1 | 落后 3½–4½ |
| 2018 | Carlsen 2835 | Caruana 2832 | 3 | 0/12/0 | 平 4–4 |
| 2021 | Carlsen 2856 | Nepomniachtchi 2782 | 74 | 4/7/0 | 领先 5–3 |
| 2023 | Nepomniachtchi 2795 | Ding 2788 | 7 | 3/8/3 | 领先 4½–3½ |
| 2024 | Gukesh 2783 | Ding 2728 | 55 | 3/9/2 | 平 4–4 |

模型（每盘独立，Sindarov 视为高分方，从当前比分精确枚举到第 8 局）：

- A（中心）：差 ≥ 50 的 5 场（58 盘，平均差 74）高分方 +14 =40 −4：胜 0.241、负 0.069。
- B：同样 5 场按执色分：执白 胜 9/29、负 2/29；执黑 胜 5/29、负 2/29。
- C：7 场全部 84 盘高分方 +17 =60 −7。
- D：Elo 期望分 0.602（差 72），和棋率固定 0.714 → 胜 0.245、负 0.041。
- A 的参数不确定性：Dirichlet（均匀先验）20,000 次。
- 另试过 Davidson 模型（和棋参数按 71.4% 拟合），1–1 时只给 0.45；但它把差 72 的期望分压到 0.53，和历史高分方 0.586 的实际得分不符，所以不用作规则，只记在这里当下界参考。

1–1、剩 6 局时：A 0.659，B 0.662，C 0.562，D 0.723；A 的 90% 区间 0.43–0.81。和市场 0.63 几乎一样，**现在不交**。

第 3 局结果对应的 P(Yes)（模型 A）：Sindarov 胜 0.887；和 0.616；Gukesh 胜 0.285。

第 6 局后（截止前最后一个可交的状态）各比分的概率和 P(Yes)（模型 A，从 1–1 出发）：

| 第 6 局后 Sindarov 净分 | 出现概率 | P(Yes) | 第 8 局后平分概率 |
|---|---|---|---|
| −1 | 0.100 | 0.058 | 0.333 |
| 0（平） | 0.323 | **0.391** | 0.509 |
| +1 | 0.350 | 0.900 | 0.095 |
| +2 | 0.170 | 0.995 | 0.005 |

最有价值的情形是"第 6 局后平分"：只剩 2 局、Sindarov 必须净胜，P(Yes) 约 0.39（区间 0.33–0.41），而平分判 No。预测者容易只看"Sindarov 等级分高"而高估 Yes。

## 发送规则（主会话执行）

1. 触发时机：每局结束后（约 17:00–20:00 UTC），官方页 `worldchampionship.fide.com/gameN` 出结果、或 PGN zip 更新后。截止前的触发点：G3（11-26 晚）、G4（11-28）、G5（11-29）、G6（11-30）；12-01、12-02 上午只是休息日，用 G6 后状态。
2. 运行：先 `python -I dephi_agent/scripts/fetch_markets.py` 拿最新 yes 价，然后
   `python -I chess_prob.py --fetch --yes <价> [--locked Yes|No] --note --csv ../../submissions/20261127_chess-wch/wch_model_G<N>.csv`
   PGN zip 还没更新时用 `--results D,D,<...>`（S=Sindarov 胜，G=Gukesh 胜，D=和），结果要先在官方 game 页亲眼核对。
3. 交的条件（脚本已实现）：中心模型 A 和市场价差 ≥ 0.10，**并且** A–D 四个模型都在市场价同一侧，**并且** 方向和本账户已交的方向一致。脚本打印 SEND 才交。
4. 方向：一个市场只押一个方向；第一次交出的方向之后用 `--locked` 锁住。
5. 次数：最多交 2 次，必须是不同的新局面（新的一局结果 + 新的概率）。别人已经交了比分本身，note 的第一句是比分，但核心是第 8 局后的概率和历史数据，被判 duplicate 的风险仍在（见风险）。
6. 每次交前照 CLAUDE.md 跑 `entry-state`、`list --market`、`limits`、`claim`，并过 evidence-reviewer 精简评审（模板已过方法层面的自查，未过正式评审）。

## 草稿

- `submissions/20261127_chess-wch/TEMPLATE_DO_NOT_SEND_note.txt`：按 1–1 生成的模板（1,446 字符），`<READ_UTC>` 要替换。真正的 note 用脚本 `--note` 按最新比分重新生成。
- `submissions/20261127_chess-wch/TEMPLATE_DO_NOT_SEND_wch_model.csv`：附件模板（2026 每局结果、等级分、四个模型的每盘概率和结果、84 行历史，每行带 source）。
- 提交 3 项：note + 链接 https://pgnfiles.fide.com/geneva2026/fwcm2026.zip + CSV。

## 新颖度检查

- WebSearch "Sindarov Gukesh match prediction probability model draws rating gap"：只有博彩赔率、预测市场和名人看法（chess.com 的 Carlsen、Caruana 预测；OLBG 赔率），没找到"第 8 局后严格领先"的计算，也没找到按等级分差的历届世锦赛胜/和/负统计。
- known_facts.md：已被领走的是第 1、2 局结果（推断）。github_intel.md：xiangbobo "第 2 局后 1–1" 判 duplicate；zKCelestia 一条 irrelevant（内容不明）。

## 风险

- duplicate：每局结果人人都会交；评审规则写"在市场已有数据上做新计算"不算新事实。我们的历史 84 盘数据不在市场上，但 judge 可能把整条看成"比分 + 基准率"。
- 样本小：58 盘、5 场里 4 场是 Carlsen；Gukesh 现在等级分 2710 可能低估他（他是卫冕冠军，峰值 2794）。所以 A 的 90% 区间很宽（1–1 时 0.43–0.81）；规则要求四个模型同侧才交，就是为了只在差距明显时交。
- 历史数据来自 Wikipedia（转录官方比赛结果），不是 FIDE 原件。
- 时间：官方 PGN 更新慢 2–3 小时；当晚赛况以官方 game 页为准。

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

## 每日重算记录

- 2026-11-26 20:37 UTC（第 3 局后）：官方 PGN zip 显示 D,D,D，比分 1.5–1.5。剩第 4–8 局（Sindarov 执 黑白黑白黑）。P(Yes)：A 0.616、B 0.597、C 0.525、D 0.673；A 的 90% 区间 0.41–0.77。市场 Yes 0.63，差 −0.014 → DO NOT SEND。第 4 局条件概率：Sindarov 胜 0.885、和 0.562、Gukesh 胜 0.212。

## 快速发送规则（2026-11-27 用户同意，取代上面"发送规则"第 1–3 条）

起因：AshWorks 在第 3 局结束后约半小时就交，领到 1.19；我们的"差 ≥ 0.10"规则让我们一局都没交。用户回答 Q1–Q4"都是"。

1. **数据源**：Lichess 上的 FIDE 官方转播（`https://lichess.org/api/broadcast/qfkdt8mn`，局 4/5/6 的 round id 写在 `fast_watch.py`）。官方 PGN zip 要晚 2–3 小时，只用来核对前几局。出结果后，`fast_watch.py` 用 Scrapling 渲染 `worldchampionship.fide.com/gameN`（robots.txt 允许全部抓取），读页面上的回合列表核对，副本存 `sources/fide_gameN_rendered.md`。
2. **监视器**：`python -I fast_watch.py --game N --prev <前几局>`（后台运行），开赛前一直睡，开赛起每 2 分钟查一次；出结果就打印 `RESULT game=… result=… fide=… match=… results=… url=…` 并退出。
3. **交的条件**：`chess_prob.py --results <results> --yes <最新价> [--locked <方向>] --fast --relay <url> --note --csv ../../submissions/20261127_chess-wch/wch_model_G<N>.csv` 打印 SEND（模型中心值在市场价哪一边就交哪个方向，不设最小差；和已锁定方向冲突就不交）。还要满足：`match=True`（FIDE 官方页和转播一致），按 `review_preround.md` 清单核对，精简评审达到 CLAUDE.md 第 4 步的分数线。
4. **方向**：第一次交出的方向锁定。之后的局只在同方向时才交，每次都必须是新的一局结果。
5. **时间目标**：出结果后 15 分钟内交。
6. 测试：`python -I -m unittest discover -s tests`（12 个测试）。

### 预审后的修订（2026-11-27，review_preround.md REVISE）

模板原样 4.7 分（G1、G2 不过），已按评审改：
- note 第一句改为历史基准率（55–95 分差的 5 场 58 盘 +14 =40 −4），比分只当输入；写出 P(level)；"game-weighted mean gap 74"；"rates taken from"。
- 提交的链接改为 `https://lichess.org/api/broadcast/qfkdt8mn.pgn`（judge 能读）；note 说明 Date 标签每局都是 2026.11.11，是转播设置，开赛时间以赛事 JSON 为准。
- 官方页原文行和读取时间写进 note 和 CSV（`fast_watch.py` 写到 `sources/fide_gameN_line.txt`，`chess_prob.py --fide-line-file` 读入）；最新一局的 CSV 出处是 Lichess PGN 加 FIDE 页；note 用 `--note-out` 存 UTF-8（Windows 终端是 cp1252）。
- 脚本打印 `PREROUND CHECK`：|A − **局后**价| ≥ 0.08，四个变体和 Dirichlet 中位数在同一侧。评审给的条件分：胜负局约 7.2–7.3（D1 7，duplicate 约 35%），和棋局约 5.9（低于 7.0 线）。所以 **和棋局不交**，PREROUND CHECK FAIL 就不交。
- 历史基准率只能交一次：第一次被接受后，后面的局再用同一组历史数据算"换说法"（D1 ≤ 5）。除非 P(Yes) 变动 ≥ 0.25 并且能比别人先交，否则不交第二次。
- 局后核对清单见 review_preround.md 第 3 节。

完整命令（第 N 局，结果出来后）：
`python -I chess_prob.py --results <results> --yes <局后价> [--locked <方向>] --fast --relay <url> --fide-line-file sources/fide_gameN_line.txt --note-out ../../submissions/20261127_chess-wch/note_G<N>.txt --csv ../../submissions/20261127_chess-wch/wch_model_G<N>.csv`
提交：note + 链接 `https://lichess.org/api/broadcast/qfkdt8mn.pgn` + CSV。

## 姊妹市场：不打加赛（2026-11-28 00:55 UTC 会话 A 加）

市场 0x36f7937d5210adb8e04ebc01c2cb029be57d8f69（任一方 14 局后 ≥ 7.5 分，证据截止 12-10 14:00 UTC）。每局出结果、本市场处理完后，接着在 `research/20261210_chess-no-tiebreak/` 跑：
`python -I chess_7p5.py --results D,D,D,<本局> --yes-live --fide-line-file ../20261202_chess-wch/sources/fide_game<N>_line.txt --note-out ../../submissions/20261128_chess-no-tiebreak/note_G<N>.txt --csv ../../submissions/20261128_chess-no-tiebreak/no_tiebreak_model_G<N>.csv --history`
发送规则、方向锁定和预审结论见那个目录的 notes.md 和 `review_preround.md`（预审完成后才有）。
2026-11-28 01:25 UTC 更新：该市场改为状态模型、方向锁 No，旧命令作废。新命令：`python -I chess_7p5.py --lichess --yes-live --locked No --fide-line-file ../20261202_chess-wch/sources/fide_game<N>_line.txt --note-out ../../submissions/20261128_chess-no-tiebreak/note_G<N>_No.txt --csv ../../submissions/20261128_chess-no-tiebreak/no_tiebreak_state_G<N>.csv --history`（见那个目录 notes.md "快速发送规则"）。

## 警告（2026-11-28 01:45 UTC 会话 A）：本市场的独立对局模型可能整体偏高约 0.28
不打加赛市场的评审发现独立对局模型低估"领先者被追平"（2000–2024 共 13 场冠军赛：19 次一分领先 14 次被追平）。用新的比分状态模型（`research/20261210_chess-no-tiebreak/chess_7p5.py --sibling-g8`）算本市场 P(Sindarov 第 8 局后严格领先)：现在 0.337（chess_prob A 0.616）；第 4 局 Sindarov 胜 0.602（A 0.885）；和 0.312（A 0.562）；Gukesh 胜 0.107（A 0.212）。市场价 0.621 几乎等于 A。**第 4 局后不要按旧规则交 Yes**；先用状态模型重算，送评审决定方向。

## 2026-11-28 12:40 UTC 新规则（用户同意"每个市场用满 3 次"，CLAUDE.md 第 6 步）
每局结束都是新记录。第 4 局起，两个象棋市场每局后都按此处理：
- 不打加赛市场（0x36f7937d…，已锁 No）：`research/20261210_chess-no-tiebreak/chess_7p5.py --lichess --yes-live --locked No ...` 重算；note 核心是"第 N 局结果 + 新比分"，状态模型概率作计算。新鲜度 FRESH 就交（不要求 D2 ≥ 7），本市场最多再交 2 条。
- 第 8 局领先市场（0x42fdc3fb…，还没交过）：用 `chess_7p5.py --sibling-g8` 的状态模型定方向（模型中心在局后价哪一边）；第一条交出就锁定方向。核心同样是新一局结果。

## 第 4 局（2026-11-28 17:35:42 UTC 结束，和，2-2）——两个市场都交了
- 不打加赛市场（锁 No）：id 9e45fc5c-6dc1-4e5a-aaaf-f21965aa8c9a，17:37:56 UTC。note 第一段改成第 4 局结果 + 状态模型 P(7-7) 0.370；新鲜度 FRESH；价 0.765。
- 本市场（第 8 局后 Sindarov 严格领先）：**方向锁 No**。id 79aa4a50-a83d-47b2-887d-f1337bd5c873，17:38:44 UTC。状态模型 P(Yes)=0.312（拟合 0.308–0.327），独立模型 0.562，市场价 0.61；新鲜度 FRESH（上次领奖 11-26 19:13）。3 项：submissions/20261128_chess-g8/note_G4_No.txt + Lichess PGN + title_match_state_model_G4.csv。
- 第 5 局监视器已开（--game 5 --prev D,D,D,D）。

- 第 4 局判定：不打加赛市场 accepted（奖励 0）；本市场 duplicate（晚了约 3 分钟）。**第 5 局起先交本市场，再交不打加赛市场**；两份 note 用 submissions/20261128_chess-g8/note_G4_No.txt 和 submissions/20261128_chess-no-tiebreak/note_G4_No.txt 改比分即可。

- 2026-11-29 规则（CLAUDE.md 第 6 步）：账户被判定满 10 条后，只交推动 ≥ 0.10 的局后记录。不打加赛市场每局变化很小（和棋 ±0.01），满 10 条后只在有人赢棋、状态模型变化 ≥ 0.10 时才交；第 8 局领先市场赢棋时变化大（例如 Sindarov 赢 0.31→0.63），照交。
- 2026-11-29 稍后：上一条"满 10 条后推动 ≥ 0.10"已被用户取代为"新记录 + FRESH + 方向把握 ≥ 60%"。不打加赛市场我们押 No，把握只有约 35%，按新规则**不再交第 3 条**；第 8 局领先市场押 No，状态模型约 69% 指向 No，照交（先交它）。
