# -*- coding: utf-8 -*-
"""Query kokkai.ndl.go.jp API (public). Usage: python -I ndl_fetch.py <endpoint> <outfile> key=value ...
Sleeps 3 s after each request."""
import sys, time, json, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
UA = "evidence-mining-agent/0.1"
def get(endpoint, params):
    url = "https://kokkai.ndl.go.jp/api/%s?%s" % (endpoint, urllib.parse.urlencode(params))
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    time.sleep(3)
    return url, data
if __name__ == "__main__":
    endpoint, out = sys.argv[1], sys.argv[2]
    params = dict(a.split("=", 1) for a in sys.argv[3:])
    params.setdefault("recordPacking", "json")
    url, data = get(endpoint, params)
    open(out, "wb").write(data)
    j = json.loads(data)
    print(url)
    print({k: v for k, v in j.items() if k not in ("meetingRecord", "speechRecord")})
