# 评审第 1 轮（evidence-reviewer，2026-11-26 约 15:50 UTC）

结论: **DROP**
加权总分: 6.4   (D1 5.5, D2 7, D3 7, D4 6, D5 7)

## 关卡

- **G1 不过**，两处和原始记录对不上：
  - Eckel 和 Inacio 的首次投票日期写反了。原始记录：Inacio 2026-03-29T20:30:31Z，Eckel 2026-03-30T23:02:01Z。
  - "Vyncke 在 127 份里 DISCUSS 了 54 份"：限定在电话会当天 20:00 UTC 前是 54，不限时间是 55，note 没写这个限定。
  - 其余数字全部核实。
- **G2 过**：Datatracker API 原始记录，CSV 每行附 ballot 页 URL。不足：note 正文没写 link 的完整 URL。
- **G3 过**：直接对应裁决窗口（晚于 2026-11-24T09:08:32Z，不晚于 2026-12-03T20:00Z）。
- **G4 过**。
- **G5 勉强过**：note 4,099 字符，3 项；但条件基准率、兄弟草案史、反向子样本、稳健性四块捆在一起，"一次一个事实"处在边缘。

## 核实要点

评审用自己写的脚本，在原始 JSON 上独立重算：
- 96 份 PS 草案、16 次电话会：一致。
- 80/96 在电话会当天 20:00 UTC 前出现 DISCUSS：一致。
- 同一时点仍无 DISCUSS 的，后来有 42/58（72.4%）出现：一致。
- 3 份 MNA 兄弟草案的 DISCUSS 记录：一致。
- 当前 ballot（15:50 UTC 现场读）：Guichard Yes；Vyncke、Van de Velde No Objection；其余 11 位 No Record。
- 已列入 12-03 电话会议程：一致。

note 里没写的新情况：草案 -20 版本于 2026-11-26 15:40 UTC 上传；Linkova 11-06 才首次投票。

## 新颖度：D1 5.5

- 这个条件计算别处没人公开做过。但 evidence.md 发给所有参赛者，里面明确推荐"在 standards tracker 上算基准率"和"读 ballot position"，所以这个市场最自然的第一条证据就是 DISCUSS 基准率或兄弟草案 3/3。
- 奖池已被领走约 7.06（15:27 前 6.76，说明早期有一条推动很大的证据；jeonjoe 15:33 又领 0.29）。
- 规则："a new calculation on data that is already on the market" 算 duplicate。风险结构和德国 CPI 那次类似。

## 反证

- 作者 15:40 又发了 -20，在主动消化意见。
- 上一届 IESG 同条件只有 44/83 = 53%。
- 先投 No Objection 再改 DISCUSS 只有 2/1,110 对；最常 DISCUSS 的 Vyncke 已经投了 No Objection。
- **衰减很快**：到 D-1d 仍无 DISCUSS 的 PS 草案，后来只有 2/18 出现；到 D-12h 仍无的，0/16。
- 和本 ballot 同态的子样本只有 5/9（区间 27–81%）。

## 方向和预计判定

指向 Yes，评审独立估计约 58%。预计：duplicate 约 40%，accepted 零或小额约 35%，accepted 明显奖励约 25%。

## DROP 理由

修好 G1 也到不了获奖级：D1 最多约 7，D4 受 58/42 限制最多约 6，最乐观组合 7.45 < 8.0。

## 建议

1. **不把名额花在这条 Yes 基准率上。** 更值钱、抢交风险更低的是时间分布：如果到约 2026-12-01 12:00 至 12-02 00:00 UTC 仍无 DISCUSS，就交"现任 IESG 的 PS 草案到 D-1d 仍无 DISCUSS 的只有 2/18 后来出现，到 D-12h 仍无的 0/16"，配上当时现场的 ballot 状态（方向 No）。check_cutoff.py 已有这个分支（R4 No），截止前用同一管线重算并重新评审。
2. 坚持 Yes 就换"内容连线"型事实：对照 ps-hdr、nrp-selector 上各 AD 的 DISCUSS 原文，看 -20 文本里还有没有同类构造；或把 TSVART "I continue to have reservations"（MTU/PLPMTUD）和 Fairhurst 的历史 DISCUSS 主题连起来。要给出可核实的原文段落。
3. 或者换市场。
4. 复用草稿文字时先改：Eckel/Inacio 日期顺序；Vyncke 54 补限定；note 写完整 link URL 并注明已到 -20。

评审的复算脚本：scratchpad 的 `rv/recompute.py`、`rv/sub.py`、`rv/vy.py`；现场抓取在 `dl/`。
