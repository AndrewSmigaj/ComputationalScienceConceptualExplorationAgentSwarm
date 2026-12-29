# A lower bound that only looks at test inputs

- id: test-set-lower-bound
- origin: known (Razborov 1985; Alon and Boppana 1987)
- trust: cited from memory. The proof was not opened again for this entry
- field: circuit complexity

## The move

Razborov's proof for clique bounds the size of any AND/OR circuit that says yes on every *yes-test* (a bare
k-clique and nothing else) and no on the *no-tests* (the fullest graphs with k-1 colour classes, drawn by
colouring the vertices at random). It never uses what the circuit answers on any other input, and it can afford
some wrong answers on the no-tests.

Two things follow at once:

1. Change the circuit in any way that keeps its answers on the tests, and the floor still holds for the result.
2. Any function that agrees with clique on the tests has the same floor.

## Reach for it when

You have changed a question (clamped it, handed the circuit extra inputs, kept only some inputs) and want to
know whether the 1985 floor survives. Ask only: are the answers on the tests the same?

## Used

- Literature: the floor for clique. The same remark is behind floors for functions that merely separate the
  tests (recalled, not opened).
- By us: W-3 ([free-parts-test](free-parts-test.md)) and the "proven" row of the gap table in
  [join-as-separator](join-as-separator.md), both by hand.

## Not tried

Other pairs of test families for clique whose weights lie closer together. The gap between the tests is the
dial of [dial-between-open-and-proven](dial-between-open-and-proven.md).

## How it fails

The tests are far apart in weight: yes-tests have few edges, no-tests have nearly all. On one layer no such pair
exists. Wegener (book, page 199) records the belief that the method cannot be applied directly to slice
functions, calls it a hypothesis, and asks for it to be made formal and proved.

## Sources

- Razborov (1985); Alon and Boppana (1987). Not opened; recalled.
- Wegener, *The Complexity of Boolean Functions* (1987), section 6.13, page 199. Opened.

## Related

[commonest-class](commonest-class.md), [restriction-and-planting](restriction-and-planting.md)
