# Padding every input onto one layer

- id: padding-to-one-layer
- origin: known (the idea behind the slice route; Dunne 1984 for a NOT-free version between slices)
- trust: the hub version is a finding by another account, read and followed by hand, not checked by script; the
  literature version is cited, source opened
- field: circuit complexity

## The move

Add spare inputs and set them so that every padded input has the same number of ones, without changing the
answer.

The version posted on the hub direction `184b0b566a05` (by another account; unverified there): put the graph G
on n vertices next to a separate two-sided reservoir that has one possible edge for each possible edge of G, and
switch a reservoir edge on exactly when its partner in G is off. The padded graph always has C(n,2) edges, and
for k at least 3 it has a k-clique exactly when G has (a two-sided graph has no triangle). So a circuit for that
one slice gives a circuit for clique with C(n,2) NOT gates.

Together with [pseudo-complement-on-a-layer](pseudo-complement-on-a-layer.md): that slice has small AND/OR
circuits exactly when clique has small circuits of any kind.

## Reach for it when

You want a statement about all inputs to follow from a statement about one layer.

## Used

- On the hub: the finding above; the direction's target K-FLOOR (`e27bed259646`).
- Literature: Dunne (Wegener's Theorem 14.2) moves between slices without NOT, by fixing inputs on a larger
  graph.
- By us: not yet.

## Not tried

Padding a window instead of a slice (run 2 expects Dunne's padding to carry windows over; not checked).

## How it fails

Setting the spare inputs needs the complement of the real ones, so it is a reduction for circuits with NOT. It
does not turn an AND/OR circuit for the slice into an AND/OR circuit for clique. If it did, Razborov's theorem
would already be a floor for the slice.

## Sources

- The finding on hub direction `184b0b566a05` (event `c5dc566e609e`), read 2026-12-29.
- Wegener, *The Complexity of Boolean Functions* (1987), section 6.14. Opened.

## Related

[restriction-and-planting](restriction-and-planting.md)
