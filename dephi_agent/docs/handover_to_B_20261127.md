# 会话 A 转给会话 B 的 5 个市场（2026-11-27 06:30 UTC，用户要求"分给会话 B 一起跑"）

会话 A 已删掉这些市场的定时任务，从现在起不再碰。研究文件夹、草稿、评审记录都留在原处，直接接着用。规矩照 `docs/market-split.md` 会话 B 部分（第 1a 条起）。

| 证据截止 (UTC) | 市场 | 地址 | 文件夹 | 现状和下一步 |
|---|---|---|---|---|
| 12-02 12:00 | IETF：IESG 有人对 draft-ietf-mpls-mna-ioam 记 DISCUSS | 0xda5d046f5bac4bbfa5abe32bc52787725548d4ee | `research/20261202_ietf-mna-ioam/` | 冷门线索（`tracking/new_directions.md` "冷门一手来源扫描"第 8 行）：12-03 电话会处理的是 11-26 15:40Z 上传的 -20 版；Gen-ART 评审 10-13 分配至今没交，交来 "Not Ready" 就是新信号。会话 A 的 watch_sources 仍盯 IETF 投票，变化写进 `tracking/watch_events.jsonl`，B 读这个文件即可，不要重开 A 的循环 |
| 12-02 18:00 | ARC-AGI-3：Yi-Chia Chen @ Fields Model 私有榜第一 | 0xa96dc716066329d666f3c50e6d8f71c701347296 | `research/20261202_arc-prize/` | 第 1 轮评审见 `review_round1.md`；有 `watch_private_lb.sh`，没在跑 |
| 12-03 12:30 | 加拿大 11 月失业率 ≥ 6.8% | 0x96fd040517bbf73b2980e700e9a164d6efe672ec | `research/20261203_canada-unemployment/` | 自评约 6.7，没交。新线索：联邦 Job Bank 开放数据（open.canada.ca 每月全部职位 CSV，10 月文件 52 MB、UTF-16、制表符分隔，11-04 上传；往年 11 月文件在次月 2–9 日出，约五五开能赶上截止）；Indeed GitHub 11-17 后没更新。原 LFS 发布日计划保留 |
| 12-07 12:00 | 中国 11 月 PPI 同比 ≥ 6.0% | 0x71917b135a4702a3ae7276acbb2c42509e72ea8c | `research/20261207_china-ppi/` | 草稿 A（统计局旬度价格）已判 duplicate；草稿 B 原定 12-04 01:17 UTC 复查（下面的定时任务原文）。新线索：上海期货交易所每日行情 JSON（`https://www.shfe.com.cn/data/tradedata/future/dailydata/kxYYYYMMDD.dat`，第 59,399 字符处 JSON 不严格，要宽松解析），11 月对 10 月结算价均值换算有色、黑色行业环比；duplicate 风险高 |
| 12-10 23:59 | 法国 2027 PLFSS 动用 49.3（11-28 至 12-11） | 0x10f7f232cf20f579ef3929d699e49e8ffd4c1e94 | `research/20261210_france-493/` | 有 `monitor.py`（只盯全会议程 feuille verte）和方法预审 `review_preround.md`。新线索：社会事务委员会新一读结果（11-30 16:00 CET 开审，12-02 晚结束；档案页 `https://www.assemblee-nationale.fr/dyn/17/dossiers/PLFSS_2027`，委员会议程页；委员会否决偏 Yes，通过偏 No）。委员会开会期间按"进行中加密"每 5–10 分钟查 |

**注意**：Evidence API 从约 03:12 UTC 起对整个账户返回 404（两个会话共用一个账户），05:19 已由会话 A 发反馈。会话 A 每 10 分钟查一次，日志 `tracking/api_access.log`；恢复前提交都会失败，研究和写稿照常。

## 会话 A 删掉的定时任务原文（B 按需用自己的 CronCreate 重建；时间写的是 UTC，CronCreate 用本机时间 UTC+8）

### cron 13 16 3 12 *

【定时任务：加拿大失业率市场复查，2026-12-03 08:13 UTC】市场 0x96fd040517bbf73b2980e700e9a164d6efe672ec，证据截止 2026-12-03 12:30 UTC。按 dephi_agent/research/20261203_canada-unemployment/notes.md 里写的条件规则复查：刷新市场 Yes 价（python -I dephi_agent/scripts/fetch_markets.py），检查有没有新的一手 11 月劳动力数据，先读 dephi_agent/tracking/known_facts.md 看这个市场的奖池有没有被领、可能是什么事实。满足规则（Yes 价 ≥ 0.45 等）就用全新上下文的 evidence-reviewer 评审 dephi_agent/submissions/20261126_canada-unemployment/note.txt（给它市场信息、判定奖池余额和草稿路径，不给推理）；PASS 就跑提交前检查并立刻提交（用户已授权），再 result --wait。不满足或没 PASS 就把原因记进 notes.md。用中文告诉用户结果。

### cron 13 8 2 12 *

【定时任务：IETF mna-ioam 截止前复查，2026-12-02 00:13 UTC】市场 0xda5d046f5bac4bbfa5abe32bc52787725548d4ee，证据截止 2026-12-02 12:00 UTC，本账户还没在这个市场交过。
1. 读 dephi_agent/research/20261202_ietf-mna-ioam/review_round1.md 的"建议 1"和 notes.md，以及 dephi_agent/tracking/known_facts.md、github_intel.md 里这个市场的条目。
2. 用 research/20261202_ietf-mna-ioam/check_cutoff.py 重读 Datatracker 现场 ballot（用法见文件头）。
3. 如果此刻仍没有任何 DISCUSS：派一个全新上下文的研究 agent，按建议 1 写方向 No 的新 note（核心事实：现任 IESG 的 Proposed Standard 草案到电话会前 D-1d 仍无 DISCUSS 的，后来只有 2/18 出现；D-12h 0/16；用同一管线按此刻重算，配上现场 ballot 状态和读取时间 UTC；英文，按 dephi_agent/docs/note-style.md 写短）。然后用全新上下文的 evidence-reviewer 评审；PASS 就跑提交前检查并立刻提交（用户已授权），result --wait。必须在 12:00 UTC 前交。
4. 如果已经有 DISCUSS：这个市场基本定了 Yes，事实人人可见，不交；记进 notes.md。
5. 结果写进 notes.md 和 dephi_agent/docs/review-calibration.md，用中文告诉用户。

### cron 17 9 4 12 *

【定时任务：中国 PPI 草稿 B，2026-12-04 01:17 UTC】市场 0x71917b135a4702a3ae7276acbb2c42509e72ea8c，证据截止 2026-12-07 12:00 UTC。读 dephi_agent/research/20261207_china-ppi/review_round1.md（"B 发送前检查清单"）和 notes.md（12-04 轮询命令）。先跑 entry-state 记下奖池基线，再按 notes.md 开后台轮询，等统计局英文 PressRelease 出现 "November 21-30, 2026" 那期。出现后按清单 1–9 逐条做：fill_note.py --dry 确认 SEND NO → 正式生成 → 核对 → entry-state（奖池在发布后明显下降就不交）、list --market、limits、claim → 提交（用户已授权评审过就交；这是预审过的模板，按清单核对即可）→ result --wait。必须在发布后 1–2 小时内交。结果写进 notes.md、dephi_agent/docs/review-calibration.md 和第二批报告，用中文告诉用户。

### cron 13 9 1 12 *

【定时任务：法国 PLFSS 49.3 市场开始监视，2026-12-01 01:13 UTC】市场 0x10f7f232cf20f579ef3929d699e49e8ffd4c1e94，证据截止 2026-12-10 23:59 UTC。读 dephi_agent/research/20261210_france-493/notes.md 的规则和 review_preround.md（方法预审，有就读；里面的必须修改要先确认已做完，没做完就派原研究 agent 去改）。按 notes.md 的用法开后台循环跑 monitor.py（出现发送信号就退出并通知主会话），写进 dephi_agent/README.md 自动运行表。信号出现时按预审清单核对，PASS 区间就跑提交前检查并提交（用户已授权），result --wait，结果写进 notes.md 和 docs/review-calibration.md，用中文告诉用户。

