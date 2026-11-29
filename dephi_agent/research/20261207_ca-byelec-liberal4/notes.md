# 加拿大 12-07 六场联邦补选：自由党拿 ≥4 席（含三个市场的共用资料）

研究 agent：会话 B（chill-miner-2），2026-11-28 01:20–02:10 UTC。另两个市场的笔记只写各自的部分，共用资料都在本文件：
- Rosemont（Céré/NDP）：[../20261207_ca-byelec-rosemont/notes.md](../20261207_ca-byelec-rosemont/notes.md)
- Brantford（Davis/CPC）：[../20261207_ca-byelec-brantford/notes.md](../20261207_ca-byelec-brantford/notes.md)

## 市场信息（抄自 market.json）

- 问题：Will the Liberals win at least 4 of the 6 Dec 7, 2026 federal by-elections, per Elections Canada's results?
- 地址：0xdd37d817d1c69aaeca3c4cee5e894943f567d604
- 类别 / tier：votes_government / A，wave 2
- 证据截止：2026-12-07T02:30:00Z（= 东部时间 12-06 周日 21:30，**投票日之前**；开票结果用不上）
- 当前 yes 赔率：0.500（market.json 快照）
- dataSources：https://enr.elections.ca/ElectoralDistricts.aspx?lang=e ；https://www.elections.ca/content.aspx?section=res&dir=rep%2Foff&document=index&lang=e
- 裁决标准原文：
  > "Yes": Wins if the Liberal Party of Canada is declared the winner in 4 or more of the 6 federal by-elections held on December 7, 2026 (Brantford—Brant South, Laurier—Sainte-Marie, Rosemont—La Petite-Patrie, Saint-Hyacinthe—Bagot—Acton, Scarborough North, and Yorkton—Melville), based on results reported by Elections Canada strictly after 2026-11-27T17:03:24.244Z and at or before 2026-12-08T10:00:00.000Z. "No": ... fewer than 4 ... Clarifications: A riding is counted as a Liberal win if Elections Canada's election-night results (preliminary or validated) show the Liberal candidate with the highest vote total ... preliminary results posted on enr.elections.ca are used.
- 判定奖池：17.42 / 20（tracking/pots.csv 2026-11-28 01:15Z；已被领 3 次：1.03、0.89、0.66，都很小）。Rosemont 19.42（被领 1 次 0.58），Brantford 19.54（被领 1 次 0.46）。小额说明已交的事实（候选人、2025 结果、全国民调这一类）只让 forecaster 动了一点。

## 来源关（strategy.md 第 4 条要求）

- 用的来源：Elections Canada 网站（robots.txt 只禁 `/pol/can/sof/efr/`，允许抓）。新闻稿、选区页、候选人名单、官方投票结果 table 12、GE45 逐投票所 CSV、补选特别选票（邮寄/办事处投票）数据 CSV。判定程序能直接打开（HTML、CSV）。
- 别人大概没读过的：特别选票 CSV（`/ele/2026/sbv/vbm-vpp-e.csv`，每天更新）、GE45 逐投票所 CSV 里的提前投票所（编号 600–699）分党得票、2026 年 6 场补选相对 GE45 的摆动。
- **不能抓的站**（robots.txt 点名 anthropic-ai / ClaudeBot 禁止）：CBC、CTV、CP24、Radio-Canada、Noovo、Le Devoir、La Presse、Brantford Expositor（Postmedia）。Abacus 的 robots 全站 Disallow。Vote-Scope 的 robots 写"AI 访问即接受其条款"——接受条款要用户点头，所以没抓。这些只通过 WebSearch 摘要当线索，不进 note。允许的：Polling Forecast（显式 Allow ClaudeBot）、Léger（Allow ClaudeBot）、Mainstreet、Est Média Montréal、Élections Québec。
- 注意一个陷阱：选区页 HTML 里有一句 "Due to the postal service disruption, electors will not receive a voter information card"，**它在 HTML 注释 `<!-- -->` 里，页面上不显示**，是模板残留。不能当"邮政中断"的事实用。

## 1. 六个选区（Elections Canada 一手记录，读取 2026-11-28 01:21–01:22 UTC）

候选人名单：EC "This list of confirmed candidates was issued on Wednesday, November 18, 2026"（开市前，早已公开）。原始文件 `sources/ec_candidates_<代码>_20261128T0121Z.html`。2025 大选（GE45，2025-04-28）结果：EC Official Voting Results table 12，解析成 `ge45_candidates.csv`；选区页的 Past results 页同样数字（`sources/ec_pastresults_*`）。

| 选区（代码） | 空缺原因（EC 空缺通知 / Wikipedia） | 2025 结果（%） | 2025 赢家差距 | 12-07 主要候选人 |
|---|---|---|---|---|
| Brantford—Brant South (35015)，原名 Brantford—Brant South—Six Nations（S.C. 2026 c.20 改名，边界不变） | CPC Larry Brock 2026-09-18 辞职回检察官办公室 | CPC 52.4，LPC 41.1，NDP 3.7，GPC 1.7 | CPC +11.3 | CPC Kevin Davis（前/现 Brantford 市长，党中央直接指定，无地方提名竞争）；LPC Joy O'Donnell（2025 同一人，商会会长）；无党派 Dave Carrol（牧师，想拿 CPC 提名被拒）；NDP Brad Ward；GPC Kathryn Kissinger；PPC；CHP；另两名无党派 Bory、Clancy（2025 各得 0.2%） |
| Laurier—Sainte-Marie (24037) | LPC Steven Guilbeault 辞职（EC 通知 2026-08-31），与 Carney 环境政策分歧 | LPC 52.1，NDP 18.8，BQ 15.4，CPC 9.2 | LPC +33.3 | LPC Guy Cormier（前 Desjardins 总裁）；NDP Nimâ Machouf（第 4 次参选）；BQ Zumretay Arkin；CPC Mathieu Fournier |
| Rosemont—La Petite-Patrie (24065) | Alexandre Boulerice 2026-08-26 辞职（4-27 起已退出 NDP 党团做无党派），10-05 魁省大选以 QS 身份当选 Gouin 省议员 | NDP 41.0，LPC 31.6，BQ 18.3，CPC 6.9 | NDP +9.4 | NDP Pierre Céré；LPC Jean-Sébastien Vallée（2025 同一人）；BQ Alexandre Curzi（UDA 总干事，Pierre Curzi 之子）；CPC Osmar Llanos Martinez |
| Saint-Hyacinthe—Bagot—Acton (24066) | Simon-Pierre Savard-Tremblay（BQ→5-28 起无党派）6-22 空缺，去参选魁省 PQ，10-05 当选（击败 CAQ 的 Chantal Soucy） | BQ 43.9，LPC 33.6，CPC 18.0 | BQ +10.3 | LPC Chantal Soucy（前 CAQ 省议员）；BQ Caroline Emond（前外交官）；CPC Luc Brodeur-Jourdain（前 Alouettes 球员）；NDP Mathieu Boisvert |
| Scarborough North (35095) | LPC Shaun Chen 健康原因辞职（EC 通知 2026-08-18） | LPC 63.0，CPC 33.1，NDP 3.9 | LPC +29.9 | LPC James Li；CPC Dameon Halstead；NDP Kingsley Kwok |
| Yorkton—Melville (47014) | CPC Cathay Wagantall 个人原因辞职（EC 通知 2026-09-02） | CPC 77.5，LPC 14.4，NDP 5.5 | CPC +63.1 | CPC Nelson Pohl；LPC Aaron Kienle（Yorkton 市长）；NDP Tammy Bobyk-Jacquemart |

历史：Brantford 自 2008 起一直是 CPC（新闻摘要说法）；Rosemont 自 2011 起 NDP（Boulerice）；Laurier—Sainte-Marie 2019 起 LPC（Guilbeault），之前 BQ（Duceppe）和 NDP（Laverdière）；Saint-Hyacinthe 2019 起 BQ；Scarborough North 2015 起 LPC；Yorkton—Melville 一直是 CPC 铁票仓。

日程（EC 新闻稿 nov0126、nov2526）：提前投票 11-27（五）到 11-30（一）9:00–21:00；特别选票申请和办事处投票截止 12-01 18:00；投票日 12-07。

## 2. 基准率：补选相对上次大选的摆动（EC 官方结果，自己算）

文件：`byelection_swing_2022_2026.csv`（来源列写明 table 12 的路径）。44 届议会补选以 2021 大选（GE44）为基准，45 届议会以 2025 大选（GE45）为基准。原始表在 `sources/byel_hist/` 和 `sources/ec_ge45_table12_*.html`、`sources/ec_ovr2026_table12_*.html`、`sources/ec_validated_aug31_*.html`。

| 日期 | 选区 | 原党→补选赢家 | LPC 变化 | CPC 变化 | NDP 变化 | BQ 变化 |
|---|---|---|---|---|---|---|
| 2022-12-12 | Mississauga—Lakeshore | LPC→LPC | +6.5 | −1.6 | −4.8 | |
| 2023-06-19 | NDG—Westmount | LPC→LPC | −2.9 | −0.6 | −5.4 | −0.8 |
| 2023-06-19 | Oxford | CPC→CPC | +15.9 | −4.1 | −7.9 | |
| 2023-06-19 | Portage—Lisgar | CPC→CPC | −2.4 | +12.4 | −6.3 | |
| 2023-06-19 | Winnipeg South Centre | LPC→LPC | +10.0 | −4.1 | −5.9 | |
| 2023-07-24 | Calgary Heritage | CPC→CPC | −2.4 | +7.9 | −3.2 | |
| 2024-03-04 | Durham | CPC→CPC | −7.3 | +11.2 | −7.4 | |
| 2024-06-24 | Toronto—St. Paul's | **LPC→CPC** | −8.8 | +16.8 | −5.8 | |
| 2024-09-16 | LaSalle—Émard—Verdun | **LPC→BQ** | −15.6 | +4.0 | +6.7 | +6.1 |
| 2024-09-16 | Elmwood—Transcona | NDP→NDP | −9.9 | +15.9 | −1.5 | |
| 2024-12-16 | Cloverdale—Langley City | **LPC→CPC** | −23.1 | +30.1 | −7.4 | |
| 2025-08-18 | Battle River—Crowfoot | CPC→CPC | −7.6 | −1.9 | −1.1 | |
| 2026-04-13 | Terrebonne | LPC→LPC | +9.6 | −14.9 | −2.1 | +8.2 |
| 2026-04-13 | Scarborough Southwest | LPC→LPC | +8.1 | −11.8 | +0.9 | |
| 2026-04-13 | University—Rosedale | LPC→LPC | +0.3 | −11.1 | +9.0 | |
| 2026-08-31 | Chicoutimi—Le Fjord | **CPC→LPC** | +20.5 | −21.5 | −0.1 | +1.6 |
| 2026-08-31 | Beaches—East York | LPC→LPC | −11.9 | −8.0 | +18.7 | |
| 2026-08-31 | North Vancouver—Capilano | LPC→LPC | −1.1 | −4.5 | −1.1 | |

要点：
- 补选摆动跟着执政党的全国民调走：特鲁多后期（2023–24）CPC 在 7 场里涨了 5 场，执政党丢 3 席；卡尼时期（2026）6 场 LPC 全胜（含 1 席从 CPC 翻过来），**CPC 在 6 场里全部下跌，−4.5 到 −21.5，平均 −12.0**。
- 2026 年 NDP 在多伦多进步派选区回升（U—R +9.0、BEY +18.7），在魁北克没有（Terrebonne −2.1、Chicoutimi −0.1）。
- 2026 年魁北克两场 LPC 对 BQ 的差距都向 LPC 移动（Terrebonne +1.4、Chicoutimi +18.9）。
- 2010–2021 年的补选没逐场下载（时间不够），上表只覆盖 2022–2026 共 18 场。翻盘 4 场（22%），全是"执政党民调背景"一侧受益。

全国民调背景（线索，不进 note）：Polling Forecast 2026-11-26 平均 LPC 44.5、CPC 32.4、NDP 10.0、BQ 6.1；"Liberals down 2.9 points over the month; Conservatives up 1.3 points over the last week"。Léger 11-16：LPC 47、CPC 36；Nanos 11-20：LPC 45（44.5）、CPC 29；Liaison 11-21：LPC 47、CPC 36。对比 GE45 全国 LPC 43.8、CPC 41.3、NDP 6.3、BQ 6.3；安大略 LPC 49.2、CPC 43.8；魁北克 LPC 42.6、BQ 27.7、CPC 23.3、NDP 4.5（EC GE45 table 9，2026-11-28 02:1x UTC 核对）。全国 LPC−CPC 差距从 +2.5 扩到约 +12（均匀摆动约 9.6 点）。新闻摘要：Liberals 自 2026-04 起靠跨党和补选拿到多数；"the Liberals' lead in the polls began to narrow"；CPC 把六场补选的大部分开支投在 Brantford（CTV 摘要，CTV 禁抓，只当线索）。魁北克：2026-10-05 魁省大选 PQ 少数政府（59/127，28.02%），QS 9 席。

## 3. 提前投票和特别选票（开市后会更新的一手记录）

### 3a. 提前投票估计数（最重要的监视对象）

- EC 的惯例：提前投票四天结束后的**周二**发新闻稿 "Estimate of turnout at advance polls now available"。2026-04-07（提前投票 4-03 至 4-06）、2026-08-25（8-21 至 8-24）、2025-04-22（GE45）、2025-08-13（Battle River）。本轮提前投票 11-27 至 11-30，**预计 2026-12-01（周二）发布**，在证据截止（12-07 02:30Z）之前。新闻稿只给各选区四舍五入到百位的估计数，不分党。
- 历史对照（`advance_ratio_2026_byelections.csv`）：

| 补选 | EC 提前投票估计 | GE45 同选区提前投票有效票 | 比值 | 补选总投票 | 提前票占总投票 | 结果 |
|---|---|---|---|---|---|---|
| Terrebonne 4-13 | 18,200 | 19,792 | 0.92 | 46,814（51.3%） | 0.39 | LPC 险胜 BQ |
| Scarborough SW 4-13 | 10,300 | 19,858 | 0.52 | 28,998（33.8%） | 0.36 | LPC 大胜 |
| University—Rosedale 4-13 | 9,400 | 21,703 | 0.43 | 31,115（33.1%） | 0.30 | LPC 大胜 |
| Chicoutimi 8-31 | 11,000 | 14,333 | 0.77 | 32,044（42.8%） | 0.34 | CPC→LPC 翻盘 |
| Beaches—East York 8-31 | 11,800 | 24,686 | 0.48 | 33,248（40.7%） | 0.35 | LPC 胜，NDP 大涨 |
| North Van—Capilano 8-31 | 16,700 | 27,045 | 0.62 | 40,600（45.5%） | 0.41 | LPC 胜 |

本轮六区 GE45 提前投票有效票（基数）：Brantford 24,732；Rosemont 19,674；Laurier—Sainte-Marie 17,837；Saint-Hyacinthe 19,257；Scarborough North 15,485；Yorkton 12,747（`ge45_advance_by_riding.csv`，由逐投票所 CSV 中编号 600–699 的提前投票所加总；EC 的估计数口径是"投票人数"，含废票，和有效票略有差别）。

怎么读：提前票约占补选总投票的 30%–41%，所以 12-01 的数字可以换算出总投票的区间。**方向信号很弱**：6 个样本里比值最高的两个（Terrebonne、Chicoutimi）恰好是魁北克竞争激烈、LPC 涨得最多的两场，但样本太小，不能当规律写进 note。

### 3b. GE45 提前投票所的分党得票（冷门计算，开市前数据，D1 封顶 6）

`ge45_advance_by_riding.csv`：12 个选区里，**提前投票所的 LPC 得票率全部高于非提前投票**。例：Brantford 提前 LPC 45.2 / CPC 49.7，非提前 38.6 / 54.1；Saint-Hyacinthe 提前 LPC 39.4 / BQ 44.0 / CPC 13.2，非提前 30.8 / 43.8 / 20.4；Rosemont 提前 NDP 41.0 / LPC 33.8，非提前 41.0 / 30.5。只能说明"提前投票的人偏 LPC"，补选里各党动员不同，不能直接外推。

### 3c. 特别选票数据（每天更新，冷门）

- 页面：https://www.elections.ca/content.aspx?section=ele&dir=2026/sbv&document=index&lang=e ；CSV：https://www.elections.ca/ele/2026/sbv/vbm-vpp-e.csv （读取 2026-11-28 01:29 UTC，"Current As of: 2026-11-26 23:59"，页面 Date Modified 11-27）。副本 `sources/ec_sbv_vbm-vpp-e_20261128T0129Z.csv`。
- 截至 11-26 23:59 发出的特别选票包（本区内邮寄/办事处 | 海外）：LSM 427 | 933（共 1,382）；Rosemont 365 | 368（759）；StH 368 | 27（407）；Brantford 649 | 101（774）；Scarborough N 183 | 180（373）；Yorkton 435 | 19（472）。全国共 4,167，已寄回 2,098。
- 方向说不清（谁家在推邮寄投票不知道），只当监视器；12-01 18:00 申请截止后的最终数可以和投票总数一起看。

## 4. 我们的概率（每个市场只押一个方向）

逐区估计（LPC 获胜概率）：LSM 0.85、Scarborough N 0.93、Rosemont 0.40、Saint-Hyacinthe 0.40、Brantford 0.52、Yorkton 0.06。理由：
- LSM：差距 33 点；即使照 BEY 那样 LPC −11.9、NDP +18.7（差距收窄 30.6），LPC 仍领先约 3 点；Cormier 名气大。Guilbeault 是抗议离开，进步派选民可能流向 NDP。
- Scarborough N：差距 30 点，2026 年多伦多 3 场 LPC 都赢 30 点以上。
- Rosemont：见 Rosemont 笔记；三方混战，Boulerice 个人票走了。
- Saint-Hyacinthe：BQ +10.3；2026 魁北克两场 LPC 对 BQ 差距移动 +1.4 和 +18.9，套上去分别 BQ +8.9 / LPC +8.6；但 10-05 魁省大选 PQ 在本地胜出（Savard-Tremblay 击败 Soucy），法语郊区选区倾向主权派；Soucy 是刚输给 PQ 的 CAQ 前议员。CPC 18% 会大幅流失，流向不明。0.40。
- Brantford：见 Brantford 笔记，LPC 0.52、CPC 0.44、Carrol 等 0.04。
- Yorkton：差距 63 点，市长候选人也很难。

蒙特卡洛（各区共享一个全国冲击，相关 ρ=0–0.5）：P(LPC ≥ 4) = 0.36–0.42。**方向：No，概率 Yes ≈ 0.40**（市场 0.50）。核心是 LPC 要在 LSM、SN 之外再拿 Rosemont / StH / Brantford 中两席，三者各自只有 0.40–0.52。

## 5. 候选事实（含 D1 估计）

| # | 事实 | 时间 | 方向 | D1 估计 | 处理 |
|---|---|---|---|---|---|
| A | EC 12-01 预计发布的提前投票估计数 + 对 GE45 和 2026 补选的比值换算 | 开市后（12-01） | 弱，取决于数字 | 7（第一条是 7–8；会有人抢原始数字，我们的比值计算是附加值） | 监视；方向弱时只交"Rosemont/StH/Brantford"里信号最清楚的一个市场 |
| B | 2026 年 6 场补选 CPC 全跌（平均 −12.0）及套到 Brantford/StH 的结果 | 数据开市前（4 月、8–9 月） | No（Brantford）/ 偏 Yes（liberal4） | 6（封顶） | 不交 |
| C | GE45 提前投票所 LPC 得票全部高于非提前 | 开市前（2025） | 不定 | 6 | 不交，配合 A 用 |
| D | 特别选票包每日数 | 每天更新（11-28 起开市后） | 不定 | 7 | D2 太低，不交 |
| E | 开市后发布的选区民调（Mainstreet、Léger、Liaison、Segma、Pallas、Nanos） | 未出现（截至 11-28 02:00Z 搜索不到任何科学的选区民调） | 视数字 | 8（若有） | 监视 |
| F | BrantPoll 社区网调（42 人，Carrol 57.1%） | 不明 | — | — | 自选样本，不用 |

**本轮没有写草稿**：截至 2026-11-28 02:10 UTC 没有找到开市后才公开、又能明显改变概率的事实（D1 ≥ 7 且 D2 足够）。

## 6. 监视清单（截止 2026-12-07 02:30 UTC 前）

| 信号 | URL | 预计时间 | 怎么读 |
|---|---|---|---|
| 提前投票估计数 | 新闻稿列表 https://www.elections.ca/content.aspx?section=med&dir=pre&document=index&lang=e ；猜测地址 https://www.elections.ca/content.aspx?section=med&dir=pre&document=dec0126&lang=e | 2026-12-01（周二），时刻不定；4-07、8-25 两次都是提前投票结束后次日 | 比值 = 估计数 ÷ GE45 基数（见 3a）。2026 补选比值 0.43–0.92。某区比值明显高于其余五区（例如 Brantford > 0.75 或 StH > 0.8）说明该区动员强，竞争激烈；单看数字没有党派方向 |
| 特别选票包 | https://www.elections.ca/ele/2026/sbv/vbm-vpp-e.csv | 每天（"Current as of" 前一天 23:59） | 只记录，12-01 18:00 后定格 |
| 选区民调 | https://www.mainstreetresearch.ca/ ；https://leger360.com/ ；Polling Forecast 新闻 https://www.pollingforecast.com/ca/news | 不定 | Brantford：CPC 领先 ≥ 5 → Davis Yes 方向；LPC 领先 → No。Rosemont：NDP 领先 → Céré Yes。StH 或 Rosemont LPC 领先 → liberal4 Yes |
| 全国民调平均 | https://www.pollingforecast.com/ca/news | 每周数次 | CPC 继续回升（LPC 领先 < 8）→ Brantford Yes、liberal4 No |
| 候选人名单 | https://www.elections.ca/Scripts/vis/candidates?L=e&ED=35015&EV=66&EV_TYPE=6&PROV=ON&PROVID=35&QID=-1&PAGEID=17 （其余 5 区把 ED 换成 24037/24065/24066/35095/47014） | 提名 11-16 已截止，选票不会再变 | 只看有没有退选声明（退选者名字仍在选票上） |
| 开票 | https://enr.elections.ca/ElectoralDistricts.aspx?lang=e | 12-07 21:30 ET 后，**已过证据截止** | 不能用 |

## 提交前检查

- [ ] `npm run evidence -- entry-state --market 0xdd37d817d1c69aaeca3c4cee5e894943f567d604`
- [ ] `npm run evidence -- list --market 0xdd37…`
- [ ] `npm run evidence -- limits`
- [ ] `npm run evidence -- claim --market 0xdd37… --note "<事实>"`

（本 agent 没跑任何 `npm run evidence`。）

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

## 文件

- `ge45_candidates.csv`：GE45 全国 343 选区候选人得票（table 12 解析）
- `byel2026_official_table12.csv`：2026-04-13 三场补选官方结果
- `byelection_swing_2022_2026.csv`：18 场补选摆动
- `ge45_advance_by_riding.csv`：12 个选区 GE45 提前投票分党得票
- `advance_ratio_2026_byelections.csv`：2026 年 6 场补选提前投票比值
- `sources/`：全部原始 HTML/CSV，文件名带 UTC 读取时间（20261128T01xxZ）；`sources/ge45_pollresults/`、`sources/byel_hist/` 是逐投票所 CSV 和历次补选表
- 解析脚本在 scratchpad（parse_t12.py、swing.py、adv.py），需要时可复制进 `scripts/`

## 扫描 2026-11-28 22:23–22:40 UTC（会话 B 子 agent，三个市场）

- EC 新闻稿列表最新仍是 nov2526（提前投票开始）；nov2726/nov2826/nov2926 都不存在。特别选票 CSV 仍是 "Current As of 2026-11-26 23:59"（没更新）。
- Polling Forecast 新闻 11-26 至 11-28：只有提前投票开始、Brantford 无党派候选人（无选区数字）、11-28 最高法院维持 Bill 21 大部分（和补选无直接关系）。
- 搜索没有任何开市后的选区民调、退选或背书。
- 结论：三个市场都没有开市后、能把概率推到 ≥ 60% 的一手记录，没写草稿。下一个信号仍是 EC 12-01 的提前投票估计数。

## 2026-11-29 coverage (session B agent)

- 05:41–05:50 UTC 重读 EC 六区 GE45 过往结果页，数字和 11-28 一致；新闻稿列表最新仍是 nov2526，特别选票 CSV 未更新，搜索无新选区民调。
- P(Yes) = 0.38（逐区 LPC：LSM 0.85、SN 0.93、Rosemont 0.42、StH 0.40、Brantford 0.55、Yorkton 0.05；需 4 席），方向 No，P(No) ≈ 0.62，接近 0.60 门槛。
- 核心记录：EC GE45 官方结果，LPC 在六区里只赢 2 个，需在落后 9.43–63.12 点的 4 区中再赢 2 个；辅助：2022-12 至 2026-08 共 18 场补选中，7 场在非 LPC 选区，LPC 只赢 1 场（Chicoutimi）。
- 草稿：`submissions/20261129_ca-byelec-liberal4/note_cov.txt`（未提交）。
