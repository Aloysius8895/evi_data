# 国际象棋世锦赛：第 14 局后有人 ≥ 7.5 分（不用加赛）

研究 agent，2026-11-28 00:25–00:45 UTC（会话 A）。做法：`engineering/tdd`（先写测试再写脚本）加 `engineering/research`（只用一手来源）。本 agent **没有提交**，没有跑 `submit`、`claim`。测试接口没有机会先和用户确认，列在"脚本和测试"一节，主会话可以改。

## 市场信息（从 tracking/.markets_poll.json 抄，2026-11-28 00:27 UTC 的快照）

- 问题：Will either Gukesh or Sindarov have at least 7.5 points after Game 14 (Dec 11, 2026), making tiebreaks unnecessary, per fide.com?
- 地址：0x36f7937d5210adb8e04ebc01c2cb029be57d8f69（https://delphi.fyi/market/560c12b1-4648-4f14-a9ad-49a20ee118d7）
- 类别 / tier：niche_communities / B，wave 2
- 证据截止 (evidenceCutoffAt)：2026-12-10T14:00:00Z；closesAt 2026-12-11T13:55:00Z
- yes 赔率：0.765485（00:36 UTC 从 competition.delphi.fyi/markets.json 再抓，同值）
- 判定奖池：20；`pot_drops.csv` 显示 2026-11-27 18:39–18:56 UTC 已被领走 0.678348，剩 19.321652
- dataSources：`https://worldchampionship.fide.com/` ；`https://www.fide.com/` ；`https://en.wikipedia.org/wiki/World_Chess_Championship_2026`
- 裁决标准原文：

```
Resolution criteria:
- "Yes, no tiebreak needed": Wins if, strictly after 2026-11-27T16:52:51.013Z and at or before 2026-12-11T21:55:00.000Z, the official match score published on the FIDE World Championship Match 2026 website shows that either Gukesh D or Javokhir Sindarov has accumulated at least 7.5 points after the conclusion of Game 14, thereby securing an outright match victory with no tiebreak games required.
- "No, tiebreaks required": Wins if, strictly after 2026-11-27T16:52:51.013Z and at or before 2026-12-11T21:55:00.000Z, the official match score published on the FIDE World Championship Match 2026 website shows that after the conclusion of Game 14, neither Gukesh D nor Javokhir Sindarov has reached 7.5 points, meaning the match is level and tiebreak games are required to determine the champion.

Clarifications:
- Points are counted in the standard classical chess scoring system: 1 point for a win, 0.5 points for a draw, 0 for a loss, summed across all completed games up to and including Game 14.
- "Game 14" refers to the fourteenth classical game of the 2026 FIDE World Chess Championship Match between Gukesh D and Javokhir Sindarov in Geneva, Switzerland.
```

要点：14 局里 No 只有一种终局，就是 **7–7**。其余终局都是 Yes。

## 赛程和规则（官方站，2026-11-28 00:31 UTC 用 Scrapling 渲染，副本在 `sources/`）

- `sources/fide_schedule_20261128T0031Z.md`（worldchampionship.fide.com/schedule）：每局 15:00 CET = 14:00 UTC。

| 局 | 日期 | Sindarov 执 | 结果 |
|---|---|---|---|
| 1 | 11-24 | 白 | ½–½ |
| 2 | 11-25 | 黑 | ½–½ |
| 3 | 11-26 | 白 | ½–½ |
| — | 11-27 | 休息日 | |
| 4 | 11-28 | 黑 | |
| 5 | 11-29 | 白 | |
| 6 | 11-30 | 黑 | |
| — | 12-01 | 休息日 | |
| 7 | 12-02 | 白 | |
| 8 | 12-03 | 黑 | |
| 9 | 12-04 | 白 | |
| — | 12-05 | 休息日 | |
| 10 | 12-06 | 黑 | |
| 11 | 12-07 | 白 | |
| 12 | 12-08 | 黑 | **截止前最后一局** |
| — | 12-09 | 休息日 | |
| 13 | 12-10 | 白 | 14:00 UTC 开始 = 证据截止时刻 |
| 14 | 12-11 | 黑 | |
| 加赛 | 12-12 | | 需要时才下 |

- 执色：`sources/fide_home_20261128T0031Z.md` 第 89 行列了 R01–R14，单数局 Sindarov 执白，全程交替。Lichess 赛事 JSON（`https://lichess.org/api/broadcast/qfkdt8mn`）的 14 个 round 的 startsAt 和上表一致。
- 规则：`sources/fide_regulations_20261128T0031Z.md` 第 70 行 "Fourteen classical games. … The first player to 7½ points wins the match, and play stops the moment that score is reached — a match can therefore end before game fourteen."；第 90 行 "If the score is 7–7 after fourteen games, the title is decided the same day by tie-break games"。（赛程页写加赛在 12-12，规则页写"the same day"，官方站两页自己不一致，和本市场无关。）
- 截止前能交的是第 4–12 局的结果，共 9 个时点。

## 提交前检查（主会话做，本 agent 没做）

- [ ] `npm run evidence -- entry-state --market 0x36f7937d5210adb8e04ebc01c2cb029be57d8f69`
- [ ] `npm run evidence -- list --market 0x36f7937d5210adb8e04ebc01c2cb029be57d8f69`
- [ ] `npm run evidence -- limits`
- [ ] `npm run evidence -- claim --market 0x36f7… --note "<事实>"`

## 已被领走、要避开的

- 本市场 0.678348（11-27 18:39–18:56 UTC，开市后不到 2 小时，`pot_drops.csv` 第 42 行）。那个时段没有棋局结束（11-27 是休息日），所以领奖的事实只能是下面两个之一：**三局全和、1.5–1.5 的比分**，或 **历届有几场打到加赛的计数**。两个都当作已领，不拿它们当第一句。领奖人没对上。
- 兄弟市场 0x42fdc3fb（`known_facts.md`）：第 1、2、3 局结果各自在约 20 分钟内被领（MetaPulse 0.79、Jiro 0.47、AshWorks 1.19）。和棋也给钱。
- `github_intel.md`：xiangbobo "第 2 局后 1–1" 判 duplicate；zKCelestia 一条 irrelevant。没有别人公开过按等级分差统计的每盘胜和负率，也没有 7–7 概率的计算。

## 计算

脚本 `chess_7p5.py`。每盘模型不在这里定义，直接 import 兄弟目录的 `chess_prob.py`（`history()`、`models()`、`p_yes()`、`colour()`）。`p_yes()` 返回"严格领先"和"平分"两个概率，这里只取第 N+1 到 14 局后的"平分"：**P(Yes) = 1 − P(7–7)**。提前结束（有人先到 7.5）和"14 局后不是 7–7"是同一件事，所以不用单独处理。

### 现在（三局全和，1.5–1.5，剩 11 局）

| 变体 | 每盘 胜/负（Sindarov） | P(7–7) | P(Yes) |
|---|---|---|---|
| A（中心）差 55–95 的 5 场 58 盘 +14 =40 −4 | 0.241 / 0.069 | 0.129 | **0.871** |
| B 同 5 场按执色分 | 白 0.310/0.069，黑 0.172/0.069 | 0.134 | 0.866 |
| C 7 场 84 盘 +17 =60 −7 | 0.202 / 0.083 | 0.176 | 0.824 |
| D Elo 期望 0.602，和棋率 0.714 | 0.245 / 0.041 | 0.098 | 0.902 |
| E 参照：双方一样强，和棋率 0.714 | 0.143 / 0.143 | 0.227 | 0.773 |

- A 的参数不确定性（Dirichlet，4,000 次，seed 1）：中位数 0.864，90% 区间 0.785–0.945。
- 模型 A 下，比赛在第 13 局或更早结束的概率 0.574。
- 市场 0.765 几乎等于参照 E（0.773）。也就是说，**市场现在的定价相当于"两人一样强"**；模型比市场高出来的 0.10 全部来自 72 分的等级分差。

### 第 4 局（11-28，Sindarov 执黑）之后

| 第 4 局 | 比分 | A | A–D 范围 | E 参照 | Dirichlet 90% |
|---|---|---|---|---|---|
| Sindarov 胜 | 2.5–1.5 | **0.937** | 0.900–0.964 | 0.802 | 0.845–0.980 |
| 和 | 2–2 | **0.857** | 0.810–0.887 | 0.762 | 0.771–0.935 |
| Gukesh 胜 | 1.5–2.5 | **0.780** | 0.757–0.786 | 0.802 | 0.735–0.864 |

值得注意：**Gukesh 赢一局反而让 7–7 更可能**（0.871 → 0.780）。模型里 Sindarov 是强的一方，落后一分时最可能的走向是追平。而"出了胜负局，加赛就更不可能"的直觉会把价格往上推。Gukesh 赢且价格涨到 0.86 以上时，方向是 No。

之后几个时点的 A 值（按 Sindarov 净分）：

| 局后 | −2 | −1 | 0 | +1 | +2 |
|---|---|---|---|---|---|
| 6 | 0.760 | 0.739 | 0.821 | 0.925 | 0.980 |
| 9 | 0.796 | 0.669 | 0.729 | 0.905 | 0.983 |
| 12 | 0.942 | 0.667 | 0.491 | 0.905 | 0.995 |

最有分量的状态是"第 12 局后平分"：只剩两局，P(Yes) 0.49。

### 历史基准率（2013–2024，7 场）

来源：兄弟目录 `sources/wch_2013_2024_classical_games.csv`（84 盘，每行带 Wikipedia permalink）。**赛制要分开看**：2013、2014、2016、2018 是 12 局制（先到 6.5），2021、2023、2024 是 14 局制（先到 7.5）。任务说明里写的"2013–2021 是 12 局"不对：2021 是第一届 14 局制，Carlsen 在第 11 局后 7.5–3.5 提前结束（`wikipedia_wch2021.wikitext` 写 "best of 14"；2013 页 "ten of the twelve scheduled games"；2014 页 "eleven of twelve scheduled games"）。

| 年 | 赛制 | 下了几局 | 慢棋终局 | 等级分差 | 加赛 |
|---|---|---|---|---|---|
| 2013 | 12 | 10 | Carlsen 6.5–3.5 Anand | 95 | 否 |
| 2014 | 12 | 11 | Carlsen 6.5–4.5 Anand | 71 | 否 |
| 2016 | 12 | 12 | Carlsen 6–6 Karjakin | 81 | **是** |
| 2018 | 12 | 12 | Carlsen 6–6 Caruana | 3 | **是** |
| 2021 | 14 | 11 | Carlsen 7.5–3.5 Nepomniachtchi | 74 | 否 |
| 2023 | 14 | 14 | Nepomniachtchi 7–7 Ding | 7 | **是** |
| 2024 | 14 | 14 | Gukesh 7.5–6.5 Ding | 55 | 否 |

- 不用加赛：**4/7 = 0.571**。12 局制 2/4，14 局制 2/3。
- 等级分差 55–95 的 5 场：4/5 = 0.80 不用加赛。差不到 10 分的 2 场：两场都加赛。
- 前三局后平分的有 6 场（2013、2014、2016、2018、2021、2024），其中 2 场加赛（2016、2018）。
- 12 局和 14 局不能直接混：局数越多，平分的机会略小（模型 A：12 局 0.117，14 局 0.097）。7 场里只有 3 场是 14 局制，样本很小。

### 模型回测（脚本 `--history`）

用同一组每盘概率，算每届赛前"打到加赛"的概率（差 ≥ 50 用 A，差 < 10 用 E）：0.117、0.117、0.117、0.217、0.097、0.201、0.097，合计期望 **0.96 场**，实际 **3 场**。按这些概率，出现 3 场或更多的机会只有 0.057。

结论：**"每盘独立"的模型低估了平分**。可能的原因是落后一方会冒险、领先一方求和，比分有被拉平的倾向（2016、2023、2024 都出现过追平）。7 场的样本下这不算定论，但方向清楚：A 的 0.871 偏高，真实值更可能在 0.78–0.85。这是样本内检查，不是独立验证。

## 快速发送规则（2026-11-28 01:25 UTC 起生效，按 review_preround.md 改；本节之后的"发送规则""第 4 局结束后的命令"作废）

- **方向锁 No**。Yes 模板已改名 `TEMPLATE_note_Yes_DO_NOT_SEND.txt`，样稿改名 `PREREVIEW_G4Swin_HYPOTHETICAL_*_DO_NOT_SEND.*`，都不交。脚本只会打印 `SEND No` 或 `DO NOT SEND`。
- **中心** = 状态模型 S13（`state_model.py`，13 场 160 盘，每盘胜和负率按"平分 / 高分方领先 / 低分方领先"分开）；变体 S8_gap50（差 ≥ 50 的 8 场）、S12_drop2000。独立模型只作对照行。
- **交 No 的条件**（脚本 `decide_no`）：局后 Yes 价 − S13 ≥ 0.10，且局后价高于三个变体；Sindarov 领先时另要局后价 ≥ 0.85（预审 2b：低于这个价该状态 6.8 分）。必须带 `--locked No`。
- 第 4 局三种结果的门槛（脚本 1.5–1.5 时打印）：Sindarov 胜 S13 0.697（0.670–0.827），价 ≥ 0.850 才交；和 0.630（0.585–0.684），价 ≥ 0.730；Gukesh 胜 0.627（0.552–0.662），价 ≥ 0.727。
- 新数据：`sources/wch_2000_2012_classical_games.csv`（76 盘，`build_history_2000_2012.py` 生成，逐格对过 `sources/wikipedia_wch<年>_oldid<rev>.wikitext`；2006 第 5 局标 forfeit）。2013–2024 仍读兄弟目录的 CSV（只读）。

第 4 局结束、兄弟目录 `fast_watch.py --game 4 --prev D,D,D` 打出 `RESULT` 并写出 `fide_game4_line.txt` 后，在本目录运行：

```
python -I chess_7p5.py --lichess --yes-live --locked No --fide-line-file ../20261202_chess-wch/sources/fide_game4_line.txt --note-out ../../submissions/20261128_chess-no-tiebreak/note_G4_No.txt --csv ../../submissions/20261128_chess-no-tiebreak/no_tiebreak_state_G4.csv --history
```

- `--lichess` 读出的结果要和 `RESULT … results=D,D,D,<X>` 一致；不一致就改用 `--results D,D,D,<X>`。
- 打印 `SEND No` 且没有 `PLACEHOLDERS LEFT`，再按 review_preround.md 第 5 节的清单核对（新颖度、反证、note 扫词），然后做提交前四个检查。提交 3 项：`note_G4_No.txt` + 链接 `https://lichess.org/api/broadcast/qfkdt8mn.pgn` + `no_tiebreak_state_G4.csv`。
- `DO NOT SEND` 就等下一局，命令里的 4 换成下一局号。
- 测试：`python -I -m unittest discover -s tests`，62 个全过（2026-11-28 01:20 UTC）。

## 发送规则（已作废，独立模型时代的旧规则，留作记录）

1. **方向** = 模型中心值 A 在**局后重新抓的** Yes 价的哪一边：A 高于价格交 Yes，低于交 No。
2. **第一次交出的方向锁定**（一个市场只押一个方向）。之后每次运行加 `--locked Yes` 或 `--locked No`，方向相反时脚本打印 DO NOT SEND。
3. 交的条件（沿用兄弟市场预审过的门槛，脚本已实现）：|A − 局后价| ≥ 0.08，并且 A–D 四个变体和 Dirichlet 中位数都在价格同一边。E 只作参照，不进规则；E 落在价格另一边时脚本打印 CAUTION，表示这次的差完全靠等级分差。
4. 和棋局：脚本会打印 WARNING。兄弟市场的预审给和棋局 5.9 分，低于 7.0 线，要重新评审才交。
5. 每次交的必须是新的一局结果。同一组历史数据第二次交，按兄弟市场预审的说法是"同一事实换说法"（D1 ≤ 5），除非 P(Yes) 变动 ≥ 0.25。
6. 分数线、五道关卡、提交前四个检查照 CLAUDE.md。

按现在的价格 0.765 试算（真正交之前要用局后价重算）：

| 第 4 局 | A − 0.765 | 脚本结论 |
|---|---|---|
| Sindarov 胜 | +0.172 | SEND Yes |
| 和 | +0.092 | SEND Yes，带 CAUTION（E 0.762 在价格下方）和 WARNING（和棋） |
| Gukesh 胜 | +0.015 | DO NOT SEND |

## 第 4 局结束后的命令（已作废，用上面"快速发送规则"里的命令）

兄弟目录的 `fast_watch.py --game 4 --prev D,D,D` 打印 `RESULT game=4 … results=D,D,D,<X>` 并写出 `sources/fide_game4_line.txt` 后，在本目录运行：

```
python -I chess_7p5.py --results D,D,D,<X> --yes-live --fide-line-file ../20261202_chess-wch/sources/fide_game4_line.txt --note-out ../../submissions/20261128_chess-no-tiebreak/note_G4.txt --csv ../../submissions/20261128_chess-no-tiebreak/no_tiebreak_model_G4.csv --history
```

- `<X>`：S（Sindarov 胜）、G（Gukesh 胜）、D（和）。也可以用 `--lichess` 代替 `--results`，脚本自己从 Lichess 赛事 PGN 读已结束的各局。
- `--yes-live` 当场从 `competition.delphi.fyi/markets.json` 抓 Yes 价并打印抓取时间。价格要等对局结束后再抓。
- 已经交过一次之后加 `--locked Yes` 或 `--locked No`。
- 提交 3 项：`note_G4.txt` + 链接 `https://lichess.org/api/broadcast/qfkdt8mn.pgn` + CSV。
- 输出里有 `PLACEHOLDERS LEFT` 就不能交。

## 候选事实

1. **每局结果之后的 7–7 概率**（上面的模板）。第一句是历史每盘胜和负率，比分只当输入。方向按发送规则定。新颖度：搜不到别人做过；但比分本身 20 分钟内会被别人交掉，duplicate 风险和兄弟市场一样（预审估计胜负局约 35%，和棋局约 60%）。
2. **"弱的一方领先时，7–7 反而更可能"**：Gukesh 赢一局后才成立，方向 No。只在价格明显上涨时有用。
3. **回测结果本身**：独立模型期望 0.96 场加赛，实际 3 场。这是往 No 方向的事实，和第 1 条方向可能相反，一个市场只押一个方向，所以两条只能选一条。先看第 4 局后的方向再定。
4. 不做：单纯的"7 场里 3 场加赛"计数（很可能就是已被领走的那条）；1.5–1.5 的比分。

## 草稿和附件

- `submissions/20261128_chess-no-tiebreak/TEMPLATE_note.txt`：模板。`=====NOTE=====` 以上是说明，脚本会丢掉；以下是四段（事实和日期、出处、和裁决标准的关系及方向、计算）。花括号里的字段由脚本填。改措辞直接改这个文件，不用动脚本。
- `submissions/20261128_chess-no-tiebreak/PREREVIEW_G4Swin_HYPOTHETICAL_note.txt` 和 `…_model.csv`：按"第 4 局 Sindarov 胜"**假设**生成的样稿（2,3xx 字符），给方法预审用，里面留着 `<FIDE_LINE>` 等占位符，不能交。
- note 长度 2,350–2,420 字符，略超 note-style.md 的 2,000 目标；核心数字都在前 400 字符里。

## 脚本和测试

- `chess_7p5.py`；测试 `tests/test_chess_7p5.py`，运行 `python -I -m unittest discover -s tests`（本目录），37 个测试全过；兄弟目录的 15 个测试也仍然全过（没有改兄弟目录的任何文件）。
- 测试的接口（没和用户确认过）：`parse_results`、`state`（比分，提前结束）、`p_no_tiebreak`、`p_early_finish`、`variants`、`base_rate`、`same_margin_after`、`decide`（发送规则）、`results_from_lichess`、`build_note`。期望值都是手算或比赛记录里的数（例如 6.5–6.5 时 P(Yes) = 18/58；三局全和时手算多项式求和得 0.871；第 4 局 Sindarov 胜手算 0.937）。
- `--yes-live` 和 `--lichess` 走网络，没有单元测试，11-28 00:36 UTC 手动跑通。

## 风险

- **裁决文字的歧义**：Yes 条件写的是"after the conclusion of Game 14"有人 ≥ 7.5。如果比赛提前结束（模型 A 概率 0.57），第 14 局根本不下。Clarifications 写"summed across all completed games up to and including Game 14"，按这句提前结束应判 Yes，本笔记按这个读法。如果 Delphi 另有解释，Yes 的概率要重算。
- **模型偏高**：见回测。交 Yes 时，真实的差可能只有模型算出来的一半。
- 样本小：58 盘，5 场里 4 场是 Carlsen。Gukesh 是卫冕冠军，2710 的等级分可能低估他；如果两人实际接近，E（0.773）才是对的，那就没有差。
- duplicate：别人会在 20 分钟内交比分；历史数据在兄弟市场可能当天也交。
- 历史数据来自 Wikipedia 的转录，不是 FIDE 原件。

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

教训：

## 提交（2026-11-28 01:33 UTC，会话 A）——方向锁 No
- 精简评审（Opus）：7.0（D1 7.5, D2 7, D3 8, D4 3.5, D5 7.5），G1 在填掉 CSV 占位符后过；duplicate 约 30%。评审建议第 4 局前交（新颖度相同，等第 4 局反而风险更高）。按修改 1、2、4 改完（CSV 占位符和内部脚本名；"6/13 打平"挪到 Working 段）。原稿 note_pre_G4_No_v1.txt。
- 发送条件：Yes 0.765485 − 中心 0.640 = +0.125 ≥ 0.10，高于三个拟合上限 0.701；奖池 19.321652 自 18:56 起未降；第 4 局未开始。
- 提交前检查：entry-state canSubmit true、剩 3 次；list 空；limits 本小时剩 4；claim 已登记。
- id f8d33f81-e88b-447c-9747-2b44425c0b06，3 项：note_pre_G4_No.txt（2,446 字符）+ Lichess PGN 链接 + no_tiebreak_state_pre_G4.csv。**以后本市场只交 No。**
