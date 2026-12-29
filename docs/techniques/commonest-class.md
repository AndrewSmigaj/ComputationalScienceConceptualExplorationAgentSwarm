# Keep the commonest class

- id: commonest-class
- origin: known (the pigeonhole principle, used this way throughout combinatorics)
- trust: by hand
- field: combinatorics

## The move

A family of test inputs is spread over at most M values of some number (their weight, say). The commonest value
holds at least one test in M. Keep only that class. A counting proof that can afford to lose a factor M still
goes through, and now every test shares one number.

## Reach for it when

A proof works over a spread of cases and you need all the cases to have the same weight, size or shape.

## Used

- By us: W-3 of run 2. Razborov's no-tests have many different edge counts. Keeping the commonest edge count
  makes every slice of clique equal a plain count on the tests that remain.

## Not tried

Nothing to list.

## How it fails

A share of all the tests is not a share of the tests the proof needs. In W-3 the proof needs half of the
no-tests to be answered wrongly by a certain approximating circuit. One class in M could in principle lie
entirely inside the other half. The repair (found 2026-12-29, by hand): first keep only the typical no-tests,
those whose colour classes have nearly equal sizes, where the proof's estimate holds for every single class of
equal shape; then take the commonest edge count among those. The first write-up of W-3 skipped this.

The general rule: pigeonhole after restricting to where the estimate is uniform, not before.

## Sources

- None needed for the principle. The repair is in `tasks/184b0b566a05/exploration-log.md` (2026-12-29).

## Related

[test-set-lower-bound](test-set-lower-bound.md), [free-parts-test](free-parts-test.md)
