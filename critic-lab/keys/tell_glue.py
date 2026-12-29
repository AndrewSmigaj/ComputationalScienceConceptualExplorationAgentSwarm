#!/usr/bin/env python3
"""Tells the lab item on gluing one more layer onto a window, as stated for a monotone g, from the same
item stated for every g.

Inputs are strings of N bits; the weight of an input is its number of ones. The window [a, b] of g says no
below weight a, yes above weight b and what g says in between; the slice at layer l is the window [l, l].
For a <= b < N, with F the window [a, b] of g, S the slice of g at layer b+1 and z^j = z with bit j set to 0,
the identity is

    window [a, b+1] of g says yes on z   exactly when   S says yes on z
                                                        or at least N - b of F(z^1), ..., F(z^N) say yes.

Tested here on every input z, for every a <= b < N: every function of 1, 2 and 3 bits, and every monotone
function of 4 bits. With "g is monotone" it never fails. Without, it does; the smallest failure is written out.

  python3 tell_glue.py        writes glue.json
"""
import itertools
import json


def weight(z):
    return bin(z).count("1")


def window(g, a, b, z):
    w = weight(z)
    return False if w < a else True if w > b else g[z]


def right_side(g, n, a, b, z):
    yeses = sum(window(g, a, b, z & ~(1 << j)) for j in range(n))
    return window(g, b + 1, b + 1, z) or yeses >= n - b


def monotone(g, n):
    return all(g[z | (1 << j)] or not g[z] for z in range(1 << n) for j in range(n))


def failure(g, n, a, b):
    """the first input on which the two sides differ, or None"""
    for z in range(1 << n):
        if window(g, a, b + 1, z) != right_side(g, n, a, b, z):
            return z
    return None


def word(bit):
    return "yes" if bit else "no"


def main():
    tally = {"monotone": {"cases": 0, "failures": 0}, "not_monotone": {"cases": 0, "failures": 0}}
    smallest = None
    for n in (1, 2, 3, 4):
        for g in itertools.product((False, True), repeat=1 << n):
            kind = "monotone" if monotone(g, n) else "not_monotone"
            if n == 4 and kind == "not_monotone":
                continue
            for b in range(n):
                for a in range(b + 1):
                    tally[kind]["cases"] += 1
                    z = failure(g, n, a, b)
                    if z is None:
                        continue
                    tally[kind]["failures"] += 1
                    if smallest is None:
                        smallest = {
                            "N": n,
                            "g": {format(x, f"0{n}b"): word(g[x]) for x in range(1 << n)},
                            "a": a,
                            "b": b,
                            "z": format(z, f"0{n}b"),
                            "window": word(window(g, a, b + 1, z)),
                            "right_side": word(right_side(g, n, a, b, z)),
                        }
    out = {"bits": {"every_function": [1, 2, 3], "monotone_only": [4]}, **tally, "smallest_failure": smallest}
    with open("glue.json", "w") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
