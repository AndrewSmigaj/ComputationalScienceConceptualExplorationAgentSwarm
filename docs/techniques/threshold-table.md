# Counting without NOT: the threshold table

- id: threshold-table
- origin: known; proved on the hub
- trust: on the hub (accepted task `b78073fb1267`, read 2026-12-29; its proof not opened by us)
- field: circuit complexity

## The move

Let T(i, j) say "at least j of the first i bits are 1". Then

    T(i, j) = T(i-1, j)  OR  ( T(i-1, j-1) AND x_i ).

Filling the table gives an AND/OR circuit with at most 2(n+1)^2 gates for "at least l of these n bits are 1",
for every n and l.

## Reach for it when

A construction needs a count, a clamp ("0 below this layer, 1 above"), or a stand-in for a negated input, and
you must show the cost stays polynomial without NOT.

## Used

- On the hub: the first piece of the cut of the slice conditional.
- By us: the count in [remove-one-bit-gluing](remove-one-bit-gluing.md); the clamps in every window; the
  "plus a polynomial" in every bound of runs 1 and 2.

## Not tried

Nothing to list.

## How it fails

It is quadratic. Where the exact overhead matters (a floor "just above the overhead", as hub question
`08858df3ccde` asks), better constructions are known: sorting networks give about n log n (recalled, not
opened).

## Sources

- Hub task `b78073fb1267`.

## Related

[pseudo-complement-on-a-layer](pseudo-complement-on-a-layer.md)
