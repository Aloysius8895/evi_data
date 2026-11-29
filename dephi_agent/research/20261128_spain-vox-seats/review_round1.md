# 评审第 1 轮（evidence-reviewer，2026-11-26）

结论: **DROP**
加权总分: 5.2   (D1 5, D2 4, D3 6, D4 6, D5 6)

## 关卡

- **G1 不过**：
  - 2023 年的均值 -4.5 复现不出来。同一天有两版民调时，应该取真正的最后一版：Data10 是 29（不是 32），Sondaxe 是 29（不是 33）。按这个口径重算，均值是 -5.1。
  - Infortécnica/La Región（11-22 发布，56/60）符合 note 自己写的纳入规则，却被静默排除了。纳入后 n=23，均值 61.0（原稿写 61.2）。2019-11 的中位数变成 42.0，2019-04 变成 29.0。
  - "every pollster ... was still moving Vox down when publication stopped" 不成立：Sigma Dos 在 22 日和 23 日都是 58/63，El Mundo 写的是 "se estabiliza"；40dB 从 49/59 升到 51/61。
- **G2 有保留地过**：唯一的链接是 Wikipedia 汇编页，不是原始记录。CSV 表 B 列出的 22 个原文 URL，抓到 21 个，其中 20 个返回 200，Articulo14 返回 403。
- **G3 过**：直接对准 60 席。历史对照用的是 JEC 的正式结果，不是内政部的临时结果，影响小。
- **G4 过**。
- **G5 过**：共 3 项，note 4,133 字符。

## 核实要点

逐家核实的数据：
- Data10 71→62、Sigma Dos、EM-Analytics、SW Demoscopia、SocioMétrica、Target Point、NC Report、IMOP：都在原文报道里核实了。
- Sondaxe 只核实了 23 日的数字，14 日那版在付费墙后。
- 40dB 的区间在两篇 El País 正文里都找不到，未核实。

整体数字：
- 10/10 下调、中位数 -6.5、均值 -6.3：复现成立。
- 2019 年两次和 2023 年的官方结果：在 BOE 三份 PDF 里核实，分别是 24、52、33 席。
- LOREG 69.7（选前 5 天禁止发布民调）：在 BOE 合并文本里核实。

## 新颖度

没找到有人做过"同一机构前后两版逐家对比"的计算，这部分算新。但"Vox 在最后一周下滑"这件事，11-23 当天就出现在多家西语报道里：
- El Periódico "Vox pierde terreno en la recta final"
- CIS "Vox retrocede en el esprint final"
- Electomanía、La Voz、El Confidencial、El Español 也都写了

草稿链接的 Wikipedia 页上，还有比 note 更新的 GESOP 禁发期数据（11-24：59/63；11-25：55/60）。判定奖池已经被别人拿走约三分之二，被判 duplicate 的风险高。

## 反证

- Sigma Dos 11-23 写的是 "se estabiliza"；40dB 最后两版是上升的。
- GESOP 禁发期第一版（11-24）的标题是 "Vox y Frente Amplio suben"，59/63。
- 草稿自己选的先例 2023，结果只比中位数低 1 席。套到今年：61 − 1 = 60，正好落在 Yes。三次历史误差分别套上去，得到 56.5、70.2、60.0，不指向任何一边。

## 方向和预计判定

评审独立判断 Vox ≥ 60 席的概率约 40%。预计判定是 accepted 零奖励（below_minimum）或 duplicate。

**裁决风险**：LOREG 第 84 条规定投票 "continuará sin interrupción hasta las veinte horas"，半岛时间折合 19:00 UTC，晚于 14:00 UTC 的窗口。按字面，这个市场的两个结果条件可能都满足不了。

## DROP 的原因

核心事实已经在西语报道和 Wikipedia 上了。新增的计数对 forecaster 的边际影响小；历史对照只有 3 次，而且结论不一致。修掉 G1 的错误之后，D1 也到不了 7。

## 建议改投的事实

1. **自算 60 席需要的得票率**：用 11 月各家民调的"Vox 得票率-席位"配对，或者用 BOE-A-2023-18907 的分省表做 D'Hondt 摆动，算出 Vox 拿 60 席需要多少全国得票率，再和最后合法民调、GESOP 禁发期的 17.2% 对比。
2. **GESOP 禁发期新版**：如果 11-28 06:00Z 之前有新一版，只交最新那版，并附上带 URL 和日期的截图。
3. **结算窗口问题**：按 feedback 流程反映，不要当证据交。

评审的复核文件在 scratchpad 的 `scripts/trend.py` 和 `wiki/rows*.tsv`。
