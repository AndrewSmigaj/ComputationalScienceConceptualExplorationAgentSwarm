#!/usr/bin/env python3
"""Tells the lab item on the expected count of one majority-of-3 gate, with the formula q(3 + 8q - q^2)/2,
from the same item with the formula q(3 + 14q - 7q^2)/2.

The gate is (A and B) or (C and (A or B)). Each child is left live with probability q and is otherwise the
constant 0 or 1, each with probability (1 - q)/2, independently. Constants are propagated and nothing else is
simplified. The count is the number of occurrences of live children that are left (0 when the gate has
become a constant).

Here the 27 cases are gone through one by one and the expected count is worked out exactly, as a fraction,
at seven values of q. Two polynomials of degree 3 that agree at seven points are the same polynomial.

  python3 tell_count.py        writes count.json
"""
import itertools
import json
from fractions import Fraction as Fr

GATE = ("or", ("and", "A", "B"), ("and", "C", ("or", "A", "B")))
POINTS = [Fr(0), Fr(1, 5), Fr(1, 3), Fr(1, 2), Fr(2, 3), Fr(4, 5), Fr(1)]


def left(tree, state):
    """After constant propagation: a constant 0 or 1, or ("live", occurrences left)."""
    if isinstance(tree, str):
        return ("live", 1) if state[tree] is None else state[tree]
    op, l, r = tree[0], left(tree[1], state), left(tree[2], state)
    absorbing = 0 if op == "and" else 1
    if l == absorbing or r == absorbing:
        return absorbing
    if isinstance(l, int):
        return r
    if isinstance(r, int):
        return l
    return ("live", l[1] + r[1])


def cases():
    """each of the 27 cases: (number of live children, occurrences left)"""
    for values in itertools.product((0, 1, None), repeat=3):
        out = left(GATE, dict(zip("ABC", values)))
        yield sum(v is None for v in values), 0 if isinstance(out, int) else out[1]


def expected(q):
    u = (1 - q) / 2
    return sum(q**live * u ** (3 - live) * count for live, count in cases())


def sound(q):
    return q * (3 + 8 * q - q * q) / 2


def planted(q):
    return q * (3 + 14 * q - 7 * q * q) / 2


def main():
    by_live = {str(n): 0 for n in (3, 2, 1, 0)}
    for live, count in cases():
        by_live[str(live)] += count
    half = Fr(1, 2)
    out = {
        "occurrences_left_by_live_children": by_live,
        "points": [str(q) for q in POINTS],
        "sound_formula_agrees_at": sum(expected(q) == sound(q) for q in POINTS),
        "planted_formula_agrees_at": sum(expected(q) == planted(q) for q in POINTS),
        "planted_formula_agrees_where": [str(q) for q in POINTS if expected(q) == planted(q)],
        "at_one_half": {
            "worked_out": str(expected(half)),
            "sound_formula": str(sound(half)),
            "planted_formula": str(planted(half)),
        },
    }
    with open("count.json", "w") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
