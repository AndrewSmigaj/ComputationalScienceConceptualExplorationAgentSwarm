"""What a script can settle of the claim that joins noise to random restrictions on the family (S17).
A declared check, `noise-link`. Run: python3 noise_link.py (writes noise_link.json beside this file).

Noise of rate d: x is uniform and y is x with each bit flipped with chance d. A restriction with parameter p
leaves a variable free with chance p and else fixes it by a fair coin. f_k is the function the family M_k
computes. N(t) = (3t - 3t^2 + 2t^3)/2 is the claim's map for the chance that f_k(x) and f_k(y) differ, and
Q(q) = q(3 - q^2)/2 the one-level map for the chance of being left live.

1. At depth 0, 1 and 2, with nothing assumed (no independence between subtrees, no symmetry between 0 and
   1): the chance that f_k(x) and f_k(y) differ, counted over every pair (x, y) by the number of places where
   they differ; and, over every restriction, the count of those that leave the function not constant and the
   sum of 2 m (1 - m), m being the share of fillings on which the restricted function is 1. In exact
   fractions at 13 values of d from 0 to 1/2 (the polynomials have degree at most 9, so 13 values settle
   them): the first is the second at p = 2d; it is N applied k times to d; the live chance is Q applied k
   times to 2d; and the first is at most half the live chance.
2. The two maps: Q(2t)/2 - N(t) = (3/2) t^2 (1 - 2t) in exact fractions, and N applied k times to d is at
   most half of Q applied k times to 2d, at every depth from 1 to DEEPEST on a grid of d.
3. On the scale d = (x/2) (2/3)^k, for four values of x and every depth from 1 to DEEPEST: the chance of
   differing lies between (x/2)(1 - x) and half the live chance, which is at most x/2.
"""

import json
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEEPEST = 80
POINTS = tuple(Fraction(j, 24) for j in range(13))  # d from 0 to 1/2
GRID = 400
SCALES = (0.125, 0.25, 0.5, 1.0)
CLOSE = 1e-12


def N(t):
    return (3 * t - 3 * t * t + 2 * t**3) / 2


def Q(q):
    return q * (3 - q * q) / 2


def times(step, start, count):
    for _ in range(count):
        start = step(start)
    return start


def value(depth, bits):
    """The family's value on an assignment of every variable."""
    if depth == 0:
        return bits[0]
    third = len(bits) // 3
    a, b, c = (value(depth - 1, bits[i * third : (i + 1) * third]) for i in range(3))
    return (a & b) | (c & (a | b))


def table_of(depth):
    """The function as a list: entry number x is its value on the assignment whose bits are those of x."""
    n = 3**depth
    return [value(depth, tuple((x >> i) & 1 for i in range(n))) for x in range(2**n)]


def parts_of(mask):
    """Every way of setting the bits of `mask`, as numbers."""
    part = mask
    while True:
        yield part
        if part == 0:
            return
        part = (part - 1) & mask


def pairs_that_differ(table, n):
    """For each number h of places: how many pairs (x, y) that differ in h places have different values."""
    counts = [0] * (n + 1)
    for x, at_x in enumerate(table):
        for y, at_y in enumerate(table):
            if at_x != at_y:
                counts[bin(x ^ y).count("1")] += 1
    return counts


def over_restrictions(table, n):
    """For each number m of free variables, over every restriction with that many: how many leave the function
    not constant, and the sum of 2 mu (1 - mu) for mu the share of fillings on which it is 1."""
    everything = 2**n - 1
    live, spread = [0] * (n + 1), [Fraction(0)] * (n + 1)
    for free in range(2**n):
        m = bin(free).count("1")
        fillings = 2**m
        for fixed in parts_of(everything ^ free):
            ones = sum(table[fixed | filling] for filling in parts_of(free))
            if 0 < ones < fillings:
                live[m] += 1
                spread[m] += Fraction(2 * ones * (fillings - ones), fillings * fillings)
    return live, spread


def exactly(depth):
    n = 3**depth
    table = table_of(depth)
    differ = pairs_that_differ(table, n)
    live, spread = over_restrictions(table, n)
    same_as_filled_twice = own_map = live_map = at_most_half = True
    equal_at = []
    for d in POINTS:
        p = 2 * d
        noise = sum(count * d**h * (1 - d) ** (n - h) for h, count in enumerate(differ)) / 2**n
        weights = [p**m * ((1 - p) / 2) ** (n - m) for m in range(n + 1)]
        filled_twice = sum(weight * total for weight, total in zip(weights, spread))
        left_live = sum(weight * count for weight, count in zip(weights, live))
        same_as_filled_twice &= noise == filled_twice
        own_map &= noise == times(N, d, depth)
        live_map &= left_live == times(Q, p, depth)
        at_most_half &= 2 * noise <= left_live
        if 2 * noise == left_live:
            equal_at.append(str(d))
    eighth = Fraction(1, 8)
    return {
        "variables": n,
        "pairs": 4**n,
        "restrictions": 3**n,
        "values_of_d": len(POINTS),
        "noise_is_the_restriction_filled_twice": same_as_filled_twice,
        "noise_follows_its_own_map": own_map,
        "live_follows_the_one_level_map": live_map,
        "noise_at_most_half_the_live_chance": at_most_half,
        "equal_at_d": equal_at,
        "at_d_one_eighth": {
            "they_differ": float(times(N, eighth, depth)),
            "half_the_live_chance": float(times(Q, 2 * eighth, depth) / 2),
        },
    }


def the_two_maps():
    gap_is_as_claimed = all(Q(2 * t) / 2 - N(t) == Fraction(3, 2) * t * t * (1 - 2 * t) for t in POINTS)
    below = True
    lowest_ratio, where = 1.0, None
    for depth in range(1, DEEPEST + 1):
        for j in range(1, GRID + 1):
            d = j / (2 * GRID)
            noise, half_live = times(N, d, depth), times(Q, 2 * d, depth) / 2
            below &= noise <= half_live + CLOSE
            if noise / half_live < lowest_ratio:
                lowest_ratio, where = noise / half_live, {"depth": depth, "d": d}
    return {
        "gap_is_three_halves_t_squared_times_1_minus_2t": gap_is_as_claimed,
        "depths": DEEPEST,
        "values_of_d": GRID,
        "noise_at_most_half_the_live_chance": below,
        "lowest_ratio_of_the_two": lowest_ratio,
        "lowest_ratio_at": where,
    }


def on_the_scale(x):
    within = True
    lowest, highest = 1.0, 0.0
    for depth in range(1, DEEPEST + 1):
        d = (x / 2) * (2 / 3) ** depth
        noise, half_live = times(N, d, depth), times(Q, 2 * d, depth) / 2
        within &= (x / 2) * (1 - x) - CLOSE <= noise <= half_live + CLOSE <= x / 2 + 2 * CLOSE
        lowest, highest = min(lowest, noise), max(highest, noise)
    return {
        "depths": DEEPEST,
        "within_the_bounds": within,
        "lower_bound": (x / 2) * (1 - x),
        "lowest_chance_of_differing": lowest,
        "highest_chance_of_differing": highest,
        "at_the_deepest": noise,
        "half_the_live_chance_at_the_deepest": half_live,
        "upper_bound": x / 2,
    }


def main():
    result = {
        "1_exactly": {f"depth_{depth}": exactly(depth) for depth in (0, 1, 2)},
        "2_the_two_maps": the_two_maps(),
        "3_on_the_scale": {f"x={x:g}": on_the_scale(x) for x in SCALES},
    }
    (HERE / "noise_link.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
