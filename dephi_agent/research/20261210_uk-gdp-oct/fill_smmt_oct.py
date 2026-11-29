"""Map SMMT's October 2026 UK vehicle production release onto ONS monthly GDP.

Usage:  python fill_smmt_oct.py <oct2026_all_vehicles_NSA> [<oct2026_cars_NSA>]
Example: python fill_smmt_oct.py 72000 69000

Inputs that are fixed (all from files in sources/):
- ONS "UK new vehicle registrations and production" dataset (published 2026-11-12,
  sources/ons_smmt_vehicle_reg_prod_121126.xlsx), Table 3: SMMT production NSA and the
  ONS seasonally adjusted series. Sep 2026 all-vehicles SA = SEP26_SA.
- Implied October seasonal factors NSA/SA, all vehicles: 2022 1.148, 2023 1.115, 2024 1.207
  (2025 = 1.339 excluded: JLR cyber-attack month).
- Regression of ONS C29 (manufacture of motor vehicles) SA MoM on SMMT SA production MoM,
  2019-2026 excl. 2020-21, n=68: C29 = 0.075 + 0.335 * SMMT_SA_MoM, corr 0.57.
- C29 share of total GVA in Sep 2026 (SA CVM, low-level dataset 2026-11-12) = 0.470%.

Output: implied SA MoM for SMMT production, implied C29 MoM, implied GDP contribution (pp).
"""
import sys

SEP26_SA = 65740.0          # all vehicles, SA, Sep 2026 (ONS table 3)
OCT_SF = {2022: 1.148, 2023: 1.115, 2024: 1.207}
SLOPE, INTERCEPT = 0.335, 0.075
C29_SHARE = 0.470 / 100


def main():
    nsa = float(sys.argv[1])
    print(f"Oct 2026 all vehicles NSA = {nsa:,.0f}")
    for label, sf in list(OCT_SF.items()) + [("mean", sum(OCT_SF.values()) / len(OCT_SF))]:
        sa = nsa / sf
        mom = (sa / SEP26_SA - 1) * 100
        c29 = INTERCEPT + SLOPE * mom
        contrib = c29 * C29_SHARE
        print(f"  SF {label}: {sf:.3f} -> SA {sa:,.0f}, SMMT SA MoM {mom:+.1f}%, "
              f"implied C29 MoM {c29:+.2f}%, GDP contribution {contrib:+.3f} pp")
    flat = SEP26_SA * sum(OCT_SF.values()) / len(OCT_SF)
    print(f"NSA level consistent with flat SA production (mean SF): {flat:,.0f}")


if __name__ == "__main__":
    main()
