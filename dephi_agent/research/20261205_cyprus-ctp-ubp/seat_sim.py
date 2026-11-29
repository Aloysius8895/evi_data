"""District D'Hondt seat simulation for the 6 Dec 2026 TRNC Assembly election.

Inputs (all from YSK primary records, saved in sources/):
- 2022 district party vote totals: YSK "Ulke bazinda secim sonuclari" + district YSK 39C tables
  (secim_sonuclari_ocak_2022_v2-2.zip on ysk.gov.ct.tr).
- 2026 seats per district: YSK Duyuru No 8 (10 Oct 2026).
Method: ratio (proportional) swing of each party's 2022 district share to a 2026 national target,
renormalised per district; district vote units scaled by 2026 seats/2022 seats; 5% national
threshold on vote units; D'Hondt per district.
Run: python -I seat_sim.py
"""
import sys, csv, os

sys.stdout.reconfigure(encoding="utf-8")

PARTIES = ["UBP", "CTP", "DP", "TKP", "BY", "YDP", "HP", "TDP", "IND"]
# 2022 vote units by district (YSK national table; columns verified against district 39C tables)
V22 = {
    "Lefkosa":    [649407, 526137, 122059, 26370, 32865, 105715, 111188, 72952, 282],
    "Gazimagusa": [526485, 423685,  99699, 20719, 25643,  86042,  88983, 58102, 313],
    "Girne":      [443902, 357744,  83439, 17341, 21319,  72530,  75669, 50684, 0],
    "Guzelyurt":  [122736,  97685,  22247,  4581,  5701,  19542,  19688, 12948, 0],
    "Iskele":     [201703, 161885,  37394,  7603,  9651,  32556,  33454, 21904, 215],
    "Lefke":      [ 81535,  64972,  14820,  3012,  3907,  13062,  13281,  8628, 0],
}
SEATS22 = {"Lefkosa": 16, "Gazimagusa": 13, "Girne": 11, "Guzelyurt": 3, "Iskele": 5, "Lefke": 2}
SEATS26 = {"Lefkosa": 16, "Gazimagusa": 12, "Girne": 12, "Guzelyurt": 3, "Iskele": 5, "Lefke": 2}


def dhondt(votes, seats):
    alloc = {p: 0 for p in votes}
    for _ in range(seats):
        p = max(votes, key=lambda q: (votes[q] / (alloc[q] + 1), votes[q]))
        alloc[p] += 1
    return alloc


def simulate(target, seats=SEATS26, swing=True, force_in=None):
    """target: dict party -> national share (any scale). Parties absent from 2022 get a flat share."""
    tot22 = {p: sum(V22[d][i] for d in V22) for i, p in enumerate(PARTIES)}
    grand22 = sum(tot22.values())
    nat22 = {p: tot22[p] / grand22 for p in PARTIES}
    tsum = sum(target.values())
    tgt = {p: v / tsum for p, v in target.items()}
    dist_votes = {}
    for d in V22:
        d_tot = sum(V22[d])
        share = {}
        for p, t in tgt.items():
            if p in PARTIES and nat22[p] > 0 and swing:
                share[p] = V22[d][PARTIES.index(p)] / d_tot * t / nat22[p]
            else:
                share[p] = t
        s = sum(share.values())
        units = d_tot * seats[d] / SEATS22[d]
        dist_votes[d] = {p: share[p] / s * units for p in share}
    nat = {p: sum(dist_votes[d][p] for d in dist_votes) for p in tgt}
    g = sum(nat.values())
    passed = [p for p in tgt if nat[p] / g >= 0.05 or (force_in and p in force_in)]
    res = {p: 0 for p in tgt}
    per_d = {}
    for d in dist_votes:
        a = dhondt({p: dist_votes[d][p] for p in passed}, seats[d])
        per_d[d] = a
        for p in a:
            res[p] += a[p]
    return res, per_d, {p: nat[p] / g for p in tgt}


def check_2022():
    target = {p: sum(V22[d][i] for d in V22) for i, p in enumerate(PARTIES)}
    res, per_d, _ = simulate(target, seats=SEATS22)
    return res, per_d


if __name__ == "__main__":
    out_rows = []
    res, per_d = check_2022()
    print("2022 reproduction (actual: UBP 24, CTP 18, DP 3, HP 3, YDP 2):", {k: v for k, v in res.items() if v})
    for d, a in per_d.items():
        print("  ", d, {k: v for k, v in a.items() if v})

    gez = {"CTP": 38.8, "UBP": 36.4, "YDP": 9.2, "DP": 5.4, "TDP": 5.2, "HP": 4.2, "TAM": 0.5, "BY": 0.3}
    res, per_d, nat = simulate(gez)
    print("\nGezici 12-17 Nov 2026 shares, 2026 seats:", {k: v for k, v in res.items() if v})
    print("   national vote-unit shares:", {k: round(v * 100, 2) for k, v in nat.items()})
    for d, a in per_d.items():
        print("  ", d, {k: v for k, v in a.items() if v})
    out_rows.append(["Gezici_12-17Nov", 2.4, res["CTP"], res["UBP"], res["YDP"], res["DP"], res["TDP"], res["HP"]])

    # margin sweep: keep the other parties at Gezici levels, move CTP-UBP lead within their 75.2 combined
    print("\nLead sweep (others at Gezici levels; threshold applied):")
    print(" lead  CTP UBP YDP DP TDP HP  result")
    for lead10 in range(-40, 81, 5):
        lead = lead10 / 10
        t = dict(gez)
        t["CTP"] = (75.2 + lead) / 2
        t["UBP"] = (75.2 - lead) / 2
        r, _, _ = simulate(t)
        verdict = "YES" if r["CTP"] > r["UBP"] else ("TIE->NO" if r["CTP"] == r["UBP"] else "NO")
        print(f" {lead:+.1f}  {r['CTP']:3d} {r['UBP']:3d} {r['YDP']:3d} {r['DP']:2d} {r['TDP']:3d} {r['HP']:2d}  {verdict}")
        out_rows.append([f"sweep_lead_{lead:+.1f}", lead, r["CTP"], r["UBP"], r["YDP"], r["DP"], r["TDP"], r["HP"]])

    # threshold variants at Gezici lead (2.4) and at +1.0
    print("\nThreshold variants:")
    for lead in (1.0, 2.4):
        for label, adj in [("DP,TDP out (4.9 each)", {"DP": 4.9, "TDP": 4.9}),
                           ("DP,TDP,HP all in (5.5)", {"DP": 5.5, "TDP": 5.5, "HP": 5.5}),
                           ("only YDP passes", {"DP": 4.5, "TDP": 4.5, "HP": 4.0})]:
            t = dict(gez); t.update(adj)
            rest = sum(v for k, v in t.items() if k not in ("CTP", "UBP"))
            t["CTP"] = (100 - rest + lead) / 2
            t["UBP"] = (100 - rest - lead) / 2
            r, _, nat = simulate(t)
            print(f"  lead {lead:+.1f} {label}: CTP {r['CTP']} UBP {r['UBP']} | " +
                  ", ".join(f"{k} {v}" for k, v in r.items() if v and k not in ('CTP', 'UBP')))
            out_rows.append([f"thr_{label}_lead{lead}", lead, r["CTP"], r["UBP"], r["YDP"], r["DP"], r["TDP"], r["HP"]])

    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "seat_sim_output.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["scenario", "ctp_minus_ubp_pts", "CTP", "UBP", "YDP", "DP", "TDP", "HP"])
        w.writerows(out_rows)


# ---------------------------------------------------------------------------
# Variant B: CTP-vs-UBP geography taken from the 19 Oct 2025 presidential result
# (YSK 39A district tables: Erhurman (CTP) vs Tatar valid votes), other parties keep
# 2022 geography. National lead is defined on VOTERS (as polls measure), weights =
# 2025 valid ballots per district; vote units = voter share x voters x district seats.
E25 = {  # district: (valid ballots, Erhurman, Tatar)
    "Lefkosa": (45386, 31260, 13538), "Gazimagusa": (33724, 20057, 13089),
    "Girne": (30969, 19523, 11105), "Guzelyurt": (10013, 6223, 3623),
    "Iskele": (13840, 7031, 6569), "Lefke": (4907, 3043, 1790),
}
import math


def simulate_b(target, lead_pts):
    others = {p: v for p, v in target.items() if p not in ("CTP", "UBP")}
    big = 100 - sum(others.values())
    tot22 = {p: sum(V22[d][i] for d in V22) for i, p in enumerate(PARTIES)}
    nat22 = {p: tot22[p] / sum(tot22.values()) for p in PARTIES}
    W = {d: E25[d][0] for d in E25}
    Wsum = sum(W.values())
    # other parties: ratio swing of 2022 district shares, scaled to hit voter-weighted national target
    osh = {}
    for p, t in others.items():
        if p in PARTIES and nat22[p] > 0:
            raw = {d: V22[d][PARTIES.index(p)] / sum(V22[d]) for d in V22}
            k = t / 100 / (sum(raw[d] * W[d] for d in V22) / Wsum)
            osh[p] = {d: raw[d] * k for d in V22}
        else:
            osh[p] = {d: t / 100 for d in V22}
    rest = {d: 1 - sum(osh[p][d] for p in osh) for d in V22}
    nat_e = sum(E25[d][1] for d in E25) / sum(E25[d][1] + E25[d][2] for d in E25)
    dev = {d: math.log(E25[d][1] / E25[d][2]) - math.log(nat_e / (1 - nat_e)) for d in E25}
    target_ctp = (big + lead_pts) / 2 / 100

    def nat_ctp(c):
        return sum(rest[d] / (1 + math.exp(-(c + dev[d]))) * W[d] for d in V22) / Wsum

    lo, hi = -5, 5
    for _ in range(80):
        mid = (lo + hi) / 2
        if nat_ctp(mid) < target_ctp:
            lo = mid
        else:
            hi = mid
    c = (lo + hi) / 2
    share = {}
    for d in V22:
        ctp = rest[d] / (1 + math.exp(-(c + dev[d])))
        share[d] = {"CTP": ctp, "UBP": rest[d] - ctp, **{p: osh[p][d] for p in osh}}
    units = {d: {p: share[d][p] * W[d] * SEATS26[d] for p in share[d]} for d in V22}
    nat = {p: sum(units[d][p] for d in V22) for p in share["Lefkosa"]}
    g = sum(nat.values())
    passed = [p for p in nat if nat[p] / g >= 0.05]
    res = {p: 0 for p in nat}
    per_d = {}
    for d in V22:
        a = dhondt({p: units[d][p] for p in passed}, SEATS26[d])
        per_d[d] = a
        for p in a:
            res[p] += a[p]
    return res, per_d, share


if __name__ == "__main__":
    gez = {"CTP": 38.8, "UBP": 36.4, "YDP": 9.2, "DP": 5.4, "TDP": 5.2, "HP": 4.2, "TAM": 0.5, "BY": 0.3}
    print("\nVariant B (2025 presidential geography for CTP vs UBP):")
    for d in E25:
        v, e, t = E25[d]
        print(f"  {d}: Erhurman {e/v*100:.1f}%  Tatar {t/v*100:.1f}%  lead {(e-t)/v*100:+.1f}")
    rows = []
    for lead10 in range(-20, 81, 5):
        lead = lead10 / 10
        r, per_d, share = simulate_b(gez, lead)
        verdict = "YES" if r["CTP"] > r["UBP"] else ("TIE->NO" if r["CTP"] == r["UBP"] else "NO")
        dl = " ".join(f"{d[:4]} {per_d[d]['CTP']}-{per_d[d]['UBP']}" for d in per_d)
        print(f"  lead {lead:+.1f}: CTP {r['CTP']} UBP {r['UBP']} YDP {r['YDP']} DP {r['DP']} TDP {r['TDP']}  {verdict} | {dl}")
        rows.append([f"B_lead_{lead:+.1f}", lead, r["CTP"], r["UBP"], r["YDP"], r["DP"], r["TDP"], r["HP"]])
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "seat_sim_output.csv"), "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)
