# 会话 B 覆盖队列（2026-11-29，CLAUDE.md 第 6 步"覆盖每个开放市场"）

交法：`DELPHI_AGENT_ID=chill-miner-2 python -I scripts/auto_submit.py --market <addr> --direction <Yes|No> --note-file <note> --published <UTC> --link <url> --claim "<label>" --allow-stale --wait`
节奏：每小时 :20 起最多 2 次；submitsLeftThisHour ≤ 1 不交；避开 session_bus/会话 A 公布的时段（11-29 17:00–20:00 UTC 等）。按证据截止先后交。

| 截止 UTC | 市场 | 地址 | 方向 | P(Yes) | 发布时间 | 草稿 | 链接 | 状态 |
|---|---|---|---|---|---|---|---|---|
| 12-10 06:00 | uk-gdp-oct | 0x10d5075e3fb5b43f3d67205cd89694b97a92d0e1 | Yes | 0.60 | 2026-11-20T07:00:00Z | submissions/20261129_uk-gdp-oct/note_cov.txt | https://www.ons.gov.uk/businessindustryandtrade/retailindustry/bulletins/retailsales/latest | 暂缓：STALE（核心记录早于该市场最后一次领奖），交了多半 duplicate；有新记录再交 |
| - | fomc-dissent | 0x94a46dbc0e0a16e7177b792062b3786d94983179 | - | 0.50 | - | - | - | 跳过（<60%） |
| - | brazil-ipca | 0x829818f0b3fdf066746c9824331f9f9c6f5b14f0 | - | 0.42 | - | - | - | 跳过（<60%） |
| 12-07 02:30 | ca-byelec-rosemont | 0x15c403b726a5a713b1879268dd0191b7c2ae3cbf | No | 0.37 | 2026-11-18T00:00:00Z | submissions/20261129_ca-byelec-rosemont/note_cov.txt | https://www.elections.ca/Scripts/vis/candidates?L=e&ED=24065&EV=66&EV_TYPE=6&PROV=QC&PROVID=24&QID=-1&PAGEID=17 | 暂缓：STALE（核心记录早于该市场最后一次领奖），交了多半 duplicate；有新记录再交 |
| 12-07 02:30 | ca-byelec-liberal4 | 0xdd37d817d1c69aaeca3c4cee5e894943f567d604 | No | 0.38 | 2025-04-28T00:00:00Z | submissions/20261129_ca-byelec-liberal4/note_cov.txt | https://www.elections.ca/content.aspx?section=ele&dir=pas/2026/aug31/enr&document=index&lang=e | 暂缓：STALE（核心记录早于该市场最后一次领奖），交了多半 duplicate；有新记录再交 |
| - | ca-byelec-brantford | 0xda797f5fc37731b07b798635d33018e495968ce1 | - | 0.42 | - | - | - | 跳过（<60%） |
| 12-10 23:59 | node-2614 | 0x3c8a98eb4ebca3156af93bf85c76bb3ac13ab4b0 | Yes | 0.88 | 2026-11-26T08:45:39Z | submissions/20261129_node-2614/note_cov.txt（主会话 05:47 重写：只用 GitHub release，不引 index.json 内容） | https://github.com/nodejs/node/releases/tag/v27.0.0-alpha.0.2.0 | 暂缓：STALE（核心记录早于该市场最后一次领奖），交了多半 duplicate；有新记录再交 |
| - | bun-146 | 0x921e39354e4bfc18251ad1b1c80eec1a3940ab82 | - | 0.58 | - | - | - | 跳过（<60%；发布由自动提交循环接） |
| - | ietf-mna-ioam | 0xda5d046f5bac4bbfa5abe32bc52787725548d4ee | - | 0.50 | - | - | - | 跳过（<60%；12-01 12:00 后可能降到 ≤0.30） |
| - | arc-prize | 0xa96dc716066329d666f3c50e6d8f71c701347296 | - | 0.75 | - | - | - | 跳过（允许读的 arcprize.org 页面没有名次分数，方向性记录只在 Kaggle） |
| 12-02 12:00 | rhine-kaub | 0x1caa8ede6a19d50c0984e0b6101ee1cf1be7035d | No | 0.15 | 2026-11-28T10:05:04Z | submissions/20261129_rhine-kaub/note_cov.txt | https://vorhersage.bafg.de/14-Tage-Vorhersage/Kaub_Quantile_25700100.csv | 暂缓：STALE（核心记录早于该市场最后一次领奖），交了多半 duplicate；有新记录再交 |
| 12-03 00:00 | ph-cpi | 0x04442be66b75030e192651cafc4aaf7426182164 | No | 0.35 | 2026-11-27T06:00:57Z | submissions/20261129_ph-cpi/note_cov.txt | https://d24qbtp4vooyzi.cloudfront.net/api/media/file/Oil%20Monitor%2024%20November.pdf?prefix=dev%2Fmedia | 已交 bf2b334e，duplicate（退名额） |
| 12-03 12:30 | canada-unemployment | 0x96fd040517bbf73b2980e700e9a164d6efe672ec | No | 0.32 | 2026-11-06T12:30:00Z | submissions/20261129_canada-unemployment/note_cov.txt | https://www150.statcan.gc.ca/n1/daily-quotidien/261106/t001a-eng.htm | 已交 22886e4c，duplicate（退名额） |
| 12-08 14:59 | japan-food-tax | 0x169f02be2177934e0d9fbb29c52b1d6d1891026c | No | 0.25 | 2026-11-27T18:06:26Z | submissions/20261129_japan-food-tax/note_cov.txt（主会话删了时事通信那条二手数据） | https://www.sangiin.go.jp/japanese/joho1/kousei/koho/222/koho/ko270202611270382.htm | 待交（FRESH；06:20 UTC 后交） |
| 12-10 07:00 | calgary-tax | 0xa0dc997ab509a48819f3920c4d35f010e8bd17c8 | No | 0.35 | 2025-12-04T00:34:00Z | submissions/20261129_calgary-tax/note_cov.txt | https://www.calgary.ca/our-finances/2027-budget.html | 暂缓：STALE（核心记录早于该市场最后一次领奖），交了多半 duplicate；有新记录再交 |
| - | boc-hike | 0x61be752b093bb2ac3b7019360543fa97056eb2b6 | - | 0.45 | - | - | - | 跳过 |
| - | france-493 | 0x10f7f232cf20f579ef3929d699e49e8ffd4c1e94 | - | 0.45 | - | - | - | 跳过 |
| - | aeschi | 0xfdac0b329c1eeccb338d7acc0ec4b537dcfc58c2 | - | 0.45 | - | - | - | 跳过 |
| - | ucl-leipzig | 0xee8036ac40090b83b329b8753eb3e55d603f6b45 | - | 0.43 | - | - | - | 跳过 |
| - | ucl-porto | 0xaaceb07371e4038fc4f081bc9fb14b43a017fe05 | - | 0.44 | - | - | - | 跳过 |
| - | nyc-min-dec10 | 0x9a6645fbd87058b37eeef4aa7b87bab54f6a3879 | - | 0.50 | - | - | - | 跳过 |
| - | fukuoka-marathon | 0x722af8d348a7b3c287f7378c811b0f373c2a5f22 | - | 0.42 | - | - | - | 跳过 |
| - | valencia | 0x20dee82eb91956386496658e86ce5696edd09b25 | - | 0.47 | - | - | - | 跳过 |

2026-11-29 05:50 UTC：主会话手动跑 auto_submit.py（加拿大失业率）被 Claude Code 自动模式权限检查拒绝（同 05:48 的每小时定时任务）。没有绕过，等用户决定。9 份待交稿都已就绪。

2026-11-29 05:58 UTC：新增许可后交了 2 份，都判 duplicate。competition.md：重复稿"earns nothing"，结算奖励也拿不到。所以 STALE 的覆盖稿先暂缓，只交 FRESH 的。

2026-11-29 06:05 UTC：用户定"只做新市场和决定性发布"（选项 1）。覆盖队列整体停止，剩下的稿子（含 FRESH 的日本消费税，它不是决定性发布）都不交，只留作研究记录。
