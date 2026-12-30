"""First check of a point both colleagues of round 1 made (2026-12-29): S7 compares repeating formulas on at
most 5 variables with read-once formulas on as many variables as leaves, so from 9 leaves on the cap
decides it. Here the repeating side keeps nearly all its variables: take the read-once AND/OR formulas with
the most influence at each number of leaves, make two leaves (then two pairs of leaves) the same variable,
and compare the influence at bias 1/2 with the best read-once formula of the same number of leaves.

Since the claims were restated (2026-12-29) it is a declared check, `round-1-merges`: S7 (c) rests on it.
What it tries is a sample (the 12 best starts at each size). Every case of one variable read twice is in
../../one_repeat.py.

Run: python3 merges.py [most leaves, default 13]   (needs numpy; a few minutes at 13; writes merges.json)
"""

import itertools
import json
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

MOST = int(sys.argv[1]) if len(sys.argv) > 1 else 13
KEEP = 12  # how many of the best read-once formulas to start from, at each number of leaves

# the read-once frontier: per number of leaves, chance of 1 -> (largest influence, a formula reaching it)
half = Fraction(1, 2)
front = {1: {half: (Fraction(1), "x")}}
for s in range(2, MOST + 1):
    best = {}
    for s1 in range(1, s // 2 + 1):
        for m1, (i1, f1) in front[s1].items():
            for m2, (i2, f2) in front[s - s1].items():
                for op, mu, inf in (
                    ("&", m1 * m2, i1 * m2 + i2 * m1),
                    ("|", m1 + m2 - m1 * m2, i1 * (1 - m2) + i2 * (1 - m1)),
                ):
                    if inf > best.get(mu, (0, None))[0]:
                        best[mu] = (inf, (op, f1, f2))
    front[s] = best


def leaves(f):
    return 1 if f == "x" else leaves(f[1]) + leaves(f[2])


def influence(f, variable_of):
    """total influence at bias 1/2 of formula f whose leaves, left to right, read the variables given"""
    n = max(variable_of) + 1
    inputs = np.arange(1 << n)
    at = iter(variable_of)

    def value(g):
        if g == "x":
            return (inputs >> next(at) & 1).astype(bool)
        left = value(g[1])
        right = value(g[2])
        return left & right if g[0] == "&" else left | right

    out = value(f)
    return sum(float(np.mean(out != out[inputs ^ (1 << v)])) for v in range(n))


def merged(count, groups):
    """leaf -> variable, when the leaves of each group read one variable and every other leaf its own"""
    name, variable_of = {}, []
    for group in groups:
        for leaf in group:
            name[leaf] = group[0]
    seen = {}
    for leaf in range(count):
        variable_of.append(seen.setdefault(name.get(leaf, leaf), len(seen)))
    return variable_of


OUT = {"most_leaves": MOST, "starts_at_each_size": KEEP, "bias": 0.5, "by_leaves": {}}
print("leaves  read-once best   one pair made equal   two pairs (or three leaves) made equal")
for s in range(5, MOST + 1):
    top = max(inf for inf, _ in front[s].values())
    starts = sorted(front[s].values(), key=lambda one: -one[0])[:KEEP]
    assert abs(influence(starts[0][1], list(range(s))) - float(top)) < 1e-12  # the two ways of counting agree
    one = two = (0.0, None)
    pairs = list(itertools.combinations(range(s), 2))
    for _, f in starts:
        for pair in pairs:
            one = max(one, (influence(f, merged(s, [pair])), (f, pair)), key=lambda t: t[0])
        for p1, p2 in itertools.combinations(pairs, 2):
            shared = set(p1) & set(p2)
            groups = [tuple(sorted(set(p1) | set(p2)))] if shared else [p1, p2]
            two = max(two, (influence(f, merged(s, groups)), (f, groups)), key=lambda t: t[0])
    verdict = "A MERGE WINS" if max(one[0], two[0]) > float(top) + 1e-12 else "read-once stays ahead"
    print(f"  {s:>2}    {float(top):.6f}        {one[0]:.6f}              {two[0]:.6f}        {verdict}")
    OUT["by_leaves"][str(s)] = {
        "read_once_best": float(top),
        "one_pair_best": one[0],
        "two_pairs_best": two[0],
        "read_once_ahead": max(one[0], two[0]) <= float(top) + 1e-12,
    }
    if s == MOST:
        print("   the best one-pair merge at", s, "leaves:", one[1])
Path(__file__).with_name("merges.json").write_text(json.dumps(OUT, indent=1) + "\n", encoding="utf-8")
