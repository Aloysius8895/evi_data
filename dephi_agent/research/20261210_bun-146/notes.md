# bun 1.4.6（会话 B，研究 agent，2026-11-26 18:15–19:00 UTC）

原始资料在 `sources/`。所有 GitHub 数据用 `gh api` 读取，读取时间 2026-11-26 18:11–18:30 UTC。

## 市场信息（抄自 markets/20261126T1803Z.json）

- 问题：Will oven-sh/bun publish a GitHub release tagged bun-v1.4.6 or later between Nov 28 and Dec 11, 2026 (UTC)?
- 地址：0x921e39354e4bfc18251ad1b1c80eec1a3940ab82
- 类别 / tier：releases_standards / B
- 证据截止 (evidenceCutoffAt, UTC)：2026-12-10T00:00:00Z；市场关闭 2026-12-11T00:00:00Z
- 当前 yes 赔率：0.540（快照 18:03 UTC）；判定奖池剩 16.61 / 20（caller 提供）
- 裁决来源：https://github.com/oven-sh/bun/releases ，https://api.github.com/repos/oven-sh/bun/releases
- 裁决标准原文：
  > "Yes": Wins if the oven-sh/bun GitHub repository publishes at least one release with a tag that is exactly "bun-v1.4.6" or follows a later semantic version (e.g., bun-v1.4.7, bun-v1.5.0, bun-v2.0.0, etc.) strictly after 2026-11-28T00:00:00Z and at or before 2026-12-11T00:00:00Z. … The release's publication timestamp on GitHub (the "published_at" field) must fall strictly after 2026-11-28T00:00:00Z and at or before 2026-12-11T00:00:00Z to count.

已被别人领走的（不能当核心事实）：发布间隔统计（1.4.0→1.4.5：15、1、35、12、28 天）；"Bump to 1.4.6 (#49295)" 2026-11-19T08:57:44Z（known_facts.md，Halfnat 2.77 + Kleeto 0.62）。

## 提交前检查

- [ ] entry-state / list --market / limits / claim：本 agent 按指令不跑 `npm run evidence`，交给主会话。

## 读到的一手记录

### 1. 发布流程在 2026-11-13 改了：从 `release/bun-vX.Y.Z` 分支发布

- PR #48769 "ci: build releases from release branches"（dylan-conway，创建 2026-11-12T22:52:23Z，合并 2026-11-13T00:04:02Z）。原文：
  > "Releases are built from a `release/bun-vX.Y.Z` branch instead of main, and CI prepares the draft releases. 1. Create the branch from a main commit, or from the previous tag with cherry-picks. `package.json` must have that version. 2. Click New Build on the branch. … 3. Publish the drafts, in that order. Publishing still creates the tag."
  > "The build stops right away if the version differs from `package.json`, is not newer than the latest tag, or the commit is not the head of the branch."
  来源：https://github.com/oven-sh/bun/pull/48769
- PR #48809 "ci: check the history of a release branch"（合并 2026-11-13T07:01:24Z）："every commit of the release branch is on `main`, or is a `git cherry-pick -x` of a commit on `main`"。来源：https://github.com/oven-sh/bun/pull/48809

### 2. release/bun-v1.4.5 分支的完整时间线（GitHub Activity API）

来源：`gh api "repos/oven-sh/bun/activity?ref=refs/heads/release/bun-v1.4.5"` → `sources/activity_release_bun-v1.4.5.json`；季度内所有 `release/` 分支创建 → `sources/activity_release_branch_creations.json`。

| 时间 (UTC) | 动作 | 指向 |
|---|---|---|
| 2026-11-13 00:39:01 | 创建分支 release/bun-v1.4.5 | 9ea3c693a2（main 上的 "Bump to 1.4.5 (#48774)"） |
| 2026-11-13 04:03:34、04:49:51 | 两次 push | main 上的 #48776、#48799 |
| 2026-11-13 06:25:15 | **删除分支**（第一次从 main 发 1.4.5 的尝试放弃） | — |
| 2026-11-19 03:21:37 | 重新创建分支 | 38afee6c84（= bun-v1.4.4 的提交） |
| 2026-11-19 04:46:03、04:57:58、07:40:49 | 三次 push（共 24 个提交，多为 main 上 PR 的挑拣） | a7733435cf |
| 2026-11-19 08:47:28 | GitHub release bun-v1.4.5 发布（作者 robobun） | a7733435cf |

- 分支创建到发布：03:21:37 → 08:47:28 = **5 小时 26 分**。
- 季度内 `release/` 分支只出现过这一个名字（两次创建、一次删除）。
- 2026-11-26 18:25 UTC 读 `git/matching-refs/heads/release/`：只有 `refs/heads/release/bun-v1.4.5`，**没有 release/bun-v1.4.6**（`sources/refs_heads_release_20261126T1825Z.json`）。tags 里最新是 bun-v1.4.5。
- 以 release 为基的 PR：`base:release/bun-v1.4.6` 0 个，`base:release/bun-v1.4.5` 0 个（search API）。

### 3. bun-v1.4.5 不在 main 上；main 上积压的未发布提交

- `compare/bun-v1.4.5...main`：status `diverged`，ahead 331、behind 24，merge base 38afee6c84 = bun-v1.4.4（`sources/compare_v1.4.5_main_20261126T1825Z.json`）。
- `compare/bun-v1.4.4...bun-v1.4.5`：24 个提交（`sources/compare_v1.4.4_v1.4.5.json`），其中 18 个按 PR 号对得上 main 上的提交（CI 改造、依赖升级 BoringSSL/lsquic/c-ares/SQLite、zstd 修复、"Bump to 1.4.5"）。
- 所以 main 上 bun-v1.4.4 之后的 331 个提交里，**313 个没有进任何正式版本**（331 − 18）。main 最新提交 e13b16bc7e，2026-11-26T05:00:50Z。
- 1.4.5 发布之后 main 又进了 66 个提交（11-19 08:47 → 11-26 05:00）。11-19 之后的提交大量是 C/C++ 换 Rust（zstd #49205、ICU #49369、URLPattern #49372、请求解析器 #49419、WebSocket 服务器 #49442、c-ares #49429）和 Bun.diff、redis 修复（`sources/main_commits_since_20261022.json`）。

**计算：每个版本发布时累积了多少提交**（`compare/<上一个 tag>...<这个 tag>` 的 ahead_by，`sources/tag_compare.csv`、`sources/commits_accumulated_per_release.csv`）：

| 版本 | 发布 (UTC) | 距上一 tag 的提交数 |
|---|---|---|
| 1.3.0 | 2025-10-10 | 148 |
| 1.3.1 | 2025-10-22 | 120 |
| 1.3.2 | 2025-11-08 | 127 |
| 1.3.3 | 2025-11-21 | 89 |
| 1.3.4 | 2025-12-07 | 77 |
| 1.3.5 | 2025-12-17 | 48 |
| 1.3.6 | 2026-01-13 | 108 |
| 1.3.7 | 2026-01-27 | 126 |
| 1.3.8 | 2026-01-29 | 12 |
| 1.3.9 | 2026-02-08 | 39 |
| 1.3.10 | 2026-02-26 | 112 |
| 1.3.11 | 2026-03-18 | 134 |
| 1.3.12 | 2026-04-10 | 125 |
| 1.3.13 | 2026-04-20 | 116 |
| 1.3.14 | 2026-05-13 | 332 |
| 1.4.0 | 2026-08-20 | 2036 |
| 1.4.1 | 2026-09-04 | 476 |
| 1.4.2 | 2026-09-05 | 12 |
| 1.4.3 | 2026-10-10 | 512 |
| 1.4.4 | 2026-10-22 | 172 |
| 1.4.5 | 2026-11-19 | 24（分支版本，不在 main 上） |
| **main 现在未发布** | 读于 11-26 | **313** |

- 21 次发布的中位数 120；累积 ≥ 313 的只有 4 次（1.3.14 的 332、1.4.0 的 2036、1.4.1 的 476、1.4.3 的 512）。也就是说，现在 main 上没发布的提交数比之前 21 次里 17 次发布时的累积都多。
- 已核实 1.3.13、1.3.14、1.4.0–1.4.4 都是 main 的祖先（compare `...main` 都是 ahead、behind 0）；1.3.0–1.3.12 没逐个核。

### 4. 发布当天的时间特征

- 1.3.x/1.4.x 共 21 次发布，星期（UTC）：周四 5、周五 4、周三 4、周六 3、周日 2、周二 2、周一 1；小时（UTC）集中在 02–10 点（21 次里 16 次），即美国太平洋时间前一天晚上。
- 感恩节前后（往年同一窗口 11-28～12-11 是否有发布）：2023 有（1.0.15 12-02、1.0.16 12-10），2024 有（1.1.38 11-29，感恩节次日），2025 有（1.3.4 12-07）。这是在发布列表上换个算法，和已领奖的间隔统计同源，**不单独交**。
- 2026-11-26 是美国感恩节（周四）。

### 5. 其他检查

- canary：`releases/tags/canary` 的附件更新于 2026-11-26T05:19Z（对应 main 05:00 的提交）；名字里的提交号是 2024 年的旧值，不可用（`sources/canary_release_*.json`）。
- 博客：https://bun.com/blog/bun-v1.4.6 返回 404（18:2x UTC）。往期博客页面的 `dateTime` 都早于 GitHub 发布：1.4.5 07:10 对 08:47，1.4.4 00:58 对 10:11，1.4.3 03:18 对 05:24，1.4.2 05:39 对 05:55，1.4.1 06:47 对 08:33。页面上线时间不一定等于 dateTime，只能当监视信号。
- 维护者表态：搜 issues/PR（"next release"、"1.4.6"、Jarred-Sumner / dylan-conway 评论，11-20 之后）没找到关于下次发布时间的话。很多 issue 里的 "1.4.6" 只是 canary 版本号。
- 发布阻断：bun 不用 milestone 或 release-blocker 标签（`label:release` 0 个）。
- 博客 "Bun in Rust"（Jarred Sumner，2026-07-08）："Merging into `main` isn't a versioned release."，1.4.0 起是 Rust 版。和本窗口无直接关系。

### 6. 11-28 之前就发布 1.4.6 的风险（会让窗口里需要 1.4.7）

- 按 #48769 的流程，发布前必须先有 `release/bun-v1.4.6` 分支；11-26 18:25 UTC 还没有。上次分支到发布 5 小时 26 分，所以理论上 11-27 白天仍可能发。
- 往年感恩节：2023 年感恩节前夜发过（1.0.14，11-23 01:52 UTC），2024 年感恩节次日发过（1.1.38，11-29 11:55 UTC），2025 年感恩节那周没发。
- 需要盯 11-27 全天的分支和 release（见文末监视清单）。

## 候选事实

1. **main 上 313 个提交没进任何版本，多于 21 次历史发布里 17 次的累积量（中位数 120）**；原因是 1.4.5 是从 1.4.4 拉分支挑拣 24 个提交发的（第一次从 main 发的分支 11-13 被删）。出处：GitHub compare API 和 Activity API，读于 2026-11-26 18:25 UTC。方向：Yes（积压的修复只能靠下一个版本发出去；新流程从拉分支到发布只要几小时）。为什么别人没有：已领奖的是间隔统计和 Bump 提交；提交累积量要逐个 compare，分支删除和重建只在 Activity API 里，网页上看不到。**D1 自评 7**。风险：方向推论较弱（积压大也可能说明 main 不稳定，11-13 那次正是放弃了从 main 发布）；评审可能认为是"在已有发布数据上换算法"。
2. **release/bun-v1.4.6 分支还不存在（11-26 18:25 UTC），上次分支到发布 5 小时 26 分**。方向：中性偏 Yes（排除了"马上在 11-28 前发布"的进行中流程，但只能说到读取时刻）。D1 自评 5：更像"没有变化"，而且一旦分支出现就过时。适合作为快速通道的前置信息。
3. **往年同一窗口（11-28～12-11）3 年都有发布**。D1 自评 4（和已领奖的间隔统计同源）。不交。

## 选定提交

候选 1，草稿：`submissions/20261127_bun-146/note.txt`，附件 `submissions/20261127_bun-146/bun_commits_per_release.csv`。待评审。3 个 item：note + 链接 https://api.github.com/repos/oven-sh/bun/compare/bun-v1.4.4...main （匿名可读，已测）+ CSV。Activity API 匿名也能读（已测 200）。交之前重读一次 compare 和 matching-refs，数字变了就更新（main 每天在进提交）。

## Upcoming primary-source signals（监视清单和预先写好的发送规则）

会话 A 的 `scripts/watch_sources.py` 只盯 `releases?per_page=5`。下面 1、2 是它没盯的，需要主会话自己查（不要改会话 A 的脚本）。

| # | 看什么 | 命令 / URL | 变化代表什么 |
|---|---|---|---|
| 1 | 发布分支出现 | `gh api repos/oven-sh/bun/git/matching-refs/heads/release/`；时间用 `gh api "repos/oven-sh/bun/activity?ref=refs/heads/release/bun-v1.4.6"` 的 branch_creation | 出现 `release/bun-v1.4.6`：发布在路上（上次 5h26m）。若在 11-27 UTC 出现，11-28 前发布的风险变大（对 1.4.6 是 No 风险）；若在 11-28 00:00 之后出现，指向 Yes |
| 2 | 发布分支被删 | 同上，activity_type=branch_deletion | 11-13 那样的放弃：短期 No 信号 |
| 3 | GitHub release | `gh api "repos/oven-sh/bun/releases?per_page=3" --jq '.[]|[.tag_name,.published_at]'` | bun-v1.4.6 或更高，published_at 在 (11-28T00:00Z, 12-11T00:00Z]：**直接决定 Yes**；published_at ≤ 11-28T00:00Z：窗口里还需要 1.4.7 |
| 4 | 博客页 | `curl -s -o /dev/null -w "%{http_code}" https://bun.com/blog/bun-v1.4.6` | 404→200：发布在几小时内（往期 dateTime 比 GitHub 发布早 16 分钟到 9 小时） |
| 5 | main 的版本号 | `gh api "repos/oven-sh/bun/commits?sha=main&path=LATEST&per_page=1"` | 出现 "Bump to 1.4.7"：1.4.6 已发 |

### 预先登记的发送规则

- **规则 A（发布分支出现，发布还没出）**：分支创建时间在 2026-11-28T00:00Z 之后，且我们在这个市场还有名额、候选 1 已交或已放弃 → 主会话核对：分支名、创建时间、指向的提交（是 main 的提交还是 bun-v1.4.5 的提交）、`package.json` 版本，然后交下面模板 A。目标 15 分钟内。分支在 11-27 出现则不交，等规则 B。
- **规则 B（release 发布）**：bun-v1.4.6 或更高版本 published_at 落在窗口内 → 核对 tag_name、published_at、draft=false、prerelease=false，立刻交模板 B。这是赛跑型事实，抢不到第一就是 duplicate；如果判定流显示已有人在 5 分钟内交过，放弃。
- **规则 C（窗口前发布）**：bun-v1.4.6 在 11-28T00:00Z 之前发布 → 不交 Yes 方向的东西；重新评估（窗口需要 1.4.7，参考 1.4.1→1.4.2 只隔 1 天）。

模板 A：
```
1) Fact: The oven-sh/bun repository created the branch release/bun-v1.4.6 at {CREATED_UTC} (GitHub Activity API, branch_creation by {ACTOR}), pointing at commit {SHA7} ({SHA_DESC}). No GitHub release bun-v1.4.6 exists yet at {READ_UTC}.
2) Source: https://api.github.com/repos/oven-sh/bun/activity?ref=refs/heads/release/bun-v1.4.6 ; https://github.com/oven-sh/bun/tree/release/bun-v1.4.6 ; release process in PR #48769 (merged 2026-11-13): "Releases are built from a release/bun-vX.Y.Z branch instead of main ... Publish the drafts ... Publishing still creates the tag." https://github.com/oven-sh/bun/pull/48769
3) Relevance: The market resolves Yes on a release tagged bun-v1.4.6 or later with published_at after 2026-11-28T00:00Z and at or before 2026-12-11T00:00Z. This branch is the first step of that release; the branch was created inside the window.
4) Working: For bun-v1.4.5 the same steps took 5 h 26 min: branch release/bun-v1.4.5 created 2026-11-19 03:21:37 UTC, release published 08:47:28 UTC (Activity API; releases API).
```

模板 B：
```
1) Fact: oven-sh/bun published the GitHub release {TAG} at {PUBLISHED_AT} (published_at field, draft false, prerelease false), read at {READ_UTC}.
2) Source: https://api.github.com/repos/oven-sh/bun/releases/tags/{TAG} ; https://github.com/oven-sh/bun/releases/tag/{TAG}
3) Relevance: The Yes condition is a release tagged bun-v1.4.6 or a later semantic version with published_at strictly after 2026-11-28T00:00:00Z and at or before 2026-12-11T00:00:00Z. {TAG} at {PUBLISHED_AT} meets both parts.
```

## 结果

| 提交 id | 时间 (UTC) | verdict | reason | 奖励 | zeroPayReason |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

## 第 1 轮评审（会话 B，2026-11-26 19:00 UTC）：DROP 5.7

D1 6、D2 4、D3 7、D4 6、D5 6。G1 不过：1.4.5 里没有 PR 编号的 "deps: update SQLite to 3.54.1"（ca90f1d0）就是 main 上 #49290 的 cherry-pick，所以未发布提交最多 312，不是 313。其余数字（331、24、18 个编号、21 个历次计数、中位数 120、分支时间线、5h26m）全部核实。
结构性问题：积压数和"14 天内会不会发布"关系弱（积压 ≥313 的 4 次发布前都隔很久）；11-13 团队放弃从 main 发布，改从 1.4.4 tag 切分支，main 上有大量 Rust 重写，可能暂时不适合发布；和已领奖的"发布节奏 / Bump to 1.4.6"太近。评审独立估 Yes 约 65%；预计 duplicate 约 40%、accepted 零奖励约 45%。
**草稿作废。** 这个市场只靠快速信号（watch_b_releases.py 已在盯）：
- release/bun-v1.4.6 分支在 11-28 00:00Z 之后出现 → 规则 A（Yes）。
- 分支或发布在 11-28 之前出现 → 1.4.6 会落在窗口外，需要 1.4.7；此时重新评估，可能转为 No 方向的事实（本市场还没交过，方向未锁定）。
- 窗口内 bun-v1.4.6+ 发布 → 规则 B，抢时间。

## 冷门一手来源扫描（会话B 2026-11-27）

扫描时间 2026-11-27 05:54–06:00 UTC。此刻：`release/` 分支只有 `release/bun-v1.4.5`；最新 release 仍是 bun-v1.4.5；`compare/bun-v1.4.5...main` diverged，ahead 332、behind 24；main 上 `package.json` 最近一次改动仍是 "Bump to 1.4.6 (#49295)"（11-19 08:57:44Z）。

| 来源网址 | curl 结果和时间 | 能给出什么事实、对准哪条裁决标准 | 为什么别人大概没读过 | 何时有数据（"进行中"时段） | 监视建议 | 预计 D1 |
|---|---|---|---|---|---|---|
| https://api.github.com/repos/oven-sh/bun/activity?ref=refs/heads/release/bun-v1.4.6 （或 `activity?activity_type=branch_creation`） | 200 JSON，05:57 UTC（匿名） | 发布分支的创建、push、删除时间和操作人。比 `matching-refs` 多一层：11-13 那种"建了又删"在两次轮询之间也留记录。对准 published_at 窗口（分支是发布的第一步，1.4.5 是 5h26m 后发布） | Activity API 不在网页上显示 | 分支一出现到发布（上次 5.5 小时）是"进行中" | 已盯 refs 的脚本补一个这个 URL，每 10 分钟；出现 `branch_creation` 后改每 2 分钟盯 releases。信号：`ref == refs/heads/release/bun-v1.4.6` 的任何事件 | 7（出现时，按规则 A） |
| https://registry.npmjs.org/bun | 200 JSON，05:54 UTC | `dist-tags`：latest 1.4.5、canary `1.4.5-canary.20261126.1`；canary 每天约 14:15 UTC 发一次。`time` 字段显示 npm 正式版都在 GitHub 发布**之后**：1.4.5 npm 08:54:36 对 GitHub 08:47:28（+7 分钟），1.4.4 +8 分钟，1.4.3 +6 分钟，1.4.1 +6 分钟 | 少有人对比 npm 和 GitHub 时间 | 发布后几分钟 | 只当确认用：`dist-tags.latest` 变成 1.4.6 = 发布已完成，比 GitHub 晚，不领先 | 3（落后于裁决来源） |
| https://api.github.com/repos/oven-sh/bun/releases （草稿 release） | 200，但草稿只对仓库成员可见 | 1.4.x 的 release 对象 created_at 比 published_at 早 1–13 小时（1.4.5 07:40:45 → 08:47:28；1.4.0 00:50 → 14:07），这段时间是草稿，匿名看不到 | — | — | 不可用 | — |
| https://api.github.com/repos/oven-sh/bun/actions/runs?branch=release/bun-v1.4.5 | 200 JSON，05:57 UTC | total_count 0：发布构建不走 GitHub Actions（走 Buildkite），这里看不到发布流水线 | — | — | 不可用 | — |

### 查过、放弃的
- Buildkite（https://buildkite.com/bun/bun ）：页面 200 但是 JS 应用；robots.txt 写 `Disallow: /*/*/builds/` 和 `Disallow: /*/*/builds?`，构建列表不能抓。`builds.json` 返回 406。
- oven-sh 组织的其他公开仓库：`homebrew-bun`（11-19 08:49 push）和 `bun-releases-for-updater`（11-19 08:48 push）都在发布后 1–2 分钟才动，落后；没找到博客源码的公开仓库。
- 标题含 "release" 的 PR（11-19 以后 5 个）：都是代码里的 "release" 一词或 bun-release 脚本修复，没有发版 PR。正文含 "cherry-pick" 的 PR 0 个。
- `release/bun-v1.4.5` 分支 11-19 07:40 以后没有新 push（没有在旧分支上准备 1.4.6 的迹象）。
- 结论：**现在没有能交的冷门事实**；这个市场仍只靠"分支出现 / release 发布"两个快速信号，不写草稿。

## 2026-11-29 coverage (session B agent)

- P(Yes) ≈ 0.58，**SKIP**（不到 0.60）。
- 05:42 UTC 读（gh api）：最新 release 仍是 bun-v1.4.5（2026-11-19T08:47:28Z）；`release/` 分支只有 release/bun-v1.4.5；main 最新 618c2546e6（11-29 01:10Z），`compare/bun-v1.4.5...main` diverged ahead 344 / behind 24；package.json 最后改动仍是 "Bump to 1.4.6 (#49295)"。
- 计算（releases API 全部 bun-v1.x.y，128 个）：距 1.4.5 已 9.87 天，窗口截止时为 21.63 天。间隔 > 9.87 天的发布里，≤ 21.63 天发出的比例：2023-09 起 40/47 = 0.85；2025-06 起 18/25 = 0.72；2025-10 起 12/18 = 0.67；1.4.x 起 2/4 = 0.50（15、35、12、28 天）。
- 往下调的理由：1.4.0 以来 main 在大量做 Rust 改写，1.4.5 是从 1.4.4 拉分支挑 24 个提交发的，没有任何 1.4.6 发布准备的迹象（无分支、无 release PR）。综合约 0.58，落在 0.40–0.60 之间。
- 只靠快速信号（release/bun-v1.4.6 分支或 release 出现）。
