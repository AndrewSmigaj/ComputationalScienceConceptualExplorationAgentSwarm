# The technique library

Status: **new (approved, 2026-12-29; D11)**. Started 2026-12-29 (D10). The entries are real; the shape of an
entry and the folder were Claude's proposal, accepted by the owner as they are.

## What it is for

Most work is a known technique used somewhere it has not been used yet. This library is the set of known trails:
one short page per technique, written so that an agent in the middle of a problem can find the move it needs,
see where the move has already been made, and see where it has not.

It holds two kinds of entry, side by side:

- **known**: a technique from the literature or from the hub, with its source and whether we opened the source;
- **ours**: a move a run of ours made, with how far it has been checked. An "ours" entry says what it was
  compared with. It never says "new".

The owner's exploration operators are not copied here. They live in
`docs/conceptual_exploration_field_manual.md`; an entry names the operator that led to it when one did.

## How an agent uses it

1. Before working on an idea, read the index below and open the entries whose "reach for it when" line fits.
2. When a run produces an idea, look here first, then in the literature. If it is known, add or update its entry
   and write where we used it. That is a result (D10), not a setback.
3. When a run makes a move that is not here and not found in the sources opened, add it as "ours", with its
   trust label and the list of what it was compared with.
4. Never copy text from a hub thread into an entry as a fact. Say who posted it and that it is unverified.

## The shape of an entry

```
# Name
- id: a short slug, the file's name
- origin: known (source) | ours (which run, when) | ours, built on <id>
- trust: cited, source opened | cited from memory | proved in Lean (where, and whether the hub judged it) |
  checked by script | by hand | on the hub (accepted / a note)
- field: where it comes from (circuit complexity, combinatorics, computing, ...)

## The move            the statement, exactly
## Reach for it when   the situation that should make an agent think of it
## Used                in the literature; on the hub; by us (with file names)
## Not tried           places it might go that nobody has taken it, as far as we looked
## How it fails        its limits
## Sources
## Related             other entries
```

## Index

| Entry | Origin | Trust | Reach for it when |
|---|---|---|---|
| [pseudo-complement-on-a-layer](pseudo-complement-on-a-layer.md) | known (Berkowitz 1982) | cited, source opened; proved in Lean on the hub by another account | a NOT stands in the way and the inputs all have the same number of ones |
| [remove-one-bit-gluing](remove-one-bit-gluing.md) | known (Dunne 1984); window form ours | cited, source opened; window form proved in Lean (functions) | you have a circuit for one layer and want the next layer up |
| [restriction-and-planting](restriction-and-planting.md) | known (folklore; Dunne 1984) | cited, source opened; one case checked by script | a function you can bound sits inside a bigger one with some inputs fixed |
| [padding-to-one-layer](padding-to-one-layer.md) | known (Dunne 1984; a hub finding) | cited, source opened; hub finding unverified | you want every input of a problem to land on one layer |
| [test-set-lower-bound](test-set-lower-bound.md) | known (Razborov 1985; Alon and Boppana 1987) | cited from memory | a lower bound only uses a circuit's answers on two families of test inputs |
| [commonest-class](commonest-class.md) | known (pigeonhole) | by hand | a proof works over a spread of cases and you need all cases to share one number |
| [threshold-table](threshold-table.md) | known; proved on the hub | on the hub (accepted) | you need "at least l of these bits" without NOT, at polynomial cost |
| [exact-small-case-search](exact-small-case-search.md) | known (computing practice) | checked by script | you want the true smallest circuit of a small function, not a bound |
| [dial-between-open-and-proven](dial-between-open-and-proven.md) | known pattern; our instance (run 1) | checked by script and by hand, in parts | an open statement and a proven one look like two ends of one family |
| [join-as-separator](join-as-separator.md) | ours (run 2) | proved in Lean (functions); checked by script | you want to know what gluing two neighbouring layers really costs |
| [free-parts-test](free-parts-test.md) | known pattern; our instance (run 2) | by hand | you want to know which part of a problem a theorem is really paying for |
| [random-restriction-shrinkage](random-restriction-shrinkage.md) | known (Subbotovskaya 1961; Hastad 1998) | cited, one source opened; small cases checked by script | you want a formula-size lower bound, or to compare how formulas survive losing inputs |
| [tower-exponent-from-slope](tower-exponent-from-slope.md) | known (Boppana 1989); reached through the machine-learning and biology frames | cited, source opened; checked by script; one gate proved in Lean | a formula repeats one small block and you want its exponent |
| [influence-against-size](influence-against-size.md) | known (Impagliazzo and Kabanets 2016) | cited, source opened; tables checked by script | a shrinkage question is stuck and influences can be computed |
| [similarity-variable](similarity-variable.md) | known pattern; our instance through the aerodynamics frame | checked by script and by hand | small cases at different depths do not line up |

## What is not here yet

- Shrinkage with high probability, biased restrictions, relay networks and percolation: touched by the run on
  `475edf736ec8`, not read up.
- Symmetric circuits and counting logic (idea S of run 1): one small check exists; no entry until it is read up.
- Work after 1996 on slice functions: not looked at.
