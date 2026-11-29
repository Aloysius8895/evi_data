# 方法预审：第 14 局后有人 ≥ 7.5 分（不用加赛）（0x36f7937d）

评审 2026-11-28 01:00–01:20 UTC（第 1 轮，方法预审，不是对已出结果的评审）。对象：`chess_7p5.py`（复用 `../20261202_chess-wch/chess_prob.py`）、`submissions/20261128_chess-no-tiebreak/TEMPLATE_note.txt`、`PREREVIEW_G4Swin_HYPOTHETICAL_note.txt` + `_model.csv`。前一个评审 agent 没有留下这个文件，本文件从头写。

本评审的计算脚本在 scratchpad（会被清掉，关键数字和数据都抄在下面）：`C:\Users\User\AppData\Local\Temp\claude\5224c2694f8db20e\74ef8f44-858b-43ab-b1f8-da3dfcf953d2\scratchpad\chess7p5\`（indep.py、ext.py、sd_model.py、sd_big.py）。

## 结论

```
结论: REVISE（方法要改：Yes 模板在第 4 局三种结果下都不交；改成押 No 的"追平记录"note，见第 4 节）
加权总分（模板原样，第 4 局 Sindarov 胜情形）: 6.3   (D1 6.5, D2 4, D3 8, D4 7, D5 7.5)
加权总分（改成 No 稿后，第 4 局 Gukesh 胜情形，预计）: 7.2   (D1 7.5, D2 7, D3 8, D4 4, D5 8)
关卡（模板原样）: G1 过 - 数字全部复算一致（见核实清单），但 "since 2013" 的样本把 2006、2012 两场等级分差 ≥ 64 的平局排除在外;
      G2 过 - Lichess PGN 接口可直接读，FIDE 页的原文写进 note 和 CSV，历史数据每行带 Wikipedia permalink;
      G3 过 - 直接算 "14 局后不是 7-7"，并处理了提前结束;
      G4 过 - 只有事实和计算，"It points toward ..." 是规则允许的方向陈述;
      G5 过 - 3 项，约 2,360 字符，CSV 允许，现在早于 12-10 14:00 UTC，本账户在本市场没交过。
```

按评审标准（加权 ≥ 8.0 且 D1 ≥ 7），第 4 局后的任何情形都到不了获奖级。按 CLAUDE.md 的 7.0 线，只有改成 No 稿、并且第 4 局是 Gukesh 胜或和棋、局后价满足第 4 节条件时，才勉强够线。

## 1. 模型方法的核心问题：独立对局模型系统性低估平局，样本起点又漏掉了反例

研究笔记自己做的回测（7 场，期望 0.96 场加赛，实际 3 场，P(≥3)=0.057）我复算一致。把样本往前延到 2000 年（同一类古典制冠军赛，Wikipedia 结果表，本评审逐场读过），问题更明显：

| 年 | 局数制 | 下了 | 高分方 v 低分方（等级分） | 差 | 慢棋终局 | 打平 |
|---|---|---|---|---|---|---|
| 2000 | 16 | 15 | Kasparov 2849 v Kramnik 2772 | 77 | 6.5–8.5 | 否 |
| 2004 | 14 | 14 | Kramnik 2770 v Leko 2741 | 29 | 7–7（卫冕者保留头衔，无加赛） | **是** |
| 2006 | 12 | 12 | Topalov 2813 v Kramnik 2743 | 70 | 6–6（含第 5 局 Kramnik 弃权判负） | **是** |
| 2008 | 12 | 11 | Anand 2783 v Kramnik 2772 | 11 | 6.5–4.5 | 否 |
| 2010 | 12 | 12 | Topalov 2805 v Anand 2787 | 18 | 5.5–6.5 | 否 |
| 2012 | 12 | 12 | Anand 2791 v Gelfand 2727 | 64 | 6–6 | **是** |
| 2013–2024 | | | 同 `wch_2013_2024_classical_games.csv` | | 2016、2018、2023 打平 | |

Wikipedia permalink（revid，2026-11-28 01:05 UTC 用 API 取）：2000 `Classical_World_Chess_Championship_2000` oldid=1375751632；2004 `Classical_World_Chess_Championship_2004` oldid=1366797932；`World_Chess_Championship_2006` oldid=1387671962；2008 oldid=1375750905；2010 oldid=1376789432；2012 oldid=1387809059。各局胜负：2000 Kramnik 胜第 2、10 局；2004 Kramnik 胜 1、14，Leko 胜 5、8；2006 Kramnik 胜 1、2、10，Topalov 胜 5（弃权）、8、9；2008 Anand 胜 3、5、6，Kramnik 胜 10；2010 Topalov 胜 1、8，Anand 胜 2、4、12；2012 Gelfand 胜 7，Anand 胜 8；其余和。（交前研究 agent 要按 permalink 再读一遍，本评审读的是当前版。）

结果（本评审计算）：
- 13 场里 **6 场在规定慢棋局数后打平**（2004、2006、2012、2016、2018、2023）。等级分差 ≥ 50 的 8 场里 3 场打平（2006 差 70、2012 差 64、2016 差 81）。研究用的 "since 2013、差 55–95" 子样本是 1/5，正好漏掉了 2006 和 2012。
- 独立对局模型（差 ≥ 50 用 A，差 < 50 用 E）预计 **1.91 场**打平，实际 6 场，P(≥6) = **0.006**。
- 有人领先时下的 74 盘：**落后方赢 16 盘，领先方赢 10 盘**，和 48。高分方领先时低分方 9 胜、高分方 8 胜（39 盘）；低分方领先时高分方 7 胜、低分方 2 胜（35 盘）。
- 21 次"从平分变成领先"里 14 次后来被追平；去掉在最后一局才取得的领先（2010 第 12 局、2024 第 14 局），**19 次里 14 次被追平**。

按比分状态分开的每盘概率（平分 / 高分方领先 / 低分方领先，各用样本频率；13 场参数：平分 胜 13/86、负 8/86；高分领先 胜 8/39、负 9/39；低分领先 胜 7/35、负 2/35）代替独立模型，P(Yes) 变成：

| 状态 | 独立模型 A | 状态模型 13 场 | 状态模型 差≥50 的 8 场 | 状态模型 去掉 2000 |
|---|---|---|---|---|
| 现在 1.5–1.5，剩 11 局 | 0.871 | **0.640** | 0.701 | 0.596 |
| 第 4 局 Sindarov 胜 2.5–1.5 | 0.937 | **0.697** | 0.827 | 0.670 |
| 第 4 局和 2–2 | 0.857 | **0.630** | 0.684 | 0.585 |
| 第 4 局 Gukesh 胜 1.5–2.5 | 0.780 | **0.627** | 0.662 | 0.552 |
| 第 9 局后平分 | 0.729 | 0.541 | 0.553 | 0.502 |
| 第 12 局后平分 | 0.491 | 0.375 | 0.355 | 0.357 |

状态模型是样本内拟合：13 场回测期望 4.49 场打平（实际 6），仍偏少，但比独立模型接近得多。手算核对：第 12 局后平分、剩 2 局，P(平) = d² + w·l(高分领先) + l·w(低分领先) = 0.6247，P(Yes) = 0.375，和枚举一致。

**回答问题 1**：应该改。独立模型 A 不能当中心，也不能当发送规则的依据。它在第 4 局后会给出"Yes 高于市场"的信号（Sindarov 胜 +0.17、和 +0.09），而状态模型和经验基准率在三种情形下都在当前价 0.765 之下。模板的 Yes 信号几乎全部来自"每盘独立"这个假设，而这个假设在 13 场里以 0.006 的概率被否定。按"一个市场只押一个方向"，第一次交 Yes 会把方向锁错。"只在某些结果下才交"救不了 Yes 方向：三种结果下校准值都低于市场。

本评审独立判断的最终结果：现在 P(Yes) 约 **0.65**（状态模型 0.60–0.70，经验 7/13 = 0.54、差 ≥ 50 时 5/8 = 0.63，独立模型 0.87 给小权重）。

## 2. 第 4 局三种结果：交不交、方向、预计分数

### 2a. 模板原样（Yes 方向，独立模型中心）

| 第 4 局 | 脚本现在的结论（价 0.765） | D1 | D2 | D3 | D4 | D5 | 加权 | 预计判定 | 交不交 |
|---|---|---|---|---|---|---|---|---|---|
| Sindarov 胜 | SEND Yes | 6.5 | 4 | 8 | 7 | 7.5 | **6.3** | accepted 零奖励约 45%，duplicate 约 35% | **不交** |
| 和 | SEND Yes（带 CAUTION、WARNING） | 6 | 3 | 8 | 6.5 | 7.5 | **5.9** | accepted 零奖励或 duplicate | **不交** |
| Gukesh 胜 | DO NOT SEND | 6 | 3 | 8 | 6 | 7.5 | 5.7 | — | 不交 |

理由：D2 低，因为它把 forecaster 推向一个被历史记录否定的数（推得越多越错）；D5 扣分，因为最关键的反证（3/7 打平）放在最后一句 "Limitation" 里。

### 2b. 改成 No 稿（第 4 节模板），状态模型作中心

| 第 4 局 | 状态模型中心（三个变体范围） | 预计局后价 | 交的条件 | D1 | D2 | D3 | D4 | D5 | 加权 | 预计判定 |
|---|---|---|---|---|---|---|---|---|---|---|
| Gukesh 胜 | 0.627（0.552–0.662） | 0.77–0.80 | 局后价 ≥ 0.73，且高于三个变体 | 7.5 | 7 | 8 | 4 | 8 | **7.2** | accepted 小额奖励约 40%，零奖励约 30%，duplicate 约 30% |
| 和 | 0.630（0.585–0.684） | 0.73–0.76 | 局后价 ≥ 0.73，且高于三个变体 | 7.5 | 6.5 | 8 | 3.5 | 8 | **7.0** | 同上，小额奖励的机会略低 |
| Sindarov 胜 | 0.697（0.670–0.827） | 0.83–0.88 | 局后价 ≥ 0.85 才考虑 | 7.5 | 6 | 8 | 3 | 8 | **6.8** | 不交，等下一个状态 |

分数理由：
- **D1 7.5**：搜不到任何人按局统计过"领先被追平"或"有人领先时落后方胜多少"；2000–2012 段也没人和本赛连起来。不到 8，因为"历届哪几场打到加赛"在 Wikipedia 上直接能看到，而且本市场 11-27 18:39–18:56 那笔 0.68 很可能就是加赛基准率或 1.5–1.5 比分（那段时间没有棋局结束）。所以 note 第一句必须是追平记录，不能是"几场打到加赛"。第 4 局比分 20 分钟内一定被别人交掉，只能作为输入。D1 封顶规则不适用：核心数据是逐局历史结果表，不是新闻稿。
- **D2**：市场 0.77 大约等于"两人一样强、每盘独立"（参照 E 0.773）。状态模型把它拉到 0.63 左右，约 −0.14，是实在的推动；Gukesh 胜后"出了胜负局所以不会打平"的直觉可能把价格推高，差更大，所以 Gukesh 胜情形 D2 最高。
- **D3 8**：note 写出 6 场平局的年份和比分、追平次数；CSV 每行带 permalink；当前比分用 Lichess PGN。
- **D4 3–4**：本评审判断三种情形下最终 Yes 都更可能（0.63–0.75），所以 No 方向证据和最终结果一致的概率只有 0.25–0.4。这是这个市场的结构性弱点：证据对的是"价格太高"，不是"结果是 No"。结算奖励只给方向对的证据，No 稿结算拿钱的机会约 35%。
- **D5 8**：四段，计算可复现。

**方向建议**：本市场锁 **No**，不交 Yes 模板。发送时点按优先顺序：(1) 第 4 局 Gukesh 胜；(2) 第 4 局和、局后价仍 ≥ 0.73；(3) Sindarov 胜就等下一个满足第 5 节第 4 步的状态。越接近平分、越往后，D4 越高（第 9 局后平分 P(Yes) 约 0.54，第 12 局后平分约 0.37），但被别人抢先交基准率的风险也越大。

## 3. 模板措辞、格式、链接、"第 14 局后"的解读

- 字符数：样稿 2,361，模板 3,048（含说明），都远低于 8,000。超过 note-style 的 2,000 目标，可以接受。
- 措辞：没有对 judge 说话，没有 should/clearly/mispriced。"It points toward ..." 合规。
- 链接：`https://lichess.org/api/broadcast/qfkdt8mn.pgn` 本评审 01:05 UTC 用 curl 读到第 1–3 局 Result "1/2-1/2"、WhiteElo/BlackElo 2782/2710、第 4 局 "*"；赛事 JSON 第 4 局 startsAt = 1795874400000（2026-11-28 14:00 UTC）。FIDE 的 game 页和 regulations 页是 JS 渲染，judge 未必打得开，所以原文要写进 note（模板已这么做）。List_of_World_Chess_Championships 页约 195k 字符，judge 读不到后半，不要当链接。
- "Game 14 结束后"的解读：规则页第 70 行原文 "The first player to 7½ points wins the match, and play stops the moment that score is reached — a match can therefore end before game fourteen."；第 90 行 "If the score is 7–7 after fourteen games, the title is decided the same day by tie-break games"。裁决标准 Clarifications 写 "summed across all completed games up to and including Game 14"。提前结束按 Yes 判是最自然的读法（题目写 "making tiebreaks unnecessary"）。模板 Relevance 段推理正确；建议把 regulations 第 70 行原句和这句 Clarification 原文直接引出来，代替现在的转述。剩余风险约 3–5%（提前结束时 Delphi 另作解释）。
- 样本描述："In the five World Championship matches since 2013 ..." 句子本身属实，但它是会误导的子样本（漏 2006、2012）。No 稿用 13 场全样本，并写明 2006 含弃权局、2004 平局没有加赛（卫冕者保留）。

## 4. 必须修改（主会话或研究 agent 做）

1. **发送规则**：中心改为"状态模型 13 场"，变体为"差 ≥ 50 的 8 场"和"去掉 2000"。交 No 的条件：局后价 − 中心 ≥ 0.10，且局后价高于三个变体。独立模型只作对照写进 note（"每盘独立时为 x，但它在 13 场里预计 1.91 场打平、实际 6 场"）。脚本固定 `--locked No`，Yes 永远 DO NOT SEND。
2. **历史数据**：把 2000、2004、2006、2008、2010、2012 六场按第 1 节的逐局结果补进一个新 CSV（放本目录 sources/，不改兄弟目录的文件），每行带 permalink；2006 第 5 局标 forfeit。
3. **新函数和测试**（engineering/tdd）：状态模型枚举，手算用例：第 12 局后平分剩 2 局，13 场参数下 P(Yes) = 0.3753；1.5–1.5 剩 11 局 = 0.640。回测：独立模型 13 场期望 1.91、P(≥6) = 0.0062；追平 14/19；有人领先时落后方 16 胜、领先方 10 胜（74 盘）。
4. **新 note 模板（No）**，四段，第一句是追平记录。示例（Gukesh 胜情形，数字交前用脚本重算）：
   > In the 13 classical World Championship title matches from 2000 to 2024, a player took a one-point lead with games still to play 19 times, and 14 of those leads were later levelled; in the 74 games played while one player led, the trailing player won 16 and the leader 10 (Wikipedia results tables, permalink per game in the attached CSV). 6 of the 13 matches finished level after the scheduled classical games (2004 7-7, 2006 6-6, 2012 6-6, 2016 6-6, 2018 6-6, 2023 7-7), including 3 of the 8 with a rating gap of 50 or more (2006, 2012, 2016). After Game 4 (2026-11-28) Gukesh leads Sindarov 2.5-1.5 with Games 5-14 to play.
   >
   > Source: Lichess relay of the official FIDE feed (score, ratings), worldchampionship.fide.com/regulations quote, Wikipedia permalinks.
   >
   > Relevance: "No, tiebreaks required" wins if neither player has 7.5 after Game 14, which over 14 games is a 7-7 score. It points toward "No, tiebreaks required".
   >
   > Working: per-game win/draw/loss frequencies by score state from the same 160 games (level / higher-rated ahead / lower-rated ahead) give P(7-7 after Game 14) = 0.373 from 1.5-2.5 (two other samples: 0.338-0.448). Treating games as independent with the 2013-2024 rates gives 0.220, but that assumption expects 1.91 level finishes in the 13 matches against 6 observed (probability of 6 or more: 0.006).
5. **links[]** 只放 Lichess PGN；files 放新 CSV；历史 permalink 在 CSV 里，6 场平局的年份和比分写进 note。
6. 交之前先读本市场 `list --market`，确认本账户没交过；交后在 notes.md 写明"方向锁 No"。

## 5. 触发时的快速核对清单（第 4 局及以后每局，目标 10 分钟）

前提：第 4 节 1–5 已做完、测试全过。没做完就不交（Yes 模板原样任何情形都不交）。

1. **结果**：Lichess PGN Round "N.1" 的 Result；赛事 JSON 的 finishedAt；FIDE gameN 页渲染后读 "Round N · … · 结果" 原文（`dephi_agent/.venv/Scripts/scrapling.exe fetch … --ai-targeted`），三者一致。偶数局 Gukesh 执白，别把 0-1 读反。
2. **比分**：逐局字母（S/G/D）和第 1 步对一遍，算出当前比分。若有人已到 7.5，或已过 2026-12-10 14:00 UTC，停。
3. **局后价**：对局结束后再抓 Yes 价（`fetch_markets.py` 或 `--yes-live`），记下抓取时间。
4. **发送规则**：状态模型中心和两个变体；局后价 − 中心 ≥ 0.10，且局后价高于三个变体 → 可交 No；否则不交，等下一局。Sindarov 领先 1 分时一般不满足（差 ≥ 50 变体约 0.83），不要放宽。
5. **新颖度**：entry-state 或 `tracking/pots.csv` 看局后奖池有没有降（降了说明比分被领走，不影响追平记录这条，记下即可）；在 `known_facts.md`、`github_intel.md` 搜 tiebreak / level / comeback / 追平。发现有人交过同类追平统计，DROP。
6. **反证**：同一来源有没有更正（FIDE 改判、Lichess 结果改动、规则页改动）；Wikipedia 2026 页的比分和第 1 步一致。
7. **note**：没有 `<…>` 占位符；note 里每个数字和脚本输出、CSV 一致；字符 < 8,000；扫词 judge / should / please / clearly / mispriced / we believe；方向句是 "No, tiebreaks required"；regulations 第 70 行原文在 note 里。
8. **CSV**：前 20 行有 2026 各局结果和出处、FIDE 原文行和读取时间、规则行；13 场每局都有 permalink；状态模型表和独立模型对照都在。
9. **提交**：3 项（note + Lichess PGN 链接 + CSV），早于 2026-12-10 14:00 UTC；按 CLAUDE.md 依次跑 entry-state、list --market、limits、claim。
10. **分数线**：只有第 2b 表里"交"的情形、条件都满足、加权 ≥ 7.0 时交（12-03 / 12-06 / 12-09 的后备规则另看）。精简评审引用本文件。本文件的分数以"局后价落在预计范围"为前提，价格明显不同时重新打 D2；第 6 局以后的状态（尤其平分）要重算 D4。

## 核实清单（样稿 PREREVIEW_G4Swin_HYPOTHETICAL_note.txt）

- "+14 =40 -4 in 58 classical games (win 0.241, draw 0.690, loss 0.069)" — 已核实（14/58、40/58、4/58；逐场计数见兄弟预审，本评审用这组数复算模型一致）。
- "Sindarov leads Gukesh by 72 (2782 v 2710, official broadcast PGN)" — 已核实（Lichess PGN，01:05 UTC）。
- "Game 4 (played 2026-11-28; Sindarov 2.5 - 1.5 Gukesh)" — 未核实（假设情形，对局 14:00 UTC 才开始）。
- "P(7-7) = 0.063, P(Yes) = 0.937" — 已核实（独立枚举 0.9370）。
- "four variants 0.900-0.964"、"colour-split 0.938"、"all 7 matches 0.900"、"Elo 0.602 / draw share 0.714: 0.964"、"equal rates 0.143: 0.802" — 已核实（独立枚举 B 0.9380、C 0.8999、D 0.9645、E 0.8015；1/(1+10^(−72/400)) = 0.6022；60/84 = 0.714）。
- "Dirichlet 90% 0.84-0.98" — 未独立复算（脚本输出 0.8448/0.9804，seed 1；不影响结论）。
- "Date tag reads 2026.11.11 on every game" — 已核实（Lichess PGN）。
- "tour JSON gives the Game 4 start as 2026-11-28 14:00 UTC" — 已核实（startsAt 1795874400000）。
- "<FINISHED_UTC>"、"<FIDE_LINE>"、"<READ_UTC>" — 占位符，未核实。
- "regulations: first player to 7.5 wins and play stops" — 已核实（`sources/fide_regulations_20261128T0031Z.md` 第 70 行）。
- "3 of the 7 matches finished level (2016, 2018, 2023), 1 of the 5 with a 55-95 gap (2016)" — 已核实；但见第 1 节：13 场里是 6 场，差 ≥ 50 的 8 场里 3 场。
- "game-weighted mean gap 74" — 已核实（兄弟预审：73.9）。
- 回测 "期望 0.96 场，实际 3 场，P(≥3) 0.057" — 已核实（0.963、0.0573）。
- 本评审新加的数字（6/13、3/8、1.91、0.006、16 对 10、14/19、状态模型各值）— 本评审算出，数据来自 Wikipedia 当前版和兄弟目录 CSV；交前研究 agent 按 permalink 重读一遍并写测试。

## 新颖度和反证

- 搜索："how often world chess championship match tiebreak classical level history Gukesh Sindarov 2026"；"world chess championship history trailing player equalised lead comeback statistics"；俄文 "Синдаров Гукеш матч за звание чемпиона мира тай-брейк прогноз"；"Gukesh Sindarov world championship game 3 draw 1.5-1.5 decisive match prediction"。结果只有专家对整场胜负的看法（Nepomniachtchi 65:35、Artemiev 60:40 看好 Sindarov，zamin.uz）、零散的"著名逆转"博客，没有按局统计的追平数据，也没有"14 局后打平"的概率。搜索索引里还没有 2026 对局的报道。
- 反证：没找到规则改动、赛程改动或等级分更正。和 No 方向相反的考虑：专家普遍看好 Sindarov 赢整场、等级分高 72，这些支持 Yes，所以 D4 给低分；状态模型是样本内拟合（160 盘，三种状态各 35–86 盘），数值不稳，所以用三个变体夹范围。
- 本市场 0.68 那笔领奖的事实未知（11-27 18:39–18:56 UTC，没有棋局在这段时间结束）。候选：1.5–1.5 比分、历届加赛次数。两者都不作 No 稿的第一句。
