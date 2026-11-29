# <市场简称>

复制本文件到 `research/<cutoff 日期>_<简称>/notes.md`，原始资料放同目录的 `sources/`。

## 市场信息（从 markets/latest.json 抄，不要凭记忆写）

- 问题：
- 地址：0x
- 类别 / tier：
- 证据截止 (evidenceCutoffAt, UTC)：
- 当前 yes 赔率：
- 唯一裁决来源 (dataSources)：
- 裁决标准原文（resolutionCriteria，整段贴过来）：

## 提交前检查

- [ ] `npm run evidence -- entry-state --market 0x…`：canSubmit = true，judgment pot 还有剩
- [ ] `npm run evidence -- list --market 0x…`：自己账户在这个市场还剩几次（每市场 3 次），没发过同一个事实
- [ ] `npm run evidence -- limits`：本小时还能交、日奖励上限没满
- [ ] `npm run evidence -- claim --market 0x… --note "<要研究的事实>"` 已登记

## 候选事实

每条写清：事实 + 日期、原始出处链接、发布时间 / 读取时间、对裁决标准的方向（Yes/No）、为什么 forecaster 大概率还没有。

1.
2.
3.

## 选定提交（一次提交只讲一个事实，最多 3 项：note + 链接 + 文件合计）

Note 草稿（英文，≤ 8,000 字符，按这个顺序）：

```
1) Fact: <数字或状态> as of <日期>.
2) Source: <发布机构>, published <日期>, read <日期>. <原始记录链接>
3) Relevance: <对应裁决标准的哪一条>, points toward <Yes/No> because <一句话>.
4) Working (有计算时): inputs <…>, formula <…>, result <…>. Full rows in the attached CSV.
```

附件（CSV / PDF / PNG 截图，截图里要有 URL 和日期）：

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

教训（下次换什么事实或换哪个市场）：
