#!/usr/bin/env python3
"""Towers of one small monotone gate, and whether using a variable twice ever buys influence.

For a monotone function g, write f_g(b) for the chance that g is 1 when each input is 1 with chance b.
Its slope f_g'(b) is the total influence of g at bias b (Russo-Margulis; checked below on every function).
A tower g(g(...), g(...), ...) of depth k with L(g) leaves per gate has L(g)^k leaves, and at a bias b that
the tower keeps (f_g(b) = b) its total influence is f_g'(b)^k. So the tower shrinks like p^gamma with

    gamma = ln L(g) / ln f_g'(b).

Smaller gamma means slower shrinkage. Two gates used in turn (g1 below g2) give
gamma = ln(L1 * L2) / ln(f_g1'(b) * f_g2'(f_g1(b))) at a bias with f_g2(f_g1(b)) = b.

  python3 towers.py      uses atlas_mono5.json; writes towers.json
"""
import itertools
import json
import math
import os
from fractions import Fraction

import numpy as np

from atlas import HERE, formula, literal_names, load

GOLDEN = 1 / math.log2(math.sqrt(5) - 1)        # 3.2706..., the read-once value (see the log for sources)


def canonical(t, perms_idx):
    return min(sum(((t >> int(p[x])) & 1) << x for x in range(32)) for p in perms_idx)


def classes(info):
    perms_idx = []
    for perm in itertools.permutations(range(5)):
        perms_idx.append([sum(((x >> i) & 1) << perm[i] for i in range(5)) for x in range(32)])
    arr = np.array(sorted(info), dtype=np.uint64)
    bits = ((arr[:, None] >> np.arange(32, dtype=np.uint64)[None, :]) & np.uint64(1)).astype(np.uint64)
    w = np.uint64(1) << np.arange(32, dtype=np.uint64)
    best = arr.copy()
    for p in perms_idx:
        best = np.minimum(best, (bits[:, p] * w[None, :]).sum(axis=1, dtype=np.uint64))
    return sorted(set(int(b) for b in best))


def bias_poly(t):
    """coefficients (lowest first) of f(b) = sum over true inputs x of b^|x| (1-b)^(5-|x|)"""
    poly = np.zeros(6)
    for x in range(32):
        if (t >> x) & 1:
            k = bin(x).count("1")
            term = np.array([1.0])
            for _ in range(k):
                term = np.convolve(term, [0.0, 1.0])
            for _ in range(5 - k):
                term = np.convolve(term, [1.0, -1.0])
            poly += term
    return poly


def influence_at(t, b):
    total = 0.0
    for x in range(32):
        for i in range(5):
            if not (x >> i) & 1 and ((t >> x) & 1) != ((t >> (x | (1 << i))) & 1):
                k = bin(x).count("1")       # the other four variables: k ones among them
                total += b ** k * (1 - b) ** (4 - k)
    return total


def read_once_frontier(max_size):
    """largest total influence (bias 1/2) of a read-once AND/OR formula with s leaves, by exact fractions.
    state: (chance of being 1) -> largest influence, per size."""
    best = {1: {Fraction(1, 2): Fraction(1)}}
    for s in range(2, max_size + 1):
        cur = {}
        for a in range(1, s // 2 + 1):
            for P, I in best[a].items():
                for Q, J in best[s - a].items():
                    for prob, inf in ((P * Q, I * Q + J * P), (1 - (1 - P) * (1 - Q), I * (1 - Q) + J * (1 - P))):
                        if inf > cur.get(prob, -1):
                            cur[prob] = inf
        best[s] = cur
    return {s: max(d.values()) for s, d in best.items()}


def main():
    n, info = load("atlas_mono5.json")
    names = literal_names(5, False)
    cls = classes(info)
    print("monotone functions of at most 5 variables, up to renaming the variables:", len(cls))
    L = {t: info[t][0] for t in cls}
    poly = {t: bias_poly(t) for t in cls}
    dpoly = {t: np.polynomial.polynomial.polyder(poly[t]) for t in cls}
    ev = np.polynomial.polynomial.polyval
    # Russo-Margulis, checked directly
    gap = max(abs(ev(b, dpoly[t]) - influence_at(t, b)) for t in cls for b in (0.3, 0.5, 0.618))
    print(f"slope of f_g against the total influence counted input by input, largest gap: {gap:.1e}")
    support = {}
    for t in cls:
        support[t] = sum(1 for i in range(5) if any(((t >> x) & 1) != ((t >> (x ^ (1 << i))) & 1) for x in range(32)))

    # ---- does using a variable twice ever buy influence? ----
    ro = read_once_frontier(14)
    by_size = {}
    for t in cls:
        I = ev(0.5, dpoly[t])
        if support[t] < L[t] and I > by_size.get(L[t], (0, 0))[0]:
            by_size[L[t]] = (I, t)
    print("\nlargest total influence at bias 1/2: read-once formulas (any number of variables) against")
    print("formulas that repeat a variable (all functions of at most 5 variables)")
    print("  leaves   read-once   ln s/ln I   repeating   ln s/ln I")
    for s in range(3, 15):
        r = float(ro[s])
        rep = by_size.get(s)
        left = f"{r:8.4f}   {math.log(s) / math.log(r):8.3f}" if r > 1 else f"{r:8.4f}        -  "
        right = f"{rep[0]:8.4f}   {math.log(s) / math.log(rep[0]):8.3f}" if rep else "     -"
        print(f"   {s:2d}     {left}    {right}")

    # ---- one gate, a bias it keeps ----
    rows = []
    grid = np.linspace(0.001, 0.999, 4991)
    for t in cls:
        vals = ev(grid, poly[t]) - grid
        for k in np.flatnonzero(vals[:-1] * vals[1:] < 0):
            lo, hi = grid[k], grid[k + 1]
            for _ in range(60):
                mid = (lo + hi) / 2
                if (ev(lo, poly[t]) - lo) * (ev(mid, poly[t]) - mid) <= 0:
                    hi = mid
                else:
                    lo = mid
            b = (lo + hi) / 2
            lam = ev(b, dpoly[t])
            if lam > 1.0001:
                rows.append((math.log(L[t]) / math.log(lam), b, lam, t))
    rows.sort()
    print("\nONE GATE at a bias it keeps: the ten slowest-shrinking towers")
    print("  gamma    bias    slope   leaves  read-once  gate")
    for g, b, lam, t in rows[:10]:
        print(f"  {g:6.4f}  {b:6.4f}  {lam:6.4f}   {L[t]:2d}      {'yes' if support[t] == L[t] else 'no '}     "
              f"{formula(info, t, names)}")
    print(f"  (read-once value from the literature: {GOLDEN:.4f})")
    one_gate = [{"gamma": g, "bias": b, "slope": float(lam), "leaves": L[t], "read_once": support[t] == L[t],
                 "gate": formula(info, t, names)} for g, b, lam, t in rows[:40]]

    # ---- two gates used in turn ----
    P = np.array([poly[t] for t in cls])
    D = np.array([dpoly[t] for t in cls])
    G = np.linspace(0.002, 0.998, 1993)
    F = np.array([ev(G, p) for p in P])                # F[i] = f_i on the grid
    pairs = []
    for i, t1 in enumerate(cls):
        mid = np.clip(F[i], 0.0, 1.0)
        H = np.array([ev(mid, p) for p in P[i:]]) - G[None, :]      # f_j(f_i(b)) - b for j >= i
        js, ks = np.nonzero(H[:, :-1] * H[:, 1:] < 0)
        for j, k in zip(js.tolist(), ks.tolist()):
            t2 = cls[i + j]
            h = lambda b: ev(ev(b, poly[t1]), poly[t2]) - b
            lo, hi = G[k], G[k + 1]
            for _ in range(60):
                m = (lo + hi) / 2
                if h(lo) * h(m) <= 0:
                    hi = m
                else:
                    lo = m
            b = (lo + hi) / 2
            lam = ev(b, dpoly[t1]) * ev(ev(b, poly[t1]), dpoly[t2])
            if lam > 1.0001:
                pairs.append((math.log(L[t1] * L[t2]) / math.log(lam), b, lam, t1, t2))
    pairs.sort()
    print("\nTWO GATES in turn: the ten slowest-shrinking towers")
    print("  gamma    bias    leaves   both read-once   lower gate   /   upper gate")
    for g, b, lam, t1, t2 in pairs[:10]:
        ro2 = support[t1] == L[t1] and support[t2] == L[t2]
        print(f"  {g:6.4f}  {b:6.4f}  {L[t1]:2d}*{L[t2]:<2d}     {'yes' if ro2 else 'no '}        "
              f"{formula(info, t1, names)}   /   {formula(info, t2, names)}")
    best_ro = min((p for p in pairs if support[p[3]] == L[p[3]] and support[p[4]] == L[p[4]]), default=None)
    best_rep = min((p for p in pairs if not (support[p[3]] == L[p[3]] and support[p[4]] == L[p[4]])), default=None)
    print(f"\nbest pair of read-once gates: gamma {best_ro[0]:.4f}   (literature value for read-once: {GOLDEN:.4f})")
    print(f"best pair with a repeated variable somewhere: gamma {best_rep[0]:.4f}:  "
          f"{formula(info, best_rep[3], names)}   /   {formula(info, best_rep[4], names)}")
    print("pairs found:", len(pairs), "| pairs below the read-once value:",
          sum(1 for p in pairs if p[0] < GOLDEN - 1e-6))
    summary = {"gates": len(cls), "one_gate_towers": len(rows), "two_gate_towers": len(pairs),
               "one_gate_below_read_once": sum(1 for r in rows if r[0] < GOLDEN - 1e-6),
               "two_gate_below_read_once": sum(1 for p in pairs if p[0] < GOLDEN - 1e-6),
               "best_one_gate": rows[0][0],
               "best_repeating_one_gate": min(r[0] for r in rows if support[r[3]] < L[r[3]]),
               "best_read_once_pair": best_ro[0], "best_repeating_pair": best_rep[0],
               "read_once_value": GOLDEN}
    with open(os.path.join(HERE, "towers.json"), "w", encoding="utf-8") as fh:
        json.dump({"summary": summary,
                   "read_once_frontier_bias_half": {str(s): float(v) for s, v in ro.items()},
                   "repeating_best_by_size": {str(s): [float(v[0]), formula(info, v[1], names)]
                                              for s, v in sorted(by_size.items())},
                   "one_gate": one_gate,
                   "two_gates": [{"gamma": g, "bias": b, "leaves": [L[t1], L[t2]],
                                  "lower": formula(info, t1, names), "upper": formula(info, t2, names)}
                                 for g, b, lam, t1, t2 in pairs[:60]]}, fh, indent=1)


if __name__ == "__main__":
    main()
