# PNOG 方法预审（evidence-reviewer，有条件，2026-11-26 约 17:00 UTC）

决定性记录还没出来：卫生委员会 69. Sitzung（12-09）的议程，和第 50 周全会议程。16:44 UTC 跑脚本：第 50、51 周 JSON 都是空的，SIGNAL=WAIT。

结论: REVISE（模板和脚本现状）。改完"必须修改"后，条件分表里标 PASS-if 的情形可以直接交，不用再等第二轮评审。
现状分 6.85（D1 7, D2 8, D3 5, D4 7, D5 7）。

## 关卡
- **G1 不过**：Working 句 "In the 25 … bills whose committee report dates the final committee session, … followed 1-2 days later" 不成立（漏了 20/12149、21/4991 两份；21/9225 结束审议后没有表决；20/1353 是二读被否决，没有三读）。模板里 "session X on <日期>" 会把发布日期和会议日期拼在一起。
- **G2 不过**：委员会议程 PDF 链接 200，但通用抓取器解不出正文（压缩流）；必须附 PDF 副本，现在只附了 CSV。
- G3 过（窗口 2026-11-24T09:54:30Z 到 2026-12-11T22:00Z，12 月两个会议周）；G4 过；G5 有条件过（Y3 要把附件换成议程 PDF）。

## 核实要点
1. 会议周 "Dezember 07.12. - 11.12.2026 14.12. - 18.12.2026"：已核实。
2. CSV 里 18 部隔 1 天、7 部隔 2 天：已核实，另抽查 7 行一致。
3. 补上漏掉的 20/12149（"115. Sitzung am 3. Juli" 2024 → 07-04）和 21/4991（25.03.2026 → 26.03.2026）后：已表决 27/27，20 部隔 1 天、7 部隔 2 天。
4. **反例 21/9225**："in seiner 64. Sitzung am 11. November 2026 … fortgesetzt und abgeschlossen"，DIP 截至 2026-11-16 状态 "Beschlussempfehlung liegt vor"，没有全会表决。样本有幸存者偏差。
5. 70. Sitzung 12-09 16:00 是听证（"Öffentliche Anhörung"，RSS pubDate 25 Nov 2026 12:46:18 GMT）。
6. 结束审议的写法还有变体 "Fortsetzung der Beratung und Abschluss"（17. Sitzung 05.11.2025 BEEP、IGV），脚本漏了。
7. DIP 340168：一读 2026-11-05，21/9361 Unterrichtung 11-24，"zustimmungsbeduerftigkeit: Nein"：已核实。
8. GKV-BSSG 委员会 07-08 → 表决 07-10；KHAG、ApoVWG 以 Zusatzpunkt 进全会：已核实。

## 信号到结果的推断
- **KHAG 直接反例**：29. Sitzung（25.02.2026）议程写 "Fortsetzung und Abschluss der Beratung … Voten angefordert für den: 25.02.2026"，Kurzprotokoll："die Tagesordnungspunkte 1a, 1b und 1c abgesetzt worden seien"；dpa 2026-02-24："Doch die Union sagt die Abstimmung ab"。04.03 结束，06.03 以 ZP 7 表决，推迟一个会议周。撤下是开会当天宣布的，委员会没发 Änderungsmitteilung，脚本看不到。
- WP21 主审政府法案"议程列了 Abschluss"：当周结束 5 部（NpSG、BEEP、IGV、ApoVWG、GKV-BSSG），没结束 1 部（KHAG）。**P(Yes | 12-09 议程列了 Abschluss) ≈ 0.80–0.85**。
- 全会 JSON 里撤下的条目会整条消失（58. Sitzung TOP 4）。P(Yes | Y1) ≈ 0.88。
- "结束审议排在 12-14～18"推断强（P(Yes) < 0.05），但 12-16 那次议程约 12-10 才发布，多半截止前看不到。截止前现实可见的 No 信号：69. 次议程里 PNOG 写 "Voten angefordert für den: 16.12.2026"。
- N3/NO_WEAK 太弱：Zusatzpunkt 临时加入、提前一天补充通知、Sondersitzung；委员会议程列表不完整（1–70 次缺 33 份，含 KHAG 的 32. 次 blob/1150424/to_32.pdf）。"列表里没有"不能当证据。

## 新颖度
- known_facts.md 推断已领奖的是 11-25 听证内容，和"议程排期"不重叠；github_intel、watch_events 无记录；奖池 11-26 15:27–16:32 一直 16.209792。
- 计划中的 12-11 已公开（AOK "Der Bundestag soll das PNOG am 11. Dezember verabschieden"；Welt "Mitte Dezember"），新的只是议程确认或推翻。
- Y3（委员会议程 PDF）：发布后约 6 小时内多半还是新的，24 小时后五五开；**第 50 周全会议程若已先列 PNOG，Y3 算同一事实，不交**。
- Y1（全会 JSON）：最多人盯，只有变更后约 1–2 小时内交才有意义。
- 计时：委员会议程 RSS 每条带 pubDate（GMT，到秒）；写进 note 作发布时间。

## 3 项和写法
- Y3：note + 议程 PDF 的 blob URL + 原样 PDF 副本；基准率挪进 note 正文 2–3 行。
- Y1：note + `conferenceWeekJSON?year=2026&week=50` + 可选 PDF 副本或 CSV。`tagesordnung?week=50` 是 JS 页面，不要当链接。
- 模板要补：德语原句（法名、21/8869、状态短语、Voten 日期）加英译；"Berlin, den …" 发布日期、RSS pubDate、读取时间 UTC；第一句写"记录名、发布日期、状态"。

## 脚本问题（1、2 已用模拟数据复现）
1. **方向反转（严重）**：会议日期从开头 1,500 字符任一 12 月日期取；"Berlin, den 9. Dezember 2026" 发布、"Mittwoch, dem 16. Dezember 2026" 开会的议程会判 YES。
2. **串条目（严重）**：只在 "a) …" 截断，下一项的 Abschluss 会算到 PNOG 头上。
3. 漏 "Fortsetzung der Beratung und Abschluss"。
4. 撤下检测不到（abgesetzt / Absetzung / entfällt）。
5. 协审委员会出现 Abschluss 也自动 YES，不对。
6. N3 的 afg_dec9 被 70. 次听证议程满足了。
7. write_note 按委员会名取第一份文件，可能抛 StopIteration，SIGNAL 行不打印。
8. Y2 不检查 "Zweite und dritte Beratung"。
9. 只捕获 HTTPError，超时或 URLError 会崩溃。
10. .venv 没有 pypdf，只能用 anaconda 的 python；脚本用相对路径，必须在研究目录里运行。
11. `new` 标记没用上，每次都重复生成 note。

## 条件分（必须修改全部做完后）
| 情形 | 总分 | 结论 |
|---|---|---|
| Y3：卫生委员会 69. 次（会议日期从 "findet statt am … dem 9. Dezember 2026" 读）列出 21/8869 带 Abschluss（任一写法），Voten 日期 12-07～11；PDF 首次出现 ≤ 6 小时；第 50 周全会议程还没列 PNOG | 8.1 | PASS-if |
| Y3，超过 24 小时，或全会议程已先公开 | 6.2 | 不交 |
| Y1：第 50 周 JSON 出现 PNOG "Zweite und dritte Beratung"（12-09～11），JSON 变更 ≤ 2 小时 | 8.1 | PASS-if |
| Y1，超过 3 小时 | 7.4 | 不交 |
| Y1 和 Y3 第一次看到时同时存在（一条 note 引两份记录） | 8.1 | PASS-if |
| Y5：12-09 委员会已通过（hib 或 DIP Beschlussempfehlung），第二条 Yes，12-10 05:30 UTC 前 | 8.05 | PASS-if（临界） |
| N-W51：69. 次议程列 21/8869 但 "Voten angefordert für den: 16.12.2026"，或委员会会议在 12-14～18 | 8.2 | PASS-if |
| N2：12-16 那次议程带 Abschluss，截止前出现 | 8.55 | PASS-if（多半赶不上） |
| N3 / NO_WEAK | 5.95 | 不交 |
| 只有协审委员会的信号 | 6.5 | 不交 |

方向：现在不押。评审独立判断 P(Yes) ≈ 50%；Y3 约 0.80–0.85，Y1 约 0.88，Y5 约 0.97，N-W51 约 0.10。

## 必须修改
1. 会议日期只从 "(\d+)\. Sitzung … (findet statt )?am <星期>, dem <d>. <月> <yyyy>" 取；"Berlin, den …" 另存为发布日期；W50/W51 只看会议日期。
2. Y3 第 3 项改成原样议程 PDF 副本（文件名带 retrUTC），链接是同一 PDF 的 blob URL；基准率挪进 note 正文。
3. Working 改成："Of the 27 Health-Committee bills put to a plenary vote in WP20–21, all were voted 1–2 days after the committee's concluding session (20 next day, 7 two days)."，再写 KHAG 和 21/9225 两个例外；20/1353 标"二读否决"。
4. CSV 补齐 27 行（加 20/12149、21/4991、DIP vorgang id 列，列名 plenary_vote_date；21/9225 和 KHAG 写进备注）。
5. 切段：遇到 "Tagesordnungspunkt \d+"、"Einziger Tagesordnungspunkt"、"[a-z]\) " 任一就截断。
6. Abschluss 正则加 "Beratung und Abschluss"、"Einführung und Abschluss"；只写 "Fortsetzung der Beratung" 单独记一种状态。
7. 撤下检测：PNOG 附近 "abgesetzt|Absetzung|entfällt|von der Tagesordnung" → CONFLICT；全会 JSON 里已见过的 PNOG 行消失 → CONFLICT。
8. 自动 YES/NO 只认主审委员会 Gesundheit；其他委员会只输出 INFO。
9. N3 降级为只记录、不生成 note。
10. write_note 按触发文件的 URL 取文件；写会议日期和发布日期（RSS pubDate 或 PDF CreationDate）；德语原句加英译；Y2 要求 PNOG 附近有 "Zweite und dritte Beratung"。
11. 新增 Y5：监视 hib RSS（https://www.bundestag.de/static/appdata/includes/rss/hib.rss）和委员会议程 RSS，state 里记每个 URL 首次出现时间 UTC。
12. 健壮性：捕获所有异常输出 SIGNAL=ERROR；写明用 anaconda 的 `python -I` 并在研究目录运行；用 `new` 去重。
13. 频率：到 12-04，全会 JSON 德国白天每 10 分钟，委员会列表和 RSS 每 15 分钟；12-09 10:00–20:00 CET hib 和 DIP 每 10 分钟；12-10 05:30 UTC 停。

## 信号出现时的发送前检查清单（5–8 分钟）
1. 早于 2026-12-10T05:30Z；entry-state（记奖池）、list --market、limits、claim。
2. 下载触发的 PDF 或 JSON（200，PDF 以 %PDF 开头），存副本（文件名带 retrUTC），记 RSS pubDate 或 PDF CreationDate。
3. 核对：主审 "Federführend: Ausschuss für Gesundheit"；会议日期短语 "findet statt am Mittwoch, dem 9. Dezember 2026"；这一项里有 "21/8869"；同一项有 Abschluss 某种写法且 "Voten angefordert für den: 0x.12.2026" 落在 12-07～11。Y1：第 50 周 JSON、"Zweite und dritte Beratung"、日期 9/10/11. Dezember 2026。
4. 查撤下：重拉卫生委员会列表、两个 RSS、第 50 周 JSON，看有没有 Änderungs-/Ergänzungsmitteilung 或 "abgesetzt"；搜一次新闻（"PNOG abgesetzt / verschoben / Gesundheitsausschuss"）。有撤下迹象就不交。
5. 新颖度：Y3 时全会 JSON 是否已先列 PNOG（是就不交）；Y1 时 JSON 首次变更是否超过 2 小时（是就不交）；奖池比上次读数降超过 0.3 就不交。
6. note：英文；第一句"记录、发布日期、状态"；德语原句加英译；窗口原文日期；Working 27/27 加两个例外；没有 "{"；≤ 2,000 字符；不对 judge 说话。
7. 项数：Y3 = note + PDF 链接 + PDF 副本；Y1 = note + JSON 链接（+ 可选 PDF 或 CSV）。
8. submit → result --wait → 记进 notes.md。

评审核查材料在 scratchpad 的 `pnog_rev/`（chk.py、scan_afg.py、kp029.pdf、to32.pdf、pp_58.json、weeks/、afg_pdf/）。
