# 瓦伦西亚马拉松男子冠军 < 2:03:00（会话 B，chill-miner-2）

研究 agent 写于 2026-11-26 18:05–18:40 UTC。原始资料在 `sources/`，所有读取时间都是 2026-11-26 UTC。

## 市场信息（抄自 markets/20261126T1803Z.json）

- 问题：Will the men's winner of the Valencia Marathon on Dec 6, 2026 finish in under 2:03:00?
- 地址：0x20dee82eb91956386496658e86ce5696edd09b25
- 类别 / tier：niche_communities / B，wave 1
- 证据截止：2026-12-05T06:00:00Z；关闭 2026-12-06T06:00:00Z
- 当前 yes 赔率：0.566744（判定奖池剩 12.20 / 20，已被领走 7.80，见 known_facts）
- dataSources：https://www.valenciaciudaddelrunning.com/en/marathon/ ，https://worldathletics.org/competition/calendar-results ，https://www.watchathletics.com
- 裁决标准原文：

> "Yes, under 2:03:00": Wins if the official men's winning finish time recorded at the Valencia Marathon on December 6, 2026 is strictly less than 2 hours, 3 minutes, and 0 seconds (2:03:00), with the race completing strictly after 2026-11-24T09:52:47Z and the result confirmed at or before 2026-12-06T14:00:00Z.
> "No, 2:03:00 or more": Wins if the official men's winning finish time ... is 2 hours, 3 minutes, and 0 seconds (2:03:00) or greater ...
> Clarifications: The men's winning finish time is the official gun time (or chip time if gun time is not published) for the first-place male finisher as reported in the official race results for the 2026 Valencia Marathon Trinidad Alfonso.

市场创建时间（窗口起点）：**2026-11-24T09:52:47Z**。

## 提交前检查（本 agent 按指示没有跑 `npm run evidence`；主会话提交前要跑）

- [ ] `DELPHI_AGENT_ID=chill-miner-2 npm run evidence -- entry-state --market 0x20dee82eb91956386496658e86ce5696edd09b25`
- [ ] `... list --market 0x20dee82e...`
- [ ] `... limits`
- [x] `claim` 已由主会话登记（evidence-log.jsonl 2026-11-26T18:05:30Z，"AEMET race-day forecast and pacing plan vs historical Valencia winning times and conditions"）

## (a) 现在的男子精英名单（官方）

来源：官方 Entry List，https://www.valenciaciudaddelrunning.com/en/listado-atletas-entry-list-del-maraton-valencia-2026/ （西语版 https://www.valenciaciudaddelrunning.com/listado-atletas-entry-list-del-maraton-valencia-2026/ ）。页面 meta：`article:published_time 2026-11-17T17:01:03+00:00`，**`article:modified_time 2026-11-24T10:18:24+00:00`**（西语版 10:17:23）。副本：`sources/official_entry_list_en_20261126T1815Z.html`、`..._es_...html`。起跑时间原文 "Sunday, December 6 (8:15 a.m.)"。

- 名单里**没有 Korir**（1 号号码布空缺，从 2 号 Bekele 开始），也没有 Kejelcha。
- 修改时间 11-24 10:17–10:18 UTC 在开市（09:52:47Z）后约 25 分钟。改了什么无法直接核对（Wayback 没有存档）。对照 Marathon Handbook 2026-11-18 根据名单做的表（有 Korir 和 Félix Bour 2:06:41），现在的名单两人都没有，所以这次修改很可能就是删 Korir（可能还有 Bour）。Korir 退赛属于 known_facts 已领奖事实，**不能交**。
- 官方"最具雄心"一文（EN https://www.valenciaciudaddelrunning.com/en/most-ambitious-valencia-marathon-history/ ，modified 2026-11-23T18:50:56Z；ES modified 2026-11-24T11:05:47Z）开头加了："UPDATE: Reigning Valencia Marathon champion John Korir will be unable to defend his title in 2026. The Kenyan athlete has been forced to withdraw due to injury." 正文没改，仍写着把希望放在 Korir 身上。副本 `sources/official_most_ambitious_en_20261126T1815Z.html`。
- 官网 RSS（`sources/official_feed_{en,es}_20261126T1815Z.xml`，最新一条 2026-11-26 16:30 UTC Zalando 赛段）：11-24 09:52 以后没有新的精英名单稿。11-25 以后的稿子是海报、地铁加班、Zalando 赛段，和精英无关。

男子名单前 10 位和近况（详表 `sources/men_field_form.csv`，每行带来源）：

| 号 | 选手 | 官方 PB | 2025–2026 马拉松 | 其他近况 |
|---|---|---|---|---|
| 2 | Kenenisa Bekele ETH（44 岁） | 2:01:41（2019 柏林） | 2025-11-02 纽约 DNF；2026 无（9 月柏林因左跟腱退赛） | 2026-10-25 瓦伦西亚半马 DNF |
| 3 | Birhanu Legese ETH | 2:02:48（2019 柏林） | 2025-03-02 东京 2:06:06（11）；2025-11-30 上海 2:22:34（30） | 2026-10-18 德里半马 1:00:33 |
| 4 | Alexander Mutiso KEN | 2:03:11（2023 瓦伦西亚） | 2026-03-01 东京 2:03:38（3） | 2026-10-18 东京半马 59:51（1） |
| 5 | Vincent Ngetich KEN | 2:03:13（2023 柏林） | 2025 东京 2:04:00；2025 世锦赛 2:13:38；2026 东京 2:05:21；2026 悉尼 2:05:28 | 2026-10-24 雅加达半马 1:01:04 |
| 6 | Geofry Toroitich KEN | 2:03:30（2025-10-19 阿姆斯特丹 1） | 2026-10-18 阿姆斯特丹 DNF（官网："se retiró por frío"） | |
| 7 | Dawit Wolde ETH | 2:03:48（2023 瓦伦西亚 3） | 2026-01-11 厦门 2:09:18（1） | |
| 8 | Nibret Melak ETH | 2:04:00（2026-02-01 迪拜首马 1） | 同左 | |
| 9 | Leul Gebreselassie ETH | 2:04:02 | 未查 | |
| 10 | Tesfaye Deriba ETH | 2:04:13 | 未查 | |
| 19 / 20 | Filex Kibet Masai KEN / Etienne Daguinos FRA | 首马 | — | 半马 59:22 / 59:27（名单所列） |

来源：PB 和号码布来自官方名单；近况来自 World Athletics 选手页（Legese PB：https://worldathletics.org/athletes/_/14554061 ）、WA 赛事报道（阿姆斯特丹 2025、厦门 2026）和 Marathon Handbook 选手页（转录 WA 成绩，属二手）。WA 选手页的成绩列表是 JS 渲染，WebFetch 读不到，curl 被权限拦截，所以近况用的是二手转录，交之前要逐条到 WA 成绩页核对。

由此算出的事实（全部来自开市前的成绩，D1 低）：
- 名单里没有人在 2019 年 9 月以后跑进过 2:03:00。2025-01-01 以来名单选手的最快马拉松是 Toroitich 2:03:30（2025-10-19），其次 Mutiso 2:03:38（2026-03-01）。
- 对照：2022–2025 四个跑进 2:03 的冠军里，两个是首马（Kiptum 半马 58:42，Sawe 半马 58:02，见 WA 2022、2024 预览），两个赛前 PB 是 2:03:36（Lemma）和 2:02:43（Korir）。今年首马选手的最快半马是 59:22。

## (b) 历史表：2011–2025 冠军成绩、比赛时段天气、名单深度

CSV：`sources/valencia_history_2011_2025.csv`（每行带 `time_source`、`pb_source`、`wx_source` 列）。

- 冠军成绩：AIMS 历年获胜者页 https://aims-worldrunning.org/statistics/event_winners/<年>.html （2012、2023 两年 AIMS 页没解析出来，用英文 Wikipedia 表；2023 Lemma 2:01:48 也是 WA 报道的数）。2018 年 AIMS 是 2:04:29，Wikipedia 是 2:04:31，枪声/净时差别，表里用 AIMS。
- 天气：Iowa Environmental Mesonet 的 METAR 存档，瓦伦西亚机场 LEVC（AEMET 发布的航空报文），每天 07:00–10:00 UTC（当地 08:00–11:00，覆盖精英男子全程）的半小时报。原始报文在 `sources/metar_levc/metar_<日期>.csv`。请求例子：`https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station=LEVC&data=tmpc&data=dwpc&data=relh&data=drct&data=sknt&data=gust&data=wxcodes&data=metar&year1=2025&month1=12&day1=07&hour1=5&year2=2025&month2=12&day2=07&hour2=11&tz=Etc/UTC&format=onlycomma&report_type=3&report_type=4`
- 局限：LEVC 在城西约 8 km 的内陆，赛道在市区和海边；风速是 10 m 高度的机场值。2020 年是"精英版"，绕圈赛道，不是常规赛道。
- 名单深度（赛前 PB < 2:03 和 < 2:04 的人数）：2018–2025 来自 WA 赛前预览（只数预览里写了 PB 的人）：2018 https://worldathletics.org/news/preview/valencia-marathon-2018-preview ，2019 https://worldathletics.org/news/preview/valencia-10k-marathon-cheptegei-kunming-singa ，2020 https://worldathletics.org/competitions/world-athletics-label-road-races/news/valencia-marathon-and-half-marathon-preview-2 ，2021 https://worldathletics.org/competitions/world-athletics-label-road-races/news/2021-valencia-marathon-elite-field-kamworor-cherono-kejeta ，2022 https://worldathletics.org/news/preview/valencia-marathon-2022-gidey-tola ，2023 https://worldathletics.org/news/preview/valencia-marathon-2023-cheptegei-bekele-kandie-ayana-dibaba ，2024 https://worldathletics.org/news/preview/valencia-marathon-2024-elite-field-lemma-beriso ，2025 https://worldathletics.org/competitions/world-athletics-label-road-races/news/jepchirchir-beriso-lemma-korir-2025-valencia-marathon 。2011–2017 记为 0：2018 年 9 月以前历史上只有 Kimetto 一人跑进 2:03（2:02:57，2014），他没跑过瓦伦西亚。这一条是推断，没逐年核对名单。

| 年 | 冠军 | 成绩 | PB<2:03 人数 | PB<2:04 人数 | 07–10Z 平均气温 °C | 平均风速 km/h | 最大风速 km/h | 相对湿度 % |
|---|---|---|---|---|---|---|---|---|
| 2011 | Isaiah Kiplagat | 2:07:59 | 0 | – | 10.9 | 15.4 | 20.4 | 75 |
| 2012 | Luka Kanda | 2:08:14 | 0 | – | 14.4 | 6.1 | 9.3 | 92 |
| 2013 | Felix Keny | 2:07:14 | 0 | – | 11.2 | 7.4 | 11.1 | 57 |
| 2014 | Jacob Kendagor | 2:08:39 | 0 | – | 15.3 | 15.0 | 18.5 | 53 |
| 2015 | John Mwangangi | 2:06:13 | 0 | – | 12.3 | 1.7 | 5.6 | 86 |
| 2016 | Victor Kipchirchir | 2:07:36 | 0 | – | 14.3 | 19.3 | 24.1 | 55 |
| 2017 | Sammy Kitwara | 2:05:15 | 0 | – | 10.0 | 4.3 | 7.4 | 70 |
| 2018 | Leul Gebresilase | 2:04:29 | 0 | 0 | 11.1 | 8.1 | 13.0 | 72 |
| 2019 | Kinde Atanaw | 2:03:51 | 0 | 2 | 15.1 | 11.7 | 27.8 | 72 |
| 2020 | Evans Chebet | 2:03:00 | 1 | 1 | 8.7 | 20.6 | 27.8 | 59 |
| 2021 | Lawrence Cherono | 2:05:11 | 0 | 2 | 12.9 | 29.6 | 40.7（阵风 55.6） | 43 |
| 2022 | Kelvin Kiptum（首马） | 2:01:53 | 0 | 2 | 10.7 | 5.4 | 9.3 | 78 |
| 2023 | Sisay Lemma | 2:01:48 | 1 | 5 | 7.7 | 10.9 | 14.8 | 64 |
| 2024 | Sabastian Sawe（首马） | 2:02:05 | 3 | 5 | 11.9 | 7.2 | 11.1 | 91 |
| 2025 | John Korir | 2:02:24 | 2 | 2 | 15.1 | 16.9 | 24.1 | 71 |
| **2026** | ? | ? | **2**（Bekele 2019、Legese 2019） | **6** | AEMET 预报 | | | |

（km/h = METAR 节 × 1.852。）

计算：
- 2019–2025（n = 7）：平均风速和冠军秒数的相关系数 r = 0.80，气温 r = 0.43。2011–2025（n = 15）风速 r = 0.04：那几年阵容慢，天气不是决定因素。
- 2019–2025 跑进 2:03 的 4 年，平均风速 5.4–16.9 km/h，气温 7.7–15.1 °C。平均风速 ≥ 20 km/h 的两年（2020 年 20.6，2021 年 29.6）冠军成绩是 2:03:00（**正好等于门槛，按裁决标准算 No**）和 2:05:11。
- 15 年里比赛时段没有一份 METAR 报降水（wxcodes 全空）。

## (c) 配速

- 官方名单列了 4 组领跑员（号码布 274–284）："GROUP 1"：Víctor Kipruto、Alex Matata、Owen Kapkama（KEN）；GROUP 2：Mao Ako（TAN）、Hillary Kipkoech（KEN）、Kaan Kigen Ozbilen（TUR）；GROUP 3：Adam Lipschitz（RSA）、Jorge Blanco（ESP）；GROUP 4：Jake Smith（GBR）、Freedom Amaniel（ITA）。**没有公布各组的目标配速。**
- 往年的半程目标（WA 预览原文）：2019 "1:02:00"；2020 "halfway point in 1:01:20, targeting a sub-2:03 finish"；2022 "steady 2:55 pace ... through the half marathon in 1:01:30"；2023 "steady 2:54 pace ... halfway in 1:01"。2024、2025 的预览没写。
- 2026 年官方目标是女子世界纪录（€100 万奖金）；男子文案写"将力争打破 2:01:48 的赛会纪录"（官方 11-17 稿），赛会纪录奖金 €30,000（Marathon Handbook 2026-11-18 引用的数字，规程原文没核对）。
- 换算：2:03:00 = 2:54.9/km，半程 1:01:30。领跑目标半程 ≤ 1:01:00（2:53/km）偏 Yes；≥ 1:01:30 偏 No（只说明计划，不等于结果）。

## (d) 填充脚本和预先登记的规则

脚本：`research/20261205_valencia-marathon/fill_weather.py`（只用标准库）。读 AEMET 日预报 XML https://www.aemet.es/xml/municipios/localidad_46250.xml 和逐时 XML https://www.aemet.es/xml/municipios_h/localidad_h_46250.xml ，取 2026-12-06 当地 08、09、10 时，原始 XML 存进 `sources/aemet_snapshots/`，结果追加到 `sources/aemet_forecast_log.csv`。

```
cd "c:\maven\Trading\Evidence Mining\dephi_agent\research\20261205_valencia-marathon"
python fill_weather.py            # 抓取并判定
python fill_weather.py --daily F --hourly G --date 2026-11-27   # 用本地文件测试
```

2026-11-26 18:17 UTC 试跑：日预报（elaborado 2026-11-26T17:39:08）只到 12-02，结果 `NO_DATA`。用 11-27 测试，逐时 XML 解析正常（风 12 km/h、10 时 10 °C → BENIGN）。

AEMET XML 的覆盖：日预报 7 天，第 1–2 天有 6 小时时段和 06/12 时气温，第 3–4 天只有 00-12 / 12-24，第 5–7 天只有全天值。逐时 XML 覆盖约 3 天。所以 12-06 大约 **11-30** 进入日预报（只有全天值），**12-02–12-03** 有 12 小时时段，**12-04** 进入日预报第 1–2 天（6 小时时段）和逐时 XML（08/09/10 时）。证据截止 12-05 06:00 UTC 之前能拿到 12-04 和 12-05 凌晨的逐时预报。

**预先登记的规则**（阈值来自上面 2019–2025 的表，写死在脚本里）：

| 判定 | 条件（比赛窗口 08–10 时当地） | 用法 |
|---|---|---|
| POINTS_NO | 平均风速 ≥ 20 km/h，或阵风 ≥ 40 km/h，或 10 时气温 ≥ 18 °C，或预报有降水（窗口降水量 > 0 或 07-13 时段降水概率 ≥ 50%） | 只有 confidence = high（逐时）或 medium（日预报 06-12 时段）才能当提交信号。写成"AEMET 预报 X + 2019–2025 风速 ≥ 20 km/h 的两届成绩"，方向 No |
| BENIGN | 平均风速 ≤ 15 km/h，10 时 ≤ 15 °C，无雨 | 不交：这是瓦伦西亚的常态，等于"没有变化" |
| NEUTRAL | 其他 | 不交 |
| NO_DATA | 日期不在 XML 里 | — |

名单条件（和天气分开，各算一个事实）：
- 偏 No：Mutiso、Toroitich 任一人退赛（他们是 2025 年以来名单里唯一跑进 2:04 的两人，加上 Melak 2:04:00）；或者赛前发布会公布第一组领跑员半程目标 ≥ 1:01:30。
- 偏 Yes：新增 2025–2026 年跑进 2:03 的选手；或者第一组领跑员目标半程 ≤ 1:01:00。

## 候选事实和自评新颖度 D1（0–10）

| # | 事实 | 方向 | 出处时间 | D1 自评 | 结论 |
|---|---|---|---|---|---|
| 1 | Korir 退赛、名单在 11-24 10:18 UTC 改过 | No | 11-23 / 11-24 | 2 | known_facts 已领奖，避开 |
| 2 | 近况计算：名单里没人在 2019 年以后跑进 2:03；2025 年以来最快 2:03:30；Bekele 半马 DNF，Legese 上海 2:22:34；首马选手最快半马 59:22（往年两个首马冠军是 58:42、58:02） | No | 全是开市前的成绩 | 5（按评审规则封顶 6：核心数据开市前就公开） | 现在不交。如果判定奖池在 12-04 前没动，可以和 #4 或 #5 一起再评 |
| 3 | 历史表：2019–2025 风速和成绩 r = 0.80；平均风 ≥ 20 km/h 的两届 2:03:00 和 2:05:11 | — | METAR 存档 | 4（单独是基准率） | 不单独交，给 #4 当计算支撑 |
| 4 | AEMET 比赛窗口逐时预报（12-04 起）对照 #3 的阈值 | 看数据 | 12-04 前后 | POINTS_NO 时 6–7；BENIGN 时 ≤ 3 | 只有 POINTS_NO 且 confidence high/medium 才写稿过评审。evidence.md 明说"人人能抓的公共天气读数"不赚钱，所以价值在和历史成绩的对照 |
| 5 | 赛前发布会（预计 12-04，西语稿）公布的领跑目标半程 | ≤ 1:01:00 → Yes；≥ 1:01:30 → No | 12-04 | 7（开市后的一手记录，西语，需要换算） | 有赛跑风险。拿到后 15 分钟内写稿、精简评审 |
| 6 | 再有人退赛（Bekele、Mutiso、Toroitich、Legese） | No | 不定 | 7–8 | 监视官方 RSS 和名单的 modified_time |

**一个市场只押一个方向。** 现有证据（#2）偏 No，赔率 0.57 偏 Yes。建议押 **No**；#5 如果给出 ≤ 1:01:00 的目标，就放弃这个市场，不交反方向。

## 即将出现的一手信号（监视清单）

| 信号 | URL | 预计时间（UTC） | 指向 |
|---|---|---|---|
| 官网新稿（退赛、发布会、领跑） | https://www.valenciaciudaddelrunning.com/feed/ 和 /en/feed/（RSS，pubDate 精确到秒） | 每天；发布会稿预计 12-04 10:00–14:00 | 退赛 → No；领跑半程 ≤ 1:01:00 → Yes，≥ 1:01:30 → No |
| 名单修改时间 | 名单页 `article:modified_time`（现在 2026-11-24T10:18:24Z）；和 `sources/official_entry_list_en_20261126T1815Z.html` 的男子名单比对 | 不定 | 前 10 号有人消失 → No |
| AEMET 日预报出现 12-06 | localidad_46250.xml（跑 `fill_weather.py`） | 约 11-29 23:00 – 11-30 06:00 | 只有全天值，只监视 |
| AEMET 日预报出现 06-12 时段 | 同上 | 约 12-04 | POINTS_NO 且 medium → 写稿 |
| AEMET 逐时预报出现 12-06 08–10 时 | localidad_h_46250.xml（脚本同时读） | 约 12-03 23:00 – 12-04 | POINTS_NO 且 high → 写稿；最后一次可用读数在 12-05 06:00 前 |
| WA 赛前预览 | https://worldathletics.org/competitions/world-athletics-label-road-races/news （往年在赛前周五发） | 12-04 | 领跑计划、天气原文 |

建议轮询：官网 RSS 每 30 分钟；AEMET 从 11-30 起每 6 小时，12-03 起每 2 小时（AEMET 一天更新几次，`<elaborado>` 给出时间）。

## 选定提交

没有。没有一条候选现在就达到 D1 ≥ 7（开市后的新一手记录、不在 known_facts 里）。所以 `submissions/20261127_valencia-marathon/` 留空。

## 过程记录

- 官方成绩子站 resultados.valenciaciudaddelrunning.com 的 robots.txt 是 `Disallow: /`（明确禁止 AI 抓取）。本 agent 在读到 robots.txt 之前调用过一次它的 DataTables 接口（2025 年前 12 名），那份数据没有保存也没有使用。以后不要用这个子站，历届成绩用 AIMS 和 WA。
- 主站 robots.txt 禁止 `/wp-json/`，所以没用 REST API，只用 RSS 和普通页面。

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

## 冷门一手来源扫描（会话B 2026-11-27）

扫描时间 2026-11-27 05:39–05:45 UTC，全部用 `curl -A "evidence-mining-agent/0.1"` 亲手请求，先读过 robots.txt（主站只禁 `/wp-json/`、站内搜索、PDF、带参数的日历；worldathletics.org、aemet.es 允许，aemet 限速：当地 08–13 时每 10 秒 2 次）。成绩子站按 robots 禁止，没碰。没有跑 `npm run evidence`，没有提交。副本在 scratchpad `cold2/val/`。

**结论：现在没有能交的冷门事实。** 开市后官方只发了海报、地铁、Zalando 赛段、路线页小改；男子名单 `article:modified_time` 仍是 2026-11-24T10:18:24Z（05:42 UTC 再查）。所以 `submissions/20261127_valencia-marathon/` 不写 note_cold.txt。

| 来源网址 | curl 结果和时间 | 能给出什么事实、对准哪条裁决标准 | 为什么别人大概没读过 | 何时有数据（"进行中"时段） | 监视建议 | 预计 D1 |
|---|---|---|---|---|---|---|
| 官网 Yoast 站点地图：https://www.valenciaciudaddelrunning.com/post-sitemap4.xml （新闻，898 条）和 https://www.valenciaciudaddelrunning.com/maraton-sitemap.xml （马拉松栏目页，234 条），每条带 `<lastmod>` | 都 200，纯 XML（05:39–05:40 UTC）。post-sitemap4 最新 2026-11-26T16:33:06Z（Zalando 赛段）；名单两条 lastmod 11-24 10:17/10:18；maraton-sitemap 最新 11-26 17:35（栏目首页），路线页 11-26 08:41（看过正文，没有实质改动） | 名单页 lastmod 变化 → 退赛或新增选手（偏 No / 偏 Yes）；新增"presentación atletas internacionales"类新闻 → 赛前发布会原话（领跑计划、天气顾虑）。对准"official men's winning finish time < 2:03:00"的前提：谁站在起跑线、按什么配速领跑 | 比 RSS 多一样东西：**旧文章被改**也会刷新 lastmod（RSS 只显示新文章）。11-24 名单被改就是这样才看得到。西语官网，英文 agent 少读 | 先例：2025 年赛前发布会稿 https://www.valenciaciudaddelrunning.com/maraton-valencia-ambiciona-mejores-marcas-mundiales-ano/ published 2025-12-05T14:03:19Z（周日比赛前的周五）。今年对应 **2026-12-04（周五）约 14:00 UTC**，在截止（12-05 06:00）前。"进行中"= 12-03 00:00 到 12-05 06:00 UTC | 轮询这两个 sitemap，比较每个 `<loc>` 的 lastmod；名单两条 URL 的 lastmod 变化、或新增含 elite / atletas / presentacion / baja / liebres / pacers 的 URL 算信号。平时每 30 分钟，进行中每 10 分钟（只请求 2 个 XML，负担很小） | 退赛 7–8；发布会原话 6–7（2025 年那篇只有"Solo estamos pendientes del viento"这类话，没有半程目标，别指望配速数字） |
| AEMET Meteoalerta 预警 RSS：Litoral norte de Valencia https://www.aemet.es/documentos_d/eltiempo/prediccion/avisos/rss/CAP_AFAZ774602_RSS.xml （城区所在区，**要核实**；同系列 774601 内陆北、774603 内陆南、774604 沿海南） | 4 个都 200，纯 XML（05:40 UTC）。现在标题 "No hay avisos para Litoral norte de Valencia"，description 写覆盖 "de 23:50 26-11-2026 CET a 23:59 29-11-2026 CET"（当天加 3 天） | 12-06 上午出现黄色以上风、雨预警 → 和本笔记(b)表对照（2019–2025 风速和成绩 r = 0.80；平均风 ≥ 20 km/h 的两届是 2:03:00 和 2:05:11），方向 No | forecaster 和多数 agent 看的是天气 App 或 AEMET 逐时 XML，不读 CAP 预警 RSS；预警是 AEMET 正式发布的状态，不是模型读数 | 覆盖窗口是当天加 3 天，所以 12-06 大约在 **12-03 22:50 UTC** 那一版才进来；"进行中"= 12-03 22:00 到 12-05 06:00 UTC | 每 3 小时一次，进行中每 30 分钟；`<item><title>` 不再是 "No hay avisos"、且 description 的时间段包含 06-12-2026 的上午算信号，再下载 link 里的 tar.gz 看 CAP 的 event / onset / expires | 6–7（有预警时）；没有预警 = 没有变化，不交 |
| AEMET 市镇 XML（日预报 localidad_46250.xml、逐时 localidad_h_46250.xml，已有 fill_weather.py） | 照旧可用（本笔记(d)） | 比赛窗口风、温、雨 → 对照预先登记阈值 | 不冷：evidence.md 明说"人人能抓的公共天气读数"不赚钱，只有和历史表一起算才有点价值 | 逐时 12-04 起 | 维持原计划 | 4–6 |
| World Athletics 选手页，例：https://worldathletics.org/athletes/_/14554061 （Legese） | 200，147,771 字节（05:39 UTC）。页面里的 `__NEXT_DATA__` JSON 带完整成绩表（venue、date、competition，例 "Vedanta Delhi Half Marathon" 18 OCT 2026），判定程序能读到 | 用来把 men_field_form.csv 里 Marathon Handbook 的二手转录换成一手记录；如果名单上有人在 11-24 以后又比了赛（几乎不会），也会出现在这里 | 成绩藏在 JSON 里，页面可见部分要 JS 才显示 | 不定 | 不必常规轮询；交 #2 之前逐人核对一次 | ≤ 5（开市前成绩，封顶） |

### 查过、放弃的来源

- 成绩子站 resultados.valenciaciudaddelrunning.com：robots `Disallow: /`，不用。主站 `/wp-json/`：robots 禁止，不用。PDF（规程、路线图）：robots 禁 `/*.pdf$`，不用。
- AEMET OpenData（opendata.aemet.es/opendata/api/...）：不带 api_key 返回 200 但内容为空（05:40 UTC），要用户注册拿 key，暂不用。AEMET 大区文字预报 HTML（/es/eltiempo/prediccion/ccaa?...）：返回 "Request Rejected"（防火墙拦 curl），判定程序也很可能打不开，放弃。AEMET 海滩 XML、大区 XML 猜的地址 404。
- Open-Meteo / ECMWF：Open-Meteo 是二手聚合，免费条款限非商业用途，比赛有奖金，条款上说不清，放弃；ECMWF 开放数据是 GRIB2，判定程序读不了。
- 选手经纪公司网站（nnrunningteam.com 404，globalsportscommunication.nl/news 没有瓦伦西亚内容）：放弃。
- 路线页 11-26 08:41 改过：正文只有"9 个补给站、3 个能量胶点"之类，和成绩无关。
- 西语地方报（Levante-EMV、Las Provincias）的领跑和退赛消息：二手，只当线索，原始记录仍以官网为准。X 不用。

## 会话B 2026-11-27 09:35 UTC：maraton-sitemap 更新

- 页面监视器 09:31 UTC 报 `maraton-sitemap.xml` 有 3 个 lastmod 变成 2026-11-27 09:22–09:27 UTC，对应马拉松首页三种语言（/en/marathon/ → /en/marathon/maraton/，article:modified_time 仍是 2026-08-04）。
- 首页关键词扫描（elite、pacer、record、天气、选手名）：只有 "INTERNATIONAL ELITE" 栏目名、"The Valencia Marathon has set its sights firmly on achieving the women's world record as its major objective for 2026."、entry list 链接。没有新的男子精英、配速或天气信息。
- 女子世界纪录目标是开市前就在页面上的旧内容，和男子 2:03 关系弱，不写稿。

## 2026-11-29 coverage (session B agent)

- 读取时间 05:57 UTC。**P(Yes) ≈ 0.47，SKIP。**
- 名单页 article:modified_time 仍是 2026-11-24T10:18:24Z；官网 RSS 最新是 11-27 18:38 UTC（New Balance Run House），没有新的精英、退赛或配速消息。AEMET 日预报 localidad_46250.xml elaborado 2026-11-28T20:59:08，还不含 12-06。
- 理由：2022–2025 连续 4 届冠军 < 2:03，但其中 2 届是首马选手、2 届赛前 PB 2:03:36 / 2:02:43；今年名单 2025 年以来最快 2:03:30（Toroitich）、2:03:38（Mutiso），Korir 已退赛。两边都到不了 60%。等 12-04 的逐时预报（风 ≥ 20 km/h 才算信号）和 12-04 发布会。
