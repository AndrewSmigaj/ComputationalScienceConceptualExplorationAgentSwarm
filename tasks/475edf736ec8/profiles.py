#!/usr/bin/env python3
"""Exact shrinkage of every small function under random restrictions, from the tables made by atlas.py.

A restriction leaves each variable free with probability p and otherwise fixes it to 0 or 1, each with
probability (1-p)/2. For a function f of n variables, A[m] is the sum, over the restrictions with exactly m free
variables, of the smallest formula size of the restricted function (0 for a constant). Then

    E[size after restriction] = S_f(p) = sum over m of A[m] * p^m * ((1-p)/2)^(n-m)      (exact)

and the total influence of f (the expected number of variables whose flip changes f) is A[1] / 2^(n-1).

  python3 profiles.py        prints the tables and writes profiles_mono5.json and profiles_dm4.json
"""
import json
import math
import os
from fractions import Fraction

import numpy as np

from atlas import HERE, formula, literal_names, load, var_tables


def profiles(n, info):
    N = 1 << n
    tables = np.array(sorted(info), dtype=np.uint64)
    sizes = np.array([info[int(t)][0] for t in tables], dtype=np.int64)
    bits = ((tables[:, None] >> np.arange(N, dtype=np.uint64)[None, :]) & np.uint64(1)).astype(bool)
    weights = (np.uint64(1) << np.arange(N, dtype=np.uint64))
    A = np.zeros((len(tables), n + 1), dtype=np.int64)
    xs = np.arange(N)
    for free in range(N):                       # free = set of free variables, as a bit mask
        fixed_vars = (N - 1) ^ free
        sub = fixed_vars
        while True:                             # sub runs over the values given to the fixed variables
            idx = (xs & free) | sub
            g = (bits[:, idx] * weights[None, :]).sum(axis=1, dtype=np.uint64)
            pos = np.searchsorted(tables, g)
            pos[pos >= len(tables)] = 0
            hit = tables[pos] == g              # a miss is a constant function: size 0
            A[:, bin(free).count("1")] += np.where(hit, sizes[pos], 0)
            if sub == 0:
                break
            sub = (sub - 1) & fixed_vars
    support = np.zeros(len(tables), dtype=np.int64)
    for i in range(n):
        flipped = bits[:, xs ^ (1 << i)]
        support += (flipped != bits).any(axis=1)
    return tables, sizes, A, support


def S(Arow, n, p):
    return sum(int(Arow[m]) * p ** m * ((1 - p) / 2) ** (n - m) for m in range(n + 1))


def is_monotone_table(t, n):
    for x in range(1 << n):
        if (t >> x) & 1:
            for i in range(n):
                if not (x >> i) & 1 and not (t >> (x | (1 << i))) & 1:
                    return False
    return True


def main():
    out = {}
    # ---------------- monotone functions of 5 variables ----------------
    n, info = load("atlas_mono5.json")
    tables, sizes, A, support = profiles(n, info)
    names = literal_names(n, False)
    infl = A[:, 1] / 2 ** (n - 1)
    out["mono5"] = {"n": n, "rows": [[int(t), int(s), int(v), [int(a) for a in row]]
                                     for t, s, v, row in zip(tables, sizes, support, A)],
                    "row": "table, smallest size L, number of variables it depends on, A[0..n]"}
    print("MONOTONE, 5 variables: for each smallest size L, the largest total influence I")
    print("  L  count   max I   ln L / ln I   read-once?   one function reaching it")
    for L in sorted(set(sizes.tolist())):
        sel = np.flatnonzero(sizes == L)
        k = sel[np.argmax(infl[sel])]
        ratio = math.log(L) / math.log(infl[k]) if infl[k] > 1 else float("inf")
        print(f" {L:2d} {len(sel):6d}  {infl[k]:6.4f}  {ratio:10.3f}   {'yes' if support[k] == L else 'no ':3s}"
              f"          {formula(info, int(tables[k]), names)}")
    print("\nMONOTONE, 5 variables: slowest shrinkers at p = 1/2 for each size (largest E[size after]/L)")
    print("  L   max E/L   exponent log2(L/E)   function")
    half = Fraction(1, 2)
    Shalf = np.array([float(S(row, n, half)) for row in A])
    for L in sorted(set(sizes.tolist())):
        sel = np.flatnonzero(sizes == L)
        k = sel[np.argmax(Shalf[sel])]
        print(f" {L:2d}   {Shalf[k] / L:6.4f}   {math.log2(L / Shalf[k]):8.3f}            "
              f"{formula(info, int(tables[k]), names)}")
    # first-order identity, checked on every function: the slope of S at p = 0 is the total influence
    worst = 0.0
    for row, I in zip(A, infl):
        eps = Fraction(1, 10 ** 6)
        worst = max(worst, abs(float(S(row, n, eps) / eps) - I))
    print(f"\nslope of E[size] at p = 0 against the total influence, largest gap over all functions: {worst:.2e}")

    # ---------------- all functions of 4 variables, negated inputs free ----------------
    n4, info4 = load("atlas_dm4.json")
    t4, s4, A4, sup4 = profiles(n4, info4)
    out["dm4"] = {"n": n4, "rows": [[int(t), int(s), int(v), [int(a) for a in row]]
                                    for t, s, v, row in zip(t4, s4, sup4, A4)],
                  "row": "table, smallest size L, number of variables it depends on, A[0..n]"}
    infl4 = A4[:, 1] / 2 ** (n4 - 1)
    S4 = np.array([float(S(row, n4, half)) for row in A4])
    full = (1 << 16) - 1
    mono = np.array([is_monotone_table(int(t), 4) for t in t4])
    # unate: monotone after negating some of the inputs
    unate = mono.copy()
    xs = np.arange(16)
    for flip in range(1, 16):
        perm = xs ^ flip
        for k, t in enumerate(t4.tolist()):
            if not unate[k]:
                t2 = sum(((t >> int(perm[x])) & 1) << x for x in range(16))
                if is_monotone_table(t2, 4):
                    unate[k] = True
    # do negations ever make a monotone function cheaper?  (compare with the monotone table)
    lift = lambda t: sum(((t >> (x & 15)) & 1) << x for x in range(32))
    cheaper = [(int(t), int(s), info[lift(int(t))][0]) for t, s, m in zip(t4, s4, mono)
               if m and info[lift(int(t))][0] != s]
    print(f"\n4 variables: monotone functions {int(mono.sum())}, unate functions {int(unate.sum())}, all {len(t4)}")
    print(f"monotone functions of 4 variables that get a smaller formula when negations are allowed: {len(cheaper)}")
    print("\n4 VARIABLES: largest total influence and slowest shrinkage at p = 1/2, all functions against unate ones")
    print("  L   max I (all)  max I (unate)   max E/L (all)  max E/L (unate)")
    for L in sorted(set(s4.tolist())):
        a = s4 == L
        u = a & unate
        fmt = lambda v: f"{v:6.4f}" if v is not None else "   -  "
        print(f" {L:2d}     {fmt(infl4[a].max())}       {fmt(infl4[u].max() if u.any() else None)}"
              f"          {fmt((S4[a] / L).max())}        {fmt((S4[u] / L).max() if u.any() else None)}")
    with open(os.path.join(HERE, "profiles.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh)


if __name__ == "__main__":
    main()
