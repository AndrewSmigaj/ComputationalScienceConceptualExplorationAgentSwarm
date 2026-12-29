# Influence against size

- id: influence-against-size
- origin: known (Khrapchenko's bound; Boppana 1989; Impagliazzo and Kabanets 2016). We reached it by Latent
  Role Mutation on the shrinkage exponent.
- trust: cited, source opened (Impagliazzo and Kabanets); the inequality below is by hand; our tables are
  checked by script
- field: formula complexity, analysis of Boolean functions

## The move

Swap a question about restrictions for a question about one number. The total influence I(f) is the expected
number of inputs whose flip changes f. For every f and p the expected size after a random restriction is at
least p * I(f). So a class in which formulas of size L can have influence L^(1/gamma) cannot shrink faster than
p^gamma. General formulas reach sqrt(L) (exclusive-or), hence 2. Read-once formulas reach L^(1/3.27), hence
3.27. For monotone formulas the largest influence at a given size is not known.

## Reach for it when

A shrinkage question is stuck and you can compute influences, or you want a small-case table that bears on an
exponent.

## Used

- By us (`tasks/475edf736ec8/towers.py`, `profiles.py`): the largest influence at each size, read-once formulas
  against formulas that repeat a variable, for every function of at most 5 variables. Repeating never wins
  (for example 1.75 against 1.91 at 9 leaves). On 4 variables, general functions pass monotone ones at size 4.

## Not tried

- 6 variables and more.
- A proof that making two leaves of a read-once formula equal cannot lift influence above the read-once best.

## How it fails

- It only gives one direction: large influence caps the exponent; small influence proves nothing by itself.
- Small tables are dominated by small functions, where a single variable already has influence 1.

## Sources

- R. Impagliazzo, V. Kabanets, Fourier concentration from shrinkage, Computational Complexity (2016); author's
  copy opened 2026-12-29: average sensitivity of read-once formulas of size s is of order s^(1/3.27).
- A search summary (source not opened: the archive was unavailable) reports the monotone exponent as an open
  problem, conjectured to be the read-once value.

## Related

[random-restriction-shrinkage](random-restriction-shrinkage.md), [tower-exponent-from-slope](tower-exponent-from-slope.md),
[exact-small-case-search](exact-small-case-search.md)
