# 福冈国际马拉松：至少 3 名日本男子跑进 2:09:00（会话 B，chill-miner-2）

研究 agent 写于 2026-11-28 01:15–01:50 UTC。原始资料在 `sources/`，文件名带读取时间（UTC）。本 agent 按指示没有跑 `npm run evidence`，没有提交。

## 来源关（strategy.md "冷门一手来源优先"）

- 用哪个来源：组委会 WordPress 接口（`index.php?rest_route=/wp/v2/posts|pages|media`，带精确的 `date_gmt`/`modified_gmt`）、组委会 PDF（邀请名单、报名名单、竞技注意事项、取材要项、2022–2025 官方成绩、2025 天气记录表）、日本陆联 MGC 网站（出场条件、MGC 决赛名单、外卡名单）、World Athletics 成绩页和赛后报道（服务器渲染的 JSON）、JMA 历史逐时观测和周预报 JSON、实业团队伍成绩页（三菱重工、旭化成）。
- 为什么别人大概没读过：MGC 出场条件和"谁已拿到 MGC 门票"是日文页面，和这个市场的 2:09:00 门槛直接对上，英文报道不会写；历届"日本人跑进 2:09 的人数"没有现成统计，要逐年从成绩表数。
- 判定程序能不能打开：组委会 PDF、WP JSON、MGC/JAAF HTML、WA 页面（HTML 里带 `__NEXT_DATA__` JSON）、JMA JSON 都能直接 GET。
- **不能用的**：西日本新聞（robots.txt 点名 ClaudeBot/anthropic-ai/Claude-User Disallow）、asahi.com、4years.asahi.com、nikkansports、hochi、sponichi、arrs.run 都点名禁止 Claude，**一律没抓**，以后也别抓。月陸Online（gekirikuonline.jp）、KBC（kbc.co.jp）、japan.storm.mg、mhi.com、asahi-kasei.com 的 robots.txt 没有限制。

## 市场信息（抄自 market.json）

- 问题：Will at least 3 Japanese men finish the Fukuoka International Marathon (Dec 6, 2026) in under 2:09:00 per official results?
- 地址：0x722af8d348a7b3c287f7378c811b0f373c2a5f22
- 类别 / tier：niche_communities / B，wave 2
- 证据截止 (evidenceCutoffAt, UTC)：2026-12-05T03:10:00Z；关闭 2026-12-06T03:00:00Z。比赛 2026-12-06 12:10 JST = **03:10 UTC** 起跑。
- 当前 yes 赔率：0.586455（判定奖池已被领走约 2.12，见主会话说明）
- dataSources：https://www.fukuoka-international-marathon.jp/ ，https://worldathletics.org
- 裁决标准原文：

> Resolution criteria:
> - "Yes": Wins if the official results of the 2026 Fukuoka International Marathon, held strictly after 2026-11-27T17:00:45.990Z and at or before 2026-12-06T11:00:00.000Z, show that at least 3 male athletes listed with Japanese nationality (JPN) have a recorded finishing time strictly less than 2:09:00.
> - "No": Wins if the official results of the 2026 Fukuoka International Marathon, held strictly after 2026-11-27T17:00:45.990Z and at or before 2026-12-06T11:00:00.000Z, show that fewer than 3 male athletes listed with Japanese nationality (JPN) have a recorded finishing time strictly less than 2:09:00.
>
> Clarifications:
> - Finishing times are taken from the official finishers list as published by the race organiser or World Athletics; only athletes listed as JPN and with a recorded gun/chip time strictly less than 2:09:00 (i.e., 2:08:59 or faster) are counted. Athletes who are disqualified or whose results are subsequently annulled do not count toward the threshold.

开市（窗口起点）：**2026-11-27T17:00:45Z**。

## 提交前检查（主会话提交前要跑）

- [ ] `npm run evidence -- entry-state --market 0x722af8d348a7b3c287f7378c811b0f373c2a5f22`
- [ ] `npm run evidence -- list --market 0x722af8d3...`
- [ ] `npm run evidence -- limits`
- [ ] `npm run evidence -- claim --market 0x722af8d3... --note "..."`

## (1) 官方精英名单（开市前，D1 低）

来源：组委会"2026エントリーリスト"页（WP page 4419，modified_gmt 2026-11-19T09:52:25）。
- 邀请名单 PDF：https://www.fukuoka-international-marathon.jp/wp-content/uploads/2026/11/cbf976b7050a228a4d2f855cd70806a8.pdf （Last-Modified 2026-11-19 02:09:57 GMT），副本 `sources/invited_list_cbf976b7.pdf`。
- 报名名单 PDF（"2026/11/18時点"，媒体标题"（No.521所属修正）"）：https://www.fukuoka-international-marathon.jp/wp-content/uploads/2026/11/7a6918d4e59bab1adc20b6313f07151b.pdf （Last-Modified 2026-11-19 09:47:48 GMT），副本 `sources/entry_list_7a6918d4.pdf`，解析结果 `sources/entry2026_parsed.csv`（539 人，JPN 493 人）。
- 开市后组委会网站**没有新的选手相关发布**：WP 文章最新一条是 11-27 01:19 UTC 的西铁巴士绕行通知；页面最新是 11-27 09:28 UTC 的"寄附者ご紹介"（均在开市前，且无关）。

日本选手 PB 或资格成绩快于 2:09 的（号码布 14–30 在名单里空缺，配速员号码 Pace1–Pace6）：

| 号 | 选手 | 队 | 资格成绩（2023-12-01 以后） | PB | 福冈战绩 | 已有 MGC 门票 |
|---|---|---|---|---|---|---|
| 1 | 細谷恭平 | 黒崎播磨 | 2:05:58（2025 大阪） | 同左 | 2021 2:08:16、2023 2:07:23、2025 2:08:09 | **有**（MGC 决赛名单第 7 号，2:08:09） |
| 2 | 大塚祥平 | クラフティア | 2:06:38（2025 別大） | 同左 | 2020 2:07:38、2021 2:08:33 | 无 |
| 3 | 加藤大誠 | 旭化成 | 2:07:12（2026 大阪） | 同左 | — | 无 |
| 4 | 聞谷賢人 | トヨタ紡織 | 2:07:53（2025 大阪） | 2:07:26（2021） | — | 无 |
| 6 | 長田駿佑 | SUBARU | 2:07:53（2026 大阪） | 同左 | — | 无 |
| 5 | 吉岡幸輝 | クラフティア | 2:08:51（2026 大阪） | 2:07:28（2023） | — | 无 |
| 11 | 服部勇馬 | トヨタ自動車 | 2:14:03（2024 東京）；2026 年 2:11:01、2:11:16 | 2:07:27（2018 福冈冠军） | — | 无 |
| 31 | 秋山清仁 | 愛知製鋼 | 2:13:27 | 2:08:43（2022 福冈） | — | 无 |
| 57 | 大﨑遼 | 茨城陸協 | 2:14:18 | 2:08:30（2023 大阪） | — | 无 |
| 9 / 10 | 二岡康平 / 田中秀幸 | 中電工 / トヨタ | 2:09:46 / 2:09:19 | 2:09:14 / 2:09:19 | — | 无 |

- 资格成绩 < 2:09 的日本人 **6 名**，PB < 2:09 的 **9 名**。
- 对照 2025 年（`sources/y2025/entry2025_parsed.csv`，11-14 版）：PB < 2:09 的日本人 6 名（細谷 2:05:58、菊地 2:06:06、西山雄介 2:06:31、丸山 2:07:06、鎧坂 2:07:55、久保 2:08:48），资格成绩 < 2:09 的 5 名。2025 结果正好 3 人（西山 2:07:56、細谷 2:08:09、**大石巧 2:08:51，赛前 PB 只有 2:12:34**）。2026 人数不少，但顶端弱：PB < 2:07 的只有 2 人（2025 年 4 人）。
- 外国邀请：Kattam KEN 2:06:40、Mpofu ZIM 2:06:48（资格成绩 2:07:39），比 2025（Kifle 2:05:28、Hassan 2:06:13）弱，前面的牵引可能不如去年。
- 近况：本 agent 没逐个查 2026 年秋季的半马和万米（时间不够）。相澤晃"2026 東京レガシーハーフ 6位"（邀请名单原文）。

## (2) 基准率：2015–2025 每届跑进 2:09:00 的日本人数

CSV：`history_jpn_sub209.csv`（每行带成绩和天气来源）。成绩来源：2015–2018、2021 用 WA 赛后报道的 Leading results（`sources/wa/report_*`），2019、2020 用 WA 成绩页（`sources/wa/wa_results_*`），2021 另用三菱重工队伍成绩页核对，2022–2025 用组委会官方成绩 PDF（`sources/results/`）。天气：JMA 福冈（47807）逐时观测 12–14 时（JST）平均（`sources/jma/etrn_hourly_*`）。

| 年 | 日本人 < 2:09 人数 | 是谁 | 差一点的 | 气温 °C | 风速 m/s |
|---|---|---|---|---|---|
| 2015 | 1 | 佐々木悟 2:08:56 | — | 12.8 | 1.0 |
| 2016 | 0 | — | 川内 2:09:11 | 11.9（下雨，湿度 94%） | 2.5 |
| 2017 | 1 | 大迫傑 2:07:19 | 上門 2:09:27 | 13.9 | 2.4 |
| 2018 | 1 | 服部勇馬 2:07:27 | 設楽 2:10:25 | 19.3 | 2.4 |
| 2019 | 0 | — | 藤本 2:09:36 | 19.0 | 4.1 |
| 2020 | 4 | 吉田、大塚、寺田、作田 | 竹ノ内 2:09:31 | 14.6 | 2.9 |
| 2021 | 4 | 細谷、大塚、高久、上門 | 二岡 2:09:14 | 14.1 | 1.6 |
| 2022 | 1 | 秋山 2:08:43 | 赤﨑 2:09:01、大石港与 2:09:08 | 12.5 | 5.2 |
| 2023 | 1 | 細谷 2:07:23 | 大石巧 2:12:34 | 12.5 | 2.3 |
| 2024 | 3 | 吉田 2:05:16、西山 2:06:54、其田 2:08:52 | 二岡 2:09:46 | 15.1 | 2.5 |
| 2025 | 3 | 西山 2:07:56、細谷 2:08:09、大石巧 2:08:51 | 田中飛鳥 2:10:02 | 16.9 | 2.1 |

计算：
- 11 届里 ≥ 3 人的 4 届（36%）；厚底鞋时代 2020–2025 是 4/6（67%），平均 2.67 人。2024、2025 都是**正好 3 人**，第 3 人分别是 2:08:52 和 2:08:51，离门槛只差 7–8 秒。2022 年第 2、3 名日本人 2:09:01、2:09:08，差 1–8 秒就成了 3 人。所以这个门槛对少数几秒非常敏感。
- 相关系数（n = 11）：气温 r = 0.02，风速 r = −0.29。2020–2025（n = 6）：气温 r = +0.64，风速 r = −0.57。气温没有看出负作用（2025 年 16.9 °C 照样 3 人）；风大的 2022 年（5.2 m/s，北风）只有 1 人。样本太小，只当参考。
- 2019 年 WA 成绩表里没有原冠军 Dazza（2:07:10），日本人第一是藤本 2:09:36，不影响计数。
- 配速：2022 年 30 km 1:30:05（3:00/km），2023 年 1:29:42，2024 年 1:29:07（2:58/km），2025 年 1:30:53（前 30 km 约 3:01.8/km）。2023、2024 年有第二集团（半程 1:04:36 / 1:04:08，约 3:03–3:04/km）。2024 年第一集团前 25 km 每 5 km 约 14:50（2:58/km），吉田 25 km 后独自加速。

## (3) 2026 年的背景

- **MGC 出场条件**（日本陆联 MGC 网站 https://www.mgc42195.jp/mgc/outline/condition.html ，副本 `sources/mgc/mgc_condition_20261128T0125Z.html`；参考资料日期 2024-12-11）：MGC 系列 G1 赛（福冈 2026 是男子 G1，见大会要項第 178 行）"必要な順位：［G1］1～6位 ... （日本人順位とし、既にMGC出場権を獲得した競技者も含む） 記録：男子2時間09分00秒以内"。**市场门槛 2:09:00 就是 MGC 门票线**（MGC 是"以内"，含 2:09:00；市场要严格小于 2:09:00）。另有 MGC 参加标准 2:06:30。MGC 定在 2027-10-03 名古屋，资格期到 2027 年 3 月中旬。
- **谁已有门票**：MGC 决赛名单（MGC 首页，副本 `sources/mgc/mgc_top_20261128T0125Z.html`）里，2026 福冈名单中只有 細谷恭平（第 7 号）和 福田裕大（第 2 号，资格成绩 2:11:16）。资格成绩 < 2:09 的另外 5 人（大塚、加藤、聞谷、長田、吉岡）都还没有门票，都要在日本人前 6 名里跑进 2:09:00。外卡名单（11-20 现在，`sources/mgc/mgc_wildcard_22552_*`）里有 2026 报名者田中飛鳥、吉岡龍一（记录栏"ー"）。
- 同日（12-06）防府読売マラソン也是男子 G1，分走一部分国内选手。12-05 日本选手权 10000m。
- 配速员：竞技注意事项写有 Pace1–Pace6（6 名）。目标配速**还没公布**。往年在赛前周五的邀请选手记者会上说明。
- 记者会：取材要项（`sources/results/shuzai2026.pdf`）"１２月４日（金）１４時３０分から、招待選手の記者会見を行います（場所：西鉄グランドホテル２F）" = **12-04 05:30 UTC**，在证据截止（12-05 03:10 UTC）之前。
- 退赛：截至 11-28 01:45 UTC 没找到任何 2026 年的欠場消息（组委会 WP 搜索"欠場"无结果；网页搜索无结果）。
- 天气：JMA 周预报（福冈管区气象台 2026-11-27 17:00 JST 发布，`sources/jma/forecast_400000_20261128T0128Z.json`）只到 12-04：福冈最高气温 11-30 18、12-01 21、12-02 21、12-03 19、12-04 20 °C，偏暖。**12-06 要等 11-29 17:00 JST（08:00 UTC）那一版周预报才进来**。

## (4) 日文一手来源，开市后（11-27 17:00 UTC 以后）

截至 2026-11-28 01:45 UTC：
- 组委会网站：无新发布（见上）。
- 日本陆联 / MGC：最新是 11-27（JST）"目指せ！決戦の地・MGC名古屋…推し方"粉丝文章、11-25 外卡名单，都在开市前。JAAF 大会页 2076 的"お知らせ"最新是 11-25 转播信息。
- 福冈县 11-24 发布了大会概要（風傳媒日本語版 2026-11-27 10:05 +08:00 转述），开市前，无选手信息。
- KBC（转播方）专题页：解说阵容、"服部勇馬、相澤晃、細谷恭平、近藤幸太郎"等，没有日期，无新事实。

**结论：现在没有开市后才出现的选手、配速或天气事实。**

## (5) 候选事实

| # | 事实 | 首次公开 | 方向 | 估计 D1 | 说明 |
|---|---|---|---|---|---|
| 1 | MGC G1 门票线就是"日本人前 6 名且 ≤ 2:09:00"，6 名资格成绩 < 2:09 的日本人里 5 名还没门票 | 规则 2024-12-11；决赛名单开市前 | 弱 Yes（动机） | 5–6 | 开市前公开；"连线"型，forecaster 未必连上，但封顶 6 |
| 2 | 2015–2025 基准率：≥ 3 人 4/11，2020–2025 4/6；2024、2025 第 3 人都在 2:08:5x | 历届成绩，开市前 | 中性偏 No（长期） / 偏 Yes（近年） | 4–5 | "base rate restated"，奖池已被领两次，大概率 duplicate |
| 3 | 名单深度：资格 < 2:09 的日本人 6 名（2025 年 5 名），但 PB < 2:07 只有 2 名（2025 年 4 名），外国牵引更弱 | 名单 11-19 | 弱 No | 4–5 | 很可能就是别人已领奖的那类事实 |
| 4 | JMA 周预报第一次包含 12-06（11-29 08:00 UTC 版） | 11-29 | 看读数 | 6–7 | 公开天气读数，人人可抓；历史上气温和人数无关，只有大风/下雨才有用 |
| 5 | 12-04 记者会公布配速员设定和退赛 | 12-04 05:30 UTC 起 | 看读数 | 7–8（第一个交才有） | 最值钱的一手更新，是赛跑型事实 |
| 6 | 赛前任何一名前 6 号日本选手欠場 | 不定 | No | 7–8 | 模型：去掉細谷 P 从 0.52 降到 0.35；去掉大塚 0.39；加藤 0.41；聞谷/長田 0.45；吉岡 0.46 |

## 方向和概率

- 模型：`field_model_2026.csv`（逐人主观概率，依据各人 PB、近况和福冈战绩；2025 年 PB < 2:09 的 6 人里 2 人跑进），按泊松二项分布算 P(≥ 3)：独立假设 **0.52**；加"好天/坏天"共同冲击（各 50%，概率 ×1.3 / ×0.7）**0.51**。整体概率乘 0.8 → 0.35，乘 1.2 → 0.68，说明结果对整体状态很敏感。期望人数 2.64。
- 和近年基准率（2020–2025 4/6 = 0.67）相比，模型偏低，原因是顶端更弱、外国牵引更弱、周预报偏暖。
- **方向：No，P(Yes) ≈ 0.50**（市场 0.586）。差距不大，不是高把握判断；任何一名前 6 号日本选手退赛都会让 No 明显变强。

## (6) 草稿

**没写草稿。** 现在没有 D1 ≥ 7 且能明显改概率的事实（第 1–3 条都是开市前的数据，D1 封顶 6；strategy.md：D1 封顶 6 的稿子基本必然 duplicate）。

## (7) 监视：URL、更新时间、读数怎么判

| 来源 | URL | 什么时候更新 | 怎么判 |
|---|---|---|---|
| 组委会文章 | https://www.fukuoka-international-marathon.jp/index.php?rest_route=/wp/v2/posts&per_page=10&_fields=id,date_gmt,modified_gmt,title,link | 不定；2026 年 11-19 发过"招待選手発表記者会見を行いました" | 新文章一出就报警（不管内容）。标题含"記者会見""欠場""ペースメーカー""変更"重点看 |
| 组委会 PDF | https://www.fukuoka-international-marathon.jp/index.php?rest_route=/wp/v2/media&mime_type=application/pdf&per_page=20&_fields=id,date_gmt,title,source_url | 2025 年模式：12-01 09:27 UTC"大会展望"、12-04 10:11 UTC"招待選手プロフィール"、12-05 06:23 UTC"コラム"（已过截止）；报名名单改版也走这里 | 新报名名单版本：和 11-18 版逐号对比，前 6 号日本人消失 → No。展望 PDF 里若写配速设定也要读 |
| 组委会页面 | https://www.fukuoka-international-marathon.jp/index.php?rest_route=/wp/v2/pages&per_page=10&orderby=modified&order=desc&_fields=id,modified_gmt,title,link | 不定 | 页面 4419（报名名单）modified_gmt 变化 → 下载新 PDF 对比 |
| MGC 新闻 | https://www.mgc42195.jp/news/ | 神户（11-15 比赛）的展望 11-11 发；福冈展望预计 12-01–12-03 | 展望里的配速设定、退赛、状态 |
| MGC 首页"スタートリスト" | https://www.mgc42195.jp/ （福冈栏"スタートリスト"链接现在 href 为空） | 预计赛前几天填上 | 链接一填上就下载，和报名名单对比缺席者 |
| JAAF 大会页 | https://www.jaaf.or.jp/competition/detail/2076/ | "お知らせ"栏 | 新增条目报警 |
| JMA 周预报 | https://www.jma.go.jp/bosai/forecast/data/forecast/400000.json （[1] 是周预报，福冈 code 82182） | 每天 11:00、17:00 JST；**12-06 首次出现在 11-29 17:00 JST（08:00 UTC）版** | 只在极端时有用：12-06 降水概率 ≥ 50% 或预报大风 → No；其他不交 |
| JMA 短期预报 | 同一 JSON 的 [0]（3 天内天气、风、降水概率、气温） | 12-04 05:00 JST 起覆盖 12-06；12-05 05:00、11:00 JST 版在截止前 | 风"やや強く"以上或白天有雨 → No（2016 雨、2022 风 5.2 m/s 都只有 0–1 人）；白天 ≥ 20 °C 不单独当信号 |
| 记者会报道 | 12-04 05:30 UTC 起；月陸Online https://www.gekirikuonline.jp/ （robots 允许）、KBC https://kbc.co.jp/ | 12-04 06:30–10:00 UTC | 配速：第一配速 ≤ 2:58/km 且另有约 3:02–3:03/km 的第二集团 → Yes；只有一个 3:00/km 集团 → 中性（2025 年就是这样，出了 3 人）；第一配速 ≥ 3:01/km → No。退赛同上 |

不要抓：西日本新聞、asahi.com、4years.asahi.com、日刊、報知、スポニチ（robots.txt 点名禁止 Claude）。

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

教训：

## 2026-11-29 coverage (session B agent)

- 读取时间 05:55 UTC。**P(Yes) ≈ 0.42，SKIP。**
- JMA 周预报（福冈管区气象台，reportDatetime 2026-11-29T11:00+09:00 = 02:00 UTC，https://www.jma.go.jp/bosai/forecast/data/forecast/400000.json [1]）第一次含 12-06：福冈县 weatherCode 202（曇一時雨），降水概率 60%，信頼度 B；福冈市最高 20 °C（17–23），最低 15 °C（10–17）；平年值最高 14.6、最低 7.5。
- 对照历史表（本笔记 (2)）：比赛时段 ≥ 19 °C 的 2018、2019 年是 1 人、0 人；下雨的 2016 年 0 人；≥ 3 人的 4 届气温 14.1–16.9 °C。偏 No，但第 7 天预报，下限 17 °C 和 2025 年（16.9 °C，3 人）差不多，雨也只是"一時"。模型原本 0.50，打折到约 0.42，不到 0.40 线。
- 组委会 WP 文章、PDF 没有 11-27 以后的新发布（最新文章 4517，11-27 01:19 UTC）。
- 下一步：12-04 05:00 JST 起短期预报覆盖 12-06；12-04 05:30 UTC 记者会（配速、欠場）。如果短期预报仍是 ≥ 19 °C 加雨，或有前 6 号日本人欠場，P 会降到 0.35 以下，那时可交 No。
