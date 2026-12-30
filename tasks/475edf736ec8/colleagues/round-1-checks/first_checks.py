"""First checks of points two colleagues made in round 1 on this opening (2026-12-29). Each part prints what
it found and puts its values into first_checks.json, beside this file. Since the claims were restated
(2026-12-29) it is a declared check, `round-1-first-checks`: S3 and S9 rest on part A.
Run: python3 first_checks.py (needs numpy; reads ../../towers.json).

A  the lead's fixed-window yardstick under two ways of charging a majority gate, and with constant 1
B  the one-level map of M_k with a lean in the fixed values (R-11)
C  the entropy form of Boppana's inequality, gate by gate: AND as calibration, then majority-of-3
D  a floor for every one-gate tower: formula size is at least the square of the spectral norm of the
   matrix joining 0-inputs to 1-inputs at distance 1, and that bound multiplies up a tower
"""

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
Q = lambda q: q * (3 - q * q) / 2
D5 = lambda q: (3 + 8 * q - q * q) / 2  # size factor, a majority gate written with 5 leaves (S1)
D3 = lambda q: 3 - 1.5 * (1 - q) ** 2  # size factor, a majority gate counted as 3 inputs


def yardstick(factor, leaves_per_gate, depth, constant, grid=20000):
    """least over p in [1/9, 1) of ln(size(p) / (constant * L)) / ln p, and where it is reached"""
    best = (math.inf, None)
    for i in range(grid):
        p = 1 / 9 + (1 - 1 / 9) * i / grid
        q, size = p, p
        for _ in range(depth):
            size *= factor(q)
            q = Q(q)
        value = math.log(size / (constant * leaves_per_gate**depth)) / math.log(p)
        best = min(best, (value, p))
    return best


OUT = {"A": {}, "B": {}, "C": {}, "D": {}}

print("A. the fixed-window yardstick (window [1/9, 1])")
for key, name, factor, per_gate in (
    ("constant_3_5_leaves", "5 leaves a gate", D5, 5),
    ("constant_3_3_inputs", "3 inputs a gate", D3, 3),
):
    found = {k: yardstick(factor, per_gate, k, 3) for k in (2, 3, 4, 6, 10)}
    OUT["A"][key] = {f"depth_{k}": {"value": value, "at_p": p} for k, (value, p) in found.items()}
    row = ", ".join(f"depth {k}: {value:.4f} at p={p:.3f}" for k, (value, p) in found.items())
    print(f"   constant 3, {name}: {row}")
found = {k: yardstick(D5, 5, k, 1) for k in (2, 3, 6, 10)}
OUT["A"]["constant_1_5_leaves"] = {f"depth_{k}": {"value": value, "at_p": p} for k, (value, p) in found.items()}
print("   constant 1, 5 leaves a gate:", ", ".join(f"depth {k}: {value:.4f}" for k, (value, _) in found.items()))
OUT["A"]["slope_at_p_1"] = {}
for k in (1, 2, 3, 6, 10):
    p = 1 - 1e-6
    q, size = p, p
    for _ in range(k):
        size *= D5(q)
        q = Q(q)
    OUT["A"]["slope_at_p_1"][f"depth_{k}"] = math.log(5**k / size) / math.log(1 / p)
print(
    "   slope of ln size against ln p next to p = 1:",
    ", ".join(f"{name.replace('_', ' ')}: {value:.4f}" for name, value in OUT["A"]["slope_at_p_1"].items()),
)

print("B. the lean: children live with chance q, fixed values lean by d; start (q, d) = (p, delta (1 - p))")
for p in (0.01, 0.001):
    for ratio in (0.01, 0.1, 0.3, 1, 3, 10):
        q, d = p, ratio * p * (1 - p)
        for level in range(200):
            s = 1 - q
            q, d = max(q * (3 - q * q) / 2 - 6 * d * d * q, 0.0), d * (3 * s - 1.5 * s * s - 2 * d * d)
        print(f"   p={p}, delta/p={ratio}: after 200 levels live with chance {q:.6f}, lean {d:.6f}")
        OUT["B"][f"p={p},lean={ratio}p"] = {"live": q, "lean": d}

print(
    "C. the entropy inequality, largest left side over right side on a grid (at most 1 means the gate passes)"
)
A = 1 / math.log2(math.sqrt(5) - 1)
A1 = A / (A - 1)
H = lambda x: -(x * np.log2(x) + (1 - x) * np.log2(1 - x))
g = np.linspace(0.004, 0.996, 249)
x, y = np.meshgrid(g, g, indexing="ij")
ratio = ((y * H(x)) ** A1 + (x * H(y)) ** A1) ** (1 / A1) / H(x * y)
i = np.unravel_index(np.argmax(ratio), ratio.shape)
print(
    f"   AND of two, each read once: {ratio.max():.6f} at ({x[i]:.3f}, {y[i]:.3f})   (the theorem: at most 1, reached at 0.618)"
)
OUT["C"]["and2"] = {"largest": float(ratio.max()), "at": [float(x[i]), float(y[i])], "points_a_side": len(g)}
g = np.linspace(0.005, 0.995, 199)
x, y, z = np.meshgrid(g, g, g, indexing="ij")
maj = x * y + x * z + y * z - 2 * x * y * z
dx, dy, dz = y + z - 2 * y * z, x + z - 2 * x * z, x + y - 2 * x * y
left = ((dx * H(x)) ** A1 / 2 ** (A1 - 1) + (dy * H(y)) ** A1 / 2 ** (A1 - 1) + (dz * H(z)) ** A1) ** (1 / A1)
ratio = left / H(maj)
i = np.unravel_index(np.argmax(ratio), ratio.shape)
print(
    f"   majority of 3 written with 5 leaves (x, y read twice, z once): {ratio.max():.6f} at ({x[i]:.3f}, {y[i]:.3f}, {z[i]:.3f})"
)
print(f"   on the diagonal: {max(ratio[k, k, k] for k in range(len(g))):.6f}")
OUT["C"]["maj3_5_leaves"] = {
    "largest": float(ratio.max()),
    "at": [float(x[i]), float(y[i]), float(z[i])],
    "on_the_diagonal": float(max(ratio[k, k, k] for k in range(len(g)))),
    "points_a_side": len(g),
}


def table(text, names="abcde"):
    """truth table of a formula written with & and | over a..e, as a list over all 32 inputs"""
    pos = 0

    def atom(bits):
        nonlocal pos
        if text[pos] == "(":
            pos += 1
            value = expr(bits)
            pos += 1
            return value
        pos += 1
        return bits >> names.index(text[pos - 1]) & 1

    def expr(bits):
        nonlocal pos
        value = atom(bits)
        while pos < len(text) and text[pos] in "&|":
            op = text[pos]
            pos += 1
            other = atom(bits)
            value = value & other if op == "&" else value | other
        return value

    out = []
    for bits in range(32):
        pos = 0
        out.append(expr(bits))
    return out


print(
    "D. floors for the one-gate towers of towers.json (ceiling: the tower as written; floor: any formula for it)"
)
towers = json.loads((HERE.parent.parent / "towers.json").read_text())["one_gate"]
READ_ONCE = 1 / math.log2(math.sqrt(5) - 1)
rows = []
for one in towers:
    f = table(one["gate"].replace(" ", ""))
    used = [v for v in range(5) if any(f[b] != f[b ^ 1 << v] for b in range(32))]
    zeros = [b for b in range(32) if not f[b] and not any(b >> v & 1 for v in range(5) if v not in used)]
    ones = [b for b in range(32) if f[b] and not any(b >> v & 1 for v in range(5) if v not in used)]
    joined = np.array([[1.0 if bin(a ^ b).count("1") == 1 else 0.0 for b in ones] for a in zeros])
    norm = np.linalg.norm(joined, 2)
    rows.append(
        (
            2 * math.log(norm) / math.log(one["slope"]),
            one["gamma"],
            one["read_once"],
            one["leaves"],
            norm**2,
            one["gate"],
        )
    )
assert abs(min(r[1] for r in rows) - READ_ONCE) < 1e-3, "the ceilings are not the stored table's"
repeating = [r for r in rows if not r[2]]
print(f"   {len(rows)} towers (gate and bias), {len(repeating)} of them of a gate that repeats a variable")
print(
    f"   repeating: floor at or above 3.2706 for {sum(r[0] >= READ_ONCE - 1e-9 for r in repeating)}, floor below it for {sum(r[0] < READ_ONCE - 1e-9 for r in repeating)}"
)
print(
    f"   read-once: floor at or above 3.2706 for {sum(r[0] >= READ_ONCE - 1e-9 for r in rows if r[2])} of {sum(1 for r in rows if r[2])}"
)
print("   the ten lowest floors among repeating gates:   floor  ceiling  leaves  norm^2  gate")
for r in sorted(repeating)[:10]:
    print(f"      {r[0]:.4f}  {r[1]:.4f}  {r[3]:>2}  {r[4]:.3f}  {r[5]}")
maj3 = [r for r in rows if r[3] == 5 and abs(r[1] - math.log(5) / math.log(1.5)) < 1e-3]
print("   majority of 3:", [(round(r[0], 4), round(r[1], 4)) for r in maj3])
OUT["D"] = {
    "towers": len(rows),
    "repeating": len(repeating),
    "repeating_floor_at_or_above_read_once": sum(r[0] >= READ_ONCE - 1e-9 for r in repeating),
    "repeating_floor_below_read_once": sum(r[0] < READ_ONCE - 1e-9 for r in repeating),
    "lowest_repeating": [
        {"floor": r[0], "ceiling": r[1], "leaves": r[3], "norm_squared": float(r[4]), "gate": r[5]}
        for r in sorted(repeating)[:4]
    ],
    "majority_of_3": [{"floor": r[0], "ceiling": r[1]} for r in maj3],
}
(HERE / "first_checks.json").write_text(json.dumps(OUT, indent=1) + "\n", encoding="utf-8")
