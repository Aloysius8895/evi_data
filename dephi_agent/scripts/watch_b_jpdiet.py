"""Session B: watch the official pages that publish the next primary records for the Japan Diet extension market
(0xfee878bd..., direction Yes, 2 slots left; CLAUDE.md step 6 "use all 3 slots").

Pages and robots status from the 2026-11-28 12:37 UTC follow-up agent (research/20261210_japan-diet-extension/notes.md):
shugiin / sangiin / kantei have no robots.txt (404); jimin.jp allows crawling.
Every 20 minutes, extract text lines of each page and compare with the baseline; new lines matching the pattern
print SIGNAL and the script exits 0. First run only records baselines.
State: tracking/watch_b_jpdiet_state.json. Usage: python -I scripts/watch_b_jpdiet.py
"""
import html
import json
import os
import re
import sys
import time
import urllib.request
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, "..", "tracking", "watch_b_jpdiet_state.json")
UA = "Mozilla/5.0 (evidence-research-watch/0.1; low request rate)"
PAGES = {
    "shu_kouhou": "https://www.shugiin.go.jp/internet/itdb_kouhou.nsf/html/kouhou/kaiji_m.htm",
    "shu_gian": "https://www.shugiin.go.jp/internet/itdb_gian.nsf/html/gian/kaiji222.htm",
    "shu_index": "https://www.shugiin.go.jp/internet/index.nsf/html/index.htm",
    "shu_kaiki": "https://www.shugiin.go.jp/internet/itdb_annai.nsf/html/statics/shiryo/kaiki.htm",
    "san_koho": "https://www.sangiin.go.jp/japanese/joho1/kousei/koho/222/koho.htm",
    "kantei_press": "https://www.kantei.go.jp/jp/tyoukanpress/index.html",
    "jimin_news": "https://www.jimin.jp/news/",
}
EVERY = 1200


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read()
    for enc in ("utf-8", "shift_jis", "cp932"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def lines(raw):
    raw = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", raw)
    raw = re.sub(r"(?i)<br\s*/?>|</(p|div|li|h\d|tr|td|a|span|dt|dd)>", "\n", raw)
    text = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    return sorted({re.sub(r"\s+", " ", ln).strip() for ln in text.splitlines()} - {""})


def now_s():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    st = json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {}
    while True:
        sig = []
        for k, u in PAGES.items():
            try:
                cur = [ln for ln in lines(fetch(u)) if 2 <= len(ln) <= 300]
            except Exception as e:  # noqa: BLE001
                print(now_s(), "ERROR", k, str(e)[:150], flush=True)
                continue
            prev = st.get(k)
            if prev is not None:
                new = sorted(set(cur) - set(prev))
                if new:
                    sig.append((k, u, new))
            st[k] = cur
            time.sleep(3)
        with open(STATE, "w", encoding="utf-8") as f:
            json.dump(st, f, ensure_ascii=False)
        if sig:
            for k, u, new in sig:
                print(now_s(), "SIGNAL", k, u, flush=True)
                for ln in new[:15]:
                    print("   +", ln[:200], flush=True)
            return
        time.sleep(EVERY)


if __name__ == "__main__":
    main()
