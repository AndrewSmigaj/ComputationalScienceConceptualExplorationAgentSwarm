"""Exact AND/OR circuit sizes for windows of layers.

size(a, b) is the fewest two-input AND/OR gates in a circuit that agrees with the function on every input with
between a and b ones. Outside those layers the circuit may answer anything, so no gates are spent on clamping.
A wider window asks for more, so size can only grow as the window widens.

Part 1: the triangle question on 4 vertices (6 possible edges), every window.
Part 2: every monotone function of 4 bits, every window, and how a two-layer window compares with its two
        single layers.

Run:  python3 window_table.py     (about 8 minutes; writes window_table_results.json next to this file)
"""
from __future__ import annotations

import collections
import json
import os

from circuit_search import all_monotone, clique_table, solve, vertex_group, window_rows

HERE = os.path.dirname(os.path.abspath(__file__))
CONSTANT = "const"


def window_sizes(n: int, table, group=None, smax: int = 12, cache: dict | None = None) -> dict:
    """size(a, b) for every window; CONSTANT where the function does not change on the window."""
    sizes = {}
    for a in range(n + 1):
        for b in range(a, n + 1):
            rows = window_rows(n, a, b)
            target = tuple(table[z] for z in rows)
            key = (a, b, target)
            if cache is None or key not in cache:
                result = solve(n, rows, list(target), group=group, smax=smax)
                assert result.constant or result.size is not None, f"window {a}..{b} needs more than {smax} gates"
                entry = (CONSTANT if result.constant else result.size, result.gates)
                if cache is None:
                    sizes[(a, b)] = entry
                    continue
                cache[key] = entry
            sizes[(a, b)] = cache[key]
    return sizes


def gates_of(entry) -> int:
    return 0 if entry[0] == CONSTANT else entry[0]


def check_growth(n: int, sizes: dict) -> None:
    for (a, b), entry in sizes.items():
        for (c, d), wider in sizes.items():
            if c <= a and b <= d:
                assert gates_of(entry) <= gates_of(wider), ((a, b), (c, d))


def triangle_part() -> dict:
    n = 6
    sizes = window_sizes(n, clique_table(4, 3), group=vertex_group(4), smax=10)
    check_growth(n, sizes)
    print("Triangle on 4 vertices: size(a, b), rows a = lowest layer, columns b = highest layer")
    print("      " + "".join(f"{b:>7}" for b in range(n + 1)))
    for a in range(n + 1):
        cells = "".join(f"{sizes[(a, b)][0]:>7}" if b >= a else " " * 7 for b in range(n + 1))
        print(f"a = {a} {cells}")
    return {f"{a}..{b}": {"size": entry[0], "gates": entry[1]} for (a, b), entry in sizes.items()}


def atlas_part() -> dict:
    n = 4
    cache: dict = {}
    per_function = {}
    for table in all_monotone(n):
        sizes = window_sizes(n, table, cache=cache)
        check_growth(n, sizes)
        per_function["".join(map(str, table))] = sizes
    whole = collections.Counter(gates_of(sizes[(0, n)]) for sizes in per_function.values())
    print(f"\nAll {len(per_function)} monotone functions of {n} bits ({len(cache)} different window problems)")
    print("whole-function sizes (size: how many functions):", sorted(whole.items()))

    extra = collections.Counter()
    costly = collections.Counter()
    for sizes in per_function.values():
        for a in range(n):
            low, high, both = sizes[(a, a)], sizes[(a + 1, a + 1)], sizes[(a, a + 1)]
            difference = gates_of(both) - gates_of(low) - gates_of(high)
            extra[difference] += 1
            if difference > 0:
                kinds = tuple(sorted("constant" if e[0] == CONSTANT else "not constant" for e in (low, high)))
                costly[kinds] += 1
    print("two-layer window minus the sum of its two layers (difference: how many cases):", sorted(extra.items()))
    print("cases where the two-layer window costs more than both layers together, by kind of the two layers:")
    for kinds, count in sorted(costly.items()):
        print(f"  {kinds[0]} + {kinds[1]}: {count}")
    return {
        "whole_function_sizes": dict(sorted(whole.items())),
        "two_layer_minus_sum": dict(sorted(extra.items())),
        "costly_cases_by_kind": {" + ".join(kinds): count for kinds, count in sorted(costly.items())},
        "sizes": {name: {f"{a}..{b}": entry[0] for (a, b), entry in sizes.items()}
                  for name, sizes in per_function.items()},
    }


def main() -> None:
    results = {"triangle_on_4_vertices": triangle_part(), "all_monotone_4_bits": atlas_part()}
    path = os.path.join(HERE, "window_table_results.json")
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(results, handle, indent=1)
    print(f"\nwrote {path}")


if __name__ == "__main__":
    main()
