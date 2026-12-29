# Restriction and planting

- id: restriction-and-planting
- origin: known (folklore; Dunne 1984 for slices of clique)
- trust: cited, source opened; our use checked by script in one case, the rest by hand
- field: circuit complexity

## The move

If fixing some inputs of f to 0 or 1 leaves the function g on the other inputs, then a circuit for f gives a
circuit for g that is no larger, and an AND/OR circuit stays AND/OR. So a floor for g is a floor for f.

Planting is choosing what to fix so that a function you can bound appears. In a graph question: keep u vertices
free, fix the graph on the other vertices, and put no edges across.

## Reach for it when

A function you can already bound might sit inside the one you care about. Or the other way: you suspect a
function is easy and want to rule out that it hides a hard one.

## Used

- Literature: Dunne (Wegener's Theorem 14.2): every slice of n/2-clique from its lowest layer up is the middle
  slice of the same question on 5n vertices with some inputs fixed.
- By us: W-2 of run 1. Fix a clique-free graph with a edges on the other vertices; then the window of layers a to
  a + C(u,2) of k-clique becomes k-clique on the u free vertices, on every input. Checked for one case (the
  triangle question on 6 vertices clamped to layers 1 to 7 becomes the triangle question on 4 vertices; claim 2
  of `check_window_glue.py`). With the Alon and Boppana bound this gives, by hand: windows of about log^6 N
  layers need more than polynomial size.

## Not tried

Planting something other than a smaller clique question inside a window.

## How it fails

The planted function lives on u vertices only. If u is at most about log N it has a circuit of polynomial size
in N whatever it is, so nothing follows: this is why windows narrower than about log^2 N are out of its reach.
The window must also start low enough for a clique-free graph with a edges to exist on the other vertices.

## Sources

- Wegener, *The Complexity of Boolean Functions* (1987), section 6.14. Opened.

## Related

[test-set-lower-bound](test-set-lower-bound.md), [padding-to-one-layer](padding-to-one-layer.md),
[dial-between-open-and-proven](dial-between-open-and-proven.md)
