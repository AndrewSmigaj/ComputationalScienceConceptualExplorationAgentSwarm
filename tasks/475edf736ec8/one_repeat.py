#!/usr/bin/env python3
"""Does reading one variable twice ever buy influence? Every case up to a number of leaves, not a sample.

A formula in which one variable is read twice and every other variable once is a read-once formula with two
of its leaves made the same variable. So: every read-once AND/OR formula with s leaves (up to the order of a
gate's inputs), every pair of its leaves, and the total influence at bias 1/2 of what results, against the
largest influence of a read-once formula with s leaves. The read-once side is found here by the same
enumeration, so it does not rest on towers.py.

  python3 one_repeat.py [most leaves, default 11]      writes one_repeat.json (needs numpy)
"""

import itertools
import json
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

MOST = int(sys.argv[1]) if len(sys.argv) > 1 else 11
LEAF = "x"


def joined(op, left, right):
    """the gate `op` over two formulas, with nested gates of the same kind flattened and its inputs in a
    fixed order, so that two ways of writing one formula come out the same"""
    inputs = []
    for one in (left, right):
        inputs += one[1] if one != LEAF and one[0] == op else [one]
    return (op, sorted(inputs, key=repr))


@lru_cache(maxsize=None)
def read_once(leaves):
    """every read-once AND/OR formula with this many leaves, each once"""
    if leaves == 1:
        return (LEAF,)
    found = {}
    for part in range(1, leaves // 2 + 1):
        for left, right in itertools.product(read_once(part), read_once(leaves - part)):
            for op in "&|":
                formula = joined(op, left, right)
                found[repr(formula)] = formula
    return tuple(found.values())


def table(formula, leaves):
    """the formula's value on every input, its leaves reading the variables 0, 1, 2, ... from left to right"""
    inputs = np.arange(1 << leaves)
    at = iter(range(leaves))

    def value(one):
        if one == LEAF:
            return (inputs >> next(at) & 1).astype(bool)
        values = [value(child) for child in one[1]]
        return np.logical_and.reduce(values) if one[0] == "&" else np.logical_or.reduce(values)

    return value(formula)


def main():
    rows = {}
    print("leaves  formulas  read-once best   best with one variable read twice   which is ahead")
    for leaves in range(2, MOST + 1):
        inputs = np.arange(1 << leaves)
        pairs = list(itertools.combinations(range(leaves), 2))
        # the inputs on which two leaves agree: what is left of the cube when they are one variable
        agree = {pair: (inputs >> pair[0] & 1) == (inputs >> pair[1] & 1) for pair in pairs}
        best_read_once, best_repeat = 0.0, (0.0, None, None)
        for formula in read_once(leaves):
            f = table(formula, leaves)
            flips = [f != f[inputs ^ (1 << v)] for v in range(leaves)]  # where flipping one leaf changes f
            every = np.sum(flips, axis=0)
            best_read_once = max(best_read_once, float(every.sum()) / (1 << leaves))
            for i, j in pairs:
                on = agree[(i, j)]
                others = (every - flips[i].astype(int) - flips[j].astype(int))[on].sum()
                both = (f != f[inputs ^ (1 << i) ^ (1 << j)])[on].sum()
                influence = float(others + both) / (1 << (leaves - 1))
                if influence > best_repeat[0]:
                    best_repeat = (influence, formula, (i, j))
        ahead = "read-once" if best_read_once > best_repeat[0] else "ONE REPEAT"
        print(
            f"  {leaves:>2}    {len(read_once(leaves)):>6}    {best_read_once:.6f}         "
            f"{best_repeat[0]:.6f}                        {ahead}"
        )
        rows[str(leaves)] = {
            "formulas": len(read_once(leaves)),
            "pairs_tried": len(read_once(leaves)) * len(pairs),
            "read_once_best": best_read_once,
            "one_repeat_best": best_repeat[0],
            "read_once_ahead": best_read_once > best_repeat[0],
            "best_one_repeat_formula": repr(best_repeat[1]),
            "its_equal_leaves": list(best_repeat[2]),
        }
    out = {"most_leaves": MOST, "bias": 0.5, "by_leaves": rows}
    Path(__file__).with_name("one_repeat.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
