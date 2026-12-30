# The exponent of a tower from one gate's slope

- id: tower-exponent-from-slope
- origin: known. Two opened sources state it, each with passages kept (`tasks/475edf736ec8/references.json`):
  Hastad, Razborov and Yao give Boppana's bound on the slope for read-once functions, and Mossel and O'Donnell
  give the same computation for noise in place of restrictions (their Proposition 8: iterating a function of
  total influence a > 1, a depth of about log_a(1/delta) is enough against noise of rate delta). From memory
  only, with no source opened, so not to be cited: Valiant's amplification, and in physics one step of
  renormalisation on a hierarchical lattice. We reached it by colliding the machine-learning frame (signal
  propagation through layers) with the biology frame (damage spreading in gene networks).
- trust: cited, sources opened and passages kept; our uses are checked by script, and for one gate proved in
  Lean
- field: formula complexity, probability

## The move

For a gate g without NOT, let f_g(b) be the chance that g outputs 1 when each input is 1 with chance b. Its
slope f_g'(b) is the gate's total influence at bias b. Build a tower: g applied to copies of itself, k levels.
At a bias the tower keeps (f_g(b) = b), a small disturbance grows by f_g'(b) per level and the size by L(g),
the gate's leaf count. So the tower shrinks under random restrictions like p^gamma with

    gamma = ln L(g) / ln f_g'(b).

Two gates used in turn: add the logarithms. One number per gate, so gates can be ranked.

## Reach for it when

A formula is built by repeating one small block, and you want its exponent without analysing the whole thing.

## Used

- The hub's family (majority-of-3 written with 5 leaves): ln 5 / ln 1.5 = 3.97. The one-level laws are proved
  in Lean (`tasks/475edf736ec8/lean/Maj3Level.lean`) and equal brute force exactly at depth 1 and 2.
- By us: every monotone gate of at most 5 variables, alone and in pairs (`tasks/475edf736ec8/towers.py`): 208
  gates, 20,732 pairs, none below the read-once value 3.2706. For the read-once gates among them that is
  Boppana's bound itself: at a bias the gate keeps, it reads slope <= L^(1/alpha).
- The tree of 3-input majority gates: ln 3 / ln 1.5 = 2.7095. This is a known value: it is the inverse of
  the 0.36907 = 1 - ln 2/ln 3 that Mossel and O'Donnell give, as folklore, for the noise rate n^(-0.36907) at
  which recursive majority of 3 becomes sensitive (claims S15 and S16 of `tasks/475edf736ec8`).
- The family's function against its own formula size, which Laplante, Lee and Szegedy put between 4^k and
  5^k: an exponent between ln 4 / ln 1.5 = 3.4190 and 3.9694 on the scale where p times 1.5^k is fixed (S16).

## Not tried

- Three or more gates in turn; gates of 6 variables.
- The smallest formula of the whole tower in place of L(g)^k.

## How it fails

- It needs a bias the tower keeps. The best gate's bias is an unstable point: a lean in the inputs grows by
  the same slope, so the formula is fragile to biased restrictions.
- It is the limit of deep towers and very small p. At depth 2 or 3 the numbers are quite different.
- A large slope at a bias the tower does not keep is worth nothing: the 4-leaf AND/OR gate reaches 3.21 at bias
  0.577, below the read-once theorem's 3.27, and cannot hold that bias.

## Sources

- Hastad, Razborov and Yao, "On the shrinkage exponent for read-once formulae", the authors' copy dated
  September 26, 1997 (opened 2026-12-29 and again 2026-12-30, passages kept): Proposition 3.1 there, which
  they credit to Boppana. Boppana's own paper was not opened.
- Mossel and O'Donnell, "On the noise sensitivity of monotone functions", the copy dated May 28, 2003 (opened
  2026-12-30, passages kept): Propositions 7 and 8, and the folklore value for recursive majority of 3.
- Laplante, Lee and Szegedy, "The quantum adversary method and classical formula size lower bounds" (2005;
  opened 2026-12-30, passages kept): the formula size of recursive majority of three.
- Our files above.

## Related

[random-restriction-shrinkage](random-restriction-shrinkage.md), [influence-against-size](influence-against-size.md)
