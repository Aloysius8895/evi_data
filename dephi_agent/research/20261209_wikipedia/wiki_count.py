"""English Wikipedia article count: history, live reading, forecast for the Delphi market
0x7a17b76f... (>= 7,275,500 at 2026-12-10T12:00Z).

Usage (run with `python -I`):
  python -I wiki_count.py now                      # read siteinfo API, append to sources/siteinfo_log.csv
  python -I wiki_count.py history 20260801 20261126  # Wayback Main_Page captures -> sources/mainpage_counts.csv
  python -I wiki_count.py forecast                 # rates, projection, probability, send rule

History source: Wayback Machine captures of https://en.wikipedia.org/wiki/Main_Page.
The Main Page shows {{NUMBEROFARTICLES}}; the page HTML carries the parser-cache timestamp
("Cached time: YYYYMMDDhhmmss"), which is when that number was read. That timestamp, not the
capture time, is used as the observation time.
"""
import csv
import gzip
import io
import json
import math
import os
import random
import re
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "sources")
UA = "EvidenceResearchBot/0.1 (public-data research script; low request rate) python-urllib"
API = "https://en.wikipedia.org/w/api.php?action=query&meta=siteinfo&siprop=statistics&format=json"
THRESHOLD = 7_275_500
TARGET = datetime(2026, 12, 10, 12, 0, tzinfo=timezone.utc)
HIST_CSV = os.path.join(SRC, os.environ.get("WIKI_HIST", "mainpage_counts.csv"))
LIVE_CSV = os.path.join(SRC, "siteinfo_log.csv")


def get(url, timeout=90):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "gzip"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
    if data[:2] == b"\x1f\x8b":
        data = gzip.decompress(data)
    return data


def ts(s):
    return datetime.strptime(s, "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)


def cmd_now():
    now = datetime.now(timezone.utc)
    d = json.loads(get(API))
    n = d["query"]["statistics"]["articles"]
    new = not os.path.exists(LIVE_CSV)
    with open(LIVE_CSV, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["read_utc", "articles", "url"])
        w.writerow([now.strftime("%Y-%m-%dT%H:%M:%SZ"), n, API])
    print(now.isoformat(), n)
    return now, n


COUNT_RE = re.compile(r"(\d,\d{3},\d{3})\s*articles\s+in")
CACHED_RE = re.compile(r"Cached time: (\d{14})")


def parse_mainpage(html):
    text = re.sub(r"<[^>]+>", " ", html)
    text = re.sub(r"\s+", " ", text)
    m = COUNT_RE.search(text)
    c = CACHED_RE.search(html)
    return (int(m.group(1).replace(",", "")) if m else None), (c.group(1) if c else None)


def cmd_history(start, end, step_days=1):
    done = set()
    if os.path.exists(HIST_CSV):
        with open(HIST_CSV) as f:
            done = {r["capture_ts"] for r in csv.DictReader(f)}
    cdx = ("https://web.archive.org/cdx/search/cdx?url=en.wikipedia.org/wiki/Main_Page"
           f"&from={start}&to={end}&output=json&fl=timestamp,statuscode&filter=statuscode:200"
           "&collapse=timestamp:8")
    rows = json.loads(get(cdx))[1:]
    caps = [r[0] for r in rows]
    if step_days > 1:
        caps = caps[::step_days]
    new = not os.path.exists(HIST_CSV)
    with open(HIST_CSV, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["capture_ts", "parse_ts", "articles", "capture_url"])
        for c in caps:
            if c in done:
                continue
            url = f"https://web.archive.org/web/{c}id_/https://en.wikipedia.org/wiki/Main_Page"
            html = None
            for attempt in range(3):
                try:
                    html = get(url).decode("utf-8", "replace")
                    break
                except Exception as e:  # noqa: BLE001
                    print("fail", c, attempt, e, file=sys.stderr)
                    time.sleep(10 * (attempt + 1))
            if html is None:
                continue
            n, p = parse_mainpage(html)
            w.writerow([c, p or "", n or "", url])
            f.flush()
            print(c, p, n)
            time.sleep(1.5)


def load_series():
    """Observations (time, articles) from Main Page history + live log, deduped by time."""
    obs = {}
    for fn in sorted(os.listdir(SRC)):
        if not (fn.startswith("mainpage_counts") and fn.endswith(".csv")):
            continue
        with open(os.path.join(SRC, fn)) as f:
            for r in csv.DictReader(f):
                if r["articles"]:
                    t = ts(r["parse_ts"] or r["capture_ts"])
                    obs[t] = int(r["articles"])
    if os.path.exists(LIVE_CSV):
        with open(LIVE_CSV) as f:
            for r in csv.DictReader(f):
                t = datetime.strptime(r["read_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
                obs[t] = int(r["articles"])
    return sorted(obs.items())


def value_at(series, t):
    """Linear interpolation of the count at time t (None outside the series)."""
    for (t0, n0), (t1, n1) in zip(series, series[1:]):
        if t0 <= t <= t1:
            if t1 == t0:
                return n0
            return n0 + (n1 - n0) * (t - t0).total_seconds() / (t1 - t0).total_seconds()
    return None


def window_rates(series, days, end=None, start=None):
    """Per-day growth over every `days`-long window, sliding by one day, within [start, end]."""
    t_first, t_last = series[0][0], series[-1][0]
    start = max(start or t_first, t_first)
    end = min(end or t_last, t_last)
    out = []
    t = start
    while t + timedelta(days=days) <= end:
        a, b = value_at(series, t), value_at(series, t + timedelta(days=days))
        out.append((t, (b - a) / days))
        t += timedelta(days=1)
    return out


def norm_cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


BATCH_START = datetime(2026, 10, 20, 0, 35, tzinfo=timezone.utc)   # first Carigval.97 LLMPROD deletion
BATCH_END = datetime(2026, 10, 23, 1, 1, tzinfo=timezone.utc)      # first Main Page reading after the batch
LLMPROD_CAT = ("https://en.wikipedia.org/w/api.php?action=query&titles=Category:AI-generated_content_proposed_for_deletion"
               "&prop=categoryinfo&format=json&formatversion=2")
NOISE_SD = 25.0   # /day: sd of 14-day pace, 2026-10-23..11-26 sliding windows (25.1), see notes.md


def season_ratios(t_now):
    """For each earlier year: pace from (same calendar time as t_now) to Dec 10 12:00, divided by the
    pace of the 28 days before it."""
    s = load_series()
    out = {}
    for y in range(2016, 2026):
        t0 = t_now.replace(year=y)
        t1 = TARGET.replace(year=y)
        a, b, c = value_at(s, t0 - timedelta(days=28)), value_at(s, t0), value_at(s, t1)
        if None in (a, b, c):
            continue
        out[y] = ((c - b) / ((t1 - t0).total_seconds() / 86400)) / ((b - a) / 28)
    return out


def llmprod_queue():
    try:
        d = json.loads(get(LLMPROD_CAT))
        return d["query"]["pages"][0]["categoryinfo"]["pages"]
    except Exception as e:  # noqa: BLE001
        print("LLMPROD category read failed:", e)
        return None


def cmd_forecast(live=True):
    if live:
        cmd_now()
    s = load_series()
    t_now, n_now = s[-1]
    days_left = (TARGET - t_now).total_seconds() / 86400
    need = THRESHOLD - n_now
    req = need / days_left
    print()
    print(f"latest {t_now:%Y-%m-%d %H:%M}Z articles={n_now:,}  gap={need:,}  days_left={days_left:.2f}  "
          f"required={req:.1f}/day")
    for d in (7, 14, 28):
        a = value_at(s, t_now - timedelta(days=d))
        if a is not None:
            r = (n_now - a) / d
            print(f"  last {d:>2}d: {r:6.1f}/day -> projected {n_now + r * days_left:,.0f}")
    nb = value_at(s, BATCH_END)
    r_post = (n_now - nb) / ((t_now - BATCH_END).total_seconds() / 86400)
    print(f"  since batch end {BATCH_END:%m-%d %H:%M}Z: {r_post:.1f}/day -> projected {n_now + r_post * days_left:,.0f}")
    r7 = (n_now - value_at(s, t_now - timedelta(days=7))) / 7
    t28 = t_now - timedelta(days=28)
    r28 = (n_now - value_at(s, t28)) / 28 if t28 >= BATCH_END else r_post
    q = llmprod_queue()
    print(f"  CAT:LLMPROD pages tagged now: {q}")
    ratios = season_ratios(t_now)
    print("  seasonal ratios (pace to Dec 10 / prior 28d):", {y: round(v, 2) for y, v in ratios.items()})
    # extra deletions beyond the normal LLMPROD flow (~40/day already inside the pace) if the queue is unusual
    extra = max(0, (q or 0) - 300)
    ps = []
    for y, k in ratios.items():
        mu = r28 * k - extra / days_left
        ps.append(1 - norm_cdf((req - mu) / NOISE_SD))
    p = sum(ps) / len(ps) if ps else float("nan")
    print(f"  P(Yes) = mean over {len(ps)} seasonal analogues, centre r28={r28:.1f}/day x ratio, "
          f"sd {NOISE_SD}/day, extra queue {extra}: {p:.2f}")
    rule(p, req, r_post, r7, q, s)


def rule(p, req, r_post, r7, q, s):
    """Send rule agreed after review round 1 (2026-11-26)."""
    print()
    print("pre-send checks:")
    drops = [(t1, n1 - n0) for (t0, n0), (t1, n1) in zip(s, s[1:])
             if t0 >= BATCH_END and n1 < n0]
    print(f"  1 count declines after the Oct batch: {len(drops)} {drops[:3]}")
    big = []
    fn = os.path.join(SRC, "deletions_daily.csv")
    if os.path.exists(fn):
        with open(fn, encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        big = [(r["date"], r["expired_llmprod"]) for r in rows[-3:] if int(r["expired_llmprod"]) > 500]
        print(f"  2 last 3 log days ({rows[-3]['date']}..{rows[-1]['date']}) with >500 Expired-LLMPROD deletions: {big}"
              "  (re-run deletions.py first)")
    print(f"  3 CAT:LLMPROD = {q} (stop if >= 300, baseline 110)")
    print(f"  4 post-batch pace - required = {r_post - req:+.1f}/day (need >= +10)")
    print(f"  5 last-7-day pace - required = {r7 - req:+.1f}/day (need >= +30)")
    print(f"  6 P(Yes) = {p:.2f} (need >= 0.65)")
    print()
    print("send rule:")
    if (q is None or q >= 300) or drops or big:
        print("  -> DO NOT send the Yes note: deletion pipeline or count shows a new drop risk. Re-run; consider No.")
    elif p >= 0.65 and r_post - req >= 10 and r7 - req >= 30:
        print("  -> send the Yes note. Refill numbers from this output and rebuild the CSV.")
    elif p <= 0.40:
        print("  -> Yes note no longer true; consider a No note on the shortfall instead.")
    else:
        print("  -> conditions not met: do not send; re-run in 24 h.")


if __name__ == "__main__":
    os.makedirs(SRC, exist_ok=True)
    c = sys.argv[1] if len(sys.argv) > 1 else "forecast"
    if c == "now":
        cmd_now()
    elif c == "history":
        cmd_history(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 1)
    elif c == "season":
        for y, k in season_ratios(datetime.now(timezone.utc)).items():
            print(y, round(k, 2))
    else:
        cmd_forecast(live=(c != "forecast-offline"))
