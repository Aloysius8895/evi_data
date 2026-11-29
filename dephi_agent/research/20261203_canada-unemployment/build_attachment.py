"""Build the CSV attachment for the (fallback) note.

Usage: python -I build_attachment.py
Reads  sources/wds_14100287_canada_series_retrieved20261126.json and realtime_changes.csv
Writes ../../submissions/20261126_canada-unemployment/canada_lfs_unrounded_rate_1976_2026.csv
and prints the counts quoted in the note.
"""
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "submissions", "20261126_canada-unemployment",
                   "canada_lfs_unrounded_rate_1976_2026.csv")


def rnd1(x):
    return np.floor(np.asarray(x) * 10 + 0.5 + 1e-9) / 10


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    d = json.load(open(os.path.join(HERE, "sources", "wds_14100287_canada_series_retrieved20261126.json"), encoding="utf-8"))
    S = {}
    for o in d:
        ob = o["object"]
        if isinstance(ob, dict) and ob.get("vectorDataPoint"):
            S[ob["coordinate"][:11]] = pd.Series({p["refPer"][:7]: p["value"] for p in ob["vectorDataPoint"]}, dtype=float)
    df = pd.DataFrame({
        "unemployment_thousands_v2062814": S["1.6.1.1.1.1"],
        "labour_force_thousands_v2062810": S["1.2.1.1.1.1"],
        "published_rate_v2062815": S["1.7.1.1.1.1"],
    })
    df.index.name = "month"
    df["unrounded_rate"] = (100 * df.unemployment_thousands_v2062814 / df.labour_force_thousands_v2062810).round(4)
    df["change_pp"] = df.unrounded_rate.diff().round(4)
    df["gap_to_next_rounding_line_pp"] = (df.published_rate_v2062815 + 0.05 - df.unrounded_rate).round(4)
    nxt = df.published_rate_v2062815.shift(-1)
    df["next_month_published_up_0.1_or_more"] = np.where(nxt.isna(), "", np.where(nxt >= df.published_rate_v2062815 + 0.1 - 1e-9, "1", "0"))
    m = pd.PeriodIndex(df.index, freq="M")
    covid = (m >= pd.Period("2020-03", "M")) & (m <= pd.Period("2021-12", "M"))
    # pair (t, t+1) excluded if either month is in the COVID window
    excl = covid | np.roll(covid, -1)
    df["excluded_covid_pair"] = np.where(excl, "1", "0")
    win = np.where(m <= pd.Period("2019-11", "M"), "1976-2019",
                   np.where(m >= pd.Period("2022-03", "M"), "2022-2026", ""))
    df["analog_window"] = np.where(excl, "", win)
    rt = pd.read_csv(os.path.join(HERE, "realtime_changes.csv")).set_index("ref_month")
    df["first_release_unemployment"] = rt.unemp_cur.reindex(df.index)
    df["first_release_labour_force"] = rt.lf_cur.reindex(df.index)
    df["first_release_unrounded_rate"] = (100 * df.first_release_unemployment / df.first_release_labour_force).round(4)
    df["first_release_published_rate"] = rt.rate_cur_pub.reindex(df.index)
    df["same_release_prev_month_unemployment"] = rt.unemp_prev.reindex(df.index)
    df["same_release_prev_month_labour_force"] = rt.lf_prev.reindex(df.index)
    df["same_release_prev_month_published_rate"] = rt.rate_prev_pub.reindex(df.index)
    df["first_release_change_vs_prev_month_as_shown_pp"] = rt.d_rt.reindex(df.index).round(4)
    df["first_release_date"] = rt.release_date.reindex(df.index)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT)
    print("wrote", os.path.abspath(OUT), len(df), "rows")

    up = df["next_month_published_up_0.1_or_more"]
    for w in ["1976-2019", "2022-2026"]:
        s = df[(df.analog_window == w) & (up != "")]
        for lab, cond in [("gap>=0.075", s.gap_to_next_rounding_line_pp >= 0.075),
                          ("0.025<gap<0.075", (s.gap_to_next_rounding_line_pp > 0.025) & (s.gap_to_next_rounding_line_pp < 0.075)),
                          ("gap<=0.025", s.gap_to_next_rounding_line_pp <= 0.025), ("all", s.gap_to_next_rounding_line_pp > -1)]:
            k = (up[s.index][cond] == "1").sum()
            print(f"{w} {lab}: {k}/{cond.sum()} = {k/cond.sum():.2f}")
    fr = df.dropna(subset=["first_release_change_vs_prev_month_as_shown_pp"])
    fr = fr[fr.index >= "2022-04"]
    print(f"first-release 2022-04..2026-10 changes >= 0.081: {(fr.first_release_change_vs_prev_month_as_shown_pp >= 0.081).sum()}/{len(fr)}")
    # real-time analog: gap of the previous month as shown in the same release
    prev_r = 100 * fr.same_release_prev_month_unemployment / fr.same_release_prev_month_labour_force
    gap = fr.same_release_prev_month_published_rate + 0.05 - prev_r
    up_rt = fr.first_release_published_rate >= fr.same_release_prev_month_published_rate + 0.1 - 1e-9
    print(f"first-release 2022-04..2026-10, prev-month gap >= 0.075: published rate up >= 0.1 in "
          f"{int(up_rt[gap >= 0.075].sum())}/{int((gap >= 0.075).sum())}; all months {int(up_rt.sum())}/{len(fr)}")
    # revision check: previous month as shown vs its own first release
    fr_all = df.dropna(subset=["first_release_unemployment"])
    prev_first = fr_all[["first_release_unemployment", "first_release_labour_force"]].shift(1)
    cmp_ = fr_all.iloc[1:]
    same = ((cmp_.same_release_prev_month_unemployment - prev_first.first_release_unemployment.iloc[1:]).abs() < 0.05) & \
           ((cmp_.same_release_prev_month_labour_force - prev_first.first_release_labour_force.iloc[1:]).abs() < 0.05)
    print(f"releases where previous month equals its first release: {int(same.sum())}/{len(cmp_)}; differs in: "
          f"{list(cmp_.index[~same.values])} (release dates {list(cmp_.first_release_date[~same.values])})")


if __name__ == "__main__":
    main()
