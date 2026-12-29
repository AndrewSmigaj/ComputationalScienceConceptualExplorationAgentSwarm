# Remove one bit, ask the layer below

- id: remove-one-bit-gluing
- origin: known (Dunne 1984) for one slice and the next; the window form is ours (run 1), built on it
- trust: cited, source opened; the window form is proved in Lean at the level of functions (compiled locally in
  og's sandbox, not handed in) and checked by script on small cases
- field: circuit complexity

## The move

To decide an input on layer b, clear one of its bits and ask a circuit that is right on layer b-1. Do this for
every bit and combine.

Dunne's form: if every smallest yes-input of f has exactly k ones, then

    slice at k+l (x) = ( OR over i of  slice at k+l-1 (x with bit i cleared)  AND  "at least k+l ones" )
                       OR "more than k+l ones",

so the slice at k+l costs at most about n times the slice at k+l-1.

The window form (W-1). Write W[a,b] for the function clamped to layers a to b (0 below, itself inside, 1 above),
F = W[a, a+t-1], and z^j for z with bit j cleared. Then for every NOT-free g on N bits

    W[a, a+t] (z) = [ at least N-a-t+1 of F(z^1), ..., F(z^N) are 1 ]  OR  slice at a+t (z).

So a window of t+1 layers costs at most N times the window of t layers, plus one slice, plus a count. The slice
term can be dropped when layer a+t holds no smallest yes-input (claim 3).

## Reach for it when

You have a circuit for one layer, or a run of layers, and want one more layer on top. Or: you want to show that
a statement about a fixed number of layers is no easier than the statement about one.

## Used

- Literature: Wegener's Theorem 14.3; Dunne's book, Theorem 3.25 (i).
- By us: run 1, idea W. `tasks/184b0b566a05/check_window_glue.py`, claims 1 and 3: 860 functions, 13,832
  windows, no failure.
- In Lean: `tasks/184b0b566a05/lean/WindowGlue.lean` (`window_glue`), Mathlib only, compiled with `og lean` on
  2026-12-29. It is stated as: for a at most b and b below N, the window of layers a to b+1 holds exactly when at
  least N-b of the inputs with one bit cleared are in the window of layers a to b, or the slice at b+1 holds.
- The operator that led to it: Latent Role Mutation (the counting trick of
  [pseudo-complement-on-a-layer](pseudo-complement-on-a-layer.md) given a second job).

## Not tried

The window form was not in the three sources we opened. Nothing after 1996 was looked at.

## How it fails

It pays a factor N for every layer added, so a window of w layers costs about N^(w-1) slices. For a fixed width
that is a polynomial. For a growing width it says nothing. The reverse does not hold either: the next slice up
can be far easier than the one below (Wegener 1986; his book, Theorem 14.4).

## Sources

- Wegener, *The Complexity of Boolean Functions* (1987), sections 6.13 to 6.15. Opened.
- Dunne, *The Complexity of Boolean Networks* (1988), section 3.6.2. Opened: statements, not proofs.
- Dunne (1984), Wegener (1986): the originals. Not opened.

## Related

[dial-between-open-and-proven](dial-between-open-and-proven.md), [join-as-separator](join-as-separator.md)
