"""Korea chief-justice impeachment market: watch the National Assembly open API (notes.md "监视" table W1, W4).

W1: ALLBILLV2 impeachment motions in the 22nd Assembly (list_total_count, baseline 20; newest BILL_NO 2210329).
W4: press-release API ninnagrlaelvtzfnt with TITLE=집회공고 (convocation notice of a new extra session).
Prints one line: SAME, or CHANGE <what> (and saves the raw response), or ERROR <why> (exit 2).
State: impeach_state.json next to this file. Raw copies on change: sources/watch_<what>_<stamp>.json.

Usage: python -I impeach_watch.py
"""
import datetime as dt
import json
import pathlib
import sys
import urllib.parse
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
STATE = HERE / "impeach_state.json"
UA = {"User-Agent": "evidence-mining-agent/0.1"}
BASE = "https://open.assembly.go.kr/portal/openapi/"
QUERIES = {
    "W1_bills": ("ALLBILLV2", {"Type": "json", "pIndex": 1, "pSize": 5, "ERACO": "제22대", "BILL_NM": "탄핵소추안"}),
    "W4_convocation": ("ninnagrlaelvtzfnt", {"Type": "json", "pIndex": 1, "pSize": 5, "TITLE": "집회공고"}),
}


def fetch(svc, params):
    url = BASE + svc + "?" + urllib.parse.urlencode(params)
    raw = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=45).read()
    d = json.loads(raw.decode("utf-8"))
    blocks = d.get(svc)
    if not blocks:
        raise ValueError(f"{svc}: unexpected response {str(d)[:200]}")
    total = blocks[0]["head"][0]["list_total_count"]
    rows = [r for b in blocks if "row" in b for r in b["row"]]
    return url, raw, total, rows


def summary(key, total, rows):
    first = rows[0] if rows else {}
    if key == "W1_bills":
        return {"total": total, "first": [first.get("BILL_NO"), first.get("BILL_NM"), first.get("PPSL_DT")]}
    return {"total": total, "first": [first.get("TITLE"), first.get("WRITE_DATE") or first.get("REG_DATE")]}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    stamp = f"{dt.datetime.now(dt.timezone.utc):%FT%TZ}"
    old = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}
    new, msgs = {}, []
    for key, (svc, params) in QUERIES.items():
        url, raw, total, rows = fetch(svc, params)
        new[key] = summary(key, total, rows)
        if key in old and old[key] != new[key]:
            msgs.append(f"{key} {old[key]} -> {new[key]}")
            (HERE / "sources" / f"watch_{key}_{stamp.replace(':', '')}.json").write_bytes(raw)
    STATE.write_text(json.dumps(new, ensure_ascii=False, indent=1), encoding="utf-8")
    if not old:
        print(f"{stamp} BASELINE {json.dumps(new, ensure_ascii=False)}")
    elif msgs:
        print(f"{stamp} CHANGE " + " | ".join(msgs))
    else:
        print(f"{stamp} SAME")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # noqa: BLE001 - failures must be loud
        print(f"ERROR {type(e).__name__}: {e}")
        sys.exit(2)
