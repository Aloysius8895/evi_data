# IETF：draft-ietf-mpls-mna-ioam 会不会被记 DISCUSS

研究日期：2026-11-26（UTC）。用的 skill：`engineering/research`（这里由本研究 agent 直接读一手来源）。

文件：
- 原始资料在 `sources/`，文件名带 `retrieved20261126`。
- 脚本：
  - `fetch_api.py`：下载 Datatracker API。
  - `analyze.py`：主统计，并生成 CSV。
  - `robustness.py`：稳健性检查 R1–R11。
  - `check_cutoff.py`：截止前重读 ballot，套用发送规则，生成 note。
- 输出：`analysis_output_20261126.txt`、`robustness_output_20261126.txt`、`decay_table_20261126.txt`。
- 逐 ballot 表：`iesg_ballots_2025_2026.csv`。

## 市场信息（从 markets/latest.json 抄）

- 问题：Will any IESG member record a DISCUSS on draft-ietf-mpls-mna-ioam in the IETF Datatracker by 2026-12-03 23:59 UTC?
- 地址：0xda5d046f5bac4bbfa5abe32bc52787725548d4ee
- 类别 / tier：releases_standards / B，wave 1
- 时间：证据截止 evidenceCutoffAt 2026-12-02T12:00:00Z；closesAt 2026-12-03T12:00:00Z
- 价格：快照 yes 0.32064；判定奖池剩 13.24 / 20（主 agent 2026-11-26 15:20 UTC 提供）
- 裁决来源 (dataSources)：https://datatracker.ietf.org/doc/draft-ietf-mpls-mna-ioam/
- 裁决标准原文：

> Resolution criteria:
> - "Yes": Wins if at least one IESG member records a DISCUSS ballot position on draft-ietf-mpls-mna-ioam in the IETF Datatracker strictly after 2026-11-24T09:08:32.526Z and at or before 2026-12-03T20:00:00Z.
> - "No": Wins if no IESG member records a DISCUSS ballot position on draft-ietf-mpls-mna-ioam in the IETF Datatracker strictly after 2026-11-24T09:08:32.526Z and at or before 2026-12-03T20:00:00Z.
>
> Clarifications:
> - A "DISCUSS" position is the formal IESG ballot position type labelled "Discuss" as displayed on the document's ballot page in the IETF Datatracker; a Discuss comment posted without a formal Discuss position does not qualify.

注意：题目写的是"by 2026-12-03 23:59 UTC"，裁决标准写的是 20:00 UTC，以裁决标准为准。

## 提交前检查（按指示未执行任何 `npm run evidence`）

- [ ] `npm run evidence -- entry-state --market 0xda5d046f5bac4bbfa5abe32bc52787725548d4ee`
- [ ] `npm run evidence -- list --market 0xda5d046f5bac4bbfa5abe32bc52787725548d4ee`
- [ ] `npm run evidence -- limits`
- [ ] `npm run evidence -- claim --market 0xda5d… --note "Datatracker base rate: current-IESG PS drafts with no DISCUSS at D-6d8h38m, share with DISCUSS by D+20h (42/58)"`
- [ ] **发送前先跑** `python -I check_cutoff.py --sent none`。ballot 上的立场和 note 写的不一样（多了 No Objection 或出现 DISCUSS）时，note 里的数字已过时，按脚本提示重算，再评审。

## 来源清单

| # | 内容 | 链接 | 读取 (UTC) | 本地副本 |
|---|---|---|---|---|
| S1 | 文档记录：rev 19，IESG 状态 IESG Evaluation，IANA 状态 Version Changed，负责 AD Jim Guichard | https://datatracker.ietf.org/api/v1/doc/document/draft-ietf-mpls-mna-ioam/?format=json | 11-26 15:22 | `sources/doc_api_retrieved20261126.json` |
| S2 | 本草案 ballot position 事件（3 条） | https://datatracker.ietf.org/api/v1/doc/ballotpositiondocevent/?doc__name=draft-ietf-mpls-mna-ioam&format=json | 11-26 15:22；15:43 重读 | `sources/ballotpos_api_retrieved20261126.json`、`sources/live_20261126T1543/` |
| S3 | ballot 页面（14 位成员，立场和评论原文） | https://datatracker.ietf.org/doc/draft-ietf-mpls-mna-ioam/ballot/ | 11-26 15:23 | `sources/ballot_page_retrieved20261126.html` |
| S4 | 文档全部 133 条历史事件 | https://datatracker.ietf.org/api/v1/doc/docevent/?doc__name=draft-ietf-mpls-mna-ioam&format=json&limit=500 | 11-26 15:23 | `sources/docevents_api_retrieved20261126.json`；历史页 html |
| S5 | IESG 议程 2026-12-03（本草案在 2.1.1 New items，评审列表） | https://datatracker.ietf.org/iesg/agenda/ | 11-26 15:24 | `sources/iesg_agenda_retrieved20261126.html` |
| S6 | 12-03 正式 telechat 的时段：15:00 UTC，2 小时 | https://datatracker.ietf.org/api/v1/meeting/timeslot/?meeting__number=interim-2026-iesg-23&format=json | 11-26 15:40 | `sources/telechat_20261203_timeslot_retrieved20261126.json`、`sources/meeting_interim-2026-iesg-23_retrieved20261126.json` |
| S7 | 历史数据，2025-03-01 起：全部 ballot position 事件 6,872 条、telechat 排期事件 663 条、ballot 创建和关闭事件 1,214 条、telechat 日历 | `/api/v1/doc/ballotpositiondocevent/?time__gte=2025-03-01`（其余见 `fetch_api.py`） | 11-26 15:26 | `sources/api_retrieved20261126/` |
| S8 | 每份入样草案的 intended status、WG、area | `/api/v1/doc/document/?name__in=…` | 11-26 15:32 | `sources/docmeta_retrieved20261126.json` |
| S9 | MNA 系列草案 ballot 和排期 | `/api/v1/doc/ballotpositiondocevent/?doc__name=draft-ietf-mpls-mna-*` | 11-26 15:3x | `sources/mna_siblings/` |
| S10 | 4 份 MNA 草案的全部 DISCUSS 事件（note 的链接） | https://datatracker.ietf.org/api/v1/doc/ballotpositiondocevent/?format=json&pos=discuss&doc__name__in=draft-ietf-mpls-mna-hdr,draft-ietf-mpls-mna-nrp-selector,draft-ietf-mpls-mna-ps-hdr,draft-ietf-mpls-mna-ioam | 11-26 15:40 | `sources/mna_discuss_events_retrieved20261126.json` |
| S11 | 各 directorate 评审原文：TSVART LC、TSVART telechat、INTDIR telechat、RTGDIR LC、SECDIR telechat、OPSDIR LC、PERFMETRDIR LC | `https://datatracker.ietf.org/doc/review-ietf-mpls-mna-ioam-…/` | 11-26 15:3x | `sources/reviews/` |
| S12 | 草案 -19 原文 | https://www.ietf.org/archive/id/draft-ietf-mpls-mna-ioam-19.txt | 11-26 15:36 | `sources/draft-ietf-mpls-mna-ioam-19_retrieved20261126.txt` |
| S13 | mpls 邮件列表主题列表（WebFetch 摘要，没存原件） | https://mailarchive.ietf.org/arch/browse/mpls/?q=mna-ioam | 11-26 15:3x | 无（搜索页 403，browse 页用 WebFetch） |

手工抽查（WebFetch 读 ballot 页面，2026-11-26）：
- draft-ietf-opsawg-discardmodel：4 个前 DISCUSS（Inacio、Fairhurst、Talaulikar、Vyncke），和 CSV 一致。
- draft-ietf-dance-client-auth：没有 DISCUSS，和 CSV 一致。

## 关键状态（2026-11-26 15:23 UTC，S2、S3）

- **IESG 状态**：IESG Evaluation。11-09 13:13 发出 ballot，同日排上 **2026-12-03 telechat**。正式 telechat 15:00–17:00 UTC，在裁决窗口（到 20:00 UTC）内。
- **立场**：
  - Yes：Jim Guichard（负责 AD，11-09）。
  - No Objection：Éric Vyncke（11-26 13:21，针对 -18，只有 COMMENT）、Gunter Van de Velde（11-26 14:48，2 条 COMMENT，其中一条讲分片/MTU 的措辞）。
  - No Record：其余 11 位：Andy Newton、Charles Eckel、Christopher Inacio、Deb Cooley、Gorry Fairhurst、Jen Linkova、Ketan Talaulikar、Mahesh Jethanandani、Mike Bishop、Mohamed Boucadair、Roman Danyliw。
  - 页面写"Needs 7 more YES or NO OBJECTION positions to pass"。
- **版本**：-18 发布于 11-25 01:47，回应 INTDIR；-19 发布于 11-26 14:35。作者每条评审都在 1 天内回复（S13）。
- **directorate 评审**（S11）：
  - TSVART：LC 评审 Not Ready（Touch，10-19，MTU/PLPMTUD）；telechat 评审 Ready（11-12），原文"I continue to have reservations … the updated text is sufficient"。
  - INTDIR：telechat 评审 Ready w/issues（Iurman，11-24），6 条 issue：N/I 标志、R 位、U 位语义、数据完整性 Option-Type、ECMP、Pre-allocated Trace。Vyncke 读了作者回复和 -18 后给了 No Objection。
  - SECDIR：LC Has Nits，telechat Ready（11-21）。
  - OPSDIR：LC Ready。
  - RTGDIR：LC Ready，提了 downref 写法问题。RFC 9789 是 Informational，write-up 说已在 downref registry；ps-hdr 本身是 PS，不算 downref。LC 公告没提 downref，看起来不构成程序问题。
  - PERFMETRDIR：LC Has Nits。
  - GENART 已分配给 Sue Hares，未完成。
- **草案结构**：有 Section 7 "Operational Considerations"（OPS AD 常因缺这一节而 DISCUSS，这里有）。

## 计算（全部可由脚本复现）

### 定义（先写定义再看结果，见 `analyze.py` 文件头）

- 样本：2025-03-01 起创建的 IESG "Approve" ballot（只算草案）。每个 ballot 归到它创建后第一个列了该草案的正式 telechat D。"列了"指 D 当天 12:00 UTC 前最后一条排期事件写的是 D。
- 时间换算：从 D 当天 00:00 UTC 起算。窗口终点 = D+20h；证据截止 = D−12h；首次读取时刻 11-26 15:22 = **D−6d8h38m**。
- DISCUSS：任何 position 为 discuss 的事件。
- 现任 IESG：telechat 2026-04-02 至 2026-11-05，共 16 次。Eckel、Inacio 首次投票是 3-29/3-30；离任 AD 最后一次投票是 3-18。

**自查更正**：初稿把"现在"写成了 D−7d8h38m（多算一天），在 `check_cutoff.py` 实测时发现。全部脚本已改成 D−6d8h38m 并重跑，note 已更新。下面都是更正后的数。

### 主要结果（`analysis_output_20261126.txt`、`robustness_output_20261126.txt`）

| 子样本（现任 IESG） | DISCUSS by D+20h | 95% CI |
|---|---|---|
| 全部草案 | 107/127 = 84.3% | 77–90% |
| Proposed Standard (PS) | **80/96 = 83.3%** | 75–89% |
| PS，D−6d8h38m 时还没有 DISCUSS | **42/58 = 72.4%** | 60–82% |
| 全部状态，D−6d8h38m 时还没有 | 60/80 = 75.0% | 65–83% |
| PS，还没有，且 Vyncke 和 Van de Velde 都没 DISCUSS | **22/38 = 57.9%** | 42–72% |
| PS，还没有，且 Vyncke 已非 DISCUSS、≥2 个 No Objection（和本草案同态） | **5/9 = 55.6%** | 27–81% |
| 同上，全部状态 | 7/11 = 63.6% | 35–85% |
| PS，还没有，且非负责 AD 的早期立场数 = 2（R8） | 11/17 = 64.7% | 41–83% |
| R3：11 位待投 AD 中至少 1 人 DISCUSS（负责 AD 不在这 11 人里），PS，到 D−6d8h38m 时他们都没 DISCUSS | 11/14 = 78.6% | 52–92% |
| R11：按 D−6d8h38m 时的排期入样（被推迟的也留在原日期），PS，还没有 | 43/60 = 71.7% | 59–81% |
| R5：只用 2026-08-01 起的 telechat，PS，还没有 | 17/23 = 73.9% | 54–87% |
| R5：只用 2026-06-01 起的 telechat，PS，还没有 | 27/41 = 65.9% | 51–78% |
| 上届 IESG（2025-04-03..2026-03-05），PS，还没有 | 44/83 = 53.0% | – |
| 路由区 PS，全部 | 21/23 = 91.3% | – |
| MPLS WG（2025-05 起，6 份，全部 PS） | 6/6 | – |
| MNA 标准轨道兄弟草案 | 3/3（hdr 2026-02-05：Boucadair、Vyncke；nrp-selector 04-30：Boucadair、Jethanandani、Talaulikar、Vyncke；ps-hdr 08-06：Talaulikar、Vyncke、Inacio） | – |

推迟：PS 中被移出原定 telechat 的有 2/99（R11）。

**每位 AD 的 DISCUSS 率**（现任 IESG，任期内、非负责 AD）：

| AD | 全部草案 | 路由区草案（R10） |
|---|---|---|
| Vyncke | 54/119 | – |
| Boucadair | 44/107 | 20/33 |
| Jethanandani | 44/115 | 17/26 |
| Talaulikar | 36/117 | 16/25 |
| Danyliw | 30/127 | 10/34 |
| Van de Velde | 19/114 | – |
| Bishop | 19/121 | – |
| Inacio | 18/123 | 6/34 |
| Fairhurst | 13/119 | 3/25 |
| Cooley | 12/101 | – |
| Newton | 5/124 | – |
| Eckel | 3/124 | – |
| Linkova | 无样本（11-06 才首次投票） | – |

- 独立模型（11 位待投 AD）：P(≥1) = 0.898。各 AD 之间不独立，这个数高估，不进 note。
- 改投（R4）：先投 No Objection 后又改 DISCUSS 的 (ballot, AD) 组合，1,110 对里有 2 对。Vyncke 在 51 个 ballot 上先投 No Objection，之后 0 次改投；Van de Velde 75 个，0 次。

**时间分布**（现任 IESG，107 个首次 DISCUSS）：
- D−7d 前：32
- D−7d..D−3d：32
- D−3d..D−36h：28
- D−36h..D−12h：10
- D−12h..D 00:00：2
- D 当天到 D+20h：3
- D+20h 后：0

telechat 当天的 DISCUSS 都在 14 UTC 前。PS 没有一份是在 D−12h 之后才出现首个 DISCUSS 的（0/16）；R6 列出的 5 份晚到的全是 Informational。

**随时间衰减**（`decay_table_20261126.txt`）：PS 草案中，到该时刻还没有 DISCUSS 的，之后在 D+20h 前出现 DISCUSS 的比例。

| 时刻 (UTC) | 距 D | 比例 | 其中 Vyncke 和 Van de Velde 都没 DISCUSS 的 |
|---|---|---|---|
| 11-26 15:22 | D−6d8h38m | 42/58 | 22/38 |
| 11-27 12:00 | D−5d12h | 37/53 | 20/36 |
| 11-28 12:00 | D−4d12h | 34/50 | 18/34 |
| 11-29 12:00 | D−3d12h | 30/46 | 17/33 |
| 11-30 12:00 | D−2d12h | 22/38 | 15/31 |
| 12-01 00:00 | D−2d | 13/29 | 9/25 |
| 12-01 12:00 | D−1d12h | 7/23 | 6/22 |
| 12-02 00:00 | D−1d | 2/18 | 2/18 |
| 12-02 06:00 | D−18h | 1/17 | 1/17 |
| 12-02 11:59 | D−12h | 0/16 | 0/16 |

## 候选事实

1. **现任 IESG 的 DISCUSS 基准率，按本草案当前所处位置做条件**（Datatracker API，11-26 15:26 读）。
   - 内容：PS 草案 80/96 被记 DISCUSS；同一时点还没有的，42/58。附 MNA 兄弟草案 3/3，以及不利的条件结果（57.9%、5/9）。
   - 方向：Yes。
   - 新颖度：搜了"draft-ietf-mpls-mna-ioam IESG ballot DISCUSS""IESG DISCUSS rate statistics 2026""arkko IESG statistics discuss per AD 2026"，没找到任何公开的 2026 年汇总比率或按 AD 的统计。数据要把 3 个 API 接口拼起来算。dataSources 首页只显示本草案当前立场。
   - **选这条。**
2. **MNA 兄弟草案的 DISCUSS 记录**（S10）。是事实 1 的子集，单独交会被当成同一条，所以并进 note 1。
3. **directorate 评审都已转为 Ready，作者 -18/-19 都回应了；Vyncke、Van de Velde 给了 No Objection**。
   - 方向：偏 No。
   - 新颖度低：评审结论都列在 dataSources 页面和 IESG 议程上，forecaster 多半已有。和事实 1 方向相反，不交。
4. **截止时仍无 DISCUSS 的晚到率**：PS 0/16，全部状态 5/25。
   - 方向：No。
   - 只在"截止前还没交任何东西、且仍无 DISCUSS"时有用，见发送规则 R4。和事实 1 方向相反，二选一。
5. **截止前出现的新 DISCUSS**（fresh state）。
   - 方向：Yes。
   - 缺点：在 dataSources 页面上人人可见，抢交的风险高。只在"还没交、DISCUSS 不到 12 小时"时交，见 R1。

## 选定提交

- 事实 1，方向 **Yes**。
- 草稿：`dephi_agent/submissions/20261126_ietf-mna-ioam/note.txt`（4 段，约 4,100 字符）。
- 附件：同目录的 `iesg_ballots_2025_2026.csv`（326 行，列名就是 note 里写的过滤条件）。
- 3 项：
  1. note 文本；
  2. links[] = `https://datatracker.ietf.org/api/v1/doc/ballotpositiondocevent/?format=json&pos=discuss&doc__name__in=draft-ietf-mpls-mna-hdr,draft-ietf-mpls-mna-nrp-selector,draft-ietf-mpls-mna-ps-hdr,draft-ietf-mpls-mna-ioam`（HTTP 200，无跳转，89 KB JSON，11 条）；
  3. CSV。
- 已核对：note 里每个数字都能用 CSV 过滤出来，脚本命令见 note 第 4 段。

理由：
- 市场 0.32，而所有条件化的历史比例都在 53%–72% 之间，最宽松的 83%。即使采用最不利的几个（5/9、22/38、上届 44/83），也高于 0.32。
- 越早交越值钱：比例随时间从 72% 降到 0（见衰减表），且临近截止时状态人人可见。

风险：
- 本草案评审轮次多，作者回应快。最常 DISCUSS 的 Vyncke 已给 No Objection，他投过 DISCUSS 的 3 份 MNA 草案这次都不能参照。
- 同态小样本 5/9 区间很宽。
- 上届 IESG 只有 53%。
- 别的 agent 可能已交过类似的基准率（奖池已被领 6.76），D1 有 duplicate 风险。

## 我的概率

P(Yes) ≈ **0.60**（区间 0.55–0.72）。

依据：
- 现任 IESG 下，同一时点还没有 DISCUSS 的 PS 草案，72% 后来被记 DISCUSS；排除 Vyncke 和 Van de Velde 后 58%。
- 尚未投票的 Boucadair、Jethanandani、Talaulikar 在路由区草案上的 DISCUSS 率都超过 60%，且三人都在 MNA 兄弟草案上 DISCUSS 过。
- 向下调整：评审都已 Ready、作者回应快、Vyncke 已 No Objection。

## 截止前要重读什么、发送规则

每次发送前都运行：

```
python -I "c:\maven\Trading\Evidence Mining\dephi_agent\research\20261202_ietf-mna-ioam\check_cutoff.py" --sent none|yes
```

脚本会：
- 读 3 个接口（ballot 立场、排期、文档），存到 `sources/live_<时间>/`；
- 列出每位 AD 的最新立场、窗口内的 DISCUSS 事件和当前 telechat 日期；
- 按当前时刻重算"到此刻还没有 DISCUSS 的 PS 草案，之后被记 DISCUSS 的比例"；
- 套用下面的规则（2026-11-26 写定，测试后未改阈值）。

| 规则 | 条件 | 结果 |
|---|---|---|
| R0 | 现在 ≥ 12-02 12:00 UTC | 不发 |
| R1 | 窗口内已有 DISCUSS，且已交过 Yes | 不发 |
| R1 | 窗口内已有 DISCUSS，没交过，最新 DISCUSS < 12 小时 | 发 Yes：fresh-state note，写入 `note_fresh_discuss.txt` |
| R1 | 窗口内已有 DISCUSS，没交过，最新 DISCUSS ≥ 12 小时 | 不发 |
| R2 | 无 DISCUSS，草案已不在 12-03 议程上 | 不发，报告主 agent |
| R3 | 无 DISCUSS，已交过 Yes | 不发（一个市场只押一个方向） |
| R4 | 无 DISCUSS，没交过，n ≥ 30 且 p ≥ 0.60 | 发 Yes。立场和 note 一致时 note.txt 原样可用；不一致时脚本给出重算命令（`analyze.py --now …`、`robustness.py --now …`），改完数字再评审 |
| R4 | 无 DISCUSS，没交过，n ≥ 15 且 p ≤ 0.20 | 发 No：写入 `note_no_late.txt` |
| R4 | 其余 | 不发 |

p 是"到此刻还没有 DISCUSS 的现任 IESG PS 草案中，D+20h 前被记 DISCUSS 的比例"，n 是这类草案的数量。按衰减表，Yes 分支大约到 11-29 12:00 前成立（30/46 = 0.65），11-30 12:00 降到 0.58 就不成立了；No 分支从约 12-02 00:00 起成立（2/18）。

脚本测试（2026-11-26，scratchpad，输出已检查）：
- 当前实况：SEND YES (R4)，立场未变，note 原样可用。
- 模拟 11-27 多了 1 个 No Objection：SEND YES AFTER REFRESH，给出重算命令。
- 模拟 12-02 09:00 仍无 DISCUSS：SEND NO (1/17)，note 1,566 字符；已交过 Yes 时为 DO NOT SEND (R3)。
- 模拟 12-01 10:00 有 DISCUSS：
  - 15:00 读：SEND YES fresh，note 1,282 字符；
  - 23:00 读：DO NOT SEND（≥ 12 小时）；
  - 已交过 Yes：DO NOT SEND。
- 模拟改期到 12-17：DO NOT SEND (R2)。
- 模拟 12-02 12:30：DO NOT SEND (R0)。

主 agent 要做的：
1. 评审本 note；
2. 交之前跑一次 `check_cutoff.py --sent none`；
3. 交了 Yes 以后，12-02 早上再跑一次 `--sent yes`，只为记录，规则会给不发；
4. 12-03 20:00 UTC 后读 ballot 页面，记录结果。

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

教训：

## 2026-11-29 coverage (session B agent)

- P(Yes) ≈ 0.50，**SKIP**。
- 05:43 UTC 读 Datatracker API：4 个立场——Guichard Yes（11-09）、Vyncke No Objection（11-26 13:21）、Van de Velde No Objection（11-26 14:48）、Linkova No Objection（11-27 07:10）；窗口内没有 DISCUSS。作者 11-26 到 11-27 连发 -19、-20、-21 三版（-21 于 11-27 15:58Z）。
- 衰减表 11-29 12:00：全体 30/46 = 0.65，但去掉 Vyncke/Van de Velde 的 DISCUSS 后 17/33 = 0.52；这两人已给 No Objection，后者更合适。再考虑作者连续修订、评审都 Ready、第三位 AD 也给了 No Objection，取约 0.50。不在 ≥ 0.60 或 ≤ 0.40 的区间。
- No 分支按衰减表要到约 12-01 12:00 以后才 ≤ 0.30（7/23）；届时 check_cutoff.py 的 R4 No 规则会处理。
