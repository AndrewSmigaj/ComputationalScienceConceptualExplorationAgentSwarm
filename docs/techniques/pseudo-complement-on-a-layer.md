# Pseudo-complement on a layer

- id: pseudo-complement-on-a-layer
- origin: known (Berkowitz 1982)
- trust: cited, source opened (Wegener's book, section 6.13); proved in Lean on the hub by another account (not
  checked by us)
- field: circuit complexity

## The move

Among inputs with exactly l ones out of n, "x_i is 0" says the same as "at least l of the other n-1 inputs are 1".
The second form needs no NOT. So a circuit with NOT gates, for a function that only has to be right on layer l,
becomes an AND/OR circuit:

1. push every NOT down to the inputs (at most doubles the size);
2. replace each negated input by that count over the other inputs;
3. clamp: (circuit AND "at least l ones") OR "more than l ones".

The cost is the circuit's size, doubled, plus n counts: a polynomial. For a slice function, AND/OR size and
ordinary size therefore agree up to a polynomial.

## Reach for it when

A NOT stands in the way and every input that matters has the same number of ones. Or: you want a lower bound for
all circuits and can only argue about AND/OR circuits.

## Used

- Literature: the reason a floor for one slice of an NP function is a floor for all circuits.
- On the hub: the whole slice route of the Not-equal side rests on it (the conditional `5fdbf86a309b`). A note by
  another account on `e27bed259646` reports a public Lean proof with the bound 2s + 14n^3.
- By us: trail 2 of run 1. Used for a second job in [remove-one-bit-gluing](remove-one-bit-gluing.md).

## Not tried

A version for inputs spread over a few layers that costs less than the factor N per layer of
[remove-one-bit-gluing](remove-one-bit-gluing.md).

## How it fails

It needs one layer. On two layers no NOT-free function of the other inputs can stand in for a negated input in a
way that does not depend on the function being computed. Dunne (1996) says exactly which pairs of clamps allow
such a stand-in ("ceilings"); a window of two or more layers is not one of them (by hand, run 2).

## Sources

- Wegener, *The Complexity of Boolean Functions* (1987), section 6.13. Opened.
- Dunne, "Ceilings of Monotone Boolean Functions", J. Universal Computer Science 2 (1996). Opened: definitions
  and the two main theorems.
- Berkowitz (1982), Valiant (1986), Wegener (1985): the originals. Not opened.

## Related

[remove-one-bit-gluing](remove-one-bit-gluing.md), [threshold-table](threshold-table.md),
[padding-to-one-layer](padding-to-one-layer.md)
