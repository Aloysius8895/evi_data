# 方法预审（evidence-reviewer，有条件，2026-11-26 约 17:30 UTC）

结论：REVISE（模板现状 6.9：D1 7, D2 7, D3 7, D4 6, D5 7）。改完后只有 **R1a-1** 是 PASS-if-filled；R2 临界；R1b 删掉；R3、R4 达不到获奖级。

## 关卡
- G1 不过：YES1 写 "this Prime Minister last invoked 49.3 on a budget bill on 20 Jan 2026"，实际最后一次是 2026-01-30（最终读）；NO3 把有争议的宪法第 45 条第 4 款解释写成事实。
- G2 有条件过：AN 页面 200 可读；legifrance 403，不能当链接；feuille verte 固定 URL 内容会被覆盖，必须附副本。
- G3 过；G4 过；G5 有条件过：模板没定死 3 项（NO1、NO2 正文各有 2–3 个 URL）。截止 2026-12-10T23:59:59Z。

## 条件分（必须修改做完后）
| 情形 | 总分 | 结论 |
|---|---|---|
| R1a-1：12-01 新议程第一次排 PLFSS 新一读在 12-14 或以后，PDF 出现 2 小时内、媒体写出日期前交 No | 8.45 | PASS-if |
| 同上，媒体已写出日期或奖池已降 | 7.75 | 不交 |
| R1a-2：议程到最后都没排 PLFSS | 7.9 | 临界，默认不交（政府可按宪法 48-3 随时加排），除非同时有官方记录写明走 ordonnance 或撤回 |
| R1b：新一读 12-09 到 12-11 才开始，交 No | 6.4 | 删掉 |
| R1c：12-07/12-08 开始；补：12-03/12-04 开始 | — | 不交 |
| R2：部长会议审议 49.3 或总理府公告，原文在通讯社前截到 | 8.0 | 临界（必须官方原文截图带 URL 和 UTC，且早于报道） |
| R2 原文晚于新闻 30 分钟以上 | 7.25 | 不交 |
| R3：档案页出现 49.3 | 8.3 但 D1 ≤ 6 | 不算获奖级 |
| R4：新一读全文表决、没用 49.3 | 7.65 | 不算获奖级 |

动用 49.3 后交 Yes：就是裁决事件本身，AFP/LCP 几分钟内报，D1 最多 6，多半 duplicate。按标准达不到获奖级。

## 已核实（摘要）
PLFSS 2027 n° 3211（10-01 递交）；AN 10-23 否决 T.A. n° 358；参议院 11-18 通过 T.A. n° 33；CMP 报告 n° 194、文本 n° 195（参议院编号），"Commission mixte paritaire (désaccord)" 只在 senat.fr；社会事务委员会新一读 11-30 至 12-02 各场；feuille verte 主席会议 11-24 RECTIFIÉE（CreationDate D:20261125180719+01'00'，10 页），PLFSS 只出现一次（12-01 "Évent., CMP"），12-07 到 12-11 逐日没有 PLFSS 新一读，议程排到 12-18；PLF 2026 和 PLFSS 2026 的时间线；宪法 49-3、45-4、47-1-3 原文。
不成立：YES1 "last invoked … 20 Jan 2026"；NO2 "7 days in both precedents" 推论误导（PLFSS 2026 没用 49.3；Borne 2022-11-21 新一读开场约 3 小时后就用）；NO3 "no such text exists" 有争议（Public Sénat 2025-12-08，Morel 对 Mulier）。

## 新颖度
- known_facts.md 推断已领奖的是"参议院 11-18 通过 + CMP 11-26 失败"，奖池自 11-26 15:27 起一直 17.470555。12-01 议程和 49.3 不重合，但 note 不要把 CMP 失败当核心。
- 没找到任何报道写明 2027 年新一读全会日期；议程目前是一手记录才有的信息。主席会议当天 LCP、Public Sénat 几小时内会报，**新颖窗口约 2 小时**。
- forecaster 肯定有：Public Sénat 2026-09-17 Lecornu "ni 49.3, ni ordonnances … il y aura un vote"。

## 反证
1. R1b 的滞后推论站不住（Borne 2022 当天就用）。
2. 最终读可以紧跟参议院新一读（2022：参议院 11-29 否决，AN 11-30 用 49.3；2026：参议院 01-29，AN 01-30）。R4 还要看参议院议程。
3. 第 45 条第 4 款解释有争议。
4. 议程会变（宪法 48-3，feuille verte 会再出 RECTIFIÉE）。
5. Lecornu 2025 年也承诺过不用，后来在 PLF 2026 上用了。
方向：现在没有优势，评审估 Yes 约 40–45%；R1a-1 出现时约 5–8%；新一读 12-07 开始约 55%。

## 脚本问题
1. **严重**：feuille verte 用 layout 提取会把 "SOIR" 栏和日期标签插进条目，PLFSS 可能漏报 → 错误的 No（实测 "France-Inde - Suite odj de l'après-midi. éviter …"）。
2. 轮询太晚：主席会议周二上午，PDF 常在中午到下午出。
3. 档案页滞后；不检查 49.3 那一行日期是否晚于 11-28。
4. NL_VOTED 也会匹配参议院新一读行（发送前人工核对哪一院）。
5. 每次存约 0.5 MB。
6. .venv 没有 pypdf，用 anaconda python。

## 必须修改
1. feuille verte 用 plain 和 layout 两种模式都跑，宽松搜 `s[ée]curit[ée]\s+sociale`、`PLFSS`、`Nlle lect|nouvelle lecture`，命中都打印；加交叉核对源 https://www.assemblee-nationale.fr/dyn/seance-publique/textes-inscrits-ordre-du-jour 。没有人工逐页看过 PDF 第 5–8 页，一律不交 No。
2. R1a 从 12-01 10:30 UTC 起每 15 分钟，以 PDF 表头变成 "mardi 1er décembre 2026" 或 textes-inscrits 变化触发；同时看 11-24 版有没有再出 RECTIFIÉE。
3. 删 R1b；新一读 12-03/12-04 开始按 R1c 不交。
4. R1a-2 默认不交，除非同时有官方记录写明走 ordonnance 或撤回。
5. YES1 删掉 "last invoked … 20 Jan 2026"，或改成 "on the 2026 finance bill on 20, 23 and 30 Jan 2026"；正文只留官方公告法语原文、英译、URL、UTC 时间和截图。
6. NO3 删掉第 45-4 条 "no such text exists"（或写成有争议）；触发加"参议院 12-11 前没排 PLFSS 新一读"；表决必须是全文表决（"sur l'ensemble"，T.A. 行）。
7. R3、R4 写明达不到获奖级。主会话决定：**R3、R4 不交**（不申请"抢速度例外"）。
8. 定死 3 项：NO1 = note + links[] feuille-verte.pdf URL + 节选 PDF（第 1 页表头加 12-07 到 12-11 那几页）；AN 档案和 senat.fr 只在正文提，"disagreement" 出处改成 senat.fr 原文，写明 n° 194 是参议院 2026-2027 编号；不用 legifrance。
9. NO1 Working 逐日引用 feuille verte 法语原文条目，每天附一句英文；写 PDF CreationDate 和读取时间 UTC；不写 PDF 元数据里的作者姓名。
10. 脚本只在内容 hash 变化时存盘；每次打印 PDF CreationDate。

## 发送前检查清单（10 分钟内）
1. 早于 2026-12-10T23:59:59Z；entry-state、list --market（没交过反方向）、limits、claim，记进 notes.md。
2. 奖池：信号出现后降过就不交。
3. 新颖度：搜 "PLFSS 2027 nouvelle lecture"（LCP、Public Sénat、AFP）；已有报道写出新一读日期（R1a）或 49.3 决定（R2）就不交；PDF 或页面更新超过 2 小时也不交。
4. R1a：表头 "Conférence des présidents du mardi 1er décembre 2026"（或更新），记 CreationDate；人工逐页读 12-07 到 12-11 每个条目并和 textes-inscrits 一致；宽松搜索都没命中 12-11 前的日期；PLFSS 第一次出现在 12-14 或以后。
5. R2：原文明确是 2027 PLFSS（不是 PLF），日期晚于 2026-11-28T00:00Z；截图带 URL 和 UTC；巴黎时间换 UTC（12 月 UTC+1）。
6. 存档：PDF 或页面副本 retrieved<时间>，节选 PDF 生成好。
7. note：没有残留 "<" 或 "["；≤ 2,000 字符；第一句是记录本身加日期；法语原句后跟英译；不写 "likely"、"this confirms"；正好 3 项。
8. 方向和本账户在这个市场交过的一致；走精简评审，引用本预审；过了就交，result --wait，结果写进 notes.md 和 review-calibration.md。

评审 live 副本（11-26 17:04 UTC）在 scratchpad 的 `fr493/`。
