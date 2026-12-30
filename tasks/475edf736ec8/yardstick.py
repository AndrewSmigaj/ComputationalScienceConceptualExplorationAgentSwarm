"""The lead's fixed-window yardstick on the family M_k at every depth from 2 to 40: its value, and where on
the window it is reached. A declared check, `yardstick-by-depth`: S11 (a) rests on it for what it says of
every depth. Run: python3 yardstick.py (writes yardstick.json beside this file).

E_k(p) = p * D(q_0) * ... * D(q_(k-1)), with q_0 = p and q_(j+1) = Q(q_j). The yardstick at depth k is the
least, over p in [1/9, 1), of ln(3 * 5^k / E_k(p)) / ln(1/p). Here the least is taken over GRID evenly
spaced values of p, of which the first is 1/9 itself and the last is below 1.
"""

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOW = 1 / 9
CONSTANT = 3
GRID = 20000
SHALLOWEST, DEEPEST = 2, 40


def Q(q):
    return q * (3 - q * q) / 2


def D(q):
    return (3 + 8 * q - q * q) / 2


def read_at(p):
    """What the yardstick reads at p, at every depth from 1 to DEEPEST, in one pass down the levels."""
    q, ln_size, readings = p, math.log(p), []
    for depth in range(1, DEEPEST + 1):
        ln_size += math.log(D(q))
        q = Q(q)
        readings.append((math.log(CONSTANT) + depth * math.log(5) - ln_size) / -math.log(p))
    return readings


def least_by_depth():
    """For every depth, the least reading over the grid and the place on the grid where it is reached."""
    least = {depth: (math.inf, -1) for depth in range(SHALLOWEST, DEEPEST + 1)}
    for place in range(GRID):
        p = LOW + (1 - LOW) * place / GRID
        readings = read_at(p)
        for depth in least:
            least[depth] = min(least[depth], (readings[depth - 1], place))
    return least


def main():
    least = least_by_depth()
    at_p = {depth: LOW + (1 - LOW) * place / GRID for depth, (_, place) in least.items()}
    at_the_end = [depth for depth, (_, place) in least.items() if place == 0]
    inside = [depth for depth, (_, place) in least.items() if place != 0]
    settled = [depth for depth in inside if depth >= 7]
    out = {
        "window": "[1/9, 1)",
        "constant": CONSTANT,
        "grid": GRID,
        "by_depth": {str(depth): {"value": value, "at_p": at_p[depth]} for depth, (value, _) in least.items()},
        "summary": {
            "depths": len(least),
            "least_at_one_ninth": at_the_end,
            "least_inside": {
                "shallowest": min(inside),
                "deepest": max(inside),
                "depths": len(inside),
                "lowest_p": min(at_p[depth] for depth in inside),
                "highest_p": max(at_p[depth] for depth in inside),
            },
            "from_depth_7": {
                "depths": len(settled),
                "lowest_value": min(least[depth][0] for depth in settled),
                "highest_value": max(least[depth][0] for depth in settled),
                "lowest_p": min(at_p[depth] for depth in settled),
                "highest_p": max(at_p[depth] for depth in settled),
            },
            # 0 but for rounding in the last digits: E_k / 5^k cannot grow with k, because D is at most 5
            "largest_fall_from_one_depth_to_the_next": max(
                max(least[depth][0] - least[depth + 1][0], 0.0) for depth in range(SHALLOWEST, DEEPEST)
            ),
        },
    }
    (HERE / "yardstick.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    for depth, (value, _) in least.items():
        print(f"depth {depth:2d}: {value:.6f} at p = {at_p[depth]:.4f}")
    print(json.dumps(out["summary"], indent=1))


if __name__ == "__main__":
    main()
