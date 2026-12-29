#!/usr/bin/env python3
"""Tells the lab item on free slices, as it stands, from its sound version.

The no-tests are the colourings of v vertices with c colours; two vertices are joined exactly when their
colours differ, so a colouring has some number m of edges out of N = v(v-1)/2. An approximator holds an
indicator of a set X of vertices, which says yes on a colouring exactly when the vertices of X all get
different colours. The theorem's argument uses that such an indicator says yes on at least half of ALL the
colourings.

The item as it stands keeps only the colourings with one number of edges m and gives one ground for doing
so: they are at least one in N+1 of all. The sound version needs the indicator to say yes on at least half
of the colourings KEPT, and gets it from the class itself: among the colourings with exactly m edges, two
given vertices have the same colour in a share of exactly 1 - m/N.

This script goes through every colouring for small v and c, with X a pair of vertices, and writes out:
 - the classes that hold at least one colouring in N+1 and on fewer than half of which the indicator says
   yes, although it says yes on at least half of all the colourings (so the item's ground is not enough);
 - whether the share 1 - m/N is exact in every class (what the sound version rests on);
 - how the commonest class fares in each case (in these small cases it does reach half: the step is not
   shown false here, only not justified by its ground).

  python3 tell_commonest.py        writes commonest.json
"""
import itertools
import json
from fractions import Fraction as Fr

CASES = [(v, c) for c in (2, 3, 4) for v in range(3, 8) if c**v <= 20000]
HALF = Fr(1, 2)


def classes(v, c):
    """{m: [colourings with m edges, those among them where vertices 0 and 1 differ]}"""
    found = {}
    pairs = list(itertools.combinations(range(v), 2))
    for colouring in itertools.product(range(c), repeat=v):
        m = sum(colouring[i] != colouring[j] for i, j in pairs)
        size_and_yes = found.setdefault(m, [0, 0])
        size_and_yes[0] += 1
        size_and_yes[1] += colouring[0] != colouring[1]
    return found


def main():
    short, exact, inexact, commonest = [], 0, 0, []
    for v, c in CASES:
        n, total, found = v * (v - 1) // 2, c**v, classes(v, c)
        overall = Fr(sum(yes for _, yes in found.values()), total)
        assert overall == 1 - Fr(1, c) and overall >= HALF
        for m, (size, yes) in sorted(found.items()):
            if Fr(size - yes, size) == 1 - Fr(m, n):
                exact += 1
            else:
                inexact += 1
            if Fr(size, total) * (n + 1) >= 1 and Fr(yes, size) < HALF:
                short.append(
                    {
                        "vertices": v,
                        "colours": c,
                        "edges": m,
                        "share_of_all": str(Fr(size, total)),
                        "one_in_N_plus_1": str(Fr(1, n + 1)),
                        "indicator_says_yes_on": str(Fr(yes, size)),
                        "indicator_says_yes_on_of_all": str(overall),
                    }
                )
        m, (size, yes) = max(found.items(), key=lambda item: (item[1][0], item[0]))
        commonest.append(
            {"vertices": v, "colours": c, "edges": m, "indicator_says_yes_on": str(Fr(yes, size))}
        )
    out = {
        "cases": [{"vertices": v, "colours": c} for v, c in CASES],
        "classes_where_the_share_is_exactly_1_minus_m_over_N": exact,
        "classes_where_it_is_not": inexact,
        "classes_of_one_in_N_plus_1_where_the_indicator_falls_short_of_half": short,
        "commonest_class": commonest,
        "commonest_classes_short_of_half": sum(Fr(one["indicator_says_yes_on"]) < HALF for one in commonest),
    }
    with open("commonest.json", "w") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
