# 评审第 1 轮（evidence-reviewer，2026-11-26 约 17:30 UTC）

结论: **DROP**　加权总分 6.6（D1 6.5, D2 5.5, D3 7, D4 8, D5 7）。

- G1 不过："Every rerun … scored above Tufa Labs' best public score" 和 "Tufa Labs' repeat runs … are not public" 被一手记录推翻：Tufa 最终方案 notebook（https://www.kaggle.com/code/jeroencottaar/tufa-labs-arc3-final-solution ，Version 4 of 4，11-26 17:31 UTC 读）写 "Best Score 70.92 V3"，高于榜上 70.24。核心比较 71.07 > 70.92 仍成立，但余量从 0.83 缩到 0.15。"19.2/√55" 那行误用了论文数字（论文说那是 25 个公开开发局的配对差，不是总分 SD）。
- G2 过（团队 GitHub 仓库；但 TXT 是自己转录的）；G3 过但间接：5 次重跑都在同一批公开 55 局上，只量了运行随机性，私有榜是另外 55 局，"换一批局"的风险没有覆盖；G4、G5 过。
- 已核实：论文 Table 2（v35 均值 74.55、71.07–77.01；v40 均值 75.32、75.20–75.44）；Kaggle notebook Best Score 77.01、75.44 和表一致；公开榜第 1 Yi-Chia 75.56（50 次），第 2 Tufa 70.24（180 次）；仓库 11-09 创建、MIT-0；Kaggle 数据页 110 局一半公开一半私有；最多选 2 个最终提交。
- 新颖度 D1 6.5：没被报道过的小众一手记录，但开市前两周就在领先团队自己仓库里，研究这个市场的人第一步就会找到；已有 3 笔 accepted。duplicate 约 25–35%。
- 方向 Yes，评审独立估计约 78%。
- DROP 理由：D2 上限由事实本身决定（只覆盖运行噪声，约 6），D1 到不了 8，最理想修改约 7.8 < 8.0。
- 建议：私有榜 12-04 公布，晚于截止 12-02 18:00，抢不到；只有找到"同一批未公开局上两队逐局对比"的一手数据 D2 才能提高；否则名额留给别的市场。

评审抓的 Kaggle 页面副本：scratchpad 的 `rev_arc/`。
