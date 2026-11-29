"""Classify each (dissenter at meeting N -> meeting N+1) pair by whether the Committee's N+1 rate decision
matched the rate action the dissenter preferred at N. Classification rules are written per pair below,
from the 'Voting against' sentence at N and the decision sentence at N+1 (federalreserve.gov statements).
Usage: python -I classify.py persistence.csv out.csv"""
import csv, sys
sys.stdout.reconfigure(encoding="utf-8")
# (meeting_N, surname) -> (preferred action at N, decision at N+1, class)
R = {
 ("20190619","Bullard"):("cut 25bp (to 2-2.25%)","cut to 2-2.25%","adopted"),
 ("20190731","Rosengren"):("hold at 2.25-2.5%","cut to 1.75-2%","not_adopted"),
 ("20190731","George"):("hold at 2.25-2.5%","cut to 1.75-2%","not_adopted"),
 ("20190918","Rosengren"):("hold at 2-2.25%","cut to 1.5-1.75%","not_adopted"),
 ("20190918","George"):("hold at 2-2.25%","cut to 1.5-1.75%","not_adopted"),
 ("20190918","Bullard"):("cut to 1.5-1.75%","cut to 1.5-1.75%","adopted"),
 ("20191030","Rosengren"):("hold at 1.75-2%","hold at 1.5-1.75%","adopted"),
 ("20191030","George"):("hold at 1.75-2%","hold at 1.5-1.75%","adopted"),
 ("20200916","Kaplan"):("guidance wording (rate held)","guidance unchanged","non_rate"),
 ("20220316","Bullard"):("raise 50bp","raise 50bp (to 0.75-1%)","adopted"),
 ("20220615","George"):("raise 50bp instead of 75bp","raise 75bp (to 2.25-2.5%)","not_adopted"),
 ("20240918","Bowman"):("cut 25bp instead of 50bp","cut 25bp","adopted"),
 ("20250319","Waller"):("balance-sheet runoff pace (rate held)","hold","non_rate"),
 ("20250730","Waller"):("cut 25bp","cut 25bp","adopted"),
 ("20250730","Bowman"):("cut 25bp","cut 25bp","adopted"),
 ("20250917","Miran"):("cut 50bp","cut 25bp","not_adopted"),
 ("20251029","Schmid"):("hold","cut 25bp","not_adopted"),
 ("20251029","Miran"):("cut 50bp","cut 25bp","not_adopted"),
 ("20251210","Miran"):("cut 50bp","hold","not_adopted"),
 ("20260128","Waller"):("cut 25bp","hold","not_adopted"),
 ("20260128","Miran"):("cut 25bp","hold","not_adopted"),
 ("20260318","Miran"):("cut 25bp","hold","not_adopted"),
 ("20260429","Hammack"):("no easing bias in statement (rate held)","hold","non_rate"),
 ("20260429","Logan"):("no easing bias in statement (rate held)","hold","non_rate"),
 ("20260429","Kashkari"):("no easing bias in statement (rate held)","hold","non_rate"),
 ("20260729","Hammack"):("raise 25bp","raise 25bp","adopted"),
 ("20260729","Logan"):("raise 25bp","raise 25bp","adopted"),
 ("20260729","Kashkari"):("raise 25bp","raise 25bp","adopted"),
}
U = "https://www.federalreserve.gov/newsevents/pressreleases/monetary{}a.htm"
rows = [r for r in csv.DictReader(open(sys.argv[1], encoding="utf-8")) if r["voter_at_N1"] == "True"]
out = []
for r in rows:
    k = (r["meeting_N"], r["dissenter"].split()[-1]); p, dN1, c = R[k]
    out.append(dict(meeting_N=r["meeting_N"], dissenter=r["dissenter"], preferred_at_N=p, meeting_N1=r["meeting_N1"],
        decision_at_N1=dN1, preference_adopted_at_N1=c, dissented_again_at_N1=r["dissented_N1"],
        source_N=U.format(r["meeting_N"]), source_N1=U.format(r["meeting_N1"])))
with open(sys.argv[2], "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
from collections import Counter
c = Counter((o["preference_adopted_at_N1"], o["dissented_again_at_N1"]) for o in out)
for cls in ("adopted", "not_adopted", "non_rate"):
    n = c[(cls,"True")] + c[(cls,"False")]; print(f"{cls}: {c[(cls,'True')]}/{n} dissented again")
