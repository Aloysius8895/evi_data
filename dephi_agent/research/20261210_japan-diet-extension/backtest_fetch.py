# -*- coding: utf-8 -*-
"""Fetch all 衆議院 本会議 speeches containing '会期延長の件' (1947-) from the NDL API; save raw pages."""
import sys, json, os
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ndl_fetch import get
start = 1; page = 1; total = None
allrec = []
while True:
    params = {"nameOfHouse": "衆議院", "nameOfMeeting": "本会議", "any": "会期延長の件",
              "from": "1947-01-01", "until": "2026-12-31", "maximumRecords": 100,
              "startRecord": start, "recordPacking": "json"}
    url, data = get("speech", params)
    fn = "sources/ndl_speech_kaiki_encho_shu_honkaigi_p%02d.json" % page
    open(fn, "wb").write(data)
    j = json.loads(data)
    total = j["numberOfRecords"]
    allrec += j.get("speechRecord", [])
    print(page, start, j["numberOfReturn"], total, url)
    if not j.get("nextRecordPosition"): break
    start = j["nextRecordPosition"]; page += 1
print(len(allrec), total)
