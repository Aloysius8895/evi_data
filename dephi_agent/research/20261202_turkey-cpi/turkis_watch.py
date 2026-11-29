"""Turkey CPI market: watch for Türk-İş's November 2026 hunger/poverty-line release (Ankara "kitchen inflation").

One run = one check. Prints one line:
  WAIT <stamp>                       not out yet
  FOUND <stamp> url=... published=... mutfak_aylik=... mutfak_yillik=...   saved to sources/, exit code 0
Checks the expected URL first, then the site RSS feed for any "kasım 2026" + "açlık" article.
robots.txt Content-Signal: search=yes, use=reference; one light request every 10-30 minutes.

Usage: python -I turkis_watch.py
"""
import datetime as dt
import html
import pathlib
import re
import urllib.error
import urllib.request

EXPECTED = "https://www.turkis.org.tr/turk-is-kasim-2026-aclik-ve-yoksulluk-siniri/"
FEED = "https://www.turkis.org.tr/feed/"
UA = {"User-Agent": "evidence-mining-agent/0.1"}
HERE = pathlib.Path(__file__).resolve().parent


def get(url):
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""


def feed_link(xml):
    """Link of a November 2026 hunger-line item in the RSS feed, or None."""
    for item in re.findall(r"<item>(.*?)</item>", xml, re.S):
        link = re.search(r"<link>([^<]+)</link>", item)
        if link and re.search(r"kasim-2026.*aclik", link.group(1)):
            return link.group(1).strip()
    return None


def parse(page):
    """(published_time, kitchen inflation monthly, yearly) from an article page."""
    pub = re.search(r'article:published_time"\s+content="([^"]+)"', page)
    text = html.unescape(re.sub(r"<[^>]+>", " ", page))
    m = re.search(r"MUTFAK\s+ENFLASYONU\s+AYLIK\s*%\s*(-?[\d.,]+)", text, re.I)
    y = re.search(r"(?:MUTFAK\s+ENFLASYONU\s+)?YILLIK\s*%\s*(-?[\d.,]+)", text, re.I)
    return (pub.group(1) if pub else None, m.group(1) if m else None, y.group(1) if y else None)


def main():
    stamp = f"{dt.datetime.now(dt.timezone.utc):%FT%TZ}"
    st, page = get(EXPECTED)
    url = EXPECTED if st == 200 else None
    if not url:
        fst, xml = get(FEED)
        url = feed_link(xml) if fst == 200 else None
        if url:
            st, page = get(url)
            if st != 200:
                url = None
    if not url:
        print(f"WAIT {stamp} expected={st}")
        return
    out = HERE / "sources" / f"turkis_kasim2026_retr{stamp.replace(':', '').replace('-', '')}.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(page, encoding="utf-8")
    pub, mon, yr = parse(page)
    print(f"FOUND {stamp} url={url} published={pub} mutfak_aylik={mon} mutfak_yillik={yr} saved={out.name}")


if __name__ == "__main__":
    main()
