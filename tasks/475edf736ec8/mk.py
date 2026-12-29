#!/usr/bin/env python3
"""The hub's family M_k: majority-of-3 iterated k times, each gate written (A & B) | (C & (A | B)).

Checks, all exact unless marked:
 1. the one-level map  q' = Q(q) = q(3 - q^2)/2,  e' = e * D(q),  D(q) = (3 + 8q - q^2)/2,
    against a brute-force count over all 3^3 and 3^9 restrictions (leaves left after constant propagation);
 2. the sharp exponents on [1/9, 1] with constant 3 reported on the hub for k = 2, 3;
 3. the same with the smallest monotone formula of each restricted function at k = 2 (sizes from atlas.py for
    the cases with at most 5 variables, and the hub's rule 2*sum - max for three live blocks);
 4. what happens as k grows: the limit of the fixed-window exponent, and the scaling exponent ln 5 / ln 1.5
    (mk.json keeps the table of E_k / (5^k p^gamma) under "scaling", one entry for each x and k);
 5. every two-level formula built from 3-input gates: which shrinks slowest by the same yardstick.

  python3 mk.py        writes mk.json
"""
import itertools
import json
import math
import os
from fractions import Fraction as Fr

from atlas import HERE

MAJ = ("or", ("and", 0, 1), ("and", 2, ("or", 0, 1)))        # (A & B) | (C & (A | B))
GATES = {"and3": ("and", 0, ("and", 1, 2)), "or3": ("or", 0, ("or", 1, 2)),
         "a&(b|c)": ("and", 0, ("or", 1, 2)), "a|(b&c)": ("or", 0, ("and", 1, 2)), "maj3": MAJ}


def cp(tree, kids):
    """constant propagation. kids[i] is ('c', bit) or ('f', leaves). Returns the same kind of pair."""
    if isinstance(tree, int):
        return kids[tree]
    l, r = cp(tree[1], kids), cp(tree[2], kids)
    absorbing = 0 if tree[0] == "and" else 1
    for x, y in ((l, r), (r, l)):
        if x[0] == "c":
            return x if x[1] == absorbing else y
    return ("f", l[1] + r[1])


def block_law(tree):
    """a gate over three fresh variables: {(outcome): number of the 27 restrictions, by free count}"""
    law = {}
    for rho in itertools.product((0, 1, None), repeat=3):
        out = cp(tree, [("f", 1) if v is None else ("c", v) for v in rho])
        key = (out, sum(v is None for v in rho))
        law[key] = law.get(key, 0) + 1
    return law


def weight(free, n, p):
    return p ** free * ((1 - p) / 2) ** (n - free)


def two_level(top, bottoms, p):
    """E[leaves left] and chance of staying non-constant, for top(bottoms[0], bottoms[1], bottoms[2])"""
    laws = [list(block_law(b).items()) for b in bottoms]
    e, q = Fr(0), Fr(0)
    for (o1, c1), (o2, c2), (o3, c3) in itertools.product(*laws):
        w = c1 * c2 * c3 * weight(o1[1] + o2[1] + o3[1], 9, p)
        out = cp(top, [o1[0], o2[0], o3[0]])
        if out[0] == "f":
            e += w * out[1]
            q += w
    return e, q


def Q(q):
    return q * (3 - q * q) / 2


def D(q):
    return (3 + 8 * q - q * q) / 2


def E_k(k, p):
    e, q = p, p
    for _ in range(k):
        e, q = e * D(q), Q(q)
    return e, q


def sharp(L, E_of_p, lo):
    """largest gamma with E(p) <= 3 p^gamma L for all p in [lo, 1): the minimum of ln(3L/E)/ln(1/p)"""
    best = (float("inf"), None)
    for i in range(0, 2000):                    # decimals here: exact fractions grow too large to sweep
        p = float(lo) + (1 - float(lo)) * i / 2000
        g = math.log(3 * L / float(E_of_p(p))) / math.log(1 / p)
        best = min(best, (g, p))
    return best


def main():
    out = {}
    ps = [Fr(1, 9), Fr(1, 3), Fr(1, 2), Fr(7, 10)]
    # 1. the one-level map against brute force
    ok = True
    for p in ps:
        law = block_law(MAJ)
        e1 = sum(c * weight(fr, 3, p) * o[1] for (o, fr), c in law.items() if o[0] == "f")
        q1 = sum(c * weight(fr, 3, p) for (o, fr), c in law.items() if o[0] == "f")
        e2, q2 = two_level(MAJ, [MAJ] * 3, p)
        ok &= (e1, q1) == E_k(1, p) and (e2, q2) == E_k(2, p)
    print("1. one-level map against brute force over 27 and 19683 restrictions, 4 values of p:",
          "exactly equal" if ok else "DIFFERENT")
    if not ok:
        raise SystemExit("the one-level map differs from brute force")
    # 2. the hub's sharp exponents
    for k, hub in ((2, 2.315366), (3, 2.638854)):
        g, at = sharp(5 ** k, lambda p: E_k(k, p)[0], Fr(1, 9))
        print(f"2. k = {k}: sharp exponent {g:.6f} at p = {at:.4f}   (hub note cd7d3a5b3e1e: {hub})")
        out[f"sharp_cp_k{k}"] = g
    # 3. smallest monotone formula of each restricted function at k = 2
    kind = {("c", 0): "0", ("c", 1): "1"}
    size = {"var": 1, "and2": 2, "or2": 2, "maj3": 5}

    def block_type(rho):
        o = cp(MAJ, [("f", 1) if v is None else ("c", v) for v in rho])
        if o[0] == "c":
            return str(o[1])
        free = sum(v is None for v in rho)
        if free == 3:
            return "maj3"
        if free == 1:
            return "var"
        return "and2" if 0 in rho else "or2"       # two free: the fixed one is 0 -> AND, 1 -> OR

    def min_size(types):
        live = [size[t] for t in types if t in size]
        consts = [t for t in types if t in "01"]
        if len(live) == 3:
            return 2 * sum(live) - max(live)        # the hub's rule (note 79e881946a10); see the log
        if len(live) == 2:
            return sum(live)                        # AND or OR of two blocks on separate variables
        if len(live) == 1:
            return live[0] if consts[0] != consts[1] else 0
        return 0

    def E_min(p):
        total = Fr(0)
        for rho in itertools.product((0, 1, None), repeat=9):
            types = [block_type(rho[i:i + 3]) for i in (0, 3, 6)]
            total += weight(sum(v is None for v in rho), 9, p) * min_size(types)
        return total
    # (19683 restrictions per p: use the block law instead of the full product for the sweep)
    tlaw = {}
    for rho in itertools.product((0, 1, None), repeat=3):
        key = (block_type(rho), sum(v is None for v in rho))
        tlaw[key] = tlaw.get(key, 0) + 1

    def E_min_fast(p):
        total = Fr(0)
        for (t1, f1), (t2, f2), (t3, f3) in itertools.product(tlaw, repeat=3):
            total += tlaw[(t1, f1)] * tlaw[(t2, f2)] * tlaw[(t3, f3)] * weight(f1 + f2 + f3, 9, p) \
                     * min_size([t1, t2, t3])
        return total
    assert E_min(Fr(1, 9)) == E_min_fast(Fr(1, 9))
    g, at = sharp(25, E_min_fast, Fr(1, 9))
    print(f"3. k = 2 with smallest formulas: sharp exponent {g:.6f} at p = {at:.4f}   (hub finding 40bf141ee285: 2.371195)")
    out["sharp_min_k2"] = g
    # 4. as k grows
    print("4. fixed window [1/9, 1], constant 3, constant propagation: the sharp exponent, and where it is reached")
    for k in (2, 3, 4, 6, 10, 20, 40):
        g, at = sharp(5 ** k, lambda p: E_k(k, p)[0], 1 / 9)
        print(f"     k = {k:2d}: {g:.6f} at p = {at:.4f}")
        out[f"window_cp_k{k}"] = [g, at]
    e, _ = E_k(20, 1 - 1e-6)
    print(f"   local exponent next to p = 1 (k = 20): {math.log(5 ** 20 / e) / math.log(1 / (1 - 1e-6)):.4f}"
          "   (1 + 3/5 from the map)")
    gam = math.log(5) / math.log(1.5)
    print(f"   scaling exponent ln 5 / ln 1.5 = {gam:.6f};  with 3 leaves per gate (read-once tree) ln 3 / ln 1.5 = "
          f"{math.log(3) / math.log(1.5):.6f};  smallest formulas: between ln 4 / ln 1.5 = "
          f"{math.log(4) / math.log(1.5):.6f} and {gam:.6f}")
    print("   E_k / (5^k p^gamma) at p = x / 1.5^k   (the same x on each row: the columns should agree)")
    print("       x      k = 8        k = 14       k = 20")
    out["scaling"] = {}
    for x in (0.25, 1.0, 4.0):
        row = []
        for k in (8, 14, 20):
            p = x / 1.5 ** k
            e, q = p, p
            for _ in range(k):
                e, q = e * D(q), Q(q)
            row.append(e / (5 ** k * p ** gam))
            out["scaling"][f"x={x:g},k={k}"] = {"x": x, "k": k, "ratio": row[-1]}
        print(f"     {x:5.2f}   " + "   ".join(f"{v:10.6f}" for v in row))
    # 5. every two-level formula of 3-input gates
    rows = []
    names = list(GATES)
    for t in names:
        for bs in itertools.combinations_with_replacement(names, 3):
            for perm in sorted(set(itertools.permutations(bs))):
                L = cp(GATES[t], [("f", cp(GATES[b], [("f", 1)] * 3)[1]) for b in perm])[1]
                e9, q9 = two_level(GATES[t], [GATES[b] for b in perm], Fr(1, 9))
                rows.append((math.log(3 * L / float(e9)) / math.log(9), L, float(e9), t, perm))
    rows.sort()
    print(f"5. two-level formulas of 3-input gates: {len(rows)} (ordered) of them; exponent at p = 1/9, constant 3")
    print("     slowest shrinking:")
    for g, L, e9, t, perm in rows[:4]:
        print(f"       {g:.4f}   leaves {L:2d}   E(1/9) = {e9:.4f}   top {t}, bottoms {perm}")
    mk = [r for r in rows if r[3] == "maj3" and r[4] == ("maj3",) * 3][0]
    print(f"     M_2 itself: {mk[0]:.4f}, place {rows.index(mk) + 1} of {len(rows)}")
    print("     fastest shrinking:")
    for g, L, e9, t, perm in rows[-2:]:
        print(f"       {g:.4f}   leaves {L:2d}   E(1/9) = {e9:.6f}   top {t}, bottoms {perm}")
    out["two_level"] = [{"exponent": g, "leaves": L, "E_at_1_9": e9, "top": t, "bottoms": list(perm)}
                        for g, L, e9, t, perm in rows]
    with open(os.path.join(HERE, "mk.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
