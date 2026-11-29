"""Dissent persistence and December frequency from dissent_table.csv + statement texts.
Usage: python -I persistence.py <dissent_table.csv> <statements_dir> <out_csv>"""
import sys, csv, re, os
sys.stdout.reconfigure(encoding="utf-8")
rows = [r for r in csv.DictReader(open(sys.argv[1], encoding="utf-8")) if r["scheduled"] == "True"]
sd = sys.argv[2]
def action(date):
    t = re.sub(r"\s+", " ", open(os.path.join(sd, f"monetary{date}a.txt"), encoding="utf-8").read())
    m = re.search(r"(?:Committee|FOMC) decided (?:today )?to (raise|lower|maintain|reduce|increase)", t)
    a = m.group(1) if m else "?"
    return {"reduce": "lower", "increase": "raise"}.get(a, a)
for r in rows:
    r["action"] = action(r["date"])
    r["dset"] = set(filter(None, r["dissenters"].split("|"))); r["vset"] = set(r["voters"].split("|"))
out = []
pairs = 0; pairs_any = 0
for a, b in zip(rows, rows[1:]):
    if a["dset"]:
        pairs += 1; pairs_any += bool(b["dset"])
        for d in sorted(a["dset"]):
            out.append(dict(meeting_N=a["date"], action_N=a["action"], dissenter=d, pref_N=a["dissent_pref"],
                            meeting_N1=b["date"], action_N1=b["action"], voter_at_N1=d in b["vset"],
                            dissented_N1=d in b["dset"], any_dissent_N1=bool(b["dset"])))
with open(sys.argv[3], "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
print(f"scheduled meetings: {len(rows)}; with >=1 dissent: {sum(bool(r['dset']) for r in rows)}")
print(f"meeting-level: N had dissent -> N+1 had any dissent: {pairs_any}/{pairs}")
nd = [r for r in rows if not r["dset"]]
nd_next = sum(bool(b["dset"]) for a, b in zip(rows, rows[1:]) if not a["dset"])
print(f"meeting-level: N unanimous -> N+1 had any dissent: {nd_next}/{sum(1 for a in rows[:-1] if not a['dset'])}")
el = [o for o in out if o["voter_at_N1"]]
print(f"individual: dissenter at N still voting at N+1: {len(el)}; dissented again: {sum(o['dissented_N1'] for o in el)}")
for o in out: print(o["meeting_N"], o["dissenter"], o["pref_N"], "->", o["meeting_N1"], o["action_N1"], "voter" if o["voter_at_N1"] else "not-voter", "DISSENT" if o["dissented_N1"] else "-")
print("December meetings:")
for r in rows:
    if r["date"][4:6] == "12": print(r["date"], r["action"], r["tally"], r["dissenters"])
print("action by meeting:", " ".join(f"{r['date']}:{r['action'][0]}{len(r['dset'])}" for r in rows))
