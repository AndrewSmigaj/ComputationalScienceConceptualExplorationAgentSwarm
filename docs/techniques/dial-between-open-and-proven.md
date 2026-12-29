# A dial between an open statement and a proven one

- id: dial-between-open-and-proven
- origin: a known pattern (putting two cases into one family with a parameter is common across mathematics; no
  single source); the instance here is ours (run 1)
- trust: the instance is checked by script in parts and by hand in parts (see below)
- field: method

## The move

When an open statement and a proven one look like the two ends of one family, name the family and its
parameter. Then at each setting of the dial ask three questions:

1. Is it proven here?
2. Would a proof here give the open end?
3. If neither: is this a new, smaller question?

The two places to find are where the proof stops working and where the step back to the open end stops working.
What lies between them is the opening.

## Reach for it when

A direction says "no method on record" and a strong theorem sits right next to it.

## Used

By us, run 1, on hub direction `184b0b566a05`. The open end: a floor for one layer (slice) of clique. The proven
end: Razborov's floor for clique on all layers. The dial: the number of neighbouring layers the circuit must get
right (a *window*), or equally the weight gap between the yes-inputs and no-inputs it must tell apart.

| Setting of the dial | Status | Trust |
|---|---|---|
| one layer | the open target | |
| any fixed number of layers | a floor here gives the target ([remove-one-bit-gluing](remove-one-bit-gluing.md)) | the identity proved in Lean; the count of gates by hand |
| growing, below about log^2 N | nothing known to us; planting cannot help | by hand |
| from about log^2 N to about log^6 N | would follow from a sharper form of the 1985 theorem | by hand |
| above about log^6 N | proven ([restriction-and-planting](restriction-and-planting.md)) | by hand |
| all layers | Razborov's theorem | cited from memory |

The operators that led to it: Frame Collision with the owner's aerodynamics frame (a thin boundary layer between
two easy regions), then Minimal Intervention, Maximal Shift.

## Not tried

- The same dial on the hub's other Not-equal attack (the floor for circuits with few NOT gates): the number of
  NOT gates is already a dial there, and the hub works on it.
- Other dials for the slice: how much of the graph's symmetry the circuit must respect (idea S of run 1, one
  small check only).

## How it fails

- The middle of the dial can be as hard as the open end, with no way to show it.
- A dial is not a method. The direction's owner on the hub declined six proposals from another account, several
  of them because they supply no method for a hard layer (read 2026-12-29). A dial is worth posting as a
  question, not as a task.
- Small cases may not show it: on 4 vertices the dial is flat ([exact-small-case-search](exact-small-case-search.md)).

## Sources

- `tasks/184b0b566a05/exploration-log.md`, ideas W and S.

## Related

[join-as-separator](join-as-separator.md), [free-parts-test](free-parts-test.md)
