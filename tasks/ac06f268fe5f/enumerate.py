#!/usr/bin/env python3
"""Exhaustive check for OpenGoat pnp task ac06f268fe5f.

Family (as enumerated on task 02faa258c11e): 5x5 arrays M whose support S is a 0/1 matrix of rank 2, each support
cell holding one of six letters; E = cells holding a,b,c and O = cells holding d,e,f; every letter used;
det(E - O) != 0; det M = (abc - def) * q for a quadratic form q.  For those with rank(Hessian q) = 4 this script
reports how many distinct lines the six columns of a kernel basis span, and the principal 4x4 minors.

Usage: enumerate.py [cell counts ...]   (default: all six support types 18 20 21 22 23 24)
Every array counted as retained passed an exact polynomial identity det M == (abc - def) * q; floating point
determinants (of small integer matrices, rounded) are used only as necessary-condition filters before that.
"""
import sys, time, itertools, json
from fractions import Fraction
from collections import Counter
from multiprocessing import Pool
import numpy as np

# support types up to transpose: p left columns; u rows supported on the left block only; v rows on the right only
TYPES = {18: (2, 1, 2), 20: (2, 1, 1), 21: (2, 0, 2), 22: (2, 1, 0), 23: (2, 0, 1), 24: (1, 0, 1)}
PTS = [((3, 4, 10), (2, 5, 12)), ((1, 6, 20), (3, 5, 8)), ((2, 9, 14), (3, 7, 12))]  # points with abc == def
PERMS = []
for _s in itertools.permutations(range(5)):
    _inv = sum(1 for i in range(5) for j in range(i + 1, 5) if _s[i] > _s[j])
    PERMS.append((-1 if _inv % 2 else 1, _s))
PAIRS = [(i, j) for i in range(6) for j in range(i, 6)]
LETTERS = "abcdef"


def support(n):
    p, u, v = TYPES[n]
    S = np.ones((5, 5))
    S[:u, p:] = 0
    S[u:u + v, :p] = 0
    rt = [0] * u + [1] * v + [2] * (5 - u - v)
    ct = [0] * p + [1] * (5 - p)
    cells = [(i, j) for i in range(5) for j in range(5) if S[i, j]]
    assert len(cells) == n
    return S, rt, ct, cells


def mats(masks, cells):
    masks = np.asarray(masks, dtype=np.int64)
    A = np.zeros((len(masks), 5, 5))
    for b, (i, j) in enumerate(cells):
        A[:, i, j] = (masks >> b) & 1
    return A


def idet(A):
    if len(A) == 0:
        return np.zeros(0, dtype=np.int64)
    return np.rint(np.linalg.det(A)).astype(np.int64)


# ---- stage 1: parity masks E with det(E + tO) = det(E) (1 - t^3)(1 - t)^2 and det E != 0 --------------------
# (1 - t)^3 divides det(E + tO) because rank S = 2, so the identity holds iff it holds at t = 0, -1, 2.
def s1_chunk(args):
    n, start, stop = args
    S, rt, ct, cells = support(n)
    m = np.arange(start | 1, stop, 2, dtype=np.int64)  # E holds cell 0; the others are their complements
    E = mats(m, cells)
    d0 = idet(E)
    k = d0 != 0
    m, E, d0 = m[k], E[k], d0[k]
    O = S[None] - E
    k = idet(E - O) == 8 * d0
    m, E, O, d0 = m[k], E[k], O[k], d0[k]
    k = idet(E + 2 * O) == -7 * d0
    return m[k]


def group_perms(rt, ct, cells):
    idx = {c: b for b, c in enumerate(cells)}

    def typed(types):
        return [p for p in itertools.permutations(range(5)) if all(types[p[i]] == types[i] for i in range(5))]
    return [[idx[(rp[i], cp[j])] for (i, j) in cells] for rp in typed(rt) for cp in typed(ct)]


def canon(masks, G, n):
    full = (1 << n) - 1
    best = np.full(len(masks), full + 1, dtype=np.int64)
    bits = [(masks >> b) & 1 for b in range(n)]
    for g in G:
        img = np.zeros(len(masks), dtype=np.int64)
        for b in range(n):
            img |= bits[b] << g[b]
        best = np.minimum(best, np.minimum(img, full ^ img))
    return best


# ---- stage 2: colourings --------------------------------------------------------------------------------------
# A class X of parity mask P (the cells of one letter) must satisfy det(P - X) = 0 (the letter divides det of the
# parity part) and det(S + sX) = k s^3 (F = +-s and q = q_xx s^2 there, by translation invariance of q).
def classes(P, S, cells):
    bits = [b for b in range(len(cells)) if P >> b & 1]
    m = len(bits)
    Pm = mats([P], cells)[0]
    out = []
    CH = 1 << 17
    for start in range(0, 1 << m, CH):
        k = np.arange(start, min(start + CH, 1 << m), dtype=np.int64)
        sub = np.zeros(len(k), dtype=np.int64)
        for t, b in enumerate(bits):
            sub |= ((k >> t) & 1) << b
        sub = sub[(sub != 0) & (sub != P)]
        X = mats(sub, cells)
        kk = idet(Pm[None] - X) == 0
        sub, X = sub[kk], X[kk]
        d1 = idet(S[None] + X)
        kk = idet(S[None] - X) == -d1
        sub, X, d1 = sub[kk], X[kk], d1[kk]
        kk = idet(S[None] + 2 * X) == 8 * d1
        out.append(sub[kk])
    return np.concatenate(out) if out else np.zeros(0, dtype=np.int64)


def partitions(P, cls, n):
    """Unordered partitions of P into three classes, all from cls."""
    look = np.zeros(1 << n, dtype=bool)
    look[cls] = True
    low = P & -P
    res = []
    for X1 in cls[(cls & low) != 0].tolist():
        R = P ^ X1
        lowR = R & -R
        cand = cls[((cls & X1) == 0) & ((cls & lowR) != 0)]
        X3 = R ^ cand
        cand = cand[(X3 != 0) & look[X3]]
        if len(cand):
            a = np.empty((len(cand), 3), dtype=np.int64)
            a[:, 0] = X1
            a[:, 1] = cand
            a[:, 2] = R ^ cand
            res.append(a)
    return np.concatenate(res) if res else np.zeros((0, 3), dtype=np.int64)


def side_ok(parts, cells):
    """Necessary: the product of the three letters of one parity divides the determinant of that parity's part."""
    if len(parts) == 0:
        return parts
    keep = np.ones(len(parts), bool)
    CH = 200000
    for st in range(0, len(parts), CH):
        p = parts[st:st + CH]
        X = [mats(p[:, k], cells) for k in range(3)]
        ok = np.ones(len(p), bool)
        for vals in [(0, 2, 3), (0, 5, 7), (2, 0, 3), (5, 0, 7), (2, 3, 0), (5, 7, 0)]:
            idx = np.nonzero(ok)[0]
            if len(idx) == 0:
                break
            ok[idx] = idet(vals[0] * X[0][idx] + vals[1] * X[1][idx] + vals[2] * X[2][idx]) == 0
        keep[st:st + CH] = ok
    return parts[keep]


def detpoly(col):
    P = {}
    for sg, s in PERMS:
        e = [0] * 6
        for i in range(5):
            c = col[i][s[i]]
            if c < 0:
                break
            e[c] += 1
        else:
            t = tuple(e)
            P[t] = P.get(t, 0) + sg
    return {k: v for k, v in P.items() if v}


def qcoeffs(P):
    q = []
    for i, j in PAIRS:
        e = [1, 1, 1, 0, 0, 0]
        e[i] += 1
        e[j] += 1
        q.append(P.get(tuple(e), 0))
    return tuple(q)


def exact_ok(P, q):
    FQ = {}
    for (i, j), c in zip(PAIRS, q):
        if c:
            for base, sg in (((1, 1, 1, 0, 0, 0), 1), ((0, 0, 0, 1, 1, 1), -1)):
                e = list(base)
                e[i] += 1
                e[j] += 1
                t = tuple(e)
                FQ[t] = FQ.get(t, 0) + sg * c
    return {k: v for k, v in FQ.items() if v} == P


def fdet(A):
    A = [[Fraction(x) for x in r] for r in A]
    n = len(A)
    d = Fraction(1)
    for c in range(n):
        p = next((i for i in range(c, n) if A[i][c] != 0), None)
        if p is None:
            return Fraction(0)
        if p != c:
            A[c], A[p] = A[p], A[c]
            d = -d
        d *= A[c][c]
        for i in range(c + 1, n):
            f = A[i][c] / A[c][c]
            if f:
                A[i] = [x - f * y for x, y in zip(A[i], A[c])]
    return d


def analyze(q):
    """q: 21 coefficients. Returns (rank, ones_in_kernel, lines, minors, signature, kernel)."""
    H = [[0] * 6 for _ in range(6)]
    for (i, j), c in zip(PAIRS, q):
        if i == j:
            H[i][i] = 2 * c
        else:
            H[i][j] = H[j][i] = c
    ones = all(sum(r) == 0 for r in H)
    A = [[Fraction(x) for x in r] for r in H]
    piv = []
    r = 0
    for c in range(6):
        p = next((i for i in range(r, 6) if A[i][c] != 0), None)
        if p is None:
            continue
        A[r], A[p] = A[p], A[r]
        inv = 1 / A[r][c]
        A[r] = [x * inv for x in A[r]]
        for i in range(6):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [x - f * y for x, y in zip(A[i], A[r])]
        piv.append(c)
        r += 1
    if r != 4:
        return (r, ones, None, None, None, None)
    basis = []
    for fc in [c for c in range(6) if c not in piv]:
        v = [Fraction(0)] * 6
        v[fc] = Fraction(1)
        for i, pc in enumerate(piv):
            v[pc] = -A[i][fc]
        basis.append(v)
    u, v = basis
    reps = []   # one representative column per line
    cls = []
    for i in range(6):
        w = (u[i], v[i])
        if w == (0, 0):
            cls.append(-1)
            continue
        for k, z in enumerate(reps):
            if w[0] * z[1] - w[1] * z[0] == 0:
                cls.append(k)
                break
        else:
            reps.append(w)
            cls.append(len(reps) - 1)
    minors = Counter()
    for I in itertools.combinations(range(6), 4):
        minors[int(fdet([[H[a][b] for b in I] for a in I]))] += 1
    # signature: sizes of the line classes split by parity, e.g. ((2,1),(1,2))
    sig = tuple(sorted((sum(1 for i in range(3) if cls[i] == k), sum(1 for i in range(3, 6) if cls[i] == k))
                       for k in range(len(reps))))
    ker = [[str(x) for x in u], [str(x) for x in v]]
    return (4, ones, len(reps), tuple(sorted(minors.items())), sig, ker)


def work(args):
    n, E = args
    t0 = time.time()
    S, rt, ct, cells = support(n)
    full = (1 << n) - 1
    O = full ^ E
    cE = classes(E, S, cells)
    cO = classes(O, S, cells)
    PE = side_ok(partitions(E, cE, n), cells)
    PO = side_ok(partitions(O, cO, n), cells)
    stat = dict(n=n, E=E, nE=bin(E).count("1"), clsE=len(cE), clsO=len(cO), PE=len(PE), PO=len(PO))
    out = dict(retained=0, ranks=Counter(), ones_fail=0, r4=Counter(), q4=Counter(), wit={}, numeric_only=0)
    if len(PE) == 0 or len(PO) == 0:
        stat["sec"] = round(time.time() - t0, 1)
        return stat, out
    uE, invE = np.unique(PE, return_inverse=True)
    invE = invE.reshape(PE.shape)
    uO, invO = np.unique(PO, return_inverse=True)
    invO = invO.reshape(PO.shape)
    XE = mats(uE, cells)
    YO = mats(uO, cells)
    # pair condition: letters x (in abc) and y (in def) both set to 1+s, the rest 1, lies on abc = def
    compat = np.zeros((len(uE), len(uO)), bool)
    for i in range(len(uE)):
        Z = XE[i][None] + YO
        ok = idet(S[None] + Z) == 0
        idx = np.nonzero(ok)[0]
        ok[idx] = idet(S[None] - Z[idx]) == 0
        idx = np.nonzero(ok)[0]
        ok[idx] = idet(S[None] + 2 * Z[idx]) == 0
        compat[i] = ok
    A = compat[:, invO[:, 0]] & compat[:, invO[:, 1]] & compat[:, invO[:, 2]]
    ME = [sum(pt[0][k] * XE[invE[:, k]] for k in range(3)) for pt in PTS]
    MO = [sum(pt[1][k] * YO[invO[:, k]] for k in range(3)) for pt in PTS]

    def colours(part, base):
        c = [-1] * n
        for k in range(3):
            x = int(part[k])
            for b in range(n):
                if x >> b & 1:
                    c[b] = base + k
        return c
    colO = {}
    cache = {}
    for e in range(len(PE)):
        os_ = np.nonzero(A[invE[e, 0]] & A[invE[e, 1]] & A[invE[e, 2]])[0]
        for t in range(len(PTS)):
            if len(os_) == 0:
                break
            os_ = os_[idet(ME[t][e][None] + MO[t][os_]) == 0]
        if len(os_) == 0:
            continue
        ce = colours(PE[e], 0)
        for o in os_.tolist():
            co = colO.get(o)
            if co is None:
                co = colO[o] = colours(PO[o], 3)
            col = [[-1] * 5 for _ in range(5)]
            for b, (i, j) in enumerate(cells):
                col[i][j] = ce[b] if ce[b] >= 0 else co[b]
            P = detpoly(col)
            q = qcoeffs(P)
            if not exact_ok(P, q):
                out["numeric_only"] += 1
                continue
            out["retained"] += 1
            a = cache.get(q)
            if a is None:
                a = cache[q] = analyze(q)
            out["ranks"][a[0]] += 1
            if not a[1]:
                out["ones_fail"] += 1
            if a[0] == 4:
                key = (a[2], a[3], a[4])
                out["r4"][key] += 1
                out["q4"][q] += 1
                if key not in out["wit"]:
                    rows = ["".join(LETTERS[c] if c >= 0 else "." for c in r) for r in col]
                    out["wit"][key] = dict(array=rows, q=list(q), kernel=a[5])
    stat["sec"] = round(time.time() - t0, 1)
    return stat, out


def main():
    ns = [int(x) for x in sys.argv[1:]] or sorted(TYPES)
    summary = {}
    allq4 = Counter()
    with Pool(7) as pool:
        for n in ns:
            t0 = time.time()
            S, rt, ct, cells = support(n)
            assert np.linalg.matrix_rank(S) == 2
            CH = 1 << 18
            ms = np.concatenate(pool.map(s1_chunk, [(n, st, min(st + CH, 1 << n)) for st in range(0, 1 << n, CH)]))
            reps = np.unique(canon(ms, group_perms(rt, ct, cells), n))
            print("n=%d type=%s masks=%d (with complements %d) classes of masks=%d  [%.0fs]"
                  % (n, TYPES[n], len(ms), 2 * len(ms), len(reps), time.time() - t0), flush=True)
            res = pool.map(work, [(n, int(E)) for E in reps], chunksize=1)
            tot = dict(retained=0, ranks=Counter(), ones_fail=0, r4=Counter(), wit={}, numeric_only=0)
            q4 = Counter()
            for stat, out in res:
                tot["retained"] += out["retained"]
                tot["ranks"] += out["ranks"]
                tot["ones_fail"] += out["ones_fail"]
                tot["r4"] += out["r4"]
                tot["numeric_only"] += out["numeric_only"]
                q4 += out["q4"]
                for k, w in out["wit"].items():
                    tot["wit"].setdefault(k, w)
            allq4 += q4
            slow = sorted(res, key=lambda r: -r[0]["sec"])[:3]
            print("  retained=%d ranks=%s rank4=%d distinct rank-4 q=%d ones-not-in-kernel=%d numeric-only-rejects=%d"
                  % (tot["retained"], dict(sorted(tot["ranks"].items())), tot["ranks"][4], len(q4), tot["ones_fail"],
                     tot["numeric_only"]), flush=True)
            for k, c in sorted(tot["r4"].items()):
                print("  rank4: lines=%d minors(value,count)=%s classes(abc,def)=%s arrays=%d" % (k[0], k[1], k[2], c))
            print("  slowest: %s  [%.0fs total]" % ([(s["nE"], s["clsE"], s["clsO"], s["PE"], s["PO"], s["sec"]) for s, _ in slow],
                                                    time.time() - t0), flush=True)
            summary[n] = dict(type=TYPES[n], mask_classes=len(reps), retained=tot["retained"],
                              ranks={str(k): v for k, v in tot["ranks"].items()}, distinct_q4=len(q4),
                              ones_fail=tot["ones_fail"],
                              rank4=[dict(lines=k[0], minors=k[1], classes=k[2], arrays=c, witness=tot["wit"][k])
                                     for k, c in sorted(tot["r4"].items())])
    print("TOTAL distinct rank-4 coefficient lists (as labelled): %d" % len(allq4))
    with open(__file__.rsplit("/", 1)[0] + "/results.json", "w") as f:
        json.dump(summary, f, indent=1)


if __name__ == "__main__":
    main()
