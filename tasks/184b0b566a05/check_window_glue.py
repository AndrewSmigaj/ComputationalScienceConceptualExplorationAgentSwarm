"""Exhaustive small-case check of four claims about clamped windows of a monotone function.

Setting. g is a monotone Boolean function of N bits. Its clamp to the window of layers [a, b] is
    W[a,b](z) = 0 if |z| < a,   g(z) if a <= |z| <= b,   1 if |z| > b.
A window of one layer is the slice.

Claim 1 (gluing one more layer on, NOT-free).
    Let F = W[a, a+t-1] and S = W[a+t, a+t] (the next slice). Put
        P(z) = [ at least N-a-t+1 of the N values F(z with bit j cleared), j = 0..N-1, are 1 ].
    Then  W[a, a+t] = P or S.
    P uses only F with inputs fixed to 0 and one threshold gate on top, so it is NOT-free whenever F is.

Claim 2 (a window wide enough contains a whole smaller clique problem).
    Triangle-on-6-vertices, clamped to [1, 7], with the edge {4,5} fixed present and every other edge
    that leaves vertices {0,1,2,3} fixed absent, is exactly triangle-on-4-vertices on the remaining 6 edges.

Claim 3 (when the slice term can be dropped).
    If no smallest yes-input of g sits on layer a+t, then W[a, a+t] = P alone. For k-clique this covers every
    layer above k(k-1)/2. This is the window form of a 1984 result of Dunne on a slice and the next slice up
    (Wegener, The Complexity of Boolean Functions, 1987, Theorem 14.3).

Claim 4 (what joining two neighbouring slices costs).
    Call H a separator for layers a and a+1 if H is monotone, says yes on every yes-input of g with a ones
    and no on every no-input of g with a+1 ones. Then for every separator H
        W[a, a+1] = W[a+1, a+1] or (W[a, a] and H),
    and W[a, a+1] is itself a separator. Checked with the smallest and the largest separator.

Run: python3 check_window_glue.py     (a couple of seconds; no input, no network)
"""
import itertools
import random


def weight(z):
    return bin(z).count("1")


def clamp(g, n, a, b):
    return [0 if weight(z) < a else 1 if weight(z) > b else g[z] for z in range(1 << n)]


def glue(f_tab, s_tab, n, a, t):
    need = n - a - t + 1
    out = []
    for z in range(1 << n):
        ones = sum(f_tab[z & ~(1 << j)] for j in range(n))
        out.append(1 if (ones >= need or s_tab[z]) else 0)
    return out


def all_monotone(n):
    """Every monotone function of n bits as a truth table (list of 0/1 of length 2^n)."""
    if n == 0:
        return [[0], [1]]
    prev = all_monotone(n - 1)
    out = []
    for lo in prev:
        for hi in prev:
            if all(x <= y for x, y in zip(lo, hi)):
                out.append(lo + hi)  # top bit 0 half, then top bit 1 half
    return out


def random_monotone(n, rng):
    terms = [rng.getrandbits(n) for _ in range(rng.randint(1, 2 * n))]
    return [1 if any(t & z == t for t in terms) else 0 for z in range(1 << n)]


def clique_function(v, k):
    """k-clique on v vertices; bit index = position of the edge in the lexicographic list of pairs."""
    edges = list(itertools.combinations(range(v), 2))
    index = {e: i for i, e in enumerate(edges)}
    masks = []
    for vs in itertools.combinations(range(v), k):
        m = 0
        for e in itertools.combinations(vs, 2):
            m |= 1 << index[e]
        masks.append(m)
    n = len(edges)
    return n, [1 if any(m & z == m for m in masks) else 0 for z in range(1 << n)], index


def check_claim_1(g, n):
    """Returns the number of (a, t) windows checked; raises on the first failure."""
    checked = 0
    for a in range(0, n + 1):
        f_tab = clamp(g, n, a, a)
        for t in range(1, n - a + 1):
            s_tab = clamp(g, n, a + t, a + t)
            got = glue(f_tab, s_tab, n, a, t)
            want = clamp(g, n, a, a + t)
            if got != want:
                raise AssertionError(f"claim 1 fails: n={n} a={a} t={t} g={g}")
            f_tab = want
            checked += 1
    return checked


def minimal_yes_layers(g, n):
    """Layers that hold a smallest yes-input of g (a yes-input all of whose one-bit-smaller inputs are no)."""
    return {weight(z) for z in range(1 << n)
            if g[z] and not any(g[z & ~(1 << j)] for j in range(n) if z >> j & 1)}


def check_claim_3(g, n):
    """Where the added layer holds no smallest yes-input, the slice term is not needed: W[a, a+t] = P alone."""
    layers = minimal_yes_layers(g, n)
    checked = 0
    for a in range(0, n + 1):
        for t in range(1, n - a + 1):
            if a + t in layers:
                continue
            nothing = [0] * (1 << n)
            if glue(clamp(g, n, a, a + t - 1), nothing, n, a, t) != clamp(g, n, a, a + t):
                raise AssertionError(f"claim 3 fails: n={n} a={a} t={t} g={g}")
            checked += 1
    return checked


def separators(g, n, a):
    """The smallest and the largest monotone function that is yes on layer-a yes-inputs, no on layer-(a+1) no-inputs."""
    light_yes = [y for y in range(1 << n) if weight(y) == a and g[y]]
    heavy_no = [y for y in range(1 << n) if weight(y) == a + 1 and not g[y]]
    smallest = [1 if any(y & z == y for y in light_yes) else 0 for z in range(1 << n)]
    largest = [0 if any(y & z == z for y in heavy_no) else 1 for z in range(1 << n)]
    return smallest, largest


def check_claim_4(g, n):
    checked = 0
    for a in range(0, n):
        low, high, both = clamp(g, n, a, a), clamp(g, n, a + 1, a + 1), clamp(g, n, a, a + 1)
        for h in separators(g, n, a):
            if [high[z] | (low[z] & h[z]) for z in range(1 << n)] != both:
                raise AssertionError(f"claim 4 fails: n={n} a={a} g={g}")
            checked += 1
        light_yes_ok = all(both[z] for z in range(1 << n) if weight(z) == a and g[z])
        heavy_no_ok = not any(both[z] for z in range(1 << n) if weight(z) == a + 1 and not g[z])
        if not (light_yes_ok and heavy_no_ok):
            raise AssertionError(f"claim 4 fails (the window is not a separator): n={n} a={a} g={g}")
    return checked


def main():
    rng = random.Random(20261228)
    total_functions = total_windows = 0

    for n in (1, 2, 3, 4):
        fs = all_monotone(n)
        for g in fs:
            total_windows += check_claim_1(g, n)
        total_functions += len(fs)
        print(f"claim 1: all {len(fs)} monotone functions of {n} bits pass")

    for n, count in ((5, 400), (6, 200), (7, 60)):
        for _ in range(count):
            total_windows += check_claim_1(random_monotone(n, rng), n)
        total_functions += count
        print(f"claim 1: {count} random monotone functions of {n} bits pass")

    for v, k in ((4, 3), (5, 3), (5, 4)):
        n, g, _ = clique_function(v, k)
        total_windows += check_claim_1(g, n)
        total_functions += 1
        print(f"claim 1: {k}-clique on {v} vertices ({n} bits) passes on every window")

    print(f"claim 1: {total_functions} functions, {total_windows} windows checked, no failure")

    n6, tri6, idx6 = clique_function(6, 3)
    n4, tri4, idx4 = clique_function(4, 3)
    window = clamp(tri6, n6, 1, 7)
    background = 1 << idx6[(4, 5)]
    for small in range(1 << n4):
        big = background
        for e, i in idx4.items():
            if small >> i & 1:
                big |= 1 << idx6[e]
        if window[big] != tri4[small]:
            raise AssertionError(f"claim 2 fails at {small}")
    print("claim 2: triangle-on-6 clamped to [1,7], restricted, equals triangle-on-4 on all 64 inputs")

    claim_3_windows = 0
    for n in (1, 2, 3, 4):
        claim_3_windows += sum(check_claim_3(g, n) for g in all_monotone(n))
    for v, k in ((4, 3), (5, 3), (5, 4)):
        n, g, _ = clique_function(v, k)
        claim_3_windows += check_claim_3(g, n)
    print(f"claim 3: no slice term needed where the added layer has no smallest yes-input: "
          f"{claim_3_windows} windows checked (all monotone functions of 1 to 4 bits, three clique functions)")

    claim_4_cases = 0
    for n in (1, 2, 3, 4):
        claim_4_cases += sum(check_claim_4(g, n) for g in all_monotone(n))
    for v, k in ((4, 3), (5, 3), (5, 4)):
        n, g, _ = clique_function(v, k)
        claim_4_cases += check_claim_4(g, n)
    print(f"claim 4: two-layer window = upper slice or (lower slice and separator): {claim_4_cases} cases checked")


if __name__ == "__main__":
    main()
