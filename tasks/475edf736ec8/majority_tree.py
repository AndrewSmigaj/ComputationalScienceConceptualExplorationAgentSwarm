"""The read-once tree of majority gates, R_k (each gate one gate of 3 inputs, 3^k leaves), under a random
restriction: the chance that it is left live and the expected number of leaves left, counted over every
restriction at depth 1 and 2, against the one-level map q -> Q(q), e -> e * D3(q). A declared check,
`majority-gate-tree`: S12 rests on it for its instances. Run: python3 majority_tree.py (writes
majority_tree.json beside this file).

The count goes through every way of leaving each variable free, 0 or 1. It uses no independence between
subtrees and no symmetry between 0 and 1: those are steps of the argument by hand, and this is their test.
"""

import itertools
import json
from fractions import Fraction as Fr
from pathlib import Path

HERE = Path(__file__).resolve().parent
FREE = "free"
VALUES_OF_P = (Fr(1, 9), Fr(1, 3), Fr(1, 2), Fr(7, 10))


def Q(q):
    return q * (3 - q * q) / 2


def D3(q):
    return 3 - Fr(3, 2) * (1 - q) ** 2


def left_of_a_gate(children):
    """What is left of one majority gate. A child is the constant 0, the constant 1, or the number of leaves
    left of it (a live child). The answer is told the same way."""
    fixed = [child for child in children if child in (0, 1) and not isinstance(child, Leaves)]
    if fixed.count(0) >= 2:
        return 0
    if fixed.count(1) >= 2:
        return 1
    # none fixed: the gate itself; one fixed: AND or OR of the other two; two fixed to different values:
    # the third child. Each child that is not fixed is left once, whole.
    return Leaves(sum(child for child in children if isinstance(child, Leaves)))


class Leaves(int):
    """The number of leaves left of a live subtree: at least 1, and never mistaken for a constant."""


def left_of_the_tree(depth, variables):
    """What is left of R_depth when its variables, in order, are each FREE, 0 or 1."""
    if depth == 0:
        return Leaves(1) if variables[0] == FREE else variables[0]
    third = len(variables) // 3
    return left_of_a_gate(
        [left_of_the_tree(depth - 1, variables[i * third : (i + 1) * third]) for i in range(3)]
    )


def counted(depth):
    """Over every restriction of R_depth: how many leave it live with a given number of leaves, by the
    number of variables left free. {(free variables, leaves left or None for a constant): how many}"""
    tally = {}
    for variables in itertools.product((FREE, 0, 1), repeat=3**depth):
        left = left_of_the_tree(depth, variables)
        key = (variables.count(FREE), int(left) if isinstance(left, Leaves) else None)
        tally[key] = tally.get(key, 0) + 1
    return tally


def by_the_map(depth, p):
    q, e = p, p
    for _ in range(depth):
        q, e = Q(q), e * D3(q)
    return q, e


def main():
    out = {"values_of_p": [str(p) for p in VALUES_OF_P]}
    for depth in (1, 2):
        tally = counted(depth)
        live_agrees = left_agrees = True
        shown = {}
        for p in VALUES_OF_P:
            live = left = Fr(0)
            for (free, leaves), how_many in tally.items():
                weight = how_many * p**free * ((1 - p) / 2) ** (3**depth - free)
                if leaves is not None:
                    live += weight
                    left += weight * leaves
            q, e = by_the_map(depth, p)
            live_agrees &= live == q
            left_agrees &= left == e
            shown[str(p)] = {"live": str(live), "leaves_left": str(left)}
        out[f"depth_{depth}"] = {
            "restrictions": sum(tally.values()),
            "live_is_q": live_agrees,
            "leaves_left_is_e": left_agrees,
            "counted": shown,
        }
        print(f"depth {depth}: {sum(tally.values())} restrictions; live is q: {live_agrees}; leaves left is e: {left_agrees}")
    (HERE / "majority_tree.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
