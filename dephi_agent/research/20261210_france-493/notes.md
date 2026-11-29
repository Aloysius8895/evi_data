# 法国 PLFSS 2027 第 49.3 条

研究时间：2026-11-26 16:40–17:30 UTC（本机日期 11-27）。研究方式：engineering/research（只用一手记录，二手新闻只当线索）。

## 市场信息（从 markets/latest.json 抄）

- 问题：Will France invoke Article 49.3 on the 2027 PLFSS between Nov 28 and Dec 11, 2026?
- 地址：0x10f7f232cf20f579ef3929d699e49e8ffd4c1e94（https://delphi.fyi/market/58a7ecf8-db0c-4ba9-8289-aa2b7019b230）
- 类别 / tier：local_language / B
- 证据截止：2026-12-10T23:59:59Z；收市 2026-12-11T23:59:59Z
- 当前 yes 赔率：0.418946；判定奖池剩 17.470555 / 20（tracking/pots.csv 2026-11-26）
- dataSources：https://www.assemblee-nationale.fr/ 、https://www.legifrance.gouv.fr/ 、https://www.lemonde.fr/ 、https://www.reuters.com/
- 裁决标准原文：

```
Resolution criteria:
- "Yes": Wins if the French Prime Minister formally invokes Article 49, alinéa 3 of the Constitution on the projet de loi de financement de la sécurité sociale (PLFSS) for 2027 strictly after 2026-11-28T00:00:00Z and at or before 2026-12-11T23:59:59Z, as confirmed by an official announcement at the National Assembly (Assemblée nationale) or by the Prime Minister's office.
- "No": Wins if no such invocation of Article 49.3 on the PLFSS 2027 is confirmed to have occurred strictly after 2026-11-28T00:00:00Z and at or before 2026-12-11T23:59:59Z.

Clarifications:
- An invocation counts only if it concerns the PLFSS for the 2027 fiscal year specifically, not the PLF (projet de loi de finances) or any other bill. Any part of the PLFSS (première partie, deuxième partie, etc.) qualifies.
```

## 别人已交过的（不要再交）

- known_facts.md：已被领 2.529445。推断已交"参议院 11-18 通过、CMP 11-26 未达成一致"。
- github_intel.md：没有任何公开记录。

## 一手记录（sources/，读取时间 2026-11-26 约 16:45–17:10 UTC）

| 文件 | 来源 | 要点 |
|---|---|---|
| an_dossier_PLFSS_2027_20261127.html | https://www.assemblee-nationale.fr/dyn/17/dossiers/PLFSS_2027 | 11-26 时状态：10-01 递交（n° 3211）；10-23 "rejeté par l'Assemblée nationale … T.A. n° 358"；参议院 11-18 通过（T.A. n° 33）；CMP 报告 n° 194、文本 n° 195 于 11-26 提交。还没有新一读栏目，没有 49.3 栏目 |
| senat_plfss2027_20261127.html | https://www.senat.fr/dossier-legislatif/plfss2027.html | 同上；"Commission mixte paritaire (désaccord)"；页面更新 2026-11-26 |
| an_agenda_cion_soc_20261127.html | https://www.assemblee-nationale.fr/dyn/17/organes/commissions-permanentes/affaires-sociales/agenda | 社会事务委员会：11-30 16:00 "Examen, en nouvelle lecture, du projet de loi de financement de la sécurité sociale pour 2027"，11-30 21:30、12-01 16:30/21:30、12-02 15:00/21:30 续审 |
| an_feuille_verte_20261127.pdf（+ _utf8.txt） | https://www.assemblee-nationale.fr/dyn/static/seance/feuille-verte.pdf | 主席会议 2026-11-24 的议程，"RECTIFIÉE"，PDF 生成于 2026-11-25 18:07 CET。11-25 到 12-18 的全会日程里，PLFSS 只出现一次："12-01 Évent., CMP Pt financement de la sécurité sociale pour 2027"（CMP 已失败，此项作废）。**12-07 到 12-11 的"政府周"里没有 PLFSS 新一读**（排的是条约、ingérences étrangères 等） |
| an_dossier_PLF_2026_20261127.html | https://www.assemblee-nationale.fr/dyn/17/dossiers/PLF_2026 | 先例：PLF 2026 一读 2025-11-21 被否决（T.A. 180），CMP 2025-12-19 失败；新一读全会 2026-01-13 开始，**Lecornu 2026-01-20 才用 49.3**（第一部分），01-23 第二部分，01-30 最终读再用；所有不信任案被否决 |
| an_dossier_PLFSS_2026_20261127.html | https://www.assemblee-nationale.fr/dyn/17/dossiers/PLFSS_2026 | 先例：PLFSS 2026 新一读全会 2025-12-02 开始，12-09 表决通过（T.A. 188，未用 49.3）；参议院新一读 12-12 否决；最终读 12-16 通过 |
| constitution_cc_20261127.html | 宪法委员会网站 宪法全文 | 第 45 条第 4 款、第 47-1 条、第 49 条第 3 款原文（见下） |
| senat_odj_20261127.html、senat_0*_Modification_ODJ_*.pdf、senat_DS_2026_0490_Lettre_ODJ_previsionnel.pdf | senat.fr 议程 | 参议院 12 月议程还没有 PLFSS 新一读；政府 10-07 的预告信只写"Éventuellement, suite de l'examen du PLFSS 2027"（12 月） |
| elysee_cm_2026-10-01.html、elysee_cm_2026-11-25.html、elysee_cm_2026-01-19.html | elysee.fr 部长会议公报 | 都没有提 49.3。**注意：2026-01-19 那次部长会议授权了 PLF 2026 的 49.3（新闻和 info.gouv.fr 标题都这么说），但 Élysée 公报正文里没有这一项**。所以"部长会议公报"不是可靠的提前信号；info.gouv.fr 对 curl 和 Scrapling 都返回 403 |

宪法原文（宪法委员会网站）：

- 第 49 条第 3 款："Le Premier ministre peut, après délibération du conseil des ministres, engager la responsabilité du Gouvernement devant l'Assemblée nationale sur le vote d'un projet de loi de finances ou de financement de la sécurité sociale. …"
- 第 45 条第 4 款："… le Gouvernement peut, après une nouvelle lecture par l'Assemblée nationale et par le Sénat, demander à l'Assemblée nationale de statuer définitivement. En ce cas, l'Assemblée nationale peut reprendre soit le texte élaboré par la commission mixte, soit le dernier texte voté par elle, modifié le cas échéant par un ou plusieurs des amendements adoptés par le Sénat."
- 第 47-1 条第 3 款："Si le Parlement ne s'est pas prononcé dans un délai de cinquante jours, les dispositions du projet peuvent être mises en oeuvre par ordonnance."

## 二手线索（只当背景，不进 note）

- Public Sénat 2026-11-26（CMP 失败）：新一读委员会下周一开始，全会 12-07；PLFSS 的 50 天期限 11-27 午夜到期；社会党不准备像去年那样帮忙。
- AFP / France 24 2026-11-26 "Le 49.3, option privilégiée d'une équation budgétaire impossible"：Lecornu 对参议员说 "il n'y a pas de volonté de passage en force de notre part"；ordonnance 是 "un outil de grande urgence"，不是 "un outil de confort"；Lescure、Amiel 据称倾向 "un vrai 49.3"；一位中间派议员说 "Ça sera le premier 49.3"；PLFSS 的 ordonnance 从 11-26 晚上起理论上可用；PLF 的 ordonnance 12-18 起可用；Lecornu 11-30 那周见各党团主席。
- Public Sénat 2026-11-03：50 天从 10-09 起算（Benjamin Morel）。

## 候选事实和判断

1. **第 47-1 条 50 天期限（new_directions 第 7 名）**：期限 11-26/27 到期，AFP 和 Public Sénat 11-26 都已写明，forecaster 已有。而且 Lecornu 公开说 ordonnance 只是"紧急工具"，期限到了并不让 49.3 变得多余。**不交**。原假设"偏 No"不成立。
2. **议程上还没有新一读全会**（feuille verte 11-24 版）：一手记录、比新闻具体，但这份议程是 CMP 失败前定的；政府可按宪法第 48 条第 3 款随时优先排入 PLFSS，媒体已报 12-07。现在交容易误导，**不交**；12-01 主席会议出新议程后再看（规则 R1）。
3. **第 45 条第 4 款的连线**：国民议会从未通过过 PLFSS 2027 文本（一读否决），CMP 也没有文本。新一读若再被否决，最终读能否进行有争议（方法预审：Public Sénat 2025-12-08 上 Morel 和 Mulier 看法相反），不能写成事实；输入也全是市场上已有的事实。**不交**。
4. **Lecornu 的节奏**：PLF 2026 新一读 01-13 开始、01-20 用 49.3。方法预审指出推论站不住：Borne 2022-11-21 新一读开场约 3 小时后就用了；PLFSS 2026 根本没用 49.3。原 R1b **删除**。
5. forecaster 肯定有的背景（预审找到）：Public Sénat 2026-09-17，Lecornu 说 "ni 49.3, ni ordonnances … il y aura un vote"。他 2025 年也这么承诺过，后来在 PLF 2026 上用了。

**现在的结论：不交。** 我对最终结果的概率：Yes 约 45%（49.3 是政府首选的说法多，但窗口只有 12-07 到 12-11 五天，全会日期还没排，社会党可能弃权让表决通过，ordonnance 也已可用）。和市场 0.42 差距太小，没有方向优势，等一手信号。

## 发送规则（2026-11-26 方法预审后修订；预审全文 review_preround.md）

方法预审结论 REVISE（模板 6.9 分）。主会话决定：只有 R1a-1 可交；R2 只作候选；R1b 删除；R1a-2、R3、R4 都不交（不申请"抢速度例外"）。**一个市场只押一个方向**，证据截止 2026-12-10T23:59:59Z。

| 规则 | 出现什么 | 动作 | 草稿 |
|---|---|---|---|
| R1a-1 | 12-01 主席会议的新 feuille verte（或 11-24 版再出 RECTIFIÉE）第一次排 PLFSS 新一读在 12-14 或以后，12-07 到 12-11 没有 PLFSS；PDF 出现 2 小时内、媒体写出日期前 | 交 **No**（预审 8.45，PASS-if）；媒体已写出日期或奖池已降就不交（7.75） | `submissions/20261127_france-493/note_NO1_agenda.txt` + 脚本生成的 `feuille_verte_excerpt_<时间>.pdf` |
| R1a-2 | 新议程到最后都没排 PLFSS | 不交（政府可按宪法 48-3 随时加排），除非同时有官方记录写明走 ordonnance 或撤回，那时再请主会话定 | — |
| R1c | PLFSS 新一读在 12-03 到 12-11 之间开始 | 不交 | — |
| R2 | 部长会议审议 49.3 或总理府公告（还没正式动用），官方原文截到、早于任何通讯社报道 | **候选**（预审临界 8.0），主会话决定；原文晚于新闻 30 分钟以上不交 | `note_YES1_announce.txt` |
| R3 | PLFSS_2027 档案页出现 49.3 | 不交（就是裁决事件，D1 ≤ 6，多半 duplicate） | — |
| R4 | 新一读全文表决、没用 49.3 | 不交（7.65，不到获奖级） | — |

脚本 `monitor.py` 最后一行输出 `SIGNAL=<SEND_NO_R1A1|CANDIDATE_R2|WAIT|INFO|ERROR>`：

- `SEND_NO_R1A1`：feuille verte 是新版（表头或 CreationDate 变了），textes-inscrits 或 feuille verte 正面显示 PLFSS 第一次在 12-14 或以后，而且没有任何只含 12-03 到 12-11 日期的页面出现 PLFSS 类文字。同时在 `submissions/20261127_france-493/` 写出节选 PDF（第 1 页 + 12-07 到 12-14 的页 + 有命中的页）。
- `CANDIDATE_R2`：当天或前一天的 Élysée 部长会议公报里同时出现"responsabilité du Gouvernement""sécurité sociale"和"49"。注意：2026-01-19 那次授权没写进 Élysée 公报，所以这个检查会漏；总理府（info.gouv.fr）挡脚本，只能人工看。
- `INFO`：有新情况但不交（新版议程把 PLFSS 排在窗口内、议程没排 PLFSS、页面同时含 12-11 和更晚日期需要人工看、R3 或 R4 已发生）。细节在 loop.log。
- `WAIT`：和 11-24 版一样，没有新东西。`ERROR`：feuille verte、textes-inscrits 或档案页重试 3 次仍取不到。
- 搜索是宽松的（"PLFSS""sociale""Nlle lect""nouvelle lecture""financement de la s"，plain 和 layout 两种提取都搜），宁可多报 INFO，不会因为 layout 把栏拼乱就漏掉 PLFSS 而误报 No。2026-11-26 用 15 个模拟情形测过（包括 PLFSS 和 "Suite odj de l'après-midi" 拼在同一行），全过；对 11-26 的真实副本输出 WAIT。
- 页面内容 hash 变了才存盘（`sources/monitor/`，`state.json` 记首次看到的 UTC 时间）。每次打印 PDF CreationDate。

### 主会话的后台循环（Git Bash，用 run_in_background 启动）

12-01 10:30 UTC 以前每小时一次，之后每 15 分钟一次；12-10 23:30 UTC 停；最后一行不是 WAIT 或 INFO 就打印全部输出并退出。

```bash
cd "/c/maven/Trading/Evidence Mining/dephi_agent/research/20261210_france-493"
PY=C:/Users/User/anaconda3/python.exe
mkdir -p sources/monitor
stop=$(date -u -d '2026-12-10 23:30' +%s); fast=$(date -u -d '2026-12-01 10:30' +%s)
while [ "$(date -u +%s)" -lt "$stop" ]; do
  out=$("$PY" -I monitor.py 2>&1); sig=$(printf '%s\n' "$out" | tail -n 1)
  printf '%s %s\n' "$(date -u +%FT%TZ)" "$sig" >> sources/monitor/loop.log
  case "$sig" in
    SIGNAL=WAIT) ;;
    SIGNAL=INFO) printf '%s\n' "$out" >> sources/monitor/loop.log ;;
    *) printf '%s\n' "$out"; exit 0 ;;
  esac
  if [ "$(date -u +%s)" -ge "$fast" ]; then sleep 900; else sleep 3600; fi
done
echo "stopped: 2026-12-10 23:30 UTC"
```

INFO 不会让循环停下。12-01 主席会议当天（约 12-01 11:00–18:00 UTC）主会话要自己看几次 `sources/monitor/loop.log`：出现新版议程的 INFO 时人工确认是不是 R1c。

### 信号出现后的处理（对照 review_preround.md 的"发送前检查清单"，10 分钟内）

**SEND_NO_R1A1**
1. 现在早于 2026-12-10T23:59:59Z；跑 entry-state、list --market（本账户没交过 Yes）、limits、claim，结果记进本文件。
2. 奖池：和 tracking/pots.csv 最近一行（17.470555）比，信号出现后降过就不交。
3. 新颖度：`state.json` 里 feuille_verte 的 first_seen_utc 距现在不超过 2 小时；搜 "PLFSS 2027 nouvelle lecture"（LCP、Public Sénat、AFP），已有报道写出新一读日期就不交。
4. 人工逐页读新 PDF：表头 "Conférence des présidents du mardi 1er décembre 2026"（或更新），记 CreationDate；12-07 到 12-11 每个条目都读一遍，和 textes-inscrits 一致；PLFSS 第一次出现在 12-14 或以后。**没有人工看过第 5–8 页（12-07 到 12-11 所在页）就不交。**
5. 填 `note_NO1_agenda.txt`：Working 逐日抄法语原文条目并附英译；写 CreationDate 和读取 UTC 时间；不写 PDF 作者；删掉所有 `<`、`[` 占位；≤ 2,000 字符；正好 3 项（note + feuille verte 链接 + 节选 PDF）。
6. 精简评审（引用本预审），过了就交，`result --wait`，结果写进本文件和 docs/review-calibration.md。

**CANDIDATE_R2**
1. 先停：这是临界情形，交不交由主会话定。
2. 打开公报原文，确认说的是 2027 PLFSS（不是 PLF），日期晚于 2026-11-28T00:00Z；浏览器截图带 URL 和 UTC 时间（巴黎时间 = UTC+1）。
3. 搜通讯社（AFP、LCP、Public Sénat）：已有报道早于我们截到原文 30 分钟以上就不交。
4. 要交就填 `note_YES1_announce.txt`（只放官方法语原文、英译、URL、UTC 时间、截图），然后同 SEND_NO_R1A1 的第 1、2、6 步。

**ERROR**：看输出里哪个网址失败；网站临时故障就重启循环，连续失败就人工打开页面看。

## 提交前检查（主会话做）

- [ ] entry-state / list / limits / claim，结果记在这里

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

## 委员会新一读快速通道（会话B 2026-11-27 预备）

研究时间：2026-11-27 05:30–05:55 UTC（子 agent，只读一手记录；AN 网站 robots.txt 要求 Crawl-delay 30，所有请求间隔 31 秒）。原始副本在 scratchpad `fr493nl/dl/`（一次性，不入库）；本节用到的结论都抄在下面。

**结论：不交（DROP）。委员会结果不预测是否动用 49.3；而且来源关过不了。** 不设新的发送规则，不写 note 模板。现有 R1a-1（No）和 R2 不变。

### 1. 来源关（strategy 第 4 条）

委员会新一读的结果（通过一个文本 / 否决）会出现在哪些一手记录里、多快、判定程序能不能打开、别人有没有读过：

| 记录 | 什么时候出现（先例实测） | 判定程序能否直接打开 | 会不会比新闻早 | 结论 |
|---|---|---|---|---|
| 委员会会议纪要 PDF `dyn/17/comptes-rendus/cion-soc/l17cion-soc<会期><编号>_compte-rendu.pdf`（写 "Puis elle adopte l'ensemble du projet de loi …, modifié" 或 "rejette"） | PLFSS 2026：11-29 上午那场的 CR n° 26，PDF CreationDate 2025-12-01 21:42（约 2.5 天后）。PLFSS 2024：11-22 21:15 那场的 CR n° 26，CreationDate 2023-11-27 08:23（约 4.4 天后）。PLFSS 2023：CR n° 22 CreationDate 2022-11-18 17:35（约 1 天后） | 能（PDF，无需登录） | 不会：晚 1–4 天 | 过不了 |
| 委员会报告 "Rapport, en nouvelle lecture … n° …"（档案页 + opendata JSON `dyn/opendata/RAPPANR5L17B<n>.json` 的 `datePublicationWeb`） | PLFSS 2026：报告 n° 2152，`datePublicationWeb` 2025-12-01T23:06+01:00，委员会表决是 11-29 23 点后（约 48 小时）。档案页和 JSON 都**不写**委员会是通过还是否决（JSON 的 `statutAdoption` 为空），要打开报告 PDF 才知道 | 档案页、JSON 能；结果要看 PDF | 不会 | 过不了 |
| 档案页 "Texte de la commission" 一行（委员会通过时才有） | 和报告同时或更晚 | 能 | 不会 | 过不了 |
| 修正案列表 `dyn/17/amendements?dossier_legislatif=DLR5L17N54951&examen=EXANR5L17PO420120B3488P0D1`（服务器渲染 HTML，每条有 "Sort: Adopté/Rejeté" 和审议日期） | 每条修正案的结果在会议后更新（具体分钟数没测到）；2026-11-27 05:37 UTC 时为 "(0 résultat)" | 能 | 可能早，但**没有"全文表决"这一项**，只能数修正案，不是委员会结果本身 | 过不了（不是我们要的那个事实） |
| AN 开放数据 data.assemblee-nationale.fr（Amendements、Scrutins） | 修正案库是批量文件；Scrutins 只有全会的公开投票，**没有委员会表决** | 能 | 不会 | 过不了 |
| 委员会直播视频（agenda 页 `dyn/videos/...`） | 实时 | 不能（要跑 JS 的播放器，判定程序读不了） | — | 过不了 |

新闻有多快（二手，只用来估新颖窗口）：PLFSS 2026 新一读，LCP 2025-11-30 00:30（巴黎时间，表决后约 1.5 小时）写 "Peu après 23 heures, la commission des affaires sociales a voté contre le projet de loi de financement de la Sécurité sociale."；PLFSS 2025 新一读，LCP 2025-01-30 16:45 发 "le PLFSS 2025 une nouvelle fois rejeté en commission"（表决在 01-29 晚上）。也就是说：**能让判定程序读到的一手文本记录，总是晚于新闻 1–4 天**；第一个能读到的一手记录出现时，forecaster 早已从 LCP / AFP / Public Sénat 读到了。三件事写不全，按 strategy 第 4 条换来源。

### 2. 先例：新一读委员会结果 vs. 全会是否动用 49.3

一手出处：AN 委员会会议纪要 PDF（委员会结果）；senat.fr 立法档案里"Nouvelle lecture à l'Assemblée nationale"一栏（全会结果，写 "considéré comme adopté … en application de l'article 49, alinéa 3"）；AN 档案页的 49.3 栏。

| 法案（总理） | 新一读委员会做了什么（一手出处） | 全会是否用 49.3（一手出处） | 和假设对得上吗 |
|---|---|---|---|
| PLFSS 2023（Borne） | **通过全文**：报告 n° 500 写 "Enfin, elle adopte l'ensemble du projet de loi de financement de la sécurité sociale modifié"（[l16b0500](https://www.assemblee-nationale.fr/dyn/16/rapports/cion-soc/l16b0500_rapport-fond.pdf)，2022-11-17 提交，PDF 生成 2022-11-18 21:19） | **用了**：senat.fr "n° 36 considéré comme adopté par l'Assemblée nationale en application de l'article 49, alinéa 3 … le 28 novembre 2022"（[plfss2023](https://www.senat.fr/dossier-legislatif/plfss2023.html)） | 不对（通过 → 仍用 49.3） |
| PLFSS 2024（Borne） | **通过全文**：CR n° 26（2023-11-22 21:15 那场）"Puis elle adopte l'ensemble du projet de loi de financement de la sécurité sociale pour 2024, modifié"（[l16cion-soc2324026](https://www.assemblee-nationale.fr/dyn/16/comptes-rendus/cion-soc/l16cion-soc2324026_compte-rendu.pdf)；报告 [l16b1918](https://www.assemblee-nationale.fr/dyn/16/rapports/cion-soc/l16b1918_rapport-fond.pdf) 同句） | **用了**：senat.fr "n° 196 considéré comme adopté … 49, alinéa 3 … le 29 novembre 2023"（[plfss2024](https://www.senat.fr/dossier-legislatif/plfss2024.html)） | 不对（通过 → 仍用 49.3） |
| PLFSS 2025（Bayrou，Barnier 被谴责后重走新一读） | **否决**：报告 n° 869 写 "La commission rejette la troisième partie … Toutes les parties du projet de loi ayant été rejetées, l'ensemble du projet de loi de financement de la sécurité sociale pour 2025 est rejeté"（[RAPPANR5L17B0869](https://www.assemblee-nationale.fr/dyn/opendata/RAPPANR5L17B0869.html)，2025-01-30 提交；表决在 01-29 晚上） | **用了**：senat.fr "n° 49 considéré comme adopté … 49, alinéa 3 … le 12 février 2025"（[plfss2025](https://www.senat.fr/dossier-legislatif/plfss2025.html)） | 对（否决 → 49.3） |
| PLFSS 2026（Lecornu） | **否决**：报告 n° 2152 写 "La commission rejette la troisième partie du projet de loi de financement de la sécurité sociale pour 2026. Puis elle rejette l'ensemble du projet de loi."（[RAPPANR5L17B2152](https://www.assemblee-nationale.fr/dyn/opendata/RAPPANR5L17B2152.html)，表决 2025-11-29 23 点后，报告上网 2025-12-01 23:06） | **没用**：AN 档案 "adopté par l'Assemblée nationale, en nouvelle lecture … le 9 décembre 2025, T.A. n° 188"，档案页没有 49.3 栏（[PLFSS_2026](https://www.assemblee-nationale.fr/dyn/17/dossiers/PLFSS_2026)，本目录 sources/ 有副本） | 不对（否决 → 表决通过，没用 49.3） |
| PLF 2026（Lecornu，财政委员会） | **否决第一部分**：CR n° 059（2026-01-09 9:30 那场）"La commission rejette la première partie du projet de loi de finances pour 2026"（[l17cion_fin2526059](https://www.assemblee-nationale.fr/dyn/17/comptes-rendus/cion_fin/l17cion_fin2526059_compte-rendu.pdf)，PDF 生成 2026-01-20 10:43） | **用了**：01-20 第一部分、01-23 第二部分和全文（AN 档案 [PLF_2026](https://www.assemblee-nationale.fr/dyn/17/dossiers/PLF_2026)，T.A. n° 218） | 对 |
| PLF 2023 / PLF 2024（Borne，财政委员会） | 时间盒内没核实委员会全文表决（报告 n° 604、n° 1994 分卷，没读到结论句） | 都用了：AN 档案 PLF_2023 2022-12-08、12-11；senat.fr pjlf2024 "n° 219 considéré comme adopté … le 18 décembre 2023" | — |

**结论：委员会结果不预测 49.3。** 同一个委员会（社会事务委员会）、同一阶段（PLFSS 新一读）的 4 次里：委员会通过 2 次，两次都用了 49.3（和"通过 → 偏 No"正好相反）；委员会否决 2 次，一次用了（Bayrou 2025）、一次没用（Lecornu 2025，就是本届政府、上一年同一法案）。决定 49.3 的是全会的票数（2025 年 12 月社会党弃权让 PLFSS 2026 表决通过），不是委员会；委员会里反对派出席率高，否决很常见。另一个会话的假设（否决 → 偏 Yes，通过 → 偏 No）**不成立**，**建议不在这条线上交任何东西**。

和本市场方向的关系：Lecornu 政府上一年 PLFSS 新一读委员会否决后，全会仍然表决通过、没用 49.3。如果 2026-12 再次否决，这件事本身也不指向 Yes。

### 3. 发送规则：不设

- 委员会结果（通过 / 否决 / 改了多少）**一律不交，任何方向都不交**。理由三条：(1) 上表先例里委员会结果和 49.3 没有对应关系；(2) 一手文本记录晚于新闻 1–4 天，来源关过不了；(3) 委员会否决只说明反对派在委员会里人多，这件事（政府没有绝对多数）forecaster 早就知道。
- 不改现有规则：R1a-1（12-01 主席会议新议程把 PLFSS 新一读第一次排在 12-14 或以后 → No）仍是唯一可交的规则；R2 仍是候选。**第一条交出去的方向锁定本市场**，委员会这条不占名额、不影响方向。
- 所以不写 note 模板，也不需要 10 分钟清单。`submissions/20261127_france-493/` 只放了一个说明文件 `README_committee_NL.txt`，写明这一点。

### 4. 给监视器的信息（只当 INFO，不触发发送）

这条线唯一有用的地方是**旁证全会日期**，帮 R1a-1 和 R1c 判断：

| 页面 | 看什么 | 变化说明什么 |
|---|---|---|
| https://www.assemblee-nationale.fr/dyn/17/dossiers/PLFSS_2027 （`watch_b_handover.py` 已在盯） | 新一读栏目里出现 "Rapport, en nouvelle lecture, sur le projet de loi de financement de la sécurité sociale pour 2027 … n° …"，下一行 "Mise en ligne : …" | 委员会审完、报告上网（先例：表决后约 1–2 天）。INFO |
| 同上 | 出现 "Discussion en séance publique" 和它下面那一行日期 | 全会开始日期。**日期 ≤ 12-11 → 按 R1c 不交 No；≥ 12-14 → 和 feuille verte 交叉核对 R1a-1**。INFO |
| 同上 | 出现 "Engagement de responsabilité du Gouvernement (Art.49.3)" | 就是 R3（裁决事件本身），不交 |
| https://www.assemblee-nationale.fr/dyn/17/amendements?dossier_legislatif=DLR5L17N54951&examen=EXANR5L17PO420120B3488P0D1 | "(N résultats)" 和每条的 "Sort" | 委员会修正案数量和结果。INFO（先例 PLFSS 2026 新一读：604 条） |

- 脚本 `committee_nl_status.py`（stdlib，`python -I`，默认取 2 个页面、间隔 31 秒）：打印 `nl_report`、`nl_report_online`、`nl_cion_text`、`nl_seance`、`art493`、`amd_total/amd_adopte/amd_rejete`，最后一行 `STATUS=<NO_REPORT|REPORT|SEANCE|ART493|ERROR>`。也能读本地副本：`python -I committee_nl_status.py dossier.html [amendements.html]`。已用三份副本测过：PLFSS 2027（11-27 05:33 UTC）→ `NO_REPORT`、`amd_total=0`；PLFSS 2026 → `SEANCE`（报告 n° 2152，Mise en ligne 2025-12-01 23h06，全会 2025-12-02）；PLF 2026 → `ART493`。注意 `nl_stage_badge_seance_not_committee` 是全会那一阶段的结果徽标，**不是**委员会结果。
- 接进 `scripts/watch_b_handover.py` 时（主会话做，本 agent 没改）：现有 `FR_PAT` 已含 "nouvelle lecture|rejet|adopt|49.3"，能抓到上表变化；可以加一个模式 `Discussion en séance publique` 后面的日期行，以及把修正案列表 URL 加进 `FR_PAGES`。AN robots.txt 写 `Crawl-delay: 30`，两个请求之间至少隔 30 秒；`/opendata/` 路径被 robots 禁止（`/dyn/opendata/` 不在禁止列表里，但没必要轮询）。
- "进行中"时段：委员会 11-30 15:00 UTC 到 12-03 00:00 UTC（现有设置每 10 分钟）。委员会结果本身不交，所以不需要再加密。

## 2026-11-29 coverage (session B agent)

- P(Yes) = 0.45，**SKIP**（在 0.40–0.60 之间）。
- 核心记录：AN "Textes inscrits à l'ordre du jour"（2026-11-29 05:43 UTC 重读）把 PLFSS 2027 列在 **Mardi 8 décembre 2026**（同日还有 communes nouvelles 的 PPL；12-09 是两个条约批准案，12-10 是一组 PPL）。该页每个文本只在第一天出现一次（全页无重复条目），所以看不出全会会开几天。feuille verte 仍是 11-24 RECTIFIÉE 版。
- 理由：全会新一读 12-08 开始，窗口（到 12-11）内可以动用 49.3；先例 3/4 次 PLFSS 新一读用了 49.3（2023、2024、2025 法案），但 Lecornu 政府自己的两次：PLFSS 2026 没用（社会党弃权），PLF 2026 是新一读开场一周后（01-13 → 01-20）才用。若照 PLF 2026 的节奏，12-08 开始一周后就是 12-15，在窗口外。加上 ordonnance 选项和"il y aura un vote"的承诺，两边接近，不交。
