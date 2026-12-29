# Exact smallest circuits for small cases

- id: exact-small-case-search
- origin: known (ordinary computing practice); this program is ours (run 2)
- trust: checked by script
- field: computing

## The move

Find the true smallest two-input AND/OR circuit for a function that only has to be right on a chosen set of
inputs. Try 1 gate, then 2, and so on, and stop at the first size that works. Keep the search small with a
normal form that drops no circuit worth keeping: no gate that is constant, repeats an earlier gate, or equals the
target early; every gate but the last feeds a later gate; gates listed in rising order; the first gate chosen up
to the symmetry of the function.

Trust a search like this only after three things:

1. a second, slow search that shares none of the shortcuts agrees with it on many targets;
2. broken on purpose, the fast search makes that comparison fail;
3. every circuit it returns is evaluated again by other code.

## Reach for it when

A claim is about exact sizes, or you want fresh numbers for the smallest cases instead of remembered ones.

## Used

- By us, run 2: the triangle question on 4 vertices on every window of layers (9 gates on any window containing
  layer 3; 5 on windows starting at layer 4); all 168 NOT-free functions of 4 bits on every window; the smallest
  separator of layer 3 from layer 4 (5 gates).
- Files, in `tasks/184b0b566a05/`: `min_circuit.c` (the search), `circuit_search.py` (driver, re-evaluation),
  `check_min_circuit.py` (the slow search and the comparison: 2,348 targets agree; `--deep` for sizes up to 7),
  `window_table.py` and `window_table_results.json` (the tables).

## Not tried

The triangle question on 5 vertices (10 inputs). A SAT solver would be the next tool; none is installed, and
installing one is the owner's call. A note by another account on the hub reports exact values got that way.

## How it fails

- Reach: about 9 gates on 6 inputs (25 seconds). 10 inputs are beyond it.
- Cases this small can be flat. On 4 vertices one layer already costs as much as the whole question, so the
  table could not show the effect it was built to look for. A flat table is a "no" for that size only.
- The driver reused a stale program after an edit until it named the program by a hash of its source. Compare
  contents, not file times, on this computer's Windows drive.

- Formula size, run on `475edf736ec8` (2026-12-29): a table of the smallest formula of every function is quick
  where a circuit search is not, because a smallest formula splits into two smallest formulas. All 7,579
  monotone functions of 5 variables take one second (`tasks/475edf736ec8/atlas.py`). One program hung for ten
  minutes on exact fractions whose size cubes at every level: use decimals for sweeps, exact numbers for the
  comparisons that must be equal.

## Sources

- The files above.

## Related

[join-as-separator](join-as-separator.md)
