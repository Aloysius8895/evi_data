"""Build FOMC dissent table from federalreserve.gov statement text files (2019-2026).
Usage: python -I dissent_table.py <statements_dir> <out_csv>"""
import sys, re, os, csv, glob
sys.stdout.reconfigure(encoding="utf-8")
d, out = sys.argv[1], sys.argv[2]
UNSCHEDULED = {"20200303", "20200315"}
ROSTER_2026_NEWFMT = ["Kevin Warsh","John C. Williams","Michael S. Barr","Michelle W. Bowman","Lisa D. Cook",
  "Beth M. Hammack","Philip N. Jefferson","Neel Kashkari","Lorie K. Logan","Anna Paulson","Jerome H. Powell","Christopher J. Waller"]
NAME = re.compile(r"([A-Z][a-z]+(?: [A-Z]\.)?(?: [A-Z][a-z]+)?(?: [A-Z]\.)? [A-Z][A-Za-z\-']+)")
UNIVERSE = set(ROSTER_2026_NEWFMT) | {"Stephen I. Miran","Loretta J. Mester","James Bullard","Esther L. George","Eric S. Rosengren","Robert S. Kaplan"}
for f in sorted(glob.glob(os.path.join(d, "monetary*a.txt"))):
    t0 = re.sub(r"\s+", " ", open(f, encoding="utf-8").read())
    m0 = re.search(r"Voting for (?:the|this) (?:FOMC )?monetary policy action were:? (.*?)\.(?: Voting| Implementation| For media| Last Update)", t0)
    if m0:
        for x in m0.group(1).split("; "):
            x = re.sub(r"^and ", "", x.strip()); x = re.sub(r",? (Chairman|Vice Chairman|Chair|Vice Chair)$", "", x)
            UNIVERSE.add(x)
rows = []
for f in sorted(glob.glob(os.path.join(d, "monetary*a.txt"))):
    date = re.search(r"monetary(\d{8})a", f).group(1)
    t = open(f, encoding="utf-8").read()
    t = re.sub(r"\s+", " ", t)
    m_for = re.search(r"Voting for (?:the|this) (?:FOMC )?monetary policy action were:? (.*?)\.(?: Voting| [A-Z][a-z]+ [A-Z]?\.? ?[A-Z][a-z]+ voted as| For media| Implementation Note| Last Update|$)", t)
    m_vote = re.search(r"by a (\d+) [–—-] (\d+) vote", t)
    m_ag = re.search(r"Voting against (?:this|the) (?:monetary policy )?action (?:was|were):? (.*?)(?: For media| [A-Z][a-z]+ [A-Z]\. [A-Z][a-z]+ voted as an alternate| Implementation Note|$)", t)
    if not m_for and not m_vote:
        continue  # not a policy statement with a vote
    against_txt = m_ag.group(1) if m_ag else ""
    against_txt = re.split(r"\. (?:Absent and not voting|(?:[A-Z][a-z]+ )+(?:[A-Z]\. )?[A-Z][a-z]+ (?:voted|was absent|did not))", against_txt)[0]
    # dissenters: names appearing before each 'who'
    dissenters = sorted({n for n in UNIVERSE if n in against_txt}, key=against_txt.index)
    if m_for:
        voters_for = [re.sub(r", (Chair|Vice Chair)$", "", x.strip()).replace("and ", "", 1) if x.strip().startswith("and ") else re.sub(r", (Chair|Vice Chair)$", "", x.strip()) for x in re.split(r"; ", m_for.group(1))]
        voters_for = [re.sub(r",? (Chairman|Vice Chairman|Chair|Vice Chair)$", "", re.sub(r"^and ", "", v.strip())).strip() for v in voters_for]
        voters = voters_for + dissenters
        fmt = "named"
    else:
        voters = ROSTER_2026_NEWFMT; fmt = "tally_only"
    lower = "lower" in against_txt; raise_ = "raise" in against_txt; maintain = "maintain" in against_txt
    rows.append(dict(date=date, scheduled=date not in UNSCHEDULED, format=fmt,
        tally=(f"{m_vote.group(1)}-{m_vote.group(2)}" if m_vote else f"{len(voters)-len(dissenters)}-{len(dissenters)}"),
        n_dissent=len(dissenters), dissenters="|".join(dissenters), voters="|".join(voters),
        dissent_pref=";".join(k for k,v in [("lower",lower),("raise",raise_),("maintain",maintain)] if v)))
with open(out, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
for r in rows: print(r["date"], r["scheduled"], r["tally"], r["n_dissent"], r["dissenters"], r["dissent_pref"], len(r["voters"].split("|")))
