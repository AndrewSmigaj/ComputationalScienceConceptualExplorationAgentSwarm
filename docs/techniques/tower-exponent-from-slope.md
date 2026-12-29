# The exponent of a tower from one gate's slope

- id: tower-exponent-from-slope
- origin: known (Boppana 1989, as used by Hastad, Razborov and Yao 1995; Valiant's amplification; in physics the
  same computation is one step of renormalisation on a hierarchical lattice). We reached it by colliding the
  machine-learning frame (signal propagation through layers) with the biology frame (damage spreading in gene
  networks).
- trust: cited, source opened (Hastad, Razborov and Yao quote Boppana's slope bound); our uses are checked by
  script, and for one gate proved in Lean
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
  gates, 20,732 pairs, none below the read-once value 3.2706.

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

- Hastad, Razborov, Yao 1995 (opened 2026-12-29), Proposition 3.1 there, credited to R. Boppana, Amplification
  of probabilistic Boolean formulas (1989).
- Our files above.

## Related

[random-restriction-shrinkage](random-restriction-shrinkage.md), [influence-against-size](influence-against-size.md)
