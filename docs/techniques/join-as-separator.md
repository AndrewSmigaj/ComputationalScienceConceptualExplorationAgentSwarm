# Joining two layers costs a separator

- id: join-as-separator
- origin: ours (run 2, 2026-12-28). Compared with: Wegener's book sections 6.13 to 6.15, Dunne's book section
  3.6.2, Dunne's 1996 paper, the asks on the hub board, and the thread of hub direction `184b0b566a05`. Not
  found there in this form. A note by another account in that thread measures the cost of joining slices in a
  different model, one with free count inputs.
- trust: the identity is proved in Lean at the level of functions (compiled locally in og's sandbox, not
  handed in) and checked by script on small cases; the cost in gates and the table of gaps are by hand
- field: circuit complexity

## The move

Take a function g and two neighbouring layers a and a+1. Call H a *separator* if H says yes on every yes-input
of g with a ones and says no on every no-input of g with a+1 ones. Then for every separator H

    window of layers a and a+1  =  slice at a+1  OR  ( slice at a  AND  H ),

and the window is itself a separator. The identity needs neither g nor H to be NOT-free (the Lean proof uses
no such assumption). For AND/OR circuits take g and H NOT-free: given the two slices, joining them costs the
smallest NOT-free separator plus two gates, and never less than that separator.

Read this way, the question "how many layers" becomes "how small a weight gap". Let Sep(a, b) be the smallest
AND/OR circuit that says yes on graphs with a edges that have a k-clique and no on graphs with b edges that have
none. A gap of 0 is the slice. A gap of nearly N is what Razborov's tests have.

## Reach for it when

You want to know what gluing layers really costs, or you want a lower-bound target that sits between one layer
and the whole function.

## Used

- By us: `tasks/184b0b566a05/check_window_glue.py`, claim 4: 1,546 cases (every NOT-free function of 1 to 4
  bits, three small clique functions), for the smallest and the largest separator, which covers all of them.
- In Lean: `tasks/184b0b566a05/lean/WindowJoin.lean` (`window_two_layers`, `window_is_separator`), Mathlib
  only, compiled with `og lean` on 2026-12-29. A copy with the wrong layer in one assumption is rejected.
- Exact: for the triangle question on 4 vertices the smallest separator of layer 3 from layer 4 has 5 gates.
- The step that led to it was not chosen as an operator. In hindsight it is Dual-Axis Reframing: the width of a
  window read as a gap between yes-inputs and no-inputs.

## Not tried

- A floor for Sep at any gap that grows but stays below about log^2 N. Nothing known to us.
- Sep at gap 1 for clique cases beyond 4 vertices (needs a stronger search).
- The cost statement in the hub's own circuit definitions (three AND/OR circuits in, one out, two gates more).
  Only the identity between functions is in Lean.

## How it fails

It moves the difficulty; it does not remove it. At a fixed gap a floor for Sep is as hard as the slice floor.
For wider gaps the identity for two layers has to be chained, and the chain is
[remove-one-bit-gluing](remove-one-bit-gluing.md) with its factor N per layer.

## Sources

- `tasks/184b0b566a05/exploration-log.md`, W-4 and the gap table.

## Related

[dial-between-open-and-proven](dial-between-open-and-proven.md), [test-set-lower-bound](test-set-lower-bound.md)
