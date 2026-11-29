# 评审第 1 轮（evidence-reviewer，2026-11-26）

结论: **DROP**
加权总分: 6.7   (D1 6, D2 7, D3 7, D4 6, D5 8)

## 关卡：五道全过

- **G1**：每个数字、日期都在原始记录里找到了。只有两处末位小数有舍入差：中位数精确值是 -4.27，最大值是 +1.39。有一句措辞有歧义："Only 8 of the 29 cases moved by more than the -1.58 points"。
- **G2**：链接都指向原始记录：gfs.bern cockpit、BFS OGD JSON、swissvotes 数据集。只有 2020 年那 4 行来自 SRF 报道。
- **G3**：对准"有效票多数，不看州多数"。
- **G4**：没有对 judge 说话。
- **G5**：共 3 项，note 4,075 字符。

## 核实清单（全部已核实）

| 内容 | 核实依据 |
|---|---|
| gfs.bern 第二波（4–11 Nov，n=13,527，18 Nov 06:00 发布）：49 Ja / 46 Nein / 5 未决定 | 新闻页和 cockpit 页原文 |
| 35% 坚定反对、33% 坚定支持 | cockpit trend_w2_29112026-2 |
| 29 次任择性公投（anr 632–687） | swissvotes rechtsform=2 |
| 29 行第二波数字 | 14 个 cockpit 页面加 SRF 2020 年报道，逐句对照 |
| 29 个官方 Ja 比例 | 15 个 BFS JSON，与 swissvotes volkja-proz 一致 |
| 均值 -4.451、SD 3.866；推算 47.128%，区间 43.262–50.995，P(R>50)=0.229 | 独立重算 |
| 8/29 次偏差好于 -1.58；T 在 45–56 之间的 12 次均值 -3.445 | 独立重算 |
| 两次公投的发起方：Zivildienst 和 Kampfjets 都由左派发起 | swissvotes urheber 字段 |

## 新颖度：D1 = 6，卡住 PASS 的原因

没人做过"gfs.bern 第二波到正式结果的有符号偏差"这个统计，计算本身是新的。但结论已经公开了：

1. **YouGov 最后一波**（2026-11-17）自己就给出了按历史校准的情景："ein Ja-Anteil von 47.5 Prozent (Unsicherheitsbereich 45.3 bis 49.8 Prozent), also eine knappe Ablehnung"。watson 当天转载了这句。草稿的 47.1% 和它几乎一样。
2. **SRF（市场列明的来源）**11-18 引用了 gfs.bern 的话："Wenn eine Behördenvorlage das Ja nicht ausbauen kann, wird es schwierig"。
3. **gfs.bern 方法页**写着第二波对 Behördenvorlagen 的平均绝对误差是 7.2 个百分点。

## 反证

- LeeWas/Tamedia 第二波是 49/48/3，只算两方是 50.5%。
- YouGov 的第二种情景是 52.9% Ja。
- gfs.bern 从 2025 年起改了方法。改了之后的三次偏差是 -10.43、+0.09、+1.40，最近两次都是正的。
- **对草稿有利的检验**：同阵营子样本（SP 建议 No、SVP 建议 Yes，n=16），平均偏差 -5.01，只有 4/16 好于 -1.58。

## 方向和预计判定

方向是 No。评审独立判断 Yes 的概率约 40%，市场价是 0.549。预计判定是 accepted，奖励在小额到零之间，零奖励（below_minimum）的风险明显。

## DROP 的理由

D1 被外部事实封顶：YouGov 和 watson 已经公开了同方向、几乎同数值的结论。就算把所有修改都做完，总分也只有约 7.5–7.9，过不了 8.0。

## 建议

1. **改用一手的投票参与记录**：城市或州的邮寄投票率。不过它只能说明投票率，说明不了 Ja 和 Nein 的比例。
2. **改用 LeeWas/Tamedia 最后一波到结果的历史偏差**：这个还没人校准过。但它可能指向 Yes，而本账户在同一市场的提交必须同一方向。
3. **换一个市场**。

评审的复核文件在 scratchpad 的 `ogd/`、`ck/`、`srf/`、`sv/sv.csv`。
