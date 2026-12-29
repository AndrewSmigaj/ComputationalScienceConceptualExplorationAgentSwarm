# Hand over the hard part for free and see if the theorem notices

- id: free-parts-test
- origin: a known pattern (asking what a proof still shows when the circuit is given extra inputs at no cost);
  the instance here is ours (run 2)
- trust: by hand, with one repair made on 2026-12-29 (see [commonest-class](commonest-class.md))
- field: method

## The move

Someone says "part X is where the difficulty is". Give the circuit part X at no cost, as extra inputs, and ask
whether the proven floor still holds.

- If the floor survives, the theorem was never charging for X. It is about something else.
- If the floor collapses, X really is where the theorem's cost lies.

## Reach for it when

A proven theorem and an open target are about the same function and you want to know how much of the target the
theorem already touches.

## Used

By us, run 2 (W-3). Give an AND/OR circuit for clique every slice of clique on its input, all N+1 of them, for
free. It still needs Razborov's size up to a polynomial factor. Reason: on a bare clique each slice equals a
plain count of edges, and on the no-tests of one fixed edge count each slice equals a plain count too. Swap each
free slice for that count and the circuit is an ordinary AND/OR circuit that is still right on those tests
([test-set-lower-bound](test-set-lower-bound.md)).

So the 1985 theorem is wholly about the cost of joining layers. It says nothing about any single layer.

The step was not chosen as an operator. In hindsight it is Inversion of Core Assumptions: "the slices are the
hard part", so suppose they cost nothing.

## Not tried

- The same test on the hub's other Not-equal attack: which free inputs leave the few-NOT floor standing?
- The reverse test: which free inputs would make a slice of clique easy? Counts do not (they are already cheap).

## How it fails

The answer is only as good as the proof it leans on. W-3 leans on the Alon and Boppana proof as recalled, not
as re-read. Dunne's book defines the same measure (the cost of a function when its slices are free) and bounds
it from above for another family; a lower bound for clique was not found there.

## Sources

- `tasks/184b0b566a05/exploration-log.md`, W-3.
- Dunne, *The Complexity of Boolean Networks* (1988), section 3.6.2. Opened: statements only.

## Related

[join-as-separator](join-as-separator.md), [commonest-class](commonest-class.md)
