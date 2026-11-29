"""Fast-submit note for 0xa0dc997ab509a48819f3920c4d35f010e8bd17c8 (Calgary 2027 tax increase <= 10.0%).

No network calls: calgary.ca terms ban robots, so a person reads the release by hand and passes the values in.

Usage (python -I, from any directory):
  python -I fill.py --pct 9.8 --vote-time 2026-12-03T23:40:00Z --published 2026-12-04T00:30:00Z \
      --url https://newsroom.calgary.ca/... --title "Council approves 2027-2030 Budget ..." \
      --quote "<sentence from the release that holds the existing-properties figure>" \
      --figure existing [--vote 10-5] [--typical 10.3]
  python -I fill.py --test     past example: 2026 adjustment budget (City release 2025-12-03 17:34 MST, 1.6 per cent)

Criteria (verbatim terms): Yes if Council "formally approves a 2027 municipal property tax revenue increase from
existing properties of 10.0% or less, as confirmed by the City of Calgary's official budget release, strictly after
2026-11-27T16:41:17.164Z and at or before 2026-12-11T07:00:00.000Z"; No if "an increase greater than 10.0%".
Which figure counts: the city-wide "tax revenue increase for existing properties" in the City's release (2026 release
wording: "the tax revenue increase for existing properties was reduced from the proposed 3.6 per cent to 1.6 per
cent"). NOT the typical-residential bill change (differs because of the 0.25% non-res -> res shift from 2027), NOT a
media rounding (Global wrote 1.64% for 2026), NOT a mid-debate running tally, NOT the April tax-rate bylaw figure.
--pct is compared exactly as stated: 10.0 and 10.00 -> Yes; 10.04 -> No.
Never submits. Prints the commands for the main session.
"""
import argparse
import datetime as dt
import decimal
import pathlib
import re
import sys
import urllib.parse

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]                      # dephi_agent/
Z = dt.timezone.utc
MST = dt.timezone(dt.timedelta(hours=-7), "MST")   # Calgary in Dec (no DST)
MARKET = "0xa0dc997ab509a48819f3920c4d35f010e8bd17c8"
SHORT = "calgary-tax"
THRESHOLD = decimal.Decimal("10.0")
LIVE = dict(win_start="2026-11-27T16:41:17.164Z", win_end="2026-12-11T07:00:00.000Z", cutoff="2026-12-10T07:00:00Z",
            tax_year="2027", proposed="15", budget_name="2027-2030 Budget")
TEST = dict(win_start="2025-11-24T00:00:00.000Z", win_end="2025-12-31T23:59:59.000Z", cutoff="2025-12-31T23:59:59Z",
            tax_year="2026", proposed="3.6", budget_name="2026 Budget")
TEST_ARGS = dict(
    pct="1.6", vote_time="2025-12-04T00:34:00Z", published="2025-12-04T00:34:28Z", vote=None, typical="1.6",
    url="https://newsroom.calgary.ca/council-approves-2026-budget-focused-on-affordability-and-priorities/",
    title="Council approves 2026 Budget focused on affordability and priorities", figure="existing",
    source_name="City of Calgary newsroom",
    quote="As a result, the tax revenue increase for existing properties was reduced from the proposed 3.6 per cent "
          "to 1.6 per cent for 2026.")
# (Test vote time = the release time: the 2025 vote minute was not read; 2025-12-03 17:34 MST = 2025-12-04 00:34 UTC.)
BANNED = re.compile(r"\b(judge|reviewer|forecaster|clearly|obviously|definitely|certainly|strongly|undeniabl\w*|"
                    r"must|should|confirms?|proves?|guarantee\w*|likely)\b", re.I)
OFFICIAL_HOSTS = ("calgary.ca", "newsroom.calgary.ca", "pub-calgary.escribemeetings.com", "data.calgary.ca")
MAX_CHARS = 2500


def ts(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(Z)


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def decide(pct):
    """pct: the stated existing-properties figure as text. Returns ('YES'|'NO', comparison sign)."""
    p = decimal.Decimal(pct)
    return ("YES", "<=") if p <= THRESHOLD else ("NO", ">")


def check_inputs(a, cfg):
    """Return (blocking problems, warnings)."""
    bad, warn = [], []
    if a.figure != "existing":
        bad.append(f"--figure {a.figure}: only the city-wide 'tax revenue increase for existing properties' counts")
    try:
        decimal.Decimal(a.pct)
    except decimal.InvalidOperation:
        bad.append(f"--pct {a.pct!r} is not a number")
        return bad, warn
    if not re.search(r"existing\s+propert", a.quote, re.I):
        bad.append("quote does not contain 'existing propert...': pass the sentence that names the criteria figure")
    num = re.escape(a.pct.rstrip("0").rstrip(".") if "." in a.pct else a.pct)
    if not re.search(rf"(?<![\d.]){num}(?:\.0+|0*)(?![\d])\s*(per\s*cent|%)", a.quote, re.I):
        bad.append(f"quote does not contain {a.pct} per cent / %: --pct must be the number in the quote")
    vt, pt = ts(a.vote_time), ts(a.published)
    if not (ts(cfg["win_start"]) < vt <= ts(cfg["win_end"])):
        bad.append(f"vote {iso(vt)} outside window ({cfg['win_start']}, {cfg['win_end']}]")
    if pt > ts(cfg["cutoff"]):
        bad.append(f"published {iso(pt)} after evidence cutoff {cfg['cutoff']}")
    if pt < vt:
        warn.append(f"published {iso(pt)} is before the vote {iso(vt)}; check both times")
    host = urllib.parse.urlparse(a.url).hostname or ""
    if not any(host == h or host.endswith("." + h) for h in OFFICIAL_HOSTS):
        warn.append(f"{host} is not a City of Calgary host; the criteria name the City's official budget release")
    if abs(decimal.Decimal(a.pct) - THRESHOLD) <= decimal.Decimal("0.1"):
        warn.append("within 0.1 pp of 10.0: compare with the City's exact wording before sending")
    if "running" in a.quote.lower() or "so far" in a.quote.lower():
        warn.append("quote reads like a mid-debate tally; only the final approval counts")
    return bad, warn


def build_note(a, cfg):
    side, cmp = decide(a.pct)
    vt, pt = ts(a.vote_time), ts(a.published)
    p, prop = decimal.Decimal(a.pct), decimal.Decimal(cfg["proposed"])
    typical = (f"; the release separately gives {a.typical} per cent for the typical residential property, which is "
               f"not the criteria figure") if a.typical else ""
    fill = dict(vote_local=vt.astimezone(MST).strftime("%Y-%m-%d %H:%M"), vote_utc=vt.strftime("%Y-%m-%d %H:%M"),
                budget_name=cfg["budget_name"], vote_clause=f" by a vote of {a.vote}" if a.vote else "",
                release_title=a.title, release_utc=pt.strftime("%Y-%m-%d %H:%M"), tax_year=cfg["tax_year"],
                pct_str=a.pct, proposed_str=cfg["proposed"], source_name=a.source_name, url=a.url,
                quote=a.quote.replace('"', "'"), win_start=cfg["win_start"], win_end=cfg["win_end"],
                typical_clause=typical, cmp=cmp, side="Yes" if side == "YES" else "No", delta=f"{p - prop:+}")
    template = (HERE / "note_template.txt").read_text(encoding="utf-8")
    note = template.format(**fill)
    problems = []
    if len(note) > MAX_CHARS:
        problems.append(f"{len(note)} chars > {MAX_CHARS}")
    if re.search(r"\{[a-z_0-9]+\}", note):
        problems.append("unfilled placeholder")
    words = sorted({m.group(0).lower() for m in BANNED.finditer(template)})
    if words:
        problems.append("template words to remove: " + ", ".join(words))
    return side, note, problems


def commands(note_path, link, published):
    p = "DELPHI_AGENT_ID=chill-miner-2"
    return "\n".join([
        f'cd "{ROOT / "gensyn-delphi-skills"}"',
        f"{p} npm run evidence -- entry-state --market {MARKET}",
        f"{p} python -I ../scripts/freshness_check.py --market {MARKET} --published {published} "
        f"--live-pot <judgementPotRemainingBaseUnits/1e6 from entry-state>",
        f"{p} npm run evidence -- list --market {MARKET}",
        f"{p} npm run evidence -- limits",
        f'{p} npm run evidence -- claim --market {MARKET} --note "City release: approved 2027 existing-properties tax increase"',
        f'{p} npm run evidence -- submit --market {MARKET} --note-file "{note_path}" --link "{link}"',
        f"{p} npm run evidence -- result --id <id from submit> --wait",
    ])


def parse(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--pct", help="approved existing-properties increase exactly as the release states it, e.g. 9.8")
    ap.add_argument("--vote-time", help="final approval vote time, ISO UTC with Z")
    ap.add_argument("--published", help="release publication time, ISO UTC with Z (default: --vote-time)")
    ap.add_argument("--url", help="the one link: the City release (or minutes)")
    ap.add_argument("--title", default="", help="release headline")
    ap.add_argument("--quote", default="", help="verbatim sentence holding the existing-properties figure")
    ap.add_argument("--figure", choices=["existing", "typical-residential", "media", "running-tally"],
                    help="which figure --pct is; only 'existing' is accepted")
    ap.add_argument("--vote", help="final vote count, e.g. 10-5 (optional)")
    ap.add_argument("--typical", help="typical-residential % from the same release (optional, context only)")
    ap.add_argument("--source-name", default="City of Calgary newsroom")
    a = ap.parse_args(argv)
    if a.test:
        for k, v in TEST_ARGS.items():
            setattr(a, k, v)
    missing = [n for n in ("pct", "vote_time", "url", "quote", "figure") if not getattr(a, n)]
    if missing:
        ap.error("missing: " + ", ".join("--" + m.replace("_", "-") for m in missing))
    a.published = a.published or a.vote_time
    return a


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    a = parse(sys.argv[1:] if argv is None else argv)
    cfg = TEST if a.test else LIVE
    now = dt.datetime.now(Z).replace(microsecond=0)
    if not a.test and now >= ts(cfg["cutoff"]):
        print(f"NO SEND evidence cutoff {cfg['cutoff']} has passed (now {iso(now)})")
        return 1
    bad, warn = check_inputs(a, cfg)
    if bad:
        print("NO SEND input check failed:\n  - " + "\n  - ".join(bad))
        return 1
    side, note, problems = build_note(a, cfg)
    out = (HERE / "test_note_final.txt" if a.test
           else ROOT / "submissions" / f"{now:%Y%m%d}_{SHORT}" / "note_final.txt")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(note, encoding="utf-8")
    if problems:
        print(f"NO SEND note failed checks ({'; '.join(problems)}); draft at {out}")
        return 1
    print(f"SEND {side}" + ("  [TEST MODE: past budget, do not submit]" if a.test else ""))
    print(f"figure: {a.pct}% {decide(a.pct)[1]} 10.0% (existing-properties revenue increase, City release)")
    print(f"vote {iso(ts(a.vote_time))}  published {iso(ts(a.published))}  link {a.url}")
    for w in warn:
        print(f"WARNING {w}")
    print(f"note: {out} ({len(note)} chars)")
    print(commands(out, a.url, iso(ts(a.published))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
