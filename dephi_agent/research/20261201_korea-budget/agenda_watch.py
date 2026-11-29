"""Korea budget market: watch the National Assembly plenary agenda API (user rule 2026-11-27: poll often while in progress).

Prints one line per run. Exits the loop (prints CHANGE ...) when any plenary meeting from 2026-11-27 on changes time
or agenda (CONTS), appears, or is removed, compared with agenda_state.json. CHANGE lines carry the numbered-item count,
the 2027 budget line and the first agenda line. The raw API bytes of every run go to agenda_raw_last.json; on CHANGE
the previous and new raw responses are kept as agenda_raw_before_<stamp>.json and agenda_raw_<stamp>.json
(attachment Part A needs the untouched originals).

Usage: python -I agenda_watch.py
"""
import json
import pathlib
import re
import sys
import urllib.request
import datetime as dt

URL = "https://open.assembly.go.kr/portal/openapi/nekcaiymatialqlxr?Type=json&pIndex=1&pSize=10&UNIT_CD=100022"
UA = {"User-Agent": "evidence-mining-agent/0.1"}  # without a UA the API returns 400
HERE = pathlib.Path(__file__).resolve().parent
STATE = HERE / "agenda_state.json"
BUDGET_RE = re.compile(r"^(\d+)\.\s*2027년도\s*예산안")


def rows_from(d):
    return [r for b in d.get("nekcaiymatialqlxr", []) if "row" in b for r in b["row"]]


def snapshot(rows, since="2026-11-27"):
    """{meeting date + title: (time, agenda text)} for meetings on or after `since`."""
    out = {}
    for r in rows:
        if (r.get("MEETTING_DATE") or "") >= since:
            key = f"{r.get('MEETTING_DATE')} {r.get('TITLE')}"
            conts = re.sub(r"<br\s*/?>", "\n", r.get("CONTS") or "").strip()
            out[key] = [r.get("MEETTING_TIME"), conts]
    return out


def numbered(c):
    return [l.strip() for l in (c or "").split("\n") if re.match(r"^\d+\.", l.strip())]


def describe(c):
    """Numbered-item count, the 2027 budget line (if any) and the first agenda line."""
    items = numbered(c)
    budget = next((l for l in items if BUDGET_RE.match(l)), None)
    out = f"items={len(items)} budget_item={BUDGET_RE.match(budget).group(1) if budget else 'none'}"
    if budget:
        out += f' budget_line="{budget}"'
    if items:
        out += f' first="{items[0]}"'
    return out


def changes(old, new):
    msgs = []
    for k, (t, c) in sorted(new.items()):
        if k not in old:
            msgs.append(f"new meeting {k} {t} {describe(c)}")
        elif old[k] != [t, c]:
            msgs.append(f"changed {k} time {old[k][0]}->{t} items {len(numbered(old[k][1]))}->{describe(c)}")
    for k in sorted(old):
        if k not in new:
            msgs.append(f"removed {k} (was {old[k][0]})")
    return msgs


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # CHANGE lines hold Korean; cp1252 would crash after the state was saved
    req = urllib.request.Request(URL, headers=UA)
    raw = urllib.request.urlopen(req, timeout=45).read()
    d = json.loads(raw.decode("utf-8"))
    new = snapshot(rows_from(d))
    old = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else None
    stamp = f"{dt.datetime.now(dt.timezone.utc):%FT%TZ}"
    tag = stamp.replace(":", "")
    last_raw, last_txt = HERE / "agenda_raw_last.json", HERE / "agenda_raw_last.txt"
    if old is None:
        STATE.write_text(json.dumps(new, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{stamp} BASELINE {len(new)} meetings")
    else:
        msgs = changes(old, new)
        if msgs:
            if last_raw.exists():
                last_raw.replace(HERE / f"agenda_raw_before_{tag}.json")
            if last_txt.exists():
                last_txt.replace(HERE / f"agenda_raw_before_{tag}.txt")
            (HERE / f"agenda_raw_{tag}.json").write_bytes(raw)
            (HERE / f"agenda_change_{tag}.json").write_text(
                json.dumps(new, ensure_ascii=False, indent=1), encoding="utf-8")
            STATE.write_text(json.dumps(new, ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"{stamp} CHANGE " + " | ".join(msgs))
        else:
            print(f"{stamp} SAME")
    last_raw.write_bytes(raw)
    last_txt.write_text(f"retrieved {stamp} {URL}\n", encoding="utf-8")


if __name__ == "__main__":
    main()
