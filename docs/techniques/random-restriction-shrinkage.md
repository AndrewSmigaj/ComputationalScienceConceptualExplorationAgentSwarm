# Shrinkage under random restrictions

- id: random-restriction-shrinkage
- origin: known (Subbotovskaya 1961; Hastad 1998; Tal 2014; for read-once formulas Hastad, Razborov and Yao 1995)
- trust: cited, one source opened (Hastad, Razborov and Yao); the others cited from memory. The first-order
  identity below is checked by script.
- field: formula complexity

## The move

Leave each variable free with probability p and fix the rest by fair coins. A formula of size L is left, on
average, with far fewer than p * L leaves, because a fixed input can kill the gate above it. If the average is
about p^gamma * L, gamma is the shrinkage exponent of the class: 2 for all AND/OR formulas with negated inputs,
about 3.27 for formulas that use each variable once. A function that provably keeps some size after the
restriction must therefore have started large. That is how the cubic formula lower bounds are obtained.

At very small p only one variable survives at a time, and then the expected size is exactly p times the total
influence of the function (the expected number of inputs whose flip changes the output).

## Reach for it when

You want a lower bound on formula size, or you want to compare how robust two formulas are to losing inputs.

## Used

- By us, run on hub question `475edf736ec8` (2026-12-29): exact expected size after restriction for every
  monotone function of 5 variables and every function of 4 variables (`tasks/475edf736ec8/profiles.py`).
- The slope at p = 0 equals the total influence on all 7,579 monotone functions of 5 variables.

## Not tried

- Restrictions that are biased or only partly independent (hub question `2c6171e2534c` works on these).
- The spread of the size after restriction, not only its mean.

## How it fails

- Two yardsticks hide under one word. Counting what constant propagation leaves is not the smallest formula of
  what is left; for the hub's family at depth 2 the first gives 2.3154 and the second 2.3712.
- A "sharp exponent" over a fixed window of p with a fixed constant is a third quantity. For the hub's family it
  settles at 3.14 while the scaling exponent is 3.97.
- The monotone value is open (between 2 and 3.27), so nothing here separates monotone from general yet.

## Sources

- J. Hastad, A. Razborov, A. Yao, On the shrinkage exponent for read-once formulae, Theoretical Computer
  Science 141 (1995). Author's copy opened 2026-12-29.
- J. Hastad, The shrinkage exponent of de Morgan formulas is 2 (1998); A. Tal (2014). From memory.

## Related

[tower-exponent-from-slope](tower-exponent-from-slope.md), [influence-against-size](influence-against-size.md),
[similarity-variable](similarity-variable.md)
