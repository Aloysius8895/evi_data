# 新闻首次出现时间检查（GDELT）

两个小工具，只用 Python 标准库，不需要安装任何东西，也不需要 API key。

数据来自 GDELT DOC 2.0 API（https://api.gdeltproject.org/api/v2/doc/doc）：全球新闻网站的文章索引，覆盖最近约 3 个月，每次最多返回 250 条。

## 1. 查一件事最早什么时候上新闻

```bash
python -I scripts/gdelt.py first-seen "\"Federal Reserve\" \"interest rate\" decision" --since 2026-11-20T00:00:00Z [--until 2026-11-29T00:00:00Z]
```

输出一行 `FIRST_SEEN <最早出现时间 UTC> count=<篇数> | <样例来源和标题>`。没有结果时打印 `FIRST_SEEN none`。

用途：判断一条事实是不是已经人人皆知。某个时间点之前就有多篇报道，说明大家早就看到了。

## 2. 新闻雷达

把要盯的主题写进 `data/radar_keywords.json`（格式见 `data/radar_keywords.example.json`：`market` 任意标识、`label` 不含空格的短名、`query` 是 GDELT 查询语句），然后：

```bash
python -I scripts/news_radar.py --once            # 跑一轮，默认看最近 20 分钟
python -I scripts/news_radar.py --once --minutes 60
```

每篇新文章打印一行 `RADAR <market> <label> <时间> <域名> <标题> <网址>`，见过的网址记在 `data/.radar_seen.json`（14 天后清掉）。查询失败打印 `RADAR_ERROR`，每轮最后一行 `RADAR_DONE`。

## 写查询的要点

- 关键词要具体到"那件事"，例如 `"Sindarov" "Gukesh" "game 6"`，只写人名会把几个月的背景报道都算进来。
- 用双引号包住短语；可以用 `OR`，例如 `(Riigikogu OR "Estonian parliament") budget`。

## 频率限制（重要）

GDELT 规定每 5 秒最多 1 次请求，超了返回 HTTP 429，频繁超限会被临时封一段时间。脚本已经做了：

- 跨进程限速：所有调用共用 `data/.gdelt_last_request`，两次请求至少间隔 20 秒；
- 遇到 429 等 60 秒重试一次，还不行就报错；雷达遇到 429 会停掉这一轮。

所以雷达建议每小时跑一轮，不要开多个循环同时查。

## 测试

```bash
cd scripts
python -I -m unittest discover -s tests -v
```

测试用假数据，不会联网。
