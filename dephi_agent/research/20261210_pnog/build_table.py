# Merge the DIP-derived tables into one CSV (research copy + slim attachment copy).
# Inputs (all in sources/dip_afg/, produced 2026-11-26 from DIP API + Beschlussempfehlung PDFs):
#   afg_be_list.json   [Drs, pdf_url, [vorgang ids]]
#   hearing_gap.csv    hearing dates, committee final session, BT 2nd/3rd reading, gap in sitting weeks
#   br_gap.csv         BT vote vs Bundesrat 2nd passage (Art. 77 GG)
# Run: python -I build_table.py sources/dip_afg <research_csv> [<attachment_csv>]
import csv, json, sys, datetime as dt, os
from collections import Counter

src, out = sys.argv[1], sys.argv[2]
lst = {d: (u, v) for d, u, v in json.load(open(os.path.join(src, "afg_be_list.json")))}
hg = {r["drs"]: r for r in csv.DictReader(open(os.path.join(src, "hearing_gap.csv"), encoding="utf-8"))}
brg = {}
for r in csv.DictReader(open(os.path.join(src, "br_gap.csv"), encoding="utf-8")):
    brg.setdefault(r["be"], []).append(r)

# Final committee sessions the regex in hearing_gap.py missed (sentence read by hand in the report PDF):
FIN_OVERRIDE = {
    "20/12149": ("2024-07-03", 'report: "Der Ausschuss hat in seiner 115. Sitzung am 3. Juli seine Beratungen fortgesetzt und abgeschlossen." (year 2024 from context)'),
    "21/4991": ("2026-03-25", 'report: "in seiner 36. Sitzung am 25. März 2026 seine Beratungen ... fortgesetzt und ... abgeschlossen"'),
}
REMARK = {
    "20/1353": "plenary vote held 2022-04-07; bill rejected in 2nd reading (no 3rd reading)",
    "21/4527": "listed for 'Fortsetzung und Abschluss der Beratung' on 25.02.2026 (29. Sitzung) but taken off at the meeting; concluded 04.03.2026, voted 06.03.2026 as Zusatzpunkt",
    "21/6076": "voted as Zusatzpunkt",
    "21/9225": "committee concluded 11.11.2026; no plenary vote yet (DIP)",
}
rows = []
for drs, r in hg.items():
    b = brg.get(drs, [])
    title = next((x["titel"] for x in b if x["bt_vote"]), b[0]["titel"] if b else "")
    vids = ";".join(lst[drs][1])
    br2 = min((x["br_2nd"] for x in b if x["br_2nd"] and x["bt_vote"]), default="")
    fin = r["committee_final"].split(";")[-1] if r["committee_final"] else ""
    remark = REMARK.get(drs, "")
    if drs in FIN_OVERRIDE:
        fin, why = FIN_OVERRIDE[drs]; remark = (remark + "; " if remark else "") + "final session from " + why
    if not r["vote_2_3"] and drs not in REMARK:
        continue  # no plenary vote and nothing to say (e.g. treaty/IGV bill voted elsewhere)
    vote = dt.date.fromisoformat(r["vote_2_3"]) if r["vote_2_3"] else None
    rows.append({
        "beschlussempfehlung": "BT-Drs. " + drs, "law": title, "dip_vorgang_id": vids, "pdf": lst[drs][0],
        "last_public_hearing": r["last_hearing"], "committee_final_session": fin,
        "plenary_vote_date": r["vote_2_3"],
        "days_committee_final_to_vote": (vote - dt.date.fromisoformat(fin)).days if (fin and vote) else "",
        "sitting_weeks_hearing_to_vote": r["gap_sitting_weeks"],
        "bundesrat_2nd_passage": br2,
        "days_vote_to_bundesrat": (dt.date.fromisoformat(br2) - vote).days if (br2 and vote) else "",
        "remark": remark,
    })
rows.sort(key=lambda x: x["plenary_vote_date"] or "9999")
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
if len(sys.argv) > 3:
    with open(sys.argv[3], "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["committee_report_BT_Drs", "law", "dip_vorgang_id", "report_pdf", "final_committee_session_per_report",
                    "plenary_vote_date", "days_between", "remark"])
        for r in rows:
            w.writerow([r["beschlussempfehlung"], r["law"], r["dip_vorgang_id"], r["pdf"], r["committee_final_session"],
                        r["plenary_vote_date"], r["days_committee_final_to_vote"], r["remark"]])
voted = [r for r in rows if r["plenary_vote_date"]]
fin_d = [r["days_committee_final_to_vote"] for r in voted if r["days_committee_final_to_vote"] != ""]
print("rows:", len(rows), "voted:", len(voted), "voted with final session:", len(fin_d))
print("committee final -> vote days:", sorted(Counter(fin_d).items()))
gaps = [float(r["sitting_weeks_hearing_to_vote"]) for r in voted if r["sitting_weeks_hearing_to_vote"]]
print("hearing -> vote sitting weeks:", sorted(Counter(gaps).items()), "n=", len(gaps))
print("vote -> Bundesrat days:", sorted(r["days_vote_to_bundesrat"] for r in voted if r["days_vote_to_bundesrat"] != ""))
