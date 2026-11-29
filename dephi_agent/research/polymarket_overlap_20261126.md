# Polymarket 对照，2026-11-26 约 07:50 UTC

**Polymarket 赔率永远不能当证据交**（官方 evidence.md）。这张表只用来：1）找值得深挖的市场；2）去对应 Polymarket 事件的评论区找线索，再回到原始官方来源核实；3）帮助判断押哪个方向。

Delphi 一列是 [markets/20261126T0735Z.json](../markets/20261126T0735Z.json) 里的 Delphi 市场价格，不是 forecaster 的概率。Polymarket 一列由 `scripts/polymarket_search.py` 取得；区间市场是把对应区间的 Yes 价格相加。

## 同一个问题（7 个）

| Delphi 市场 | Delphi yes | Polymarket | 怎么算的 | Polymarket 事件（成交额） |
|---|---|---|---|---|
| 瑞士战争物资法修正案通过 | 0.55 | 0.49 | 直接对应 | [switzerlands-november-referendum](https://polymarket.com/event/switzerlands-november-referendum-what-will-pass-20260713145059520)（$67k，整个事件） |
| Aeschi 当选联邦委员 | 0.52 | 0.655 | 直接对应 | [swiss-federal-council-by-election-winner](https://polymarket.com/event/swiss-federal-council-by-election-winner)（$20k） |
| Vox ≥ 60 席 | 0.48 | 约 0.54–0.58 | ≥61 席合计 0.54，另加 56–60 区间里 60 席那一部分 | [spain-general-election-vox-of-seats](https://polymarket.com/event/spain-general-election-vox-of-seats)（$27k） |
| 加拿大 11 月失业率 ≥ 6.8% | 0.35 | 0.40 | 6.8% + 6.9% + ≥7.0% | [november-2026-unemployment-rate-canada](https://polymarket.com/event/november-2026-unemployment-rate-canada)（$35k） |
| 美国 11 月非农首次公布 ≥ +90k | 0.50 | 约 0.53 | ≥100k 合计 0.445，另加 75–100k 区间（0.21）的一部分 | [how-many-jobs-added-in-november-2026](https://polymarket.com/event/how-many-jobs-added-in-november-2026)（$9k，很薄） |
| 加拿大央行 12-09 利率 > 2.50% | 0.64 | 加息合计 0.78 | **能不能直接对应，要看现在的利率**：如果现在是 2.50%，加息 25bp 就算 Yes；如果是 2.25%，加 25bp 只到 2.50%，不算 | [bank-of-canada-decision-in-december](https://polymarket.com/event/bank-of-canada-decision-in-december-20260908230600011)（$388k） |
| FOMC 12-09 至少一张反对票 | 0.36 | 0.295 | 1 − "没人反对" 0.705 | [how-many-dissent-at-the-december-fed-meeting-2026](https://polymarket.com/event/how-many-dissent-at-the-december-fed-meeting-2026)（$77k） |

## 相关但问题不同（4 个）

| Delphi 市场 | Polymarket 上有的 |
|---|---|
| 第 8 局后 Sindarov 积分严格多于 Gukesh | 世锦赛冠军：Sindarov 0.755（$491k）；还有每局胜负市场 |
| 中国 11 月 PPI ≥ 6.0% | 只有 11 月 **CPI**（月度和同比） |
| 墨西哥 11 月 CPI ≥ 3.80% | 只有 "Mexico Annual Inflation 2026"（全年） |
| 法国对 2027 PLFSS 动用 49.3 | "法国 12-31 前通过国家预算" 0.445。PLFSS 是社保预算，和国家预算 (PLF) 不是同一个法案 |

## Polymarket 上没有（16 个）

瑞士投票率、德国 CPI、瑞士 CPI、韩国预算案、土耳其 CPI、IETF DISCUSS、ARC Prize、瓦伦西亚马拉松、日本 GDP 二次速报（只有 Q4）、Go 1.27.5、日本食品消费税法案、维基条目数、bun、德国 PNOG、英国月度 GDP、Node.js。

这些反而是我们的主战场：没有别的市场在盯着，forecaster 更可能缺信息。
