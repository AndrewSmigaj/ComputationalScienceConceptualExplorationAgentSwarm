"""First check of a point of round 1 (2026-12-29): is the limit amplitude of M_k periodic in ln p, and not
constant? Run: python3 amplitude.py (needs mpmath; writes amplitude.json).
Since the claims were restated (2026-12-29) it is a declared check, `round-1-amplitude`: S3 (b) rests on its
last part, the lead's yardstick read off the limit curve.

c(p) = lim size_k(p) / 5^k = p * prod_{i>=0} D(q_i)/5, with q_0 = p, q_{i+1} = Q(q_i)   (the one-level map, S1)
G(p) = c(p) / p^gamma, gamma = ln 5 / ln 1.5.
"""

import json
from pathlib import Path

from mpmath import log, mp, mpf

mp.dps = 40
GAMMA = log(5) / log(mpf(3) / 2)
Q = lambda q: q * (3 - q * q) / 2
D = lambda q: (3 + 8 * q - q * q) / 2


def c(p):
    q, out = mpf(p), mpf(p)
    for _ in range(4000):
        f = D(q) / 5
        out *= f
        if abs(1 - f) < mpf(10) ** -35:
            break
        q = Q(q)
    return out


def G(p):
    return c(p) / mpf(p) ** GAMMA


OUT = {"gamma": float(GAMMA), "amplitude": {}}
print("gamma =", GAMMA)
for x in (mpf("1e-3"), mpf("1e-6"), mpf("1e-9")):
    row = [G(x * (mpf(3) / 2) ** (mpf(j) / 8)) for j in range(9)]
    lo, hi = min(row), max(row)
    print(f"x = {float(x):.0e}: G over one period [x, 1.5x] in 8 steps:")
    print("   ", " ".join(f"{float(v):.6f}" for v in row))
    print(
        f"    least {float(lo):.6f}, most {float(hi):.6f}, swing {(float(hi / lo) - 1) * 100:.3f}% ; G(1.5x)/G(x) - 1 = {float(row[8] / row[0] - 1):.2e}"
    )
    OUT["amplitude"][f"x={float(x):.0e}"] = {
        "least": float(lo),
        "most": float(hi),
        "swing": float(hi / lo) - 1,
        "one_period_on": float(row[8] / row[0] - 1),
    }
# where does a fixed window [1/9, 1] with constant 3 read its exponent? the yardstick: least g with c(p) <= 3 p^g on the window
import math

best = max(
    (
        (math.log(float(c(p)) / 3) / math.log(p), p)
        for p in [1 / 9 + i * (1 - 1 / 9) / 4000 for i in range(4000)]
    ),
    key=lambda t: -t[0],
)
print(
    "fixed-window exponent of the limit curve: least over the window of ln(c(p)/3)/ln p =",
    round(best[0], 4),
    "at p =",
    round(best[1], 4),
)
OUT["limit_curve_yardstick"] = {"value": best[0], "at_p": best[1], "window": [1 / 9, 1], "constant": 3}
Path(__file__).with_name("amplitude.json").write_text(json.dumps(OUT, indent=1) + "\n", encoding="utf-8")
