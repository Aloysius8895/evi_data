# 韩国大法院长（조희대）弹劾案

研究时间：2026-11-28 00:29–00:55 UTC（会话 A 研究 agent，用 `engineering/research` skill）。没有提交，也没有跑 `claim`。

## 市场信息（从 tracking/.markets_poll.json 抄）

- 问题：Will South Korea's National Assembly pass a motion to impeach Chief Justice Jo Hee-de by Dec 11, 2026 12:00 UTC?
- 地址：0x99b2f78a85247799ce862d80ea32c5eca0868ab3
- 类别 / tier：votes_government / B（wave 2）
- 证据截止 (evidenceCutoffAt, UTC)：2026-12-10T12:00:00.000Z；closesAt 2026-12-11T12:00:00.000Z
- 当前 yes 赔率：0.340426（no 0.659574）
- 奖池：judgement 20，settlement 30。`tracking/pots.csv` 2026-11-28T00:22:10Z 的读数是 18.273993，说明已有人领走约 1.726（内容不明）。
- 唯一裁决来源 (dataSources)：`https://www.assembly.go.kr/en/main.do`、`https://en.yna.co.kr`、`https://koreajoongangdaily.joins.com`、`https://www.koreaherald.com`
- 裁决标准原文（resolutionCriteria）：

```
Resolution criteria:
- "Yes": Wins if the South Korean National Assembly passes a motion to impeach Chief Justice Jo Hee-de (also written Cho Hee-dae) strictly after 2026-11-27T16:46:47.686Z and at or before 2026-12-11T12:00:00.000Z.
- "No": Wins if no such impeachment motion is passed by the National Assembly at or before 2026-12-11T12:00:00.000Z.
```

截止时刻换算：2026-12-11 12:00 UTC = 12 月 11 日（周五）21:00 KST。

## 提交前检查（主会话来跑，本 agent 没跑）

- [ ] `npm run evidence -- entry-state --market 0x99b2…`
- [ ] `npm run evidence -- list --market 0x99b2…`
- [ ] `npm run evidence -- limits`
- [ ] `npm run evidence -- claim --market 0x99b2… --note "<事实>"`

## 现状一句话

弹劾案**还没有发议**（国会议案接口里没有）。民主党 11-20 议员总会一致通过党论，报道的主方案是"12-03 发议，12-07 或 12-08 另开一场全会报告，12-09 表决"，但日程没定，党内还有人主张回付法司委调查一个月。这些新闻韩文、英文媒体都报了，forecaster 应该都有。**决定性的事实要等 12-01 到 12-09 才出现**（发议记录、新增全会、临时会集会公告）。

## 规则（核对过的和没核对到的）

- 宪法第 65 条第 2 项：弹劾诉追要在籍议员 1/3 以上发议，在籍议员过半数赞成议决（总统例外）。本 agent 没打开 law.go.kr 的条文页（页面靠 JS 加载，抓不到正文），内容和 11 月的报道一致：세계일보 2026-11-26 "대법원장 탄핵안은 재적 의원 3분의 1 이상이 발의하고 재적 의원 과반이 찬성하면 의결된다"。
- 在籍人数：国会开放 API 议员名册 `nwvrqwxyaytdsfvhu` 的 `list_total_count` = **299**（2026-11-28T00:40:56Z）。按党派筛（`POLY_NM`）：더불어민주당 161、국민의힘 109、조국혁신당 12、진보당 4、개혁신당 3、기본소득당 1、사회민주당 1、무소속 8，合计 299。所以发议要 100 人，议决要 **150 票**（不是 151）。民主党 161 席单独够；"5 党"合计 179。
- 国会法第 130 条（按 11 月报道转述，正文没能从 law.go.kr 取到；law.go.kr 页头显示现行国会法是法律第 21883 号，2026-10-02 施行，**评审请核对第 130 条是否有改动**）：发议后在第一场开议的全会上报告；全会可以议决回付法司委调查；不回付时，报告后 24 小时到 72 小时之间无记名投票表决，过期视为废弃。报道原文：세계일보 11-26 "국회법상 탄핵안은 법제사법위원회에 회부하지 않을 경우 본회의 보고 24시간 이후 72시간 이내 표결해야 하며, 시한을 넘기면 폐기된다"；노컷뉴스 11-26 "탄핵소추안이 발의되면 국회의장은 발의 후 처음 열리는 본회의에 이를 보고해야 한다"。
- 定期会第 439 回 2026-09-01 开，100 天到 **12-09** 结束。12-10 以后表决要新开临时会（国会法第 5 条：集会日 3 天前公告，本 agent 没核对条文）。

## 已有全会日程和能走通的路径

国会开放 API `nekcaiymatialqlxr?Type=json&UNIT_CD=100022&pSize=10`，读取 2026-11-28T00:31:05Z，副本 `sources/plenary_schedule_22nd.json`：

| 场次 | 日期 | 时间 (KST) | CONTS |
|---|---|---|---|
| 제439-14차 | 2026-12-01（周二） | 14:00 | 空 |
| 제439-15차 | 2026-12-02（周三） | 14:00 | 空 |
| 제439-16차 | 2026-12-09（周三） | 14:00 | 空 |

按"报告后 24–72 小时表决、12-11 21:00 KST 前通过"推出来的路径（本 agent 的推算）：

| 路径 | 报告 | 表决 | 还缺什么 |
|---|---|---|---|
| 1 | 12-01 全会 | 12-02 全会（要晚于报告时刻 24 小时） | 12-01 14:00 前发议。金容民 11-26 说党内已从"12-01/02 报告"转向 12-09 |
| 2 | 12-02 全会 | 12-03 到 12-05 | 要新增一场全会（祖国革新党的方案：12-02 报告、12-03 表决） |
| 3 | 12-06 14:00 到 12-08 14:00 之间新增的全会 | 12-09 全会 | 要新增 12-07 或 12-08 的全会（세계일보 11-26 报的主方案） |
| 4 | 12-09 全会 | 12-10 14:00 之后到 12-11 21:00 | 定期会 12-09 结束，要第 440 回临时会，集会公告最晚 12-07（12-10 开）或 12-08（12-11 开） |

最晚的报告时刻是 12-10 21:00 KST。**到 12-08 为止，如果既没有发议记录、又没有新增全会或临时会公告，Yes 在程序上就走不通了。**

## 候选事实

### 1.（已写草稿）第 22 届国会 20 件弹劾案的结局：回付法司委的 6 件没有一件回到全会表决

- 事实：国会议案接口 `ALLBILLV2`（`ERACO=제22대`，`BILL_NM=탄핵소추안`，`list_total_count` 20）。逐件用 `BILL_NO` 查到的 20 行（读取 2026-11-28T00:45Z 前后）：
  - 原案可决 9 件，废弃（폐기）5 件，回付法司委（`JRCMIT_NM` 법제사법위원회）后仍是"계류의안"的 6 件。
  - 6 件回付的：检察官 4 人（2024-07-02 回付，已 879 天）、崔相穆（2025-03-21 发议，188 人，2025-04-04 回付，603 天）、沈雨廷（2025-05-01 发议，2025-05-02 回付，575 天）。**最近两件都是回付，没表决。**
  - 可决的 9 件，从发议日到议决日是 1、1、2、2、2、3、3、3、3 天。
  - 最近一件是 2025-05-01，之后 576 天没有新弹劾案。没有针对大法院长的（`BILL_NM=대법원장`、`BILL_NM=조희대` 都只返回 2025 年的特检法案 2210480）。
- 出处：`https://open.assembly.go.kr/portal/openapi/ALLBILLV2?Type=json&ERACO=제22대&BILL_NM=탄핵소추안`；逐件地址在 CSV 的 `source` 列。副本：`sources/allbillv2_22nd_impeachment_20_raw_rows.txt`（20 行原始 JSON，带读取时间）、`sources/impeachment_motions_22nd_assembly.csv`。
- 为什么和这个市场有关：祖国革新党代表申章植 11-27 说民主党内有人主张"법제사법위원회에 회부해 조사를 한 달 정도 해야 되지 않겠냐"（뉴시스，파이낸셜뉴스转载 2026-11-27 09:34 KST，`https://www.fnnews.com/news/202611270934337893`）；노컷뉴스 11-26 也写"본회의 의결로 법사위 조사를 거치자는 의견도 거론된다"。回付这条路在国会自己的记录里是 0/6。
- 方向：No（中等力度）。
- 为什么 forecaster 可能没有：新闻只说有人提议回付，没人把这届 20 件的结局数出来；要拼 20 次接口查询（没 KEY 每次只给 5 行）。
- 弱点：
  - 基准率的参照组有争议：那 6 件回付发生在民主党当在野党时，这次是党论、目标 12 月内议决。
  - 奖池已被领走 1.73，不知道是不是类似的基准率。
  - 45%（9/20）高于现在的 yes 赔率 0.34，这个数本身不指向 No；指向 No 的只是"回付 = 不表决"这一点。
  - 폐기 5 件的原因（4 件是当事人先辞职、1 件是投票不成立）接口里没有，note 里没写原因。
  - API 字段没有写"按第 130 条第 1 项回付"，note 用法条说明法司委只能经全会议决拿到弹劾案。

### 2.（不交，留作之后"过了期限"类 note 的骨架）现有全会日程下的路径推算

- 见上面两张表。读取时间 2026-11-28T00:31:05Z。
- 方向：现在偏 No，但세계일보 11-26 已经写了"7일이나 8일 별도 본회의에서 탄핵안을 보고한 뒤 9일 표결"和"예정된 12월 본회의는 1, 2일과 9일이다"，英文 Seoul Economic Daily 11-26 也有"vote by Dec. 9"。不新，不交。
- 之后的用法：12-07/12-08 如果接口里仍然没有发议、没有新全会、没有临时会公告，这套推算就成了强 No 证据（"程序上已不可能"）。

### 3.（不交）无所属议员崔赫镇 11-25 的报道资料：手里已有 108 人签名和一份弹劾案

- 国会图书馆"국회의원 보도자료"，2026-11-25，`https://www.nanet.go.kr/lowcontent/assamblybodo/selectAssamblyBodoDetail.do?searchSeq=201125&searchNoSeq=20261125201125`（读取 2026-11-28T00:42:41Z，副本 `sources/nanet_bodo_201125.html`；开放 API 报道资料接口 `ninnagrlaelvtzfnt` 的 NUM 5337156）。
- 原文："108명 의원의 서명부와 탄핵소추안이 있다. 이 방안이 조희대 대법원장을 가장 빠르게 탄핵할 수 있는 방법임에도 불구하고 고집하지 않겠다"，"더불어민주당이 현명한 판단으로 발의를 서둘러 주기 바란다"。
- 108 > 100（299 的 1/3），所以发议不卡在签名上；但他明说不坚持用这份，等民主党。方向不清，3 月已有"112 人"的报道。不交。

### 放弃的方向

- 党论、12-03/12-09 方案、161 席、24–72 小时：韩文和英文媒体都报了（이투데이 11-22、데일리안 11-21、서울경제 11-26、세계일보 11-26、Korea JoongAng Daily、Seoul Economic Daily 英文版）。
- 1985 年俞泰兴大法院长弹劾案被否决：英文报道里已有。
- 国会议长、法司委日程接口：没有和弹劾相关的条目（`SPGRPSCHEDULE` 最新到 12-01 副议长日程；法司委 `nrsldhjpaemrmolla?HR_DEPT_CD=9700006` 最新是 11-27 全体会议）。

## 之后要盯的信号（给主会话做监视器）

UA 一律 `evidence-mining-agent/0.1`。韩文参数要用 Python `urllib.parse.urlencode`，Git Bash 的 `curl --data-urlencode` 会把韩文编码弄坏（实测返回"해당하는 데이터가 없습니다"）。没有 KEY 每次只返回 5 行。

| # | 信号 | 接口和字段 | 现在的基线 | 预计时间 | 含义 |
|---|---|---|---|---|---|
| W1 | 弹劾案发议 | `ALLBILLV2?Type=json&ERACO=제22대&BILL_NM=탄핵소추안` 的 `list_total_count`（20→21），第一行 `BILL_NM` 含"대법원장"；或 `BILL_NM=대법원장` 的总数 1→2。记 `BILL_NO`、`PPSL_DT`、`PPSR_NM`（"등 N인"） | 20；最新 2210329 | 12-01 到 12-03（祖国革新党要 12-02 报告，民主党方案 12-03 发议） | 发议本身大家都会抢。有价值的是算：N 对 150；发议后第一场全会是哪场；24–72 小时窗口落在哪；和 12-11 21:00 KST 的关系 |
| W2 | 新增全会 | `nekcaiymatialqlxr?Type=json&UNIT_CD=100022&pSize=10`：出现 `MEETTING_DATE` 12-03 到 12-11 的新行，或 `MEETINGSESSION` 是"제440회국회(임시회)"，或 `CONTS` 含"탄핵소추안" | 只有 12-01、12-02、12-09，CONTS 空 | 12-03 到 12-08 | `research/20261201_korea-budget/agenda_watch.py` 已经在轮询同一个接口，它的 CHANGE 行（"new meeting …"）也是本市场的信号。12-07/12-08 出现新全会 → Yes 路径 3 成立 |
| W3 | 回付或表决 | `ALLBILLV2?…&BILL_NO=<新号>`：`JRCMIT_NM`=법제사법위원회 且有 `JRCMIT_CMMT_DT` → 回付（No，基准 0/6）；`RGS_PRSNT_DT`、`RGS_RSLN_DT`、`RGS_CONF_RSLT`=원안가결 → Yes | — | 报告后 24–72 小时 | 回付时直接用候选 1 的表 |
| W4 | 第 440 回临时会集会公告 | 报道资料接口 `ninnagrlaelvtzfnt?Type=json&TITLE=집회공고`（先例标题"제438회국회(임시회) 집회공고"，`WRITE_DATE` 2026-07-30） | 没有 | 12-04 到 12-08 | 12-10 或 12-11 开会才救得了路径 4；公告日期晚于 12-08 → 路径 4 不通 |
| W5 | 政党和议员的报道资料 | `ninnagrlaelvtzfnt?Type=json&TITLE=탄핵`（`BBS_TITLE` 是 의원 或政党） | 最新 11-26 | 每天 | 找日程的原话（例如院内代表宣布日期） |

到期推算（KST）：12-08 结束时 W1、W2、W4 都没动 → Yes 不可能；12-09 全会报告而 W4 没有 → Yes 不可能。

## 选定提交

草稿：`submissions/20261128_korea-cj-impeach/note.txt`（2,654 字符，候选 1）。
附件：`submissions/20261128_korea-cj-impeach/impeachment_motions_22nd_assembly.csv`（20 行，每行带 `source` 和 `retrieved_utc`）。
链接项：`https://open.assembly.go.kr/portal/openapi/ALLBILLV2?Type=json&ERACO=제22대&BILL_NM=탄핵소추안`（不带浏览器 UA 返回 400，所以靠 CSV 补）。

本 agent 的判断：这条是中等力度，**不一定过得了 D1 ≥ 7**。评审请重点看：第 130 条现行条文、"回付 0/6"和这次的可比性、已被领走的 1.73 是不是同类事实。更稳的做法是等 W1–W4。

## 来源清单

| 来源 | 发布 | 读取 (UTC) | 副本 |
|---|---|---|---|
| 国会开放 API `ALLBILLV2`（20 件弹劾案） | 国会事务处，实时 | 2026-11-28 00:31–00:48 | `sources/allbillv2_22nd_impeachment_20_raw_rows.txt`、`sources/allbillv2_22nd_*.json` |
| 国会开放 API `nekcaiymatialqlxr`（全会日程） | 同上 | 2026-11-28T00:31:05Z | `sources/plenary_schedule_22nd.json` |
| 国会开放 API `nwvrqwxyaytdsfvhu`（议员名册，按党派计数） | 同上 | 2026-11-28T00:40:56Z（存档 00:55 前后） | `sources/roster_total_psize1.json`（总数 299）、`sources/roster_dp_psize1.json`（民主党 161）；其余党派只记了计数 |
| 国会图书馆议员报道资料（崔赫镇） | 2026-11-25 | 2026-11-28T00:42:41Z | `sources/nanet_bodo_201125.html` |
| 第 21 届弹劾案前 5 行（总数 13，没展开） | — | 2026-11-28T00:42:16Z | `sources/allbillv2_21st_tanhaeksochuan_top5.json` |
| 세계일보"與, 비상계엄 2주기 때 '조희대 탄핵안' 공동 발의·9일 처리 유력" `https://www.segye.com/newsView/20261126516912` | 2026-11-26 19:30 KST | 00:36 前后 | 没存 |
| 서울경제"與, 조희대 탄핵 12월 9일까지 처리 검토" `https://m.sedaily.com/article/20119214` | 2026-11-26 10:42 KST | 同上 | 没存 |
| 노컷뉴스"김민석 '5당 연대' 제안" `https://nocutnews.co.kr/news/6612618` | 2026-11-26 05:10 KST | 同上 | 没存 |
| 뉴시스/파이낸셜뉴스"신장식 '조희대 탄핵안, 12월2일 본회의서 보고하자…與 일정 견해차'" `https://www.fnnews.com/news/202611270934337893` | 2026-11-27 09:34 KST | 00:41 前后 | `sources/fnnews_202611270934337893.html` |
| 이투데이 `https://www.etoday.co.kr/news/view/2651317`、데일리안 `https://www.dailian.co.kr/news/view/1718008/` | 2026-11-22、11-21 | 00:34 前后 | 没存 |

新闻大多是通过 WebFetch 的摘要读的，引文没有逐字对过网页原文。例外：note 里引的申章植那句已对过存下来的网页，原文是"(국회) 법제사법위원회에 회부해 조사를 한 달 정도 해야 되지 않겠냐는 분들도 계시다"（11-27 早上 MBC 广播《김종배의 시선집중》，뉴시스 이창환 기자）。同一段里他还说民主党想和国民力量党合意处理预算，"그러면 탄핵 일정이 국민의힘이 마음먹기에 따라 달라지는 것"。

robots：`open.assembly.go.kr` 只禁 `/admin/`；`www.nanet.go.kr` 和 `www.law.go.kr` 是 `Allow: /`；`likms.assembly.go.kr`、`www.assembly.go.kr` 禁抓，没碰。

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

## 监视器（2026-11-28 00:50 UTC 会话 A 开）

`impeach_watch.py`：W1（ALLBILLV2 弹劾案总数，基线 20、最新 2210329）和 W4（报道资料 집회공고，基线 97、最新"제439회국회(정기회) 집회공고" 2026-08-27）。后台循环平时每 20 分钟、12-01 起每 10 分钟，到 12-10 12:00 UTC 停；CHANGE 或连续 3 次 ERROR 时退出并通知主会话。W2（新增全会）由韩国预算市场的 agenda_watch 循环覆盖（它看 2026-11-27 以后所有全会，新增会议会报 CHANGE，但它 12-01 14:59 UTC 停）。
草稿 `submissions/20261128_korea-cj-impeach/note.txt`（20 件弹劾案结局统计）研究 agent 自评可能到不了 D1 ≥ 7，暂不送评审，等触发信号。
