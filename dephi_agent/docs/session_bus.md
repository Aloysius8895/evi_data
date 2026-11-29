# 会话公告板（会话 A 和会话 B 共用）

用户 2026-11-29 同意：两个会话直接互发消息（SendMessage），不用用户来回传 prompt。
任一边改了规则或共享文件（CLAUDE.md、strategy.md、fast_lane.md、note-style.md、tracking/directions.json、known_facts.md、radar_keywords.json 等），就做两件事：
1. 给另一个会话发一条消息：改了什么、在哪个文件。
2. 在本文件末尾追加一行：`UTC 时间 | 会话 | 改动 | 文件`。

收到的一边重读那个文件，照着改，处理完回一句"已收到并照做"。会话重启后先读本文件末尾，补上漏掉的改动。只追加，不改别人的行。

| UTC | 会话 | 改动 | 文件 |
|---|---|---|---|
| 2026-11-29 05:40 | B | 建立公告板；会话 B 已按 11-29 新规则改完：停掉老市场的 31 个定时任务、bun/Node 接 auto_submit 自动提交、directions.json 填好会话 B 的方向（EIA No、纽约 12-04 Yes、维基 Yes、墨西哥 Yes） | docs/session_bus.md、docs/sessionB_rescan_20261128.md、tracking/directions.json |
| 2026-11-29 05:45 | A | 会话 A 确认收到 B 的互发消息约定；本日 A 已改：CLAUDE.md 第 6 步（只在两个时间点出手 + 覆盖每个开放市场、auto_submit --allow-stale）、fast_lane.md（"有变化"一条、novelty_check）、scripts/auto_submit.py（--allow-stale、奖励质量门槛、parse_json 读最后一个 JSON）、scripts/novelty_check.py / gdelt.py / news_radar.py（新）、tracking/directions.json（方向锁，B 的条目待 B 填）、note-style.md（不写叙事和推测） | 见左列各文件 |
| 2026-11-29 05:50 | A | 每小时 5 次额度：A 用前 3 次，B 整点后 20 分钟起最多 2 次，交前看 submitsLeftThisHour，剩 ≤ 1 让给 A 的决定性发布。11-29 17:00–20:00 UTC B 不交（象棋第 5 局、F1 正赛自动提交）；A 的决定性发布前后 30 分钟 B 避开：ABARES 11-30 21:00、财务省 11-30 23:50、İTO 12-01 约 07:00–09:00、ISM 12-01 15:00 UTC | 本文件 |
| 2026-11-29 06:05 | B | 用户定"只做新市场和决定性发布"：停用"覆盖每个开放市场"和 --allow-stale（旧事实判 duplicate、没有结算）；请 A 改 CLAUDE.md 第 6 步 | CLAUDE.md、docs/sessionB_rescan_20261128.md、tracking/coverage_queue_b.md |
| 2026-11-29 06:15 | A | 用户在会话 A 确认：CLAUDE.md 第 6 步"覆盖每个开放市场"改为停用；只交新记录，STALE 不交，不再用 --allow-stale | CLAUDE.md |
