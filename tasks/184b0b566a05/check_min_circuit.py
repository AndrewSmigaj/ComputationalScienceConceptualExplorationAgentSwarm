"""Checks min_circuit.c against a slow search that shares none of its shortcuts.

The slow search grows sets of functions one gate at a time, with a single rule: a gate must compute something
not yet in the set. It knows nothing about gate order, unused gates or symmetry. Wherever both searches finish,
their sizes must agree, including the answer "no circuit up to the cap".

Run:  python3 check_min_circuit.py           (about 15 seconds)
      python3 check_min_circuit.py --deep    (adds a slower check that reaches 7 gates)
"""
from __future__ import annotations

import itertools
import random
import sys

from circuit_search import all_monotone, solve, weight, window_rows


def slow_sizes(columns: list[int], cap: int) -> dict[int, int]:
    """Smallest gate count (up to cap) for every function reachable from the given columns (bitmask per column)."""
    best = {column: 0 for column in columns}
    level = {frozenset(columns)}
    for size in range(1, cap + 1):
        following = set()
        for state in level:
            members = sorted(state)
            for a, b in itertools.combinations(members, 2):
                for f in (a & b, a | b):
                    if f not in state:
                        best.setdefault(f, size)
                        following.add(state | {f})
        level = following
    return best


def slow_sizes_deep(columns: list[int], cap: int) -> dict[int, int]:
    """The same slow search, with each set of functions packed into one integer so that it can go deeper."""
    number = {column: i for i, column in enumerate(columns)}
    functions = list(columns)
    best = {column: 0 for column in columns}
    level = {(1 << len(columns)) - 1}
    for size in range(1, cap + 1):
        following = set()
        for state in level:
            members = [functions[i] for i in range(len(functions)) if (state >> i) & 1]
            for a, b in itertools.combinations(members, 2):
                for f in (a & b, a | b):
                    if f not in number:
                        number[f] = len(functions)
                        functions.append(f)
                    bit = 1 << number[f]
                    if not state & bit:
                        best.setdefault(f, size)
                        if size < cap:
                            following.add(state | bit)
        level = following
    return best


def deep_check() -> None:
    """All monotone functions of 4 bits up to 7 gates: reaches the largest sizes that occur for 4 bits."""
    n, cap = 4, 7
    rows = list(range(1 << n))
    slow = slow_sizes_deep([column(rows, [(z >> i) & 1 for z in rows]) for i in range(n)], cap)
    histogram: dict[int, int] = {}
    for table in all_monotone(n):
        key = column(rows, list(table))
        if key in (0, (1 << len(rows)) - 1):
            continue
        result = solve(n, rows, list(table), smin=1, smax=cap)
        assert result.size == slow.get(key), (table, result.size, slow.get(key))
        assert result.size is not None, "a 4-bit monotone function needed more than 7 gates"
        histogram[result.size] = histogram.get(result.size, 0) + 1
    print(f"deep check, all monotone functions of 4 bits up to {cap} gates: agree; sizes {sorted(histogram.items())}")


def column(rows: list[int], bits: list[int]) -> int:
    return sum(bit << j for j, bit in enumerate(bits))


def compare(n: int, rows: list[int], targets: list[list[int]], cap: int, group=None) -> int:
    full = (1 << len(rows)) - 1
    slow = slow_sizes([column(rows, [(z >> i) & 1 for z in rows]) for i in range(n)], cap)
    checked = 0
    for target in targets:
        key = column(rows, target)
        result = solve(n, rows, target, group=group, smin=1, smax=cap)
        if key in (0, full):
            assert result.constant, "a constant target was not reported as constant"
            continue
        assert result.size == slow.get(key), (n, rows, target, result.size, slow.get(key))
        checked += 1
    return checked


def main() -> None:
    random.seed(20261228)
    total = 0

    for n, cap in ((2, 4), (3, 6), (4, 5)):
        rows = list(range(1 << n))
        total += compare(n, rows, [list(t) for t in all_monotone(n)], cap)
    print(f"all monotone functions of 2, 3 and 4 bits on all rows: agree ({total} targets)")

    count = 0
    tables = all_monotone(4)
    for a in range(5):
        for b in range(a, 5):
            rows = window_rows(4, a, b)
            count += compare(4, rows, [[t[z] for z in rows] for t in tables], 5)
    print(f"all monotone functions of 4 bits on every window of layers: agree ({count} targets)")

    count = 0
    for _ in range(12):
        n = 5
        rows = sorted(random.sample(range(1 << n), random.randint(6, 20)))
        targets = [[random.randint(0, 1) for _ in rows] for _ in range(40)]
        count += compare(n, rows, targets, 4)
    print(f"random targets on random rows, 5 inputs: agree ({count} targets)")

    count = 0
    for n in (4, 5):
        group = list(itertools.permutations(range(n)))
        for a in range(n + 1):
            for b in range(a, n + 1):
                rows = window_rows(n, a, b)
                symmetric = [[1 if weight(z) >= k else 0 for z in rows] for k in range(1, n + 1)]
                symmetric.append([1 if weight(z) in (2, 4) else 0 for z in rows])
                count += compare(n, rows, symmetric, 5 if n == 4 else 4, group=group)
    print(f"symmetric targets with the symmetry shortcut switched on: agree ({count} targets)")
    if "--deep" in sys.argv:
        deep_check()
    print("PASS")


if __name__ == "__main__":
    main()
