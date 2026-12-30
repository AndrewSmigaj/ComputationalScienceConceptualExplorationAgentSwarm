"""What a script can settle of the claim that joins our exponents to the values in the opened sources (S16).
A declared check, `sources-bridge`. Run: python3 bridge.py (writes bridge.json beside this file).

1. The exponents: ln 3 / ln 1.5 against 1 / (1 - ln 2 / ln 3), the form the source gives; ln 4 / ln 1.5 and
   ln 5 / ln 1.5; and that (2/3)^k is n^(-alpha) for n = 3^k and alpha = 1 - ln 2 / ln 3.
2. At depth 1 and 2, over every restriction (27 and 19,683 of them): what is left of the family after constant
   propagation is a constant exactly when the restricted function is constant. The function is monotone, so it
   is constant exactly when it has the same value with every free variable at 0 and with every one at 1.
3. On the scale p = x * (2/3)^k, for x = 0.25, 0.5 and 1 and every depth from 1 to DEEPEST: the chance q_k of
   being left live lies between (11/15) x and x, and the expected number of leaves left e_k between x and
   x * exp(16x/3).
4. On the same scale: 5^k * p^g = x^g for g = ln 5 / ln 1.5, and 4^k * p^g4 = x^g4 for g4 = ln 4 / ln 1.5.
"""

import itertools
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEEPEST = 80
SCALES = (0.25, 0.5, 1.0)
FREE = None  # a variable the restriction leaves free
CLOSE = 1e-9


def Q(q):
    return q * (3 - q * q) / 2


def D(q):
    return (3 + 8 * q - q * q) / 2


def exponents():
    read_once, source_form = math.log(3) / math.log(1.5), 1 - math.log(2) / math.log(3)
    return {
        "read_once_tree": read_once,
        "alpha_as_the_source_writes_it": source_form,
        "their_product": read_once * source_form,
        "their_product_is_1": abs(read_once * source_form - 1) < CLOSE,
        "four_leaves": math.log(4) / math.log(1.5),
        "five_leaves": math.log(5) / math.log(1.5),
        "the_scale_is_n_to_minus_alpha": all(
            abs((2 / 3) ** k / (3**k) ** -source_form - 1) < CLOSE for k in (1, 5, 10, 20, 40)
        ),
    }


def left(depth, values):
    """What constant propagation leaves of the family of this depth: 0, 1, or FREE for a formula still live.
    `values` holds one entry per variable: 0, 1 or FREE."""
    if depth == 0:
        return values[0]
    third = len(values) // 3
    a, b, c = (left(depth - 1, values[i * third : (i + 1) * third]) for i in range(3))
    return either(both(a, b), both(c, either(a, b)))


def both(a, b):
    """AND, with constants propagated: x and 1 = x, x and 0 = 0."""
    if a == 0 or b == 0:
        return 0
    if a == 1:
        return b
    return a if b == 1 else FREE


def either(a, b):
    """OR, with constants propagated: x or 0 = x, x or 1 = 1."""
    if a == 1 or b == 1:
        return 1
    if a == 0:
        return b
    return a if b == 0 else FREE


def value(depth, bits):
    """The family's value on an assignment of every variable."""
    if depth == 0:
        return bits[0]
    third = len(bits) // 3
    a, b, c = (value(depth - 1, bits[i * third : (i + 1) * third]) for i in range(3))
    return (a & b) | (c & (a | b))


def constant_exactly_when_left_constant(depth):
    restrictions = agree = 0
    for values in itertools.product((0, 1, FREE), repeat=3**depth):
        lowest = value(depth, tuple(0 if v is FREE else v for v in values))
        highest = value(depth, tuple(1 if v is FREE else v for v in values))
        formula = left(depth, values)
        restrictions += 1
        agree += (lowest == highest) == (formula is not FREE) and (formula is FREE or formula == lowest)
    return {"restrictions": restrictions, "agree_on_all": agree == restrictions}


def on_the_scale(x):
    live_within = left_within = sizes_agree = True
    lowest_live, highest_left = math.inf, 0.0
    g5, g4 = math.log(5) / math.log(1.5), math.log(4) / math.log(1.5)
    for depth in range(1, DEEPEST + 1):
        p = x * (2 / 3) ** depth
        q, size = p, p
        for _ in range(depth):
            size *= D(q)
            q = Q(q)
        live_within &= (11 / 15) * x <= q <= x * (1 + CLOSE)
        left_within &= x * (1 - CLOSE) <= size <= x * math.exp(16 * x / 3)
        lowest_live, highest_left = min(lowest_live, q / x), max(highest_left, size / x)
        sizes_agree &= abs(5**depth * p**g5 / x**g5 - 1) < CLOSE and abs(4**depth * p**g4 / x**g4 - 1) < CLOSE
    return {
        "depths": DEEPEST,
        "live_within_the_bounds": live_within,
        "left_within_the_bounds": left_within,
        "lowest_live_over_x": lowest_live,
        "highest_left_over_x": highest_left,
        "the_upper_bound_over_x": math.exp(16 * x / 3),
        "sizes_are_powers_of_p_over_x": sizes_agree,
    }


def main():
    result = {
        "1_exponents": exponents(),
        "2_left_constant_is_function_constant": {
            f"depth_{depth}": constant_exactly_when_left_constant(depth) for depth in (1, 2)
        },
        "3_on_the_scale": {f"x={x:g}": on_the_scale(x) for x in SCALES},
    }
    (HERE / "bridge.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
