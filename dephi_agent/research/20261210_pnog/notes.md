# 德国护理法 PNOG（BT-Drs. 21/8869）12 月 11 日前三读通过

研究日期：2026-11-26（UTC，本机时钟 16:00–16:45 UTC），研究 agent 写。所有"读取"都在这一天。原始资料在 `sources/`，下载文件名带 `retr20261126`。

## 市场信息（从 markets/latest.json 抄）

- 问题：Will the German Bundestag pass the Pflegeneuordnungsgesetz (PNOG, BT-Drs. 21/8869) in its final third-reading vote by Dec 11, 2026, per bundestag.de?
- 地址：0x2b7c2f3fc81678be6b7bae7ac24cf5f99b6e0326
- 类别 / tier：votes_government / B
- 证据截止 (evidenceCutoffAt)：2026-12-10T06:00:00Z；closesAt 2026-12-11T06:00:00Z
- 当前 yes 赔率：0.516（快照）；任务说明约 0.52；判定奖池剩 16.21 / 20
- dataSources：https://dip.bundestag.de 、https://www.bundestag.de/dokumente/protokolle 、https://www.bundestag.de/dokumente/parlamentsdokumentation
- 裁决标准原文：

> Resolution criteria:
> - "Yes": Wins if the German Bundestag holds a third-reading (3. Lesung) plenary vote on the Pflegeneuordnungsgesetz (PNOG, BT-Drs. 21/8869) strictly after 2026-11-24T09:54:30.470Z and at or before 2026-12-11T22:00:00.000Z, and the bill is adopted by a majority of votes cast, as confirmed by the official plenary record (Plenarprotokoll) or the legislative tracking entry (Beratungsvorgang) published on bundestag.de.
> - "No": Wins if no such third-reading vote adopting the bill is recorded on bundestag.de within that same window – including if the vote was held but the bill was rejected, or if no third-reading vote took place at all by 2026-12-11T22:00:00.000Z.
>
> Clarifications:
> - "Adopted" means the Bundestag approved the bill in its final third reading (3. Lesung) with a majority of valid votes cast, as reflected in the official Plenarprotokoll or the DIP Beratungsvorgang for BT-Drs. 21/8869 on bundestag.de. A referral back to committee or a failed vote does not satisfy this condition.
>
> Corrected Nov 26, 2026: the end of the settlement window was moved from 2026-12-11T14:00:00.000Z to 2026-12-11T22:00:00.000Z so that it covers the time the official result is published. The on-chain metadata keeps the original text.

要点：窗口内唯一的全会周是 12-07～11（全会通常周三到周五，即 12-09、10、11）。12-14～18 那周表决就判 No。

## 提交前检查（本 agent 按任务要求没有跑 `npm run evidence`，由主 agent 补）

- [ ] entry-state：canSubmit、judgment pot
- [ ] list --market：本账户剩余次数、有没有发过同一事实
- [ ] limits
- [ ] claim --market 0x2b7c… --note "Health Committee / plenary agenda for 7-11 Dec: PNOG final deliberation, plus committee-final-to-vote base rate (DIP)"

## 已被领奖的事实（不要再交）

见 `tracking/known_facts.md`：11-25 卫生委员会听证的内容（专家批评、GKV-Spitzenverband 赤字预测、BAGSO 说法）和执政联盟修正案的存在。下面所有候选都不碰这两样。

## 现状（截至 2026-11-26 16:40 UTC，全部一手记录）

| 事实 | 来源（发布 / 读取） |
|---|---|
| 联邦议院 2026 年会议周：11 月 02–06、09–13、23–27；**12 月只有 07.12.–11.12. 和 14.12.–18.12.** 原文 "Dezember 07.12. - 11.12.2026 14.12. - 18.12.2026" | https://www.bundestag.de/parlament/plenum/sitzungskalender/bt2026-1084980 （页面 Stand 26.11.2026；副本 `sources/sitzungskalender_bt2026_retr20261126.html`） |
| 11-23～27 这周是预算周：全会 110.–113. Sitzung 全部是 Haushaltsgesetz 2027 各分册，没有 PNOG | 《Geplanter Ablauf der Plenarsitzungen》Stand 25.11.2026 10:43（`sources/bt_geplanter_ablauf_111-113_retr20261126.pdf`）；Tagesordnung komplett（`sources/TO_komplett_110-113_retr20261126.pdf`） |
| 12-07～11 那周的全会议程**还没发布**：议程数据接口返回 `{"conferences":[]}` | https://www.bundestag.de/apps/plenar/plenar/conferenceWeekJSON?year=2026&week=50 （读取 16:05 UTC；副本 `sources/bt_conferenceWeekJSON_2026w50_retr20261126T1605Z.json`） |
| DIP 进程（Vorgang 340168）：BR 首轮 1070 次会议 2026-11-20 表态（Art. 76 Abs. 2 Satz 4 GG）；BT 一读 2026-11-05（21/105 号全会记录，转交卫生委员会，共同审议：法律、劳动社会、住房、预算委员会 + § 96 GO）；11-24 Unterrichtung 21/9361（BR 意见和政府反驳）。beratungsstand "1. Durchgang im Bundesrat abgeschlossen"；**zustimmungsbeduerftigkeit "Nein, laut Gesetzentwurf (Drs 587/26 (bes.eilbed.))"**（异议法，参议院不能否决，只能召集调解委员会） | DIP API `https://search.dip.bundestag.de/api/v1/vorgang/340168` 和 `/vorgangsposition?f.vorgang=340168`（公开 API key 见 dip.bundestag.de/über-dip/hilfe/api，"bis Ende Mai 2027 gültig"；副本 `sources/dip_vorgang_340168_retr20261126.json`、`sources/dip_vorgangsposition_340168_retr20261126.json`） |
| 法案第 11 条："(1) Dieses Gesetz tritt vorbehaltlich der Absätze 2 und 3 am 1. Januar 2027 in Kraft."（主体 2027-01-01 生效）；总理函："Der Gesetzentwurf ist dem Bundesrat am 9. Oktober 2026 als besonders eilbedürftig zugeleitet worden." | BT-Drs. 21/8869 第 61 页、第 9 页，https://dserver.bundestag.de/btd/21/088/2108869.pdf （2026-11-02，Last-Modified 2026-11-02；副本 `sources/btdrs_21-8869_retr20261126.pdf`） |
| 联邦参议院 2026 年最后一次全会 **Freitag 18.12.2026 09:30**；下一次 **29.01.2027**。参议院卫生委员会 705. Sitzung 在 2026-12-02 11:00 | https://www.bundesrat.de/DE/plenum/to-plenum/to-plenum-node.html 和 https://www.bundesrat.de/DE/termine/termine-node.html （读取 2026-11-26；副本 `sources/bundesrat_to-plenum_termine_retr20261126.html`）。1071 次会议议程页 https://www.bundesrat.de/SharedDocs/TO/1071/tagesordnung-1071.html 目前 404 |
| 卫生委员会议程：67. Sitzung（11-25 14:30，Sondersitzung）决定把修正案和"Notfallreform 议定书声明的落实"（S-21(14)81，Ausschussdrucksache 21(14)130）一起纳入听证；68. Sitzung = 11-25 15:00 听证（修正案 21(14)131 已分发）；**70. Sitzung = 12-09 16:00 另一场听证（绿党精神科动议 21/7853）**，2026-11-25 发布。69. Sitzung 尚未发布，按编号应在 11-25 之后、12-09 16:00 之前，最可能是 12-09 上午的常规会 | 委员会议程列表 `https://www.bundestag.de/ajax/filterlist/de/ausschuesse/gesundheit/tagesordnungen/1078702-1078702?limit=20&noFilterSet=true&offset=0`；PDF 副本 `sources/AfG_to_067-Sondersitzung…`、`AfG_to_068…`、`AfG_to_070_Psch-Versorg…` |
| 委员会议程里"结束审议"的固定写法是 **"Fortsetzung und Abschluss der Beratung"**，并写 "Voten angefordert für den: <日期>"（例：64. Sitzung 2026-11-11 的补充通知，Transplantationsgesetz 21/7570，前一天 11-10 才补进议程） | `sources/AfG_to_064_ergMI_retr20261126.pdf`、`AfG_to_064_retr20261126.pdf` |
| 计划表：AOK 立法监测写 "2./3. Lesung Bundestag: 11. Dezember 2026 / 2. Durchgang Bundesrat: 18. Dezember 2026"。多家二手网站（assistenzplus 11-11、ageonline 11-21、aerzteverbund 11-25、dco-care 11-25）照抄，并都说"未确定"。dco-care 11-25 20:17 还写"Änderungsanträge der Koalition liegen noch nicht vor"，与委员会议程（21(14)131 已分发）不一致 | https://www.aok.de/pp/gesetz/pnog/ （副本 `sources/aok_gesetzesmonitor_pnog_retr20261126.html`）。**这条计划是公开的，forecaster 多半已有，不当作新事实** |
| 搜索摘要提到 Tagesspiegel Background 一篇《Schafft es das PNOG rechtzeitig über die Ziellinie?》说委员会"kaum vor dem 16. Dezember"结束审议。付费墙、403，**没有核实，不用** | — |

## 计算：卫生委员会 WP 20–21 全部已表决法律（DIP + 委员会报告原文）

做法：DIP API 拉出 WP 20、21 全部 "Beschlussempfehlung und Bericht"（552 + 1056 份），筛出 urheber = Ausschuss für Gesundheit、挂在 Gesetzgebung 进程上的 32 份（DIP 的 vorgangsbezug 字段只给前几个，5 份被截断，用 `vorgang?f.drucksache=<id>` 补全，补出 KHVVG 20/13407）。从每份报告第 IV 部分（Beratungsverlauf）读出公开听证日期和"…fortgesetzt und abgeschlossen"那次委员会会议的日期，从 DIP vorgangsposition 读 BT 二读/三读日期和 BR "2. Durchgang" 日期。会议周用 DIP 全部 BT 全会记录（WP 20 共 214 次、WP 21 共 113 次）的 ISO 周。脚本：`dip_be.py`、`dip_pp.py`、`hearing_gap.py`、`br_gap.py`、`build_table.py`（本目录，`python -I`）；报告 PDF 在 `sources/dip_afg/`；合并表 `sources/dip_afg/afg_laws_wp20-21_table.csv`；精简版 `sources/dip_afg/afg_committee_final_to_vote_wp20-21.csv`（28 行：27 部已表决 + 21/9225，带 DIP vorgang id、plenary_vote_date、remark）。抽查过 6 份报告原文（20/4708、20/6983、20/13407、21/6076、21/7016、21/8629），日期都对。

结果（27 部已表决）：

1. **委员会结束审议 → 全会表决：已表决的 27 部全部 1–2 天（20 部 1 天，7 部 2 天）。**（第一版写 25 部，漏了 20/12149、21/4991，预审指出后按报告原文补上，见 CSV remark 列。）例外和注意：KHAG 2026-02-25 议程写了 "Fortsetzung und Abschluss der Beratung"，开会时撤下，03-04 才结束、03-06 以 Zusatzpunkt 表决（推迟一个会议周，预审核实 Kurzprotokoll）；21/9225 移植法 11-11 结束审议，至今没有全会表决（样本有幸存者偏差）；20/1353 是二读被否决。所以"议程列了 Abschluss"不等于一定表决，预审估 P(Yes | 12-09 议程列 Abschluss) ≈ 0.80–0.85。
2. **最后一次公开听证 → 二三读，隔几个会议周**（24 部有听证日期）：0 周 2 部、1 周 5 部、2 周 10 部、3 周 3 部、4 周 2 部、6 周 2 部。PNOG 听证在 11-23～27 那周，要 Yes 必须"隔 1 周"。不在听证当周表决的 22 部里，隔 1 周的 5 部（23%）。其中包括两部最像的：**PUEG 2023**（上一次护理保险改革：听证 2023-05-10，委员会 05-24，表决 05-26，7 月 1 日生效）和 **GKV-BSSG 2026**（本届联合政府的医保费率稳定法：听证 2026-06-22，委员会 07-08，表决 07-10）。
3. **BT 表决 → BR 第二轮**（21 部有日期）：0、8、14、14、15…85 天。唯一同一天的是 **GKV-BSSG：2026-07-10 BT 三读（记名表决 318:284:4），BR 1067 次会议同日"kein Antrag auf Einberufung des Vermittlungsausschusses"**（`sources/dip_vorgangsposition_334469_GKV-BSSG_retr20261126.json`）。说明本届联合政府做过"BT 周五表决、BR 当天放行"，所以 BR 12-18 这个日子**并不逼着** PNOG 必须在 12-11 前表决：12-17 表决、12-18 BR 放行也赶得上 1 月 1 日。

| 方向 | 依据 |
|---|---|
| 偏 Yes | 计划 12-11（公开）；修正案在听证前已分发并纳入听证，不需要第二次听证（对比 2025 年 BEEP 要为修正案再开一次听证）；两部最像的法（PUEG、GKV-BSSG）都是"隔 1 周"；1 月 1 日生效，BR 想要一周时间 |
| 偏 No | 历史上隔 1 周只占 23%，众数是隔 2 周；部长在听证会上又宣布要改（dco-care 转述）；GKV-BSSG 证明 12-17 表决 + 12-18 BR 同日放行可行，拖一周不耽误 1 月 1 日 |

我的概率：**Yes 约 58%**。和市场 0.52 差不多，现有公开事实不足以单独押方向。

## 候选事实和取舍

1. **（不交）历史基准率"隔 1 周只有 23%"＋"BR 可同日放行"**：一手数据、别人没算过，指向 No。但最像的两部恰好是隔 1 周，如实写出来方向就不清楚；而且 12 月初委员会议程一出，基准率就没用了，到时候我们还想按议程方向交。一个市场只押一个方向，现在押 No 可能和之后的硬事实冲突。所以只留作背景，不单独交。
2. **（等）卫生委员会 12-09 那次会议（69. Sitzung 或补充通知）的议程**：列出 21/8869 并写 "Fortsetzung und Abschluss der Beratung" → 交 Yes；结束审议排在 12-16 → 交 No。配上计算 1（27/27 部在委员会结束后 1–2 天表决，加两个例外）当 Working。委员会议程比全会议程冷门，别人未必盯，而且计算要下功夫，不是单纯抢跑。
3. **（等）全会议程 12-09～11（114.–116. Sitzung）**：出现 "Zweite und dritte Beratung … Pflegeneuordnungsgesetz" → 交 Yes。人人都会看到，抢跑型，能先交就先交，否则用 2。
4. **（等）共同审议委员会（劳动社会、法律、预算、住房）12-09 议程**："Frist für die Abgabe der Voten: 09.12.2026" 也算 Yes 信号。
5. **（只看）BR 1071 次会议（12-18）议程**页面出现 PNOG：辅助信号，不单独交。

## 发送规则（第 2 版，按方法预审 `review_preround.md` 的 13 条改过）

### 脚本

`pnog_watch.py`，**必须用 anaconda 的 python（.venv 没有 pypdf），在本目录运行**：

```
cd "/c/maven/Trading/Evidence Mining/dephi_agent/research/20261210_pnog"
/c/Users/User/anaconda3/python.exe -I pnog_watch.py          # 全部来源（约 20 秒）
/c/Users/User/anaconda3/python.exe -I pnog_watch.py --fast   # 只看第 50 周全会 JSON
```

最后一行是分级：

| SIGNAL | 含义 | 自动生成 |
|---|---|---|
| YES_Y3 | **主审**卫生委员会议程：会议日期（只从 "… Sitzung des Ausschusses … am <星期>, dem <d>. <月> <yyyy>" 读，"Berlin, den …" 只当发布日期）在 12-07～11，PNOG 这一项（遇到 "Tagesordnungspunkt N"、"Einziger Tagesordnungspunkt"、"a) " 就切段）有 Abschluss 某种写法（Fortsetzung und Abschluss / Fortsetzung der Beratung und Abschluss / Einführung und Abschluss / Abschluss der Beratung / abschließende Beratung），Voten 日期没有或在 12-07～11 | note + 议程 PDF 原样副本（文件名带 retrUTC） |
| YES_Y1 | 第 50 周全会 JSON（或全会议程 PDF）PNOG 附近有 "Zweite und dritte Beratung" | note + JSON 的 TXT 副本（或 PDF 副本） |
| YES_Y5 | DIP 出现卫生委员会的 Beschlussempfehlung（≤ 12-11），或 hib RSS 里 PNOG/Pflegereform 条目带"billigt/beschlossen/angenommen/zugestimmt"和"Ausschuss" | note（hib 那种要人工看原文） |
| NO_W51 | 主审议程里 PNOG 的 Voten 日期在 12-14～18，或结束审议排在 12-14～18 的会议；或第 51 周 JSON 有二三读而第 50 周没有 | note + 议程 PDF / JSON 副本 |
| CONFLICT | PNOG 附近出现 "abgesetzt / Absetzung / entfällt / von der Tagesordnung"；已见过的第 50 周 PNOG 行消失；同时有 Yes 和 No | 不生成 |
| INFO | 协审委员会（劳动社会、法律、预算、住房）的信号；主审只写 "Fortsetzung der Beratung"；hib 里的听证报道；旧 N3"议程里没有"（只记录，不再出 note）；已经生成过 note 的同一触发（去重） | 不生成 |
| WAIT | 什么都没有 | — |
| ERROR | 任何抓取或解析异常（超时、URLError、HTTP 错误、目录不对） | 不生成 |

状态文件 `sources/watch/state.json` 记：每个委员会 PDF / RSS 条目 / hib 条目的首次出现时间（UTC）、PNOG 全会行首次出现时间、第 50 周 JSON 首次非空时间、已出过 note 的触发（`emitted`）。下载放 `sources/watch/<UTC>/`。note 草稿放 `submissions/20261127_pnog/note_<signal>_<UTC>.txt`，同名 `.json` 写 link、attachment、字数、有没有 "{"。

测试（2026-11-26 17:09 UTC，模拟网络，测完已删）：发布 "Berlin, den 9. Dezember" 但 16. Dezember 开会 → NO_W51（不再误判 YES）；下一项的 Abschluss 串不到 PNOG → INFO；Y3 正常情形 → YES_Y3；Voten 16.12.2026 → NO_W51；协审委员会 Abschluss → INFO；"wird abgesetzt" → CONFLICT；网络超时 → ERROR；同一 Y3 第二次跑 → INFO（去重）；第 50 周 JSON 出现二三读 → YES_Y1，再跑 → INFO，行消失 → CONFLICT。全部符合预期。实跑 2026-11-26 17:1x UTC：SIGNAL=INFO（只有 hib 一条 PNOG 听证报道；第 50 周 JSON 仍空；卫生委员会 12 月只有 70. 次听证）。

### 主会话后台循环（run_in_background；出现 WAIT、INFO 以外的信号就打印全文并退出；12-10 05:30 UTC 停）

频率（第 13 条）：全量（委员会列表 + 两个 RSS + DIP + BR + PDF）每 15 分钟；全会 JSON 在德国白天（06–20 UTC）每 10 分钟、夜里每 30 分钟；12-09 09:00–19:00 UTC（10:00–20:00 CET）全量每 10 分钟（hib 和 DIP）。

```bash
cd "/c/maven/Trading/Evidence Mining/dephi_agent/research/20261210_pnog"
PY=/c/Users/User/anaconda3/python.exe; last_full=0; last_fast=0  # 现行版本见文末 11-27 更新：加了 ERROR 容错和 12-09 每 5 分钟
stop=$(date -u -d "2026-12-10T05:30:00Z" +%s)
while :; do
  now=$(date -u +%s); [ "$now" -ge "$stop" ] && { echo "STOP 2026-12-10 05:30 UTC"; break; }
  h=$(date -u +%H); d=$(date -u +%Y-%m-%d)
  full_iv=900; fast_iv=1800; [ "$h" -ge 6 ] && [ "$h" -lt 20 ] && fast_iv=600
  [ "$d" = "2026-12-09" ] && [ "$h" -ge 9 ] && [ "$h" -lt 19 ] && full_iv=600
  if [ $((now-last_full)) -ge $full_iv ]; then out=$($PY -I pnog_watch.py 2>&1); last_full=$now; last_fast=$now
  elif [ $((now-last_fast)) -ge $fast_iv ]; then out=$($PY -I pnog_watch.py --fast 2>&1); last_fast=$now
  else sleep 60; continue; fi
  sig=$(echo "$out" | grep -o 'SIGNAL=[A-Z0-9_]*' | tail -1)
  case "$sig" in
    SIGNAL=WAIT|SIGNAL=INFO) echo "$(date -u +%FT%TZ) $sig" ;;
    *) echo "$out"; echo "$(date -u +%FT%TZ) $sig"; break ;;
  esac
  sleep 60
done
```

循环退出后处理完，再重启同一条命令即可（已出过 note 的触发会降为 INFO，不会马上再退出；CONFLICT 会一直在，处理完要在 state.json 里看清原因再决定是否重启）。

### 每种信号出现后（对照预审清单，5–8 分钟）

共同步骤：确认早于 2026-12-10T05:30Z；跑 entry-state（记奖池）、list --market、limits、claim；奖池比上次读数（16.209792）降超过 0.3 就先停，可能已有人交了同一议程。

- **YES_Y3**（预审 PASS-if 8.1）：
  1. 打开 note 的 link（blob PDF，200、以 %PDF 开头），核对：主审 "Federführend: Ausschuss für Gesundheit"；会议日期短语 "findet statt am Mittwoch, dem 9. Dezember 2026"（或补充通知里的同一会议）；这一项里有 "21/8869"；同一项有 Abschluss 写法，"Voten angefordert für den" 在 12-07～11。
  2. 查撤下：重跑一次全量；看卫生委员会列表和 tagesordnungen RSS 有没有新的 Änderungs-/Ergänzungsmitteilung 或 "abgesetzt"；搜一次新闻（"PNOG abgesetzt" / "Pflegereform verschoben Gesundheitsausschuss"）。有撤下迹象就不交。
  3. 新颖度：PDF 首次出现（state.json `first_seen` 或 RSS pubDate）≤ 6 小时才交；第 50 周 JSON 若已先列 PNOG（state.json `pnog_row_first_seen` 更早），Y3 算同一事实，不交。
  4. 项数：note + 这个 PDF 链接 + 原样 PDF 副本（脚本已复制到 submissions/）。
- **YES_Y1**（PASS-if 8.1）：核对 JSON 里 "Zweite und dritte Beratung"、会议日期 9./10./11. Dezember 2026；`pnog_row_first_seen` 距现在 ≤ 2 小时才交（超过 3 小时不交）；如果 Y3 在同一次第一次一起出现，改成一条 note 引两份记录。链接用 `conferenceWeekJSON?year=2026&week=50`，不要用 JS 页面 `tagesordnung?week=50`。
- **YES_Y5**（PASS-if 临界 8.05，只作同方向的第二条）：DIP 的要打开 Beschlussempfehlung PDF 确认日期；hib 的要读原文确认是"委员会通过"而不是听证报道。只在已经交过 Yes 的前提下考虑。
- **NO_W51**（PASS-if 8.2）：核对议程里 PNOG 项 "Voten angefordert für den: 16.12.2026"（或结束审议的会议日期在 12-14～18）；同样查撤下和新颖度；项数 note + PDF 链接 + PDF 副本。交了 No 以后不能再交 Yes。
- **CONFLICT**：不交。打开 `sources/watch/<最新>/result.json` 看 triggers，人工读原文后再决定。
- **ERROR**：看输出里的异常；网络问题就过几分钟重启循环；连续出错检查网站是否改版（URL、列表接口）。

每条 note 交之前都要按研究流程过 evidence-reviewer（预审说 PASS-if 情形可以不再等第二轮，但核对清单要做完）。英文、第一句"记录、发布日期、状态"、德语原句加英译、窗口日期按原文、Working 27/27 加两个例外、没有 "{"、≤ 2,000 字符、不对 judge 说话。提交后 `result --wait`，结果记进下面的"结果"表。

## 风险

- 议程会变：委员会可以撤下议题（Absetzung），全会也可以在当周改议程。Yes 信号出来后仍有小概率拖到 12-16～18。
- 委员会议程里列出 PNOG 但只写 "Fortsetzung der Beratung"（没有 Abschluss）时，脚本不会触发 Yes，需要人工判断。
- WP 20 的 DIP 列表可能不全（DIP 字段截断的问题已补，但没逐个核对全部 WP 20 卫生法律）；结论 1 是"已表决的 27 部全部 1–2 天"，样本再多几部也大概率不变。委员会议程列表接口也不全（预审发现 1–70 次缺 33 份），"列表里没有"不能当证据。
- 抢跑：全会议程一出，很多 agent 会看到。我们靠委员会议程（更早、更冷门）和计算来区分。

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

教训：

- 2026-11-27 04:28 UTC：联邦参议院网站断开一次连接，循环收到 SIGNAL=ERROR 就停了。重启时加了容错：ERROR 连续 3 次才停，单次只记进 watch.log。新任务 id blm9pgp2u。
- 2026-11-27 05:00 UTC：按用户"进行中加密"规则，12-09 06–20 UTC 全量和全会 JSON 都改为每 5 分钟（full_iv=300、fast_iv=300）。新任务 id bny1szslf。
