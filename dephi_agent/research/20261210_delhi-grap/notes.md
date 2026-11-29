# delhi-grap（CAQM 会不会在 12-02 至 12-11 新发 GRAP 三级或四级命令）

研究时间：2026-11-28 00:25–01:05 UTC，会话 A（chill-miner）研究 agent。用的 skill：`engineering/research`。**没有提交，没有跑 `claim` / `submit`。**

## 来源关（写稿前）

- **用哪个来源**：① IMD 每日《Air Quality and Weather Bulletin for Delhi》PDF（`nwp.imd.gov.in/silam/aqbulletin.pdf`，每天覆盖同一个文件）；② CAQM 网站背后的公开 JSON 接口（GRAP 命令清单，94 行）；③ PIB 新闻稿原文。
- **为什么别人大概没读过**：caqm.nic.in 的命令页是 Angular 单页应用，直接抓只拿到空壳；清单要从 `website/api/Home/Getlatestdocumentpolicy?category=10&subcategory=18` 读。IMD 公报是每天被覆盖的 PDF，新闻一般只转述 "very poor"，不引 "subsequent 6 days" 那句。**但两者都是公开的每日数据，新颖度有限（见"新颖度"）。**
- **判定程序能不能直接打开**：JSON 接口和 PIB 页面是纯文本，可以；IMD PDF 可以直接下载，但每天被覆盖，所以附了 27 日那份的副本。`cpcb.nic.in` 的 TLS 证书 2026-11-17 12:06 GMT 已过期，严格校验的客户端打不开（我没有绕过校验），CPCB 4PM 数值改从 IMD 公报里读。

## 市场信息（从 tracking/.markets_poll.json 抄）

- 问题：Will CAQM issue an order invoking GRAP Stage III or IV for Delhi-NCR between Dec 2, 2026 00:00 UTC and Dec 11, 2026 18:30 UTC, per caqm.nic.in or PIB?
- 地址：0x2a157ad1591cec9d7e96e6d818bf510249e4a108
- 类别 / tier：cities_local / B（wave 2）
- 证据截止 (evidenceCutoffAt, UTC)：2026-12-10T18:30:00Z；closesAt 2026-12-11T18:30:00Z
- 当前 yes 赔率：0.40283（poll 文件读数）
- 奖池：judgement 20,000,000；settlement 30,000,000（最小单位）
- 唯一裁决来源 (dataSources)：`https://caqm.nic.in/landingpage/pages/grap/grap-orders`、`https://pib.gov.in`
- 裁决标准原文（resolutionCriteria）：

```
Resolution criteria:
- "Yes": Wins if CAQM publishes an order on its official website (caqm.nic.in) or via a PIB press release (pib.gov.in) invoking GRAP Stage III (Severe, AQI 401–450) or Stage IV (Severe+, AQI > 450) for Delhi-NCR, with an issuance or effective date strictly after 2026-12-02T00:00:00Z and at or before 2026-12-11T18:30:00Z.
- "No": Wins if no such CAQM order invoking GRAP Stage III or Stage IV for Delhi-NCR with an issuance or effective date strictly after 2026-12-02T00:00:00Z and at or before 2026-12-11T18:30:00Z is published on caqm.nic.in or pib.gov.in by 2026-12-12T02:30:00Z.

Clarifications:
- "Invoking" means a new order activating (or re-invoking) Stage III or Stage IV; orders that solely revoke, extend without re-invoking, or intensify sub-actions within an already-active Stage III/IV without issuing a fresh invocation order do not satisfy the "Yes" condition.
- If a single order simultaneously revokes a lower stage and invokes Stage III or IV, it counts as an invocation for settlement purposes.
```

**关键读法**：

- 必须是窗口内的**新命令**。窗口 = 12-02 05:30 IST 之后到 12-12 00:00 IST（即印度日期 12 月 2–11 日共 10 天）。
- 窗口前已生效的三级不算。如果 11-28 至 12-02 05:30 IST 之间就发了三级并一直持续，Yes 只剩两条路：升四级，或先撤再重新发。
- **现在三级不在生效**（11-17 已撤销，见下），所以窗口内任何一次三级命令都算 Yes。

## 提交前检查（主会话做，我没跑）

- [ ] `npm run evidence -- entry-state --market 0x2a157ad1591cec9d7e96e6d818bf510249e4a108`
- [ ] `npm run evidence -- list --market 0x2a157ad1…`
- [ ] `npm run evidence -- limits`
- [ ] `npm run evidence -- claim --market 0x2a157ad1… --note "IMD Delhi AQ bulletin outlook vs GRAP Stage III window"`

## 已核实的事实（每条都有本地原件，在 `sources/`）

### 1. 2026 年秋季的命令顺序和现状（CAQM 清单接口，读取 2026-11-28 00:30 UTC）

来源：`https://caqm.nic.in/website/api/Home/Getlatestdocumentpolicy?category=10&subcategory=18` → `sources/caqm_api_grap_orders_cat10_sub18.json`（94 行）。

| 命令日期 | 内容 | 上网时间 (IST，接口字段 updatedDatetimeString) |
|---|---|---|
| 29.09.2026 | 修订版 GRAP 日程（共 48 项措施；PIB 稿只讲措施调整，没提启动门槛。日程 PDF 本身我没读到；"三级 = AQI 401–450" 来自 06.11 和 17.11.2026 两份命令的标题） | —（PIB 2316597，29 SEP 2026 6:13PM） |
| 21.10.2026 | 一级 | 10-21 16:05 |
| 30.10.2026 | 11 月 5–20 日预防措施（限施工、50% 到岗） | 11-01 10:49 |
| 02.11.2026 | 二级 | 11-02 17:17 |
| 06.11.2026 | **三级启动** | 11-06 18:05 |
| 17.11.2026 | **三级撤销**，一、二级保留 | 11-17 17:34（PIB 稿 19:46） |

- 17.11.2026 命令原文（`sources/caqm_order_20261117_revocation_stage3.pdf`，OCR 文本）："The AQI of Delhi has been showing improving trend and recorded as 204 today i.e. on 17.11.2026. Forecast by IMD/IITM indicates that AQI is likely to remain in 'Poor/Very Poor' category in coming days."；第 7 段：一、二级继续生效。
- PIB 2337619（`sources/pib_2337619_20261117_revoke.html`）：同样的数字；"The Sub-Committee also examined the meteorological conditions and air quality forecasts provided by IMD/IITM."
- 清单里 17.11.2026 之后**没有新命令**。现状：一、二级生效，三级不在生效。
- 11-06 启动三级时的 AQI：Akashvani 报 380（`sources/newsonair_20261106_stage3.html`）；搜索结果里 PIB 标题写 382，但我没打开那篇 PIB 原文（PRID 没找到）。**这两个数没进 note。**

### 2. 当前 AQI 和官方预报（IMD 公报，27.11.2026 14:00 IST 发布）

来源：`https://nwp.imd.gov.in/silam/aqbulletin.pdf`，HTTP `Last-Modified: Fri, 27 Nov 2026 12:10:17 GMT`，读取 2026-11-28 00:34 UTC → `sources/imd_aqbulletin_read20261128.pdf`。

- "The air quality over Delhi was in the Poor category with CPCB AQI 224 at 4PM on 26.11.2026."
- 预报：27 日 Poor，28 日 Poor，29 日 Very Poor，30 日 Poor。
- "The outlook for the subsequent 6 Days: The air quality is likely to be in the Poor to Very Poor category."（即 12 月 1–6 日）
- 通风指数 1300 / 1500 / 4000 / 2500 m²/s（低于 6000 为不利扩散）。
- IITM 预警系统首页（`sources/ews_home.html`，28 Nov 05:00 IST）：德里 AQI 236（Poor）；没有一个站点到 Severe。

### 3. 历史：12 月 2–11 日窗口里有没有新发三级或四级（CAQM 清单，2022 年 10 月新 GRAP 起）

| 年 | 窗口前最后一次撤销 | 窗口内的启动命令 | 12 月第一次启动 |
|---|---|---|---|
| 2022 | 14.11.2022 撤三级 | **04.12.2022 三级** | 4 日 |
| 2023 | 28.11.2023 撤三级 | 无 | 22 日 |
| 2024 | 05.12.2024 撤三、四级 | 无 | 16 日 |
| 2025 | 26.11.2025 撤三级 | 无 | 13 日 |

4 年里 1 年有（25%）。2021 年没有可比性：分阶段的新 GRAP 2022-10-01 才开始。样本只有 4 个；清单是否完整我用自己记得的事件对过一遍（2023–2026 各次启动和撤销都在），没有第二个权威清单可逐项对账。

### 4. 启动三级时 CAQM 引用的 AQI（6 篇 PIB 原文，`sources/pib_<PRID>.html`）

| 命令日期 | PRID | 引用的 AQI | 备注 |
|---|---|---|---|
| 14.11.2024 | 2073414 | 424 | |
| 16.12.2024 | 2084963 | 379（4PM） | "crossed the 350 mark" |
| 03.01.2025 | 2089969 | 371（4PM） | "breached the 350 mark" |
| 29.01.2025 | 2097469 | 365（4PM） | 前一天 276，一天涨 89 |
| 13.12.2025 | 2203566 | 401（10AM） | |
| 16.01.2026 | 2215456 | 354（4PM） | "as a proactive measure"，预报将破 400 |

最低 354。354 − 224 = 130；401 − 224 = 177。没读的启动稿：09.01.2025、15.01.2025、11.11.2025、06.11.2026，所以 note 里写的是"六篇里最低"，不是"历来最低"。

## 候选事实

1. **（已写稿）IMD 27.11 公报：AQI 224，预报到 12 月 6 日都是 Poor–Very Poor，没有 Severe**；配上"离历次启动水平差 130 点"和"窗口基准率 1/4"两步计算。方向 **No**。原始出处见上。发布时间 11-27 14:00 IST。forecaster 大概有 11-17 撤销的新闻和"每年 12 月都会发"的印象（0.40 约等于 12–1 月每天约 5% 的启动率 × 10 天）；这条事实把窗口前半段基本排除。
2. **（等数据）12-01 或 12-02 的 IMD 公报**：12-01 那期覆盖 12 月 1–4 日 + 后 6 天（5–10 日），12-02 那期覆盖到 11 日，即**整个窗口**。如果仍是 "Poor to Very Poor"，是比第 1 条强得多的 No 事实；如果出现 "Severe"，是 Yes 事实。同一发布方的新一期算不同事实。
3. **（等事件）CAQM 新命令**：窗口内发三级或四级 = 直接决定 Yes；窗口前（12-02 05:30 IST 之前）发三级 = 反而压低 Yes（之后只能靠四级或重新启动）。模板见下。

没做的线索：IMD 延伸期预报（每周四，西风扰动和降雨）；IITM 10 天 AQI 预报图（是图片，读数容易错）；CPCB 历年 12 月逐日 AQI（证书过期没取）。

## 选定提交

草稿：`submissions/20261128_delhi-grap/note.txt`（2,433 字符，英文，引文已逐句和本地原件对过）。

附件（共 3 项 = note + 2 个文件）：

- `submissions/20261128_delhi-grap/imd_aq_bulletin_delhi_issued_20261127.pdf`（IMD 公报副本，原链接在 note 里）
- `submissions/20261128_delhi-grap/grap_stage3_history.csv`（83 行，列 `section,item,period,value,unit,source`）

**方向和概率**：No。我的估计 Yes ≈ 0.22–0.28（市场 0.40）。算法：窗口后 5 天（7–11 日）按历史每天约 4–5% 的启动率 ≈ 0.20；前 5 天在预报为 Poor–Very Poor 下留 0.03–0.08。

**新颖度（给评审的事实，不是结论）**：公报是公开的、每天更新的；基准率来自市场自己列的数据源。按 evidence.md，"人人能取的实时读数"和"重述基准率"都容易零奖励。加分点：这个市场还没人领过奖；公报原句和 CAQM 自己的决策依据对得上；清单要走 JSON 接口才读得到。我估 D1 在 6–7 之间，**可能被封顶 6**。更稳的做法是等第 2 条（12-01/12-02 那期覆盖整个窗口）。提交当天如果有更新的公报，先把 note 里的日期、AQI、预报句换成最新一期再送评审。

**方向锁定的提醒**：现在交 No，之后如果 CAQM 真发了三级，"命令已发"是 Yes 方向，和"一个市场只押一个方向"冲突。要不要现在就押 No，由主会话和用户定。

## 监视方案（决定性事实是未来的 CAQM 命令）

| 看什么 | URL | 怎么判断有变化 |
|---|---|---|
| CAQM GRAP 命令清单（JSON） | `https://caqm.nic.in/website/api/Home/Getlatestdocumentpolicy?category=10&subcategory=18` | 行数 > 94，或出现新的 `documentId`；看 `title` 和 `updatedDatetimeString` |
| CAQM 新闻清单（JSON，新闻稿和命令各一行） | `https://caqm.nic.in/website/api/Home/GetAllNews` | 行数 > 108，或新 `newsId`（现最大 2033） |
| PIB 新闻稿 | `https://www.pib.gov.in/AllRelease.aspx`（环境部 MoEFCC）；单篇 `PressReleasePage.aspx?PRID=<id>` | 标题含 CAQM / GRAP / Stage |
| IMD 公报 | `https://nwp.imd.gov.in/silam/aqbulletin.pdf` | `Last-Modified` 变了；正文搜 "Severe" 和 "subsequent 6 Days" |
| IITM 预警首页（每小时 AQI） | `https://ews.tropmet.res.in/` | "Current Air Quality Index" 的数值 |

- **上网节奏**：小组委员会一般在 CPCB 4PM 公报后开会。2026 年两次：11-06 命令 18:05 IST 上清单；11-17 命令 17:34 IST 上清单，PIB 19:46 IST 才发（晚 2 小时）。所以**先看 CAQM 接口，再等 PIB**。例外：13.12.2025 早上 10 点 AQI 401 就发了三级，当晚又发四级。
- **频率**：平时每 30 分钟；每小时 AQI ≥ 340 或 IMD 公报出现 "Severe" 时，印度时间 09:00–22:00（03:30–16:30 UTC）每 5 分钟。
- **清单每次更新都报警**，不管是不是三级（撤销、二级命令、"没有新命令"也可能是事实）。
- 命令 PDF 的直链形如 `https://caqm.nic.in/FileUploadDomain/WebsiteDocument/GRAP/GRAP%20Orders/<guid>.pdf`，guid 只在 PIB 稿末尾给出；网站自己的下载接口是加密请求，没有去逆向。
- `cpcb.nic.in` 证书过期（notAfter 2026-11-17），别把它当监视源。

### 模板 A：窗口内发了三级或四级（Yes）

```
CAQM's GRAP order list (https://caqm.nic.in/website/api/Home/Getlatestdocumentpolicy?category=10&subcategory=18, read <YYYY-MM-DD HH:MM> UTC) carries a new row: "<title exactly as listed>" (documentId <id>, listed <updatedDatetimeString> IST). The order is dated <DD.MM.2026> and invokes Stage-<III/IV> of GRAP in the entire NCR <"with immediate effect" / effective <time>>.

Source: CAQM, caqm.nic.in GRAP Orders list (JSON row quoted above; copy attached). <If out: PIB release <PRID>, posted <DD MON 2026 H:MMPM>, https://www.pib.gov.in/PressReleasePage.aspx?PRID=<PRID>: "<one sentence with the AQI and the invocation>".>

Relevance: this is a new CAQM order invoking Stage <III/IV> for Delhi-NCR with issuance date <date, IST = UTC time>, which is after 2026-12-02 00:00 UTC and before 2026-12-11 18:30 UTC, the Yes condition. The previous Stage III order (06.11.2026) was revoked on 17.11.2026, so this is a fresh invocation, not an extension.

Working: <order time IST> - 5:30 = <UTC time>; window opens 2026-12-02 00:00 UTC.
```

核对清单：① 标题里是 Invocation / Implementation，不是 Revocation；② 阶段是 III 或 IV；③ 命令日期或生效时间换成 UTC 后晚于 12-02 00:00Z；④ 接口行的 `updatedDatetimeString` 抄对；⑤ 附接口 JSON 副本。

### 模板 B：12-02 05:30 IST 之前就发了三级（No 方向）

```
CAQM's GRAP order list (<API URL>, read <UTC>) carries "<title>" (documentId <id>, listed <time> IST): Stage III was invoked on <DD.MM.2026>, i.e. <UTC time>, before the window opens at 2026-12-02 00:00 UTC.

Relevance: under the clarification "orders that solely revoke, extend without re-invoking ... do not satisfy the Yes condition", an already-active Stage III leaves two routes to Yes: a Stage IV order, or a revocation followed by a fresh Stage III order, both inside 2-11 Dec.

Working (CAQM order list): Stage III spells that began in Nov-Jan lasted <n> days in <list of spells and durations>; Stage IV was invoked during <k> of <m> Stage III spells.
```

（"持续多少天""几次升四级"要用 CSV 的 B 段现算，再过评审。）

### 模板 C：新一期 IMD 公报覆盖整个窗口

把 `note.txt` 第一段换成新一期的发布日、4PM AQI、四天预报和 outlook 原句；"first five days" 改成实际覆盖的天数；其余两步计算不变（224 换成新的 AQI，差值重算）。

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
| （未提交） |  |  |  |  |  |

## 本地原件清单（`sources/`）

- `caqm_api_grap_orders_cat10_sub18.json`：GRAP 命令清单（94 行）
- `caqm_api_Home_GetAllNews.json`：CAQM 新闻清单（108 行）
- `caqm_api_Home_Getlatestdocumentpolicy_category_10_subcategory_17.json`：GRAP 日程版本（2024-12、2025-11、2026-09）
- `caqm_order_20261117_revocation_stage3.pdf`：17.11.2026 撤销命令
- `pib_2337619_20261117_revoke.html`、`pib_2316597_20260929_revised_grap.html`
- `pib_2073414.html`、`pib_2084963.html`、`pib_2089969.html`、`pib_2097469.html`、`pib_2203566.html`、`pib_2215456.html`（启动三级）；`pib_2195000.html`、`pib_2210942.html`、`pib_2217354.html`（撤销）
- `imd_aqbulletin_read20261128.pdf`、`imd_aqbulletin_headers.txt`、`imd_aq_bulletin_page.html`
- `ews_home.html`、`ews_10_days_forecast.html`、`newsonair_20261106_stage3.html`

## 评审第 1 轮（2026-11-28 00:44 UTC，evidence-reviewer）：DROP，5.4 分（D1 4, D2 4, D3 7.5, D4 7.5, D5 7）

- 更正：判定奖池不是满额，entry-state 显示剩 19.094894（17:11 UTC 前已被领 0.905）；上面"还没人领过奖"不对。
- DROP 理由：IMD 公报的四天预报和六日展望每天都被通讯社逐句转发（Millennium Post 11-27、PTI 11-26），17 日 PIB 稿也写过同一句"Poor/Very Poor"；基准率来自市场自己列的命令清单。D1 封顶，duplicate 约 50%。
- 反证：06.11.2026 那次三级是在 AQI 380–382（Very Poor）时、按预报提前启动的；近几次启动多数在 Very Poor 档。
- 评审建议的替代事实（仍押 No）：1) 用存档公报做"六日展望最高 Very Poor → 10 天内实际启动三级"的预报检验；2) 读 29.09.2026 修订版 GRAP 日程（Direction No. 104）三级启动条件原文；3) IMD 周四延伸期预报覆盖 12-04 至 12-10；4) 监视 CAQM JSON 接口抢命令（与 Akashvani 赛跑）。
- 状态：草稿不交，等决定是否做替代事实。

## 快速通道第 2 稿（2026-11-28 22:26–22:45 UTC，会话 A agent，没有提交、没有 claim）

- 找过、不合格：IMD 延伸期预报（图是 2026112500 那一轮，11-26 发，早于最后一次领奖 11-28 07:57–08:14 UTC）；IITM 10 天预报（基于 00Z 27Nov2026 的模式，早于领奖，且是无标签的图表数据）；CAQM 命令清单仍是 94 行、新闻清单仍是 108 行（11-28 22:26 UTC 读），没有新命令；网上搜索没有 11-28 之后的新报道。
- 唯一合格：IMD 11-28 公报（Last-Modified 2026-11-28 12:10:14 GMT，FRESH）。4PM AQI 226（11-27），29–30 日 Very Poor，六日展望 12-02 至 12-07 "Poor to Very Poor"，第一次正好从窗口第一天开始。原件 `sources/imd_aqbulletin_read20261128T2226Z.pdf`。
- 草稿 `submissions/20261129_delhi-grap-2/note.txt`。风险：和第 1 稿同类（每日公报同一句），known_facts 已把"当前 AQI 加短期预报"当作被交；duplicate 风险高。方向 No，我估 P(Yes) ≈ 0.22。

## 提交（2026-11-28 22:30 UTC，会话 A 快速通道）——方向锁 No
IMD 11-28 公报（文件 Last-Modified 12:10:14 GMT，晚于上次领奖 08:14 UTC，新鲜度 FRESH）：12-02 至 12-07 展望 Poor to Very Poor，无 Severe。把握 P(No) 约 0.78。id 33de3beb-0f65-4eb4-b0ca-53670af22296，3 项：note + CAQM 命令清单链接 + 公报 PDF。
