# Northern Cyprus: CTP vs UBP seats (6 Dec 2026)

Session A, research agent, 2026-11-28 ~01:20-02:05 UTC. Not submitted; no `claim`.

## 来源关（写稿前三件事）

- 用哪个来源：YSK 官网 ysk.gov.ct.tr 的原始表格（2022 议会选举分区表 YSK 39C、2025 总统选举分区表 YSK 39A、2026 年 Duyuru 8 席位分配、Duyuru 25 民调禁令）。WordPress 接口 `https://ysk.gov.ct.tr/wp-json/wp/v2/posts` 可以直接列出全部公告。
- 为什么别人大概没读过：分区表在 65 MB 的 zip 里，是扫描/TCPDF 的 PDF，没有人公开做过"2026 新席位 + 2025 地理分布"的 D'Hondt 换算（本地媒体只有一次 9 月民调的 23/20/7 席模拟）。
- 判定程序能否直接打开：Duyuru 8 / 25 是单页扫描 PDF（图像，无文本层），能打开但要看图；分区表 zip 太大，所以 note 附 CSV（每行带 source）。

forecaster 已有的信息（开市时最显眼的现状）：民调 CTP 领先（Gezici 11-21 发布 +2.4；CTP 自己委托的 METRON 等更高），2025 总统选举 Erhürman 62.76% 大胜，2022 议会 UBP 24 : CTP 18。奖池 11-27 18:05–18:22 被 dewa_kipas 领走 0.527716（开市约 2 小时后），最可能是 Gezici 民调或类似现状。

## 市场信息（从 tracking/.markets_poll.json 抄）

- 问题：Will the CTP win more seats than the UBP in Northern Cyprus's Dec 6, 2026 Assembly election, per the YSK's announced seat totals?
- 地址：0xc99496a87eaaf0c38b9788be1336a5ab0f04a04b
- 类别 / tier：votes_government / A，wave 2
- 证据截止：2026-12-05T16:00:00Z；closesAt 2026-12-07T16:00:00Z
- 当前 yes：0.813979（poll 文件快照）
- dataSources：https://ysk.gov.ct.tr, https://www.aa.com.tr/en, https://www.reuters.com
- resolutionCriteria 原文：

```
Resolution criteria:
- "Yes": Wins if the YSK's official announced seat totals for the December 6, 2026 Northern Cyprus Assembly election, published strictly after 2026-11-27T16:19:15.999Z and at or before 2026-12-08T00:00:00.000Z, show the CTP receiving a strictly greater number of seats than the UBP.
- "No": Wins if the YSK's official announced seat totals for the December 6, 2026 Northern Cyprus Assembly election, published strictly after 2026-11-27T16:19:15.999Z and at or before 2026-12-08T00:00:00.000Z, show the CTP receiving a number of seats equal to or less than the UBP's seat total.

Clarifications:
- The seat totals used for resolution are the final, official figures announced by the Supreme Election Council (YSK) of Northern Cyprus (Yüksek Seçim Kurulu) for the December 6, 2026 Assembly of the Republic election. Preliminary or unofficial tallies do not qualify; the figures must be the YSK's formally announced results.
```

## 提交前检查（只读部分已做）

- [x] entry-state（2026-11-28 ~01:25 UTC）：canSubmit true，remainingOnMarket 3，judgementPotRemainingBaseUnits 19472284（19.47，被领 0.527716，和 pot_drops.csv 一致），tier standard。
- [ ] list --market / limits / claim：留给主会话（本 agent 不提交、不 claim）。

## 已核实的事实（一手）

| # | 事实 | 出处 | 发布 | 本地副本 |
|---|---|---|---|---|
| F1 | 2026 席位：Lefkoşa 16, Gazimağusa 12, Girne 12, İskele 5, Güzelyurt 3, Lefke 2（人口 273,271） | YSK Duyuru No 8 https://ysk.gov.ct.tr/wp-content/uploads/2026/10/YSKnin-8-Nolu-Duyurusu.pdf | 2026-10-10 | sources/YSKnin-8-Nolu-Duyurusu.pdf |
| F2 | 2022 席位：Gazimağusa 13, Girne 11（其余相同）；分区结果 UBP 24 CTP 18 DP 3 HP 3 YDP 2 | YSK 2022 zip https://ysk.gov.ct.tr/wp-content/uploads/2025/03/secim_sonuclari_ocak_2022_v2-2.zip（YSK 39C 分区表） | 2022-01-27 表；2025-03 上传 | sources/ysk2022_district_*.pdf |
| F3 | 民调禁令：Law 5/1976 art. 65(3)，**2026-11-21 以后**禁止发布任何民调（含网站、GSM） | YSK Duyuru No 25 https://ysk.gov.ct.tr/wp-content/uploads/2026/11/YSK-25-Nolu-Duyuru.pdf | 2026-11-18 | sources/YSK-25-Nolu-Duyuru.pdf |
| F4 | 2025 总统选举分区（有效票 / Erhürman / Tatar）：Lefkoşa 45,386/31,260/13,538；Gazimağusa 33,724/20,057/13,089；Girne 30,969/19,523/11,105；Güzelyurt 10,013/6,223/3,623；İskele 13,840/7,031/6,569；Lefke 4,907/3,043/1,790；全国 Erhürman 87,137 = 62.76% | YSK zip https://ysk.gov.ct.tr/wp-content/uploads/2025/10/SecimSonuclari-1.zip（YSK 39A） | 2025-10-19/20 | sources/ysk2025_pres_*.pdf |
| F5 | Gezici 民调（12–17 Nov，n=2,384，面访，±2.5）：去掉未决 CTP 38.8, UBP 36.4, YDP 9.2, DP 5.4, TDP 5.2, HP 4.2, TAM 0.5, BY 0.3；未决 19.4% | Kıbrıs Postası https://www.kibrispostasi.com/c35-KIBRIS_HABERLERI/n620562-gezici-anketinde-ctp-ile-ubp-basa-bas-aradaki-fark-24-puan | 2026-11-21 10:33 | （WebFetch 读，未存副本） |
| F6 | 混合投票（karma oy）已废除：只能投一个政党（盖章，或盖章 + 同党内优先票）；议会 2026-09-10 以 26:19 通过 | Cyprus Mail https://cyprus-mail.com/2026/09/10/turkish-cypriots-change-voting-system-ahead-of-legislative-elections | 2026-09-10 | — |
| F7 | YSK 网站 11-18 之后没有新公告（截至 2026-11-28 01:30 UTC，最新是 Duyuru 25） | wp-json posts 列表 | — | sources/ysk_wp_posts_2026-11-28.json |

未核实（只来自搜索摘要，不能写进 note）：Ada Araştırma 15–18 Nov CTP 37.9 / UBP 33.3；Demo Ajans 28 Oct–2 Nov CTP 37.14 / UBP 32.79；METRON（CTP 委托）CTP 43.9；CMIRS 9 月 CTP 47.28 / UBP 21.73；Üstel 声称"四份民调势均力敌、UBP 至少领先 3 点"；2022 Gezici 1 月 2–3 日 UBP 37.8 / CTP 29.2（结果 39.54 / 32.04 票单位）；2025 总统选举民调普遍低估 Erhürman（GENAR Tatar +2、Areda Erhürman +5.2，结果 +27）。

## 计算：分区 D'Hondt 换算（seat_sim.py，输出 seat_sim_output.csv 和 submissions/.../seat_simulation.csv）

- 校验：用 2022 票数和 2022 席位，模型**逐区精确复现** 2022 结果（UBP 24, CTP 18, DP 3, HP 3, YDP 2；各区也一致）。
- 发现 1：2022 年 UBP:CTP 票数比在六个区几乎一样（1.234–1.256），即 2022 的地理分布对两党没有偏向。用 2022 地理（变体 A），CTP 只要全国领先 > 0，就得 25 : 20–21 席；平票（0.0）是 22 : 24。
- 发现 2：2025 总统选举的地理很不均匀：Erhürman 领先 Lefkoşa +39.0、Girne +27.2、Güzelyurt +26.0、Lefke +25.5、Gazimağusa +20.7、**İskele 只有 +3.3**。用这个地理（变体 B，选民加权、新席位），CTP 的票集中在 Lefkoşa，席位门槛上移：

| CTP−UBP 选民领先 | CTP−UBP 席 | 结果 |
|---|---|---|
| 0.0 | 22–24 | No |
| +0.5, +1.0 | 23–23 | 平 → No |
| +1.5, +2.0 | 24–22 | Yes |
| +2.5 … +5.0 | 24–21 | Yes |
| ≥ +5.5 | 25–20 | Yes |

- Gezici（+2.4）：变体 A 25–20；变体 B 24–21/22。
- 门槛变体（领先 +1.0 / +2.4）：DP、TDP 跌破 5% → CTP 26 UBP 21；DP、TDP、HP 都过 → CTP 24 UBP 20。小党过不过门槛不改变谁多。

## 新颖度判断（按 evidence-reviewer.md "D1 封顶"）

"这条信息在 11-27 18:05 别人领奖那一刻是否已经存在？" ——**输入全部已存在**（民调 11-21、席位 10-10、2025/2022 表格更早）；换算本身没人公开做过，但按 2026-11-28 更新的规则，在"最显眼的现状（民调领先）"上做的换算算已有信息，D1 预计最多 6。影响力也有限：结论是"席位问题基本等于得票问题，CTP 需要领先约 1.5 点"，而民调领先已经在 2.4 以上，市场 0.81 已经反映。

**结论：HOLD，不建议现在送评审去交。** 草稿 `submissions/20261128_cyprus-ctp-ubp/note.txt` + `seat_simulation.csv` 留作底稿；只有出现下面"监视"里的新记录时，把新数字代入（换算是现成的，几分钟能出结果），那时的核心信息才是新的。

我的独立概率：P(Yes) ≈ 0.80（民调全部 CTP 领先，2025 年民调低估 CTP 一方；但 Gezici 领先只比 1.5 点门槛高 0.9，在误差内；UBP 有执政资源，2022 年 UBP 领先 7.5 点）。

## 截止前要监视什么（证据截止 2026-12-05 16:00 UTC）

1. **YSK 公告**（最可能出新记录的一手源）：`curl -s -A "evidence-mining-agent/0.1" "https://ysk.gov.ct.tr/wp-json/wp/v2/posts?per_page=5&_fields=date,link,title"`，每 2–3 小时一次。可能出现：Duyuru 26+（宣传截止时间、投票日禁令——无方向）、选民名册最终人数（分区选民数，可替换模型权重）、对某党名单或候选人的取消/撤回决定（**有方向**，例如某区某党名单被撤）、选票印刷/泄露事件处理（11-18 Cyprus Mail 报道过"黄色选票"）。
2. **民调**：TRNC 媒体 11-21 后不能发。可能的漏口是 TRNC 管辖外的媒体（Cyprus Mail、Politis、Sigmalive、土耳其大陆媒体）在 11-27 后首次发布的新民调（需带机构、样本、田野日期）。搜索："KKTC anket Aralık 2026"、"Turkish Cypriot poll December 2026"、politis "poll" north。新民调的田野日期若在 11-18 之后，就是领奖之后才存在的信息。
3. **党派事件**：候选人退选、党派合作或呼吁投票（例如 YDP/DP 呼吁选民投 UBP、HP/TDP 撤出）、土耳其政府表态。来源：kibrispostasi.com、yeniduzen.com、havadiskibris.com 当天新闻。
4. 投票日（12-06）之后的初步结果在证据截止之后，无用。

### 出现新民调时的填充模板

```
1) Fact: <Pollster> (fieldwork <dates>, n=<N>, <method>), first published <YYYY-MM-DD HH:MM UTC> by <outlet>, gives CTP <x>% and UBP <y>% of decided voters, a CTP lead of <x-y> points. Converted to seats with YSK's 2026 district seat counts and the 2025 district vote geography, this gives CTP <a> seats and UBP <b>.
2) Source: <direct link>; quoted line: "<Turkish original>" (<English>). YSK Duyuru No 8 (10 Oct 2026) for seats; YSK 2025 presidential district tables (YSK 39A).
3) Relevance: Yes requires CTP's YSK seat total strictly above UBP's; a tie resolves No. The seat break-even in this model is a CTP voter lead of about 1.5 points; the new poll's lead is <above/below> it, pointing toward <Yes/No>.
4) Working: python -I seat_sim.py with gez = {<new shares>}; 2022 reproduction check UBP 24 CTP 18 DP 3 HP 3 YDP 2; output row <...> in the attached CSV.
```

### 出现 YSK 决定时

第一句写公告号、日期、原文一句（土耳其文 + 英文）；如果改变某党在某区的名单或某党资格，用 seat_sim.py 去掉该党或该区重算，写出席位变化。

## 被放弃的方向

- 2022/2025 民调误差基准率：输入都是领奖前就有的民调和结果，按规则算"在现状上做基准率"，D1 封顶；而且 2022（民调大致准）和 2025（严重低估 CTP 一方）方向相反，不稳。
- 席位重分配（Gazimağusa −1、Girne +1）：10-10 公布，开市前已知；在变体 A 下对两党几乎无影响。

## 主会话决定（2026-11-28 01:50 UTC，会话 A）
- 不送评审：选区席位模拟的输入在 11-27 18:05 领奖前都已存在，核心结论"CTP 领先 > 1.5 点就多席"建立在最显眼的民调领先上，按 D1 新规则封顶 6；方向和市场一致（约 0.80 对 0.81），影响小。
- 监视：后台每小时读 YSK wp-json 最新帖子（基线 id 5196，11-18），有新公告（名单撤销、选民数）就通知主会话，用 seat_sim.py 重算。北塞 11-21 起禁止发布民调，新民调只可能来自塞浦路斯南部或土耳其媒体。
