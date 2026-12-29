#!/usr/bin/env python3
"""Exact smallest formula size (number of leaves) for small Boolean functions.

  python3 atlas.py mono5     every monotone function of 5 variables, gates AND and OR      -> atlas_mono5.json
  python3 atlas.py dm4       every function of 4 variables, AND, OR, negated inputs free   -> atlas_dm4.json
  python3 atlas.py check     the slow independent check on 3 variables, and known values
  python3 atlas.py break     the same check against a table built WITHOUT the OR gate: it must fail

A function is its truth table as an integer: bit x is the value on input x, and bit i of x is variable i.
Method: functions of smallest size s are exactly the AND or OR of a function of smallest size a and one of
smallest size s - a, that were not seen at a smaller size. Each entry keeps one witness (gate, left, right).
"""
import itertools
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def var_tables(n):
    return [sum(1 << x for x in range(1 << n) if (x >> i) & 1) for i in range(n)]


def build(start, total, nbits, use_or=True):
    """start: truth tables of the size-1 formulas. total: how many non-constant functions exist.
    Returns {table: (size, gate, left, right)}."""
    full = (1 << nbits) - 1
    dtype = np.uint16 if nbits <= 16 else np.uint32
    info = {int(t): (1, "x", 0, 0) for t in start}
    levels = {1: np.array(sorted(info), dtype=dtype)}
    seen = None
    if nbits <= 16:
        seen = np.zeros(1 << nbits, dtype=bool)
        seen[[0, full]] = True
        seen[levels[1]] = True
    gates = [("and", np.bitwise_and)] + ([("or", np.bitwise_or)] if use_or else [])
    s = 1
    while len(info) < total:
        s += 1
        if s > 80:
            return info          # not everything is reachable (used by the "break" run)
        cand = {}
        for a in range(1, s // 2 + 1):
            A, B = levels.get(a), levels.get(s - a)
            if A is None or B is None or len(A) == 0 or len(B) == 0:
                continue
            for name, fn in gates:
                for lo in range(0, len(A), 1024):
                    Ac = A[lo:lo + 1024]
                    flat = fn.outer(Ac, B).ravel()
                    if seen is not None:
                        pos = np.flatnonzero(~seen[flat])
                        if len(pos) == 0:
                            continue
                        vals, first = np.unique(flat[pos], return_index=True)
                        first = pos[first]
                        seen[vals] = True
                    else:
                        vals, first = np.unique(flat, return_index=True)
                    for v, ix in zip(vals.tolist(), first.tolist()):
                        if v in info or v in cand or v == 0 or v == full:
                            continue
                        i, j = divmod(ix, len(B))
                        cand[v] = (s, name, int(Ac[i]), int(B[j]))
        info.update(cand)
        levels[s] = np.array(sorted(cand), dtype=dtype)
    return info


def formula(info, t, names):
    size, gate, l, r = info[t]
    if gate == "x":
        return names[t]
    sym = " & " if gate == "and" else " | "
    return "(" + formula(info, l, names) + sym + formula(info, r, names) + ")"


def literal_names(n, negations):
    names = {t: "abcdefgh"[i] for i, t in enumerate(var_tables(n))}
    if negations:
        full = (1 << (1 << n)) - 1
        names.update({full ^ t: "~" + "abcdefgh"[i] for i, t in enumerate(var_tables(n))})
    return names


def save(info, path, n, negations):
    rows = [[t, *info[t]] for t in sorted(info)]
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"n": n, "negated_inputs": negations, "rows": rows,
                   "row": "table, size, gate, left, right"}, fh)


def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as fh:
        d = json.load(fh)
    return d["n"], {r[0]: tuple(r[1:]) for r in d["rows"]}


def slow_sizes_3():
    """Independent of build(): writes out every formula of up to 5 leaves over a, b, c as a nested tuple,
    evaluates it input by input, and keeps the smallest leaf count per truth table."""
    def trees(k):
        if k == 1:
            for v in range(3):
                yield v
            return
        for a in range(1, k):
            for left in trees(a):
                for right in trees(k - a):
                    yield ("and", left, right)
                    yield ("or", left, right)

    def ev(t, x):
        if isinstance(t, int):
            return (x >> t) & 1
        l, r = ev(t[1], x), ev(t[2], x)
        return (l & r) if t[0] == "and" else (l | r)

    best = {}
    for k in range(1, 6):
        for t in trees(k):
            table = sum(ev(t, x) << x for x in range(8))
            best.setdefault(table, k)
    return best


def check(info5):
    ok = True
    slow = slow_sizes_3()
    # the 3-variable functions sit inside the 5-variable table as functions that ignore d and e
    def lift(table3):
        return sum(((table3 >> (x & 7)) & 1) << x for x in range(32))
    wrong = [(t, k, info5.get(lift(t), (None,))[0]) for t, k in slow.items()
             if t not in (0, 255) and info5.get(lift(t), (None,))[0] != k]
    print(f"slow check, 3 variables: {len([t for t in slow if t not in (0, 255)])} functions, {len(wrong)} disagree")
    ok &= not wrong
    a, b, c, d, e = var_tables(5)
    maj = lambda x, y, z: (x & y) | (x & z) | (y & z)
    known = [("majority of a, b, c", maj(a, b, c), 5),
             ("majority of (a&b), c, d", maj(a & b, c, d), 6),
             ("majority of (a|b), c, d", maj(a | b, c, d), 6),
             ("majority of (a&b), (c&d), e", maj(a & b, c & d, e), 8),
             ("majority of (a&b), (c|d), e", maj(a & b, c | d, e), 8),
             ("majority of (a|b), (c|d), e", maj(a | b, c | d, e), 8),
             ("majority of maj(a,b,c), d, e", maj(maj(a, b, c), d, e), 9),
             ("a & b & c & d & e", a & b & c & d & e, 5)]
    for name, t, want in known:
        got = info5.get(t, (None,))[0]
        print(f"  {name}: {got} (expected {want})", "" if got == want else "  <-- DIFFERENT")
        ok &= got == want
    return ok


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else "check"
    if what == "mono5":
        info = build(var_tables(5), 7579, 32)
        print("monotone functions of 5 variables found:", len(info), "(7579 expected: 7581 less the two constants)")
        by = {}
        for t, row in info.items():
            by[row[0]] = by.get(row[0], 0) + 1
        print("how many have each smallest size:", dict(sorted(by.items())))
        save(info, os.path.join(HERE, "atlas_mono5.json"), 5, False)
    elif what == "dm4":
        full = (1 << 16) - 1
        start = var_tables(4) + [full ^ t for t in var_tables(4)]
        info = build(start, 65534, 16)
        print("functions of 4 variables found:", len(info), "(65534 expected)")
        by = {}
        for t, row in info.items():
            by[row[0]] = by.get(row[0], 0) + 1
        print("how many have each smallest size:", dict(sorted(by.items())))
        save(info, os.path.join(HERE, "atlas_dm4.json"), 4, True)
    elif what == "check":
        n, info = load("atlas_mono5.json")
        ok = check(info)
        print("PASS" if ok else "FAIL")
        if not ok:
            raise SystemExit(1)
    elif what == "break":
        info = build(var_tables(5), 7579, 32, use_or=False)
        print("built without OR:", len(info), "functions")
        print("the check must now FAIL:", "it passed (BAD)" if check(info) else "it failed, as it should")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
