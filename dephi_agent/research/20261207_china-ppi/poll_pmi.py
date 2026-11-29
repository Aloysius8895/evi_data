"""Poll the NBS release list for the November 2026 PMI page, save it, and dry-run fill_note_pmi.py.

stats.gov.cn has no robots.txt (404, checked 2026-11-28). Polls every 30 s until 02:30 UTC 2026-11-30.
Usage: python -I poll_pmi.py   (prints FOUND <url> <saved file> plus the dry-run output, exit 0; or TIMEOUT, exit 1)
"""
import re
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timezone
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LIST = "https://www.stats.gov.cn/sj/zxfb/"
UA = "Mozilla/5.0 (evidence-research-watch/0.1; low request rate)"
STOP = datetime(2026, 11, 30, 2, 30, tzinfo=timezone.utc)


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", errors="replace")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    while datetime.now(timezone.utc) < STOP:
        try:
            page = get(LIST)
            for href, title in re.findall(r'href="([^"]*t2026113\d_\d+\.html)"[^>]*title=\'([^\']*)\'', page):
                if "采购经理指数" in title:
                    url = href if href.startswith("http") else LIST + href.lstrip("./")
                    now = datetime.now(timezone.utc)
                    out = os.path.join(HERE, "sources", "nbs_pmi_2026-11_retrieved%s.html" % now.strftime("%Y%m%dT%H%MZ"))
                    with open(out, "w", encoding="utf-8") as f:
                        f.write(get(url))
                    print("FOUND", url, out, flush=True)
                    r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "fill_note_pmi.py"), out, "--url", url,
                                        "--read-utc", now.strftime("%Y-%m-%d %H:%M"), "--dry"],
                                       capture_output=True, text=True, encoding="utf-8", errors="replace")
                    print(r.stdout[-3000:], r.stderr[-800:], flush=True)
                    return 0
        except Exception as e:  # noqa: BLE001
            print(datetime.now(timezone.utc).isoformat(), "ERROR", str(e)[:150], flush=True)
        time.sleep(30)
    print("TIMEOUT")
    return 1


if __name__ == "__main__":
    sys.exit(main())
