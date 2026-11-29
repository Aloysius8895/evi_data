"""Nov 2026 annual INPC inflation as a function of the 2nd-half-November biweekly change.

Inputs (INEGI bulletins): Nov 2025 monthly INPC 142.645 (718/25); 1st half Nov 2026 148.110 (701/26).
INEGI monthly index = average of the two half-month indices (e.g. Nov 2025: (142.470+142.819)/2 = 142.6445 -> 142.645).
Usage: python -I threshold.py [q2_change_pct ...]
"""
import sys

NOV25_M, Q1NOV26 = 142.645, 148.110
assert abs((142.470 + 142.819) / 2 - NOV25_M) < 0.001  # reproduce the published Nov 2025 average

need_m = NOV25_M * 1.03795
need_q2 = 2 * need_m - Q1NOV26
print(f"Yes needs Nov-2026 monthly index >= {need_m:.4f}; 2nd-half index >= {need_q2:.4f}; "
      f"2nd-half change >= {100 * (need_q2 / Q1NOV26 - 1):.3f}%")
for s in (sys.argv[1:] or ["-0.12", "-0.07", "0.00", "0.07", "0.24"]):
    q2 = Q1NOV26 * (1 + float(s) / 100)
    m = (Q1NOV26 + q2) / 2
    print(f"2nd-half change {float(s):+.2f}% -> monthly {m:.3f} -> annual {100 * (m / NOV25_M - 1):.2f}%")
