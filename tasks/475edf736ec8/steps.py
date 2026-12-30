#!/usr/bin/env python3
"""The steps of the arguments by hand behind S1, S3 and S4 that a script can settle, and a second route for
the numbers that rest on those arguments. An argument is not proved by this: each part says which step it
speaks for.

 1. one gate, state by state: the 27 states of three children, for majority written with 5 leaves and for
    majority charged as one gate of 3 inputs (S1, steps 2 and 3; S3, step 9), by exact fractions;
 2. the bounds of the scaling argument: E_k(x (2/3)^k) stays between x and x exp(16x/3), and settles
    (S3, steps 2 to 5), and the same for 3 inputs a gate (step 10);
 3. the exponents a second way: the slope of the limit curve of size over (leaves a gate)^k, in ln p,
    between two small values of p (S3 (a) and (d));
 4. the slope at p = 1, by exact differentiation (S3, steps 6 to 8);
 5. the influence of a tower at a bias it keeps, counted input by input, against the gate's slope to the
    power of the depth (S4, steps 3 to 6): majority of 3 at bias 1/2, and (a and b) or (c and d) at the
    golden-ratio bias.

  python3 steps.py      writes steps.json (needs numpy)
"""

import itertools
import json
import math
from fractions import Fraction as Fr
from pathlib import Path

import numpy as np

GAMMA5 = math.log(5) / math.log(1.5)
GAMMA3 = math.log(3) / math.log(1.5)
ZERO, ONE, LIVE = "0", "1", "live"


def Q(q):
    return q * (3 - q * q) / 2


def D5(q):
    return (3 + 8 * q - q * q) / 2


def D3(q):
    return 3 - Fr(3, 2) * (1 - q) ** 2 if isinstance(q, Fr) else 3 - 1.5 * (1 - q) ** 2


# ---- 1. one gate, state by state -------------------------------------------------------------------------
def both(a, b):
    """AND after constant propagation; a live side is the number of child occurrences left in it"""
    if ZERO in (a, b):
        return ZERO
    if a == ONE:
        return b
    return a if b == ONE else a + b


def either(a, b):
    if ONE in (a, b):
        return ONE
    if a == ZERO:
        return b
    return a if b == ZERO else a + b


def written_with_5_leaves(a, b, c):
    return either(both(a, b), both(c, either(a, b)))  # (A and B) or (C and (A or B))


def as_one_gate(a, b, c):
    """majority as a gate of 3 inputs: with one input fixed it is AND or OR of the other two, with two
    fixed to different values it is the third, with two fixed to the same value it is that value"""
    fixed = [s for s in (a, b, c) if s in (ZERO, ONE)]
    if fixed.count(ZERO) >= 2:
        return ZERO
    if fixed.count(ONE) >= 2:
        return ONE
    return 3 - len(fixed)  # every input that is not fixed is left, once


def one_gate(gate, q):
    """over the 27 states of three children, each live with chance q and else 0 or 1 by a fair coin: the
    chance the gate is live, is 0, is 1, and the expected number of child occurrences left"""
    chance = {LIVE: q, ZERO: (1 - q) / 2, ONE: (1 - q) / 2}
    live = zero = one = left = Fr(0)
    for states in itertools.product((ZERO, ONE, LIVE), repeat=3):
        weight = chance[states[0]] * chance[states[1]] * chance[states[2]]
        out = gate(*(1 if s == LIVE else s for s in states))
        if out == ZERO:
            zero += weight
        elif out == ONE:
            one += weight
        else:
            live += weight
            left += weight * out
    return live, zero, one, left


def part_1():
    qs = [Fr(1, 9), Fr(1, 3), Fr(1, 2), Fr(7, 10), Fr(1)]
    five = [one_gate(written_with_5_leaves, q) for q in qs]
    three = [one_gate(as_one_gate, q) for q in qs]
    return {
        "values_of_q": [str(q) for q in qs],
        "five_leaves_live_is_Q": all(r[0] == Q(q) for r, q in zip(five, qs)),
        "five_leaves_left_is_q_D": all(r[3] == q * D5(q) for r, q in zip(five, qs)),
        "five_leaves_0_and_1_equally_likely": all(r[1] == r[2] for r in five),
        "three_inputs_live_is_Q": all(r[0] == Q(q) for r, q in zip(three, qs)),
        "three_inputs_left_is_q_D3": all(r[3] == q * D3(q) for r, q in zip(three, qs)),
        "three_inputs_0_and_1_equally_likely": all(r[1] == r[2] for r in three),
    }


# ---- 2. the bounds of the scaling argument ---------------------------------------------------------------
def size(k, p, factor):
    q, e = p, p
    for _ in range(k):
        e, q = e * factor(q), Q(q)
    return e


def part_2():
    out = {}
    for name, factor, growth, gamma in (("five_leaves", D5, 16 / 3, GAMMA5), ("three_inputs", D3, 4.0, GAMMA3)):
        rows = {}
        for x in (0.25, 1.0, 4.0):
            first = max(1, math.ceil(math.log(x) / math.log(1.5)))  # from here on p = x (2/3)^k is at most 1
            sizes = {k: size(k, x * (2 / 3) ** k, factor) for k in range(first, 81)}
            rows[f"x={x:g}"] = {
                "depths": [first, 80],
                "within_the_bounds": all(x * (1 - 1e-12) <= e <= x * math.exp(growth * x) for e in sizes.values()),
                "least": min(sizes.values()),
                "most": max(sizes.values()),
                "upper_bound": x * math.exp(growth * x),
                "at_depth_80": sizes[80],
                "moved_from_depth_60_to_80": abs(sizes[80] / sizes[60] - 1),
                "over_x_to_the_gamma": sizes[80] / x**gamma,
            }
        out[name] = rows
    return out


# ---- 3. the exponents a second way -----------------------------------------------------------------------
def limit_curve(p, factor, leaves):
    """lim over k of size_k(p) / leaves^k: the product settles once q is 1 to the last digit"""
    q, c = p, p
    for _ in range(2000):
        f = factor(q) / leaves
        c *= f
        if f == 1.0:
            break
        q = Q(q)
    return c


def part_3():
    out = {}
    for name, factor, leaves, gamma in (("five_leaves", D5, 5, GAMMA5), ("three_inputs", D3, 3, GAMMA3)):
        high = 1e-6
        low = high * (2 / 3) ** 20  # the same place in the period, 20 periods down
        slope = math.log(limit_curve(low, factor, leaves) / limit_curve(high, factor, leaves)) / math.log(low / high)
        out[name] = {"between": [low, high], "slope": slope, "formula": gamma, "apart": abs(slope - gamma)}
    return out


# ---- 4. the slope at p = 1, exactly ----------------------------------------------------------------------
class Dual:
    """a value with its derivative in p, in exact fractions"""

    def __init__(self, value, slope):
        self.value, self.slope = Fr(value), Fr(slope)

    def __mul__(self, other):
        return Dual(self.value * other.value, self.value * other.slope + self.slope * other.value)


def part_4():
    out = {}
    for name, factor_and_slope, leaves in (
        ("five_leaves", lambda q: (D5(q), 4 - q), 5),  # D5'(q) = 4 - q
        ("three_inputs", lambda q: (D3(q), 3 * (1 - q)), 3),  # D3'(q) = 3 (1 - q)
    ):
        slopes = {}
        for k in range(1, 7):
            q, e = Dual(1, 1), Dual(1, 1)  # p = 1, and dp/dp = 1
            for _ in range(k):
                value, rate = factor_and_slope(q.value)
                e = e * Dual(value, rate * q.slope)
                q = Dual(Q(q.value), Fr(3, 2) * (1 - q.value**2) * q.slope)  # Q'(q) = 3 (1 - q^2) / 2
            assert e.value == leaves**k
            slopes[f"depth_{k}"] = str(e.slope / e.value)  # d ln E / d ln p at p = 1
        out[name] = slopes
    return out


# ---- 5. the influence of a tower at a bias it keeps -------------------------------------------------------
def tower_influence(gate, inputs_a_gate, depth, bias):
    """total influence at this bias of the tower, counted input by input over every input"""
    n = inputs_a_gate**depth
    x = np.arange(1 << n)

    def value(level, first):
        if level == 0:
            return (x >> first & 1).astype(bool)
        width = inputs_a_gate ** (level - 1)
        return gate(*(value(level - 1, first + i * width) for i in range(inputs_a_gate)))

    f = value(depth, 0)
    ones = np.zeros(1 << n, dtype=np.int64)
    for i in range(n):
        ones += x >> i & 1
    weight = bias**ones * (1 - bias) ** (n - ones)
    chance = float(weight[f].sum())
    influence = sum(float(weight[f != f[x ^ (1 << i)]].sum()) for i in range(n))
    return chance, influence


def part_5():
    maj = lambda a, b, c: (a & b) | (c & (a | b))
    and_or = lambda a, b, c, d: (a & b) | (c & d)
    golden = (math.sqrt(5) - 1) / 2
    out = {}
    for name, gate, inputs, leaves, bias, slope in (
        ("majority_of_3", maj, 3, 5, 0.5, 6 * 0.5 - 6 * 0.5**2),  # f = 3b^2 - 2b^3, f' = 6b - 6b^2
        ("and_or_4", and_or, 4, 4, golden, 4 * golden - 4 * golden**3),  # f = 2b^2 - b^4, f' = 4b - 4b^3
    ):
        rows = {}
        for depth in (1, 2):
            chance, influence = tower_influence(gate, inputs, depth, bias)
            rows[f"depth_{depth}"] = {
                "chance_of_1_less_bias": abs(chance - bias),
                "influence": influence,
                "slope_to_the_depth": slope**depth,
                "apart": abs(influence - slope**depth),
            }
        out[name] = {
            "bias": bias,
            "leaves": leaves,
            "slope": slope,
            "ln_leaves_over_ln_slope": math.log(leaves) / math.log(slope),
            **rows,
        }
    out["read_once_value"] = 1 / math.log2(math.sqrt(5) - 1)
    return out


def main():
    out = {
        "1_one_gate": part_1(),
        "2_scaling_bounds": part_2(),
        "3_exponent_second_route": part_3(),
        "4_slope_at_p_1": part_4(),
        "5_tower_influence": part_5(),
    }
    Path(__file__).with_name("steps.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
