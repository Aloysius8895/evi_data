"""Half-month (quincena) price changes from SNIIM wholesale CSVs, matched-series Jevons.

Usage: python -I sniim_quincena.py <csv> [<csv> ...]  > out.csv
For each product: every (destination, origin, presentation) series gets its mean log
'precio frecuente' per period; the change between two periods is the geometric mean of the
per-series ratios over series observed in both periods (same idea as INEGI's Jevons step).
Periods: quincenas Q1 = days 1-15, Q2 = day 16-end; months = all days.
"""
import csv, math, sys
from collections import defaultdict


def period_keys(d):  # d = dd/mm/yyyy
    dd, mm, yy = int(d[:2]), int(d[3:5]), int(d[6:])
    return [f"{yy}-{mm:02d}{'Q1' if dd <= 15 else 'Q2'}", f"{yy}-{mm:02d}M"], dd


def load(paths):
    data = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))  # prod -> series -> period -> logs
    days = defaultdict(set)
    for p in paths:
        for r in csv.DictReader(open(p, encoding="utf-8")):
            try:
                v = float(r["price_frequent_mxn_kg"])
            except ValueError:
                continue
            if v <= 0:
                continue
            keys, dd = period_keys(r["date"])
            ser = (r["destination_market"], r["origin"], r["presentation"])
            for k in keys:
                data[r["inpc_generic"] + "|" + r["sniim_product"]][ser][k].append(math.log(v))
                days[k].add(r["date"])
    return data, days


def change(series, a, b, market_filter=None):
    diffs = []
    for ser, per in series.items():
        if market_filter and market_filter not in ser[0]:
            continue
        if per.get(a) and per.get(b):
            diffs.append(sum(per[b]) / len(per[b]) - sum(per[a]) / len(per[a]))
    if not diffs:
        return None, 0
    return 100 * (math.exp(sum(diffs) / len(diffs)) - 1), len(diffs)


PAIRS = [  # (from, to)
    ("2024-10Q2", "2024-11Q1"), ("2024-11Q1", "2024-11Q2"), ("2024-10M", "2024-11M"),
    ("2025-10Q2", "2025-11Q1"), ("2025-11Q1", "2025-11Q2"), ("2025-10M", "2025-11M"),
    ("2026-09M", "2026-10M"), ("2026-10Q1", "2026-10Q2"), ("2026-10Q2", "2026-11Q1"),
    ("2026-11Q1", "2026-11Q2"),
]


def main():
    data, days = load(sys.argv[1:])
    w = csv.writer(sys.stdout)
    w.writerow(["product", "from", "to", "scope", "pct_change", "n_series", "days_in_to_period"])
    for prod in sorted(data):
        for a, b in PAIRS:
            for scope, flt in (("national", None), ("CDMX_Iztapalapa", "Iztapalapa")):
                c, n = change(data[prod], a, b, flt)
                if c is not None:
                    w.writerow([prod, a, b, scope, f"{c:.2f}", n, len(days[b])])


if __name__ == "__main__":
    main()
