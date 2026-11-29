# 评审校准记录

每次 Delphi 判定回来就记一行。目的：检查 evidence-reviewer 的分数和真实结果对不对得上。如果高分的也常拿零奖励，就提高门槛或调整权重（改 `.claude/agents/evidence-reviewer.md`）。

| 日期 | 市场 | 提交 id | 评审总分 (D1/D2/D3/D4/D5) | 评审预计判定 | 实际 verdict | 判定奖励 | zeroPayReason | 结算奖励 | 备注 |
|---|---|---|---|---|---|---|---|---|---|
| 2026-11-26 | 德国 11 月 CPI ≥ 2.8%（押 No） | 2db6ff54-2a14-4f49-ad90-788a1d720e00 | 8.1 (8/8.5/8/8.5/7.5) | accepted 并拿奖励；duplicate 风险 25–35% | duplicate："We already have this information." | 0 | — | 无（duplicate 不参与结算） | 提交时奖池已被别人拿走 4.67。我们的核心输入是 ADAC 每周油价新闻（dpa 转发），别人很可能先交了"11 月油价大跌"；规则说在已上市数据上做新计算不算新事实。评审把这个风险算出来了，却仍给了 D1 = 8 |
| 2026-11-26 | 瑞士投票率 ≥ 50%（押 No） | 3af33078-048d-4e2b-8c50-9a1bd58284a1 | 6.9 (7/6.5/7/7/7.5)，改正 19:00Z 后按 7.0 线交 | accepted 小额奖励约 55%；duplicate 约 35% | **accepted**（"This information was reviewed against the market question."） | 0 | below_minimum | settlementUpTo 15.000000（待 11-29 结算） | 第一条被接受。判定奖励为 0（推动太小），但结算时方向对可拿最多 15 |
| 2026-11-26 | 瑞士 CPI ≥ 1.6%（押 No） | 34dea37b-6432-43f0-8fe8-1db7b03ab8ad | 7.1 (6/8/7/8.5/7) | duplicate 约 45% | duplicate："We already have this information." | 0 | — | 无 | 又是"油价下跌 + 门槛换算"被判重复，和德国 CPI 同一模式；名额已退回 |
| 2026-11-26 | 中国 11 月 PPI ≥ 6.0%（押 No） | f556ec9e-13e5-48db-a03d-ab3623fec170 | 7.2 (6/8/7.5/9/7)，改单位后按 7.0 线交 | duplicate 35–45% | duplicate："We already have this information." | 0 | — | 无 | 开市前就挂在指定来源首页的旬度数据，别人已交；名额退回。D1 封顶 6 的稿子 3 交 3 重复 |
| 2026-11-26 | 日本参院消费税（押 No，会话B） | 未交 | 7.2 (6/7.5/8/8.5/7.5) | duplicate 约 45% | DROP，未交 | — | — | — | 核心是时事 11-26 新闻稿（"成立拖到 12-11"），D1 封顶 6 |
| 2026-11-26 | 加拿大央行加息（押 No，会话B） | 未交 | 6.1 (6/5.5/7/5/7.5) | duplicate 约 55% | DROP，未交 | — | — | — | NRCan 11 月油价换算 11 月 CPI；行长 11-24 已说过油价回落 |
| 2026-11-26 | bun-v1.4.6（押 Yes，会话B） | 未交 | 5.7 (6/4/7/6/6) | duplicate 约 40% | DROP，未交 | — | — | — | main 积压提交数；313 算错（应 ≤312），和发布时间关系弱 |
| 2026-11-26 | Node.js v26.14.0（押 Yes，会话B） | 未交 | 7.2→7.2→7.1 (第3轮 7/6.5/7/8.5/8) | duplicate 约 35–40% | 3 轮未过，DROP | — | — | — | 发布提案延误统计；每轮都漏样本（G1），主会话还漏了 events 翻页 |
| 2026-11-27 | FOMC 反对票（押 Yes，会话B，冷门来源） | 未交 | 6.0 (7/3/7.5/5/7.5) | duplicate 约 20%；accepted 零奖励约 50% | DROP，未交 | — | — | — | 费城联储 PIES Q4 + 票委 Paulson 的"加快"条件；D1 够 7，但两步推断、D2 只有 3 |
| 2026-11-27 | 英国 10 月 GDP ≥ 0.1%（押 No，会话B） | 未交 | 5.3 (6/3/6.5/4/7.5) | duplicate 约 35–40%；accepted 零奖励约 45% | DROP，未交 | — | — | — | SMMT 10 月产量季调约 −15.6% → C29 → GDP −0.024pp；行业份额太小，D2 只有 3。教训：占 GVA < 1% 的行业读数不值得写稿 |
| 2026-11-28 | 俄克拉荷马 USDM D2+ ≥ 61.5%（押 Yes） | f5da51a1-efc2-4dfb-b3cf-20a9df0abdb3 | 7.9 (7.5/8/8/8.5/8)，按 7.0 线交 | duplicate 25–30%；accepted+奖励约 55% | duplicate："We already have this information." | 0 | — | 无 | Tictac 开市 31 分钟领 2.11，大概率就是"紧贴门槛 + 本周无雨"；我们换了数据源（ACIS 测站）加条件基准率，信息相同。评审把开放数据接口豁免用错了地方：重复按信息内容判，不按来源 |
| 2026-11-28 | 日本众院延长会期（押 Yes，会话B） | 876b7f76-d7f5-4be2-a716-e25f0121cbb9 | 7.2 (7.5/6/8.5/5/8)，第 2 轮；第 1 轮 6.2 | accepted 加小额奖励约 6 成；duplicate 约 3 成 | **accepted** | 0 | below_minimum | settlementUpTo 15.000000（待结算） | 31 次延长表决时间回测（条件性事实）；D1 判对，D2 6 → 0 奖励。第 2 条 D2 ≤ 6 的 accepted 都是 0 |
| 2026-11-28 | 象棋 14 局后有人 ≥ 7.5 分（押 No） | f8d33f81-e88b-447c-9747-2b44425c0b06 | 7.0 (7.5/7/8/3.5/7.5)，精简评审 | duplicate 约 30% | duplicate："We already have this information." | 0 | — | 无 | 公开历史结果表上的"追平记录"和状态模型；judge 当作已有。历史基准率/回测一律按已有信息处理 |
| 2026-11-28 | EIA 12-04 当周提取 ≥ 50 Bcf（押 No，会话B） | 未交 | 6.2 (6/5/7/7/7) | accepted 零奖励最可能；duplicate 35–40% | DROP，未交 | — | — | — | CPC 11-28 期 HDD 预报，FRESH，但和已领奖的 11-27 期只差 4 HDD，且新一期略往 Yes 推；滚动预报的下一期 D2 到不了 7 |
| 2026-11-28 | 象棋不打加赛 第 4 局（押 No，第 2 条） | 9e45fc5c-6dc1-4e5a-aaaf-f21965aa8c9a | 无评审（新记录，新鲜度 FRESH） | 预计 accepted 零奖励（推动 0.360→0.370） | accepted | 0（below_minimum） | 待结算，最多 15 | — | 新记录（第 4 局结果）被接受；推动太小所以零奖励。按"每市场用满 3 次"规则的第一条，验证了 FRESH 新记录不会判重复 |
| 2026-11-28 | 象棋第 8 局后 Sindarov 领先 第 4 局（押 No，第 1 条） | 79aa4a50-a83d-47b2-887d-f1337bd5c873 | 无评审（新记录，新鲜度 FRESH） | 预计 accepted | duplicate："We already have this information." | 0 | — | — | 第 4 局结果 17:35:42 结束，我们 17:38:44 交，晚了约 3 分钟；这个市场每局比分都有人抢（11-26 前 3 局都被领过）。新鲜度 FRESH 只说明结果在上次领奖之后，挡不住同一分钟内别人先交 |
| 2026-11-28 | 美国 11 月非农首值 ≥ +90k（押 Yes，快速通道） | d63a6abc-887a-40e8-b6f2-18cf734060dd | 无评审（新鲜度 FRESH，奖池从没被领过，把握 0.62） | 预计 accepted 零奖励 | accepted | 0（below_minimum） | 待结算，最多 15 | — | 周度申领参考周数据：没判重复（市场从没被领过），推动小。第 10 条被判定提交，过拿奖门槛 |
| 2026-11-28 | EIA 12-04 当周提取 ≥ 50 Bcf（押 No，会话B） | 0932221d-437b-46d6-9a05-b3719913a560 | 6.2 (6/5/7/7/7)，评审 DROP；按 11-29 新规则（FRESH + 把握 ≥ 60%，不看推动）交 | duplicate 35–40% | duplicate："We already have this information." | 0 | — | 无 | CPC 11-28 期预报，和已领奖的 11-27 期只差 4 HDD；滚动预报的下一期，judge 当作已有；名额退回 |
| 2026-11-28 | 维基条目数 ≥ 7,275,500（押 Yes，会话B） | 8884b7f8-6718-485d-89b7-ab91efddb386 | 未评审（新规则：FRESH + 把握约 0.70） | — | **accepted** | 0 | below_minimum | settlementUpTo 15 | 核心换成 22:18Z 最新 siteinfo 读数 + 近 7/28 天增速；旧稿的 10 月批量删除只作背景 |
| 2026-11-28 | 纽约中央公园 12-04 最低 ≥ 46°F（押 Yes，会话B） | 4cde70c3-21d8-4190-9a57-aaae3f8561fc | 未评审（新规则：FRESH + 把握约 0.62） | — | **accepted** | 0 | below_minimum | settlementUpTo 15 | NBM NBE 11-28 21Z 新一轮预报（TXN 46 = 门槛）+ 回测；开市后新一轮模式输出被接受 |
| 2026-11-28 | 墨西哥 11 月 CPI ≥ 3.80%（押 Yes，会话B） | b9f4257f-cba5-46e8-b1d2-770d0dea2726 | 旧稿第 1 轮 REVISE 7.2；新规则（FRESH + 把握约 0.68）交 | — | **accepted** | 0 | below_minimum | settlementUpTo 15 | SNIIM 数据更新到 11-27，拟合 3.85%；开市后才有的新一期批发价被接受 |
| 2026-11-28 | 德里 GRAP III/IV（押 No，快速通道） | 33de3beb-0f65-4eb4-b0ca-53670af22296 | 无评审（新鲜度 FRESH，把握 0.78） | duplicate 风险高（同一公报句式每天被转发） | duplicate："We already have this information." | 0 | — | 无 | 新一期 IMD 公报的展望和前几期一样（Poor to Very Poor）。新鲜度只看发布时间，挡不住"内容和已有信息相同"：每日重复的固定句式算已有 |
| 2026-11-29 | 波兰预算三读 ≥ 236 票（押 No，覆盖模式） | a0affb78-6753-439b-a083-ec4713b2af25 | 无评审（STALE，--allow-stale；原评审 6.8 DROP） | duplicate 约 60% | duplicate | 0 | — | — | 覆盖模式：开市前就有的席位和出席数据，预料中的重复；名额退回 |
| 2026-11-29 | 斯洛文尼亚 ZIURS 赞成 > 50%（押 No，覆盖模式） | 02d7e0d1-c950-41e7-b968-88e16639a9fc | 无评审（STALE，--allow-stale） | 预计重复 | duplicate | 0 | — | — | 11-25 民调 + 10 月民调误差，开市前已有；名额退回 |
| 2026-11-29 | 北塞浦路斯 CTP 席位多于 UBP（押 Yes，覆盖模式） | 97769d1f-4a8a-42ca-adc1-6fbe965abb49 | 无评审（FRESH） | — | accepted | 0（below_minimum） | 待结算，最多 15 | — | 选区 D'Hondt 席位模型，被接受；推动小 |
| 2026-11-29 | 德国护理法 PNOG 三读（押 No，覆盖模式） | 5aa5ced0-f4e4-4b00-9892-e4323f713908 | 无评审（STALE，--allow-stale） | — | duplicate | 0 | — | — | 第 50 周全会日程不含 PNOG（11-27 发布），别人 11-27 10:25 已领；名额退回 |
| 2026-11-29 | B | 加拿大失业率 coverage（StatCan 10 月，STALE） | 无评审，agent 自评多半 duplicate | duplicate | 0 |
| 2026-11-29 | B | 菲律宾 CPI coverage（DOE 油价 11-27，STALE） | 无评审，把握 0.65 | duplicate | 0 |
| 2026-11-29 | 瑞士 11 月 CPI ≥ 1.6%（押 No，覆盖模式第 2 条） | ec27d5d9-fbe3-46b2-9838-a84265a929c6 | 无评审（STALE，--allow-stale） | — | duplicate | 0 | — | — | 覆盖模式 STALE 稿全账户 6 交 6 重复（A：波兰、斯洛文尼亚、PNOG、瑞士 CPI；B：加拿大失业率、菲律宾 CPI）；FRESH 的北塞浦路斯被接受 |
