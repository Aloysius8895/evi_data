# 评审第 1 轮（evidence-reviewer，2026-11-26 约 17:30 UTC）

结论: **REVISE**　加权总分 7.6（D1 8.5, D2 7, D3 7, D4 7, D5 8），改完预计 8.0–8.1。

## 关卡
- G1 不过：摘要含 "Carigval.97" 的 Expired LLMPROD 删除，在 note 的窗口内实际 2,622 条（2,619 单独引 Carigval.97，另 3 条同时引 Pristino：10-20 00:42:31，Iván Poduje、Bettina Horst、Gabriel Osorio；窗口外 10-19 12:29 还有 1 条）。
- G2 不过（小）：CSV 里 batch 那行出处是本地路径；2,619 总数要翻 8 页日志，judge 几分钟内核对不了。
- G3、G4、G5 过（3 项，1,758 字符）。

## 已核实
执行者全部是 Explicit；摘要原文；链接那页 500 条里 390 条引 Carigval.97（06:36:49–06:44:41）；Wayback 计数 7,255,119（10-20 01:10）、7,253,923（10-23 01:01）、7,246,663（10-02 00:00）及 10-21、10-22；10-21 到 10-23 是序列里仅有的下降；当前 7,269,607（17:24:46Z 实查）；需要 427.76/天（剩 13.776 天）；平均 411.75；批量删除后 452.24；28 天 457.1；projection 7,275,837；14 天窗口 424.9–501.2；最近 7 天 419.9；其他日子删除 120–720 条；案件页 llmprod=completed（最新版 2026-11-07）；分类 110 页。

## 新颖度：D1 8.5
两笔已领奖内容不明，最可能是"当前读数 + 所需增速"外推。sarjanacrypto10 未提交的草稿用的正是被拉低的 411/天。没找到任何关于这批删除的报道。核心是开放接口数据，不受封顶。duplicate 约 15–25%。

## 反证
AI noticeboard 未结案：llmprod=ongoing 60 个、pending 10 个（几个页面很大）；再来一批同规模删除会吃掉约 337 条余量。最近 7 天 419.9 < 427.8。
方向 Yes，评审独立估计约 68–70%。

## 必须修改
1. 口径：用 2,622，写成 "2,622 Expired-LLMPROD deletions whose summary cites Carigval.97 (2,619 cite it alone; 3 also cite Pristino)"，或保留 2,619 并明说 "summary citing only …"。CSV batch 行一起改。
2. 整批删除明细放进附件 CSV（新 section "batch_entry"：timestamp、admin、title、引的案件、日志 API URL）；删掉本地路径出处；给一个 judge 一键复查的 URL（leuser=Explicit&lestart=2026-10-22T14:44:00Z&leend=2026-10-20T00:35:00Z），注明翻页 8 次得全数。
3. Working 加反事实计算：(7,269,607 − 7,246,663 + 2,619) / 55.72 = 458.8/day（按第 1 条口径算）。
4. （建议）Relevance 末尾照实写待删管道状态："60 AI-noticeboard case pages carry llmprod=ongoing and 10 llmprod=pending (search insource, read …); the LLMPROD category held 110 pages"。
5. 交前刷新所有读数，时间戳改成实际读数时间。

## 发送规则
- "P ≥ 0.65 且领先 ≥ 10/天"可用；另加：最近 7 天增速不低于需要增速 30/天以上，否则重新评估（现在 419.9 对 427.8，已低 8/天）。
- "待删 ≥ 1000 页不交"太高：改成分类页数 ≥ 300，或比基线 110 高 +200 就不交。
- 交前清单：(1) siteinfo 没有单日下降；(2) 过去 48 小时 lenamespace=0 删除日志没有单日 > 500 条的 LLMPROD 批量删除；(3) 分类 < 300；(4) 刷新数字、重跑、对 CSV；(5) entry-state、list --market、limits、claim；(6) ≤ 8,000 字符、3 项。
- 越早交越好。
