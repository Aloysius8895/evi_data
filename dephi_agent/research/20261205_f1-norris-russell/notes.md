# F1 Norris vs Russell（会话 A）

研究 agent 2026-11-28 01:30–01:45 UTC。原始资料在 `sources/`。

## 市场信息（摘自 tracking/.markets_poll.json）

- 问题：Will Lando Norris finish ahead of George Russell in the 2026 F1 drivers' standings on formula1.com after the Dec 6 Abu Dhabi GP?
- 地址：0xf4a6ea6e9a424efaaaf97fa7d8cd332ae7306994
- 类别 / tier：niche_communities / B，wave 2
- 证据截止 (evidenceCutoffAt)：2026-12-05T13:00:00Z；closesAt 2026-12-06T12:30Z
- yes 赔率：0.605（poll 时）
- 唯一裁决来源：https://www.formula1.com/en/results/2026/drivers
- 裁决标准原文：

> Resolution criteria:
> - "Yes, Norris ahead": Wins if, in the 2026 F1 Drivers' Championship standings published on formula1.com after the Abu Dhabi Grand Prix concludes strictly after 2026-11-27T16:11:38.260Z and at or before 2026-12-06T20:30:00.000Z, Lando Norris holds a higher championship position (i.e. more points, or equal points but ranked above by the official F1 tie-breaking rules) than George Russell.
> - "No, Russell ahead or equal": Wins if, in the 2026 F1 Drivers' Championship standings published on formula1.com after the Abu Dhabi Grand Prix concludes strictly after 2026-11-27T16:11:38.260Z and at or before 2026-12-06T20:30:00.000Z, George Russell holds a higher championship position than Norris, or both drivers are ranked equally by the official F1 tie-breaking rules.
>
> Clarifications:
> - Championship position is determined by the final points total and, in the event of a tie, by the official FIA Formula One tie-breaking rules (most wins, then most second places, etc.) as reflected in the standings published on formula1.com after the Abu Dhabi Grand Prix.

## 提交前检查

- [x] `entry-state`（2026-11-28 01:3x UTC）：canSubmit true，remainingOnMarket 3，judgement pot 剩 18.576863 USDC（20 里已付 1.42；pot_drops.csv 记到 Tictac 0.92，11-27 18:56–19:13）。standing standard，strikes 0。
- [ ] `list --market`、`limits`、`claim`：交之前再跑（本 agent 不交）。

## 现状（formula1.com，2026-11-28 01:30 UTC 读取，`sources/drivers_20261128.html`）

| 名次 | 车手 | 积分 |
|---|---|---|
| 4 | George Russell | 264 |
| 5 | Lando Norris | 264 |

- 已完赛 21 站 GP（到 Las Vegas 11-21），6 站冲刺（中国、迈阿密、加拿大、英国、荷兰、新加坡）。逐站核对：GP 积分 Norris 231 / Russell 230，冲刺 33 / 34，合计 264 / 264，和榜单一致（`sources/season/`，`sources/season_h2h.csv`）。
- 剩 2 站：卡塔尔（11-27–29，标准赛制，FIA Doc 3 "FORMAT Standard"）和阿布扎比（12-04–06，日程里没有冲刺）。每站最多 25 分，2026 没有最快圈分（拉斯维加斯成绩表 P1=25，无 +1）。
- 同分规则：FIA 2026 Section A Art. A2.1.4.c："the holder of the greatest number of first places in a race"，然后第二名次数……（`sources/fia_2026_sectionA_iss02.txt`）。只算正赛。
- 正赛 countback：胜场 3–3（Russell 澳大利亚/奥地利/阿塞拜疆；Norris 匈牙利/荷兰/巴西），第二名 Russell 4（中国/巴塞罗那/英国/意大利）、Norris 2（迈阿密/拉斯维加斯）。所以现在同分时 Russell 排前面，榜单也把 Russell 放第 4。

**新颖度判断**：上面这些全是 Tictac 领奖（11-27 18:56）时已存在的"最显眼现状"，按 D1 封顶规则不能当核心事实交。

## 候选事实

1. **卡塔尔正赛成绩（11-29 16:00–18:00 UTC）**：Tictac 领奖后才出现的新记录，决定性最强。赛后两人分差 G，阿布扎比只剩 25 分。方向取决于结果。模板 `submissions/20261128_f1-norris-russell/template_qatar_race.txt`，计算用 `after_session.py <NOR名次> <RUS名次>`（会输出"Russell 第 k 名时 Norris 最差要第几"表和 P(Yes)）。**主打这一条，结果一出几分钟内交。**
2. **卡塔尔排位（11-28 18:00–19:00 UTC）**：新记录，但只是发车位。2026 年两人谁发车在前、谁完赛在前，21 站里 17 站一致（`season_h2h.csv` 算出）。只在差距大（≥4 位或一人 Q1/Q2 出局）而且和我们要押的方向一致时才交。一个市场只押一个方向，排位那条可能和正赛方向相反，所以宁可不交。
3. **PU 罚退**：FIA 卡塔尔 Doc 8（11-27 12:30 当地，09:37 UTC 发布，早于开市）给出到卡塔尔前的用量：

| 元件 | 2026 上限（B8.2.2 + B8.2.3 的 +1） | Norris | Russell |
|---|---|---|---|
| ICE | 4 | 4 | 6 |
| TC | 4 | 4 | 5 |
| EXH | 4 | 4 | 5 |
| MGU-K | 3 | 2 | 4 |
| ES | 3 | 3 | 4 |
| PU-CE | 3 | 4 | 4 |
| PU-ANC | 6 | 6 | 6 |

   两人除 Norris 的 MGU-K 外都没有余量，再换任何元件都罚：B8.2.8 规定某类第一次超限罚 10 位，之后每次 5 位。Norris 在 ICE/TC/EXH/ES/ANC 上换就是第一次超限，罚 10 位；Russell 除 ANC 外都已超过，罚 5 位。今年 Russell 新加坡罚 60 位（P19 起步，P9 完赛）、巴西罚 5 位；Norris 比利时罚 10 位。这份文件本身早于开市，方向不明，**不交**。只在卡塔尔周六/周日或阿布扎比周四/周五出现"Car 1 / Car 63 新元件或罚退"文件时才交（模板 `template_pu_penalty.txt`）。
4. **我们自己的重抽样（未公开的计算）**：把两人 2026 年 21 站 GP 的成绩当作每站可能的结果来重抽，算剩下两站 P(Yes)：全季同站配对 0.515；只用最近 8 站 0.766；两人独立抽 0.481。最近 8 站（西班牙 9-13 起）Norris 得 92 分对 Russell 63 分，8 站里 7 站完赛在前。这是对开市前已有数据的计算，按 D1 封顶规则算 duplicate 风险高，**单独不交**；放进第 1 条当计算部分。
5. 卡塔尔 FP1/FP2（11-27 13:30、17:00 UTC）：两次练习都是 Russell P2、Norris P4/P3，差 0.34–0.32 秒。练习圈速弱，FP2 分类 FIA 18:32 UTC 发布，在 Tictac 领奖窗口之前，不交。

## 观察计划（所有时间 UTC）

| 时间 | 场次 | 看哪里 | 动作 |
|---|---|---|---|
| 11-28 14:30–15:30 | 卡塔尔 FP3 | `…/races/1301/qatar/practice/3` | 只记录 |
| 11-28 18:00–19:00 | 卡塔尔排位 | `…/1301/qatar/qualifying`；FIA Qatar 事件页 "Qualifying Classification" | 按候选 2 的条件决定交不交 |
| 11-28 晚 – 11-29 15:00 | 罚退/新元件 | FIA Qatar 事件页；`…/1301/qatar/starting-grid` 的 Note | Car 1/63 有罚就用模板 3 |
| **11-29 16:00–18:00** | **卡塔尔正赛** | `…/1301/qatar/race-result`、`/en/results/2026/drivers`；FIA "Race Classification"、赛后处罚 | **用模板 1，几分钟内交** |
| 12-04 09:30–10:30 | 阿布扎比 FP1 | `…/1302/abu-dhabi/practice/1`；FIA "Abu%20Dhabi%20Grand%20Prix" 事件页（周四会出 PU 用量 Doc） | 看 PU 用量和罚退 |
| 12-04 13:00–14:00 | 阿布扎比 FP2 | `…/1302/abu-dhabi/practice/2` | 只记录 |
| 12-05 10:30–11:30 | 阿布扎比 FP3 | `…/1302/abu-dhabi/practice/3` | 截止前最后一个场次；排位 14:00 UTC 在截止之后 |

- formula1.com 前缀：`https://www.formula1.com/en/results/2026/races/`。
- FIA 事件页：`https://www.fia.com/documents/championships/fia-formula-one-world-championship-14/season/season-2026-2072/event/Qatar%20Grand%20Prix`（阿布扎比把事件名换成 `Abu%20Dhabi%20Grand%20Prix`）。robots.txt 要求 Crawl-delay 10，轮询间隔 ≥ 60 秒。
- 一次性检查脚本：`python -I watch.py qatar`（或 `abu-dhabi`）。结果一贴出就打印 READY 行，FIA 有 PU、分类或 Car 1/63 相关文件就打印 FIADOC 行；状态存在 `sources/watch_state_<event>.json`。正赛期间每 1–2 分钟跑一次。

## 选定提交

还没有。现在能交的都是开市前已有的信息。第一份要交的是卡塔尔正赛（模板 1），附 `season_h2h.csv` 和 `after_qatar_<n>_<r>.csv`，交之前过 evidence-reviewer。

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

## 主会话安排（2026-11-28 02:00 UTC，会话 A）
- 现在不交：现状（264 平分、Russell 按 countback 在前、剩卡塔尔和阿布扎比）都在 Tictac 11-27 领奖前就有，D1 封顶 6。
- 后台循环：平时每 30 分钟、11-29 17:15 UTC 起每 90 秒跑 `watch.py qatar`（日志 watch_qatar.log），卡塔尔正赛结果一出就通知主会话。主会话随即跑 `after_session.py <NOR 名次> <RUS 名次>`，填 `submissions/20261128_f1-norris-russell/template_qatar_race.txt`，送 evidence-reviewer 精简评审，达标就交（方向取结果指向的一边，第一次交锁定）。
- 排位赛（11-28 18:00 UTC）只记录，按笔记规则只有差距大且与之后方向一致时才考虑。

## 自动提交（2026-11-29 建好，30 个测试通过，演练 AUTO_DRY_RUN ok）
启动命令（定时任务 11-29 23:23 本机 = 15:23 UTC 执行，后台）：
`cd "c:/maven/Trading/Evidence Mining/dephi_agent/research/20261205_f1-norris-russell" && python -I auto_f1.py 2>&1 | tee -a auto_f1_qatar.log`
每 75 秒轮询，21:00Z 停。结果出现后等 2 分钟（2026-11-29 从 10 分钟改短：排位赛有人比 FIA 文件早 9 分钟交），P(Yes) 三池平均 ≥ 0.60 交 Yes、≤ 0.40 交 No，之间不交；1 号或 63 号车被传唤/调查、结果变动、积分榜对不上都中止，转人工。启动前停掉旧的 watch_qatar 循环。
