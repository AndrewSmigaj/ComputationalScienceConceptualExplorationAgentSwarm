# One similarity variable in place of two knobs

- id: similarity-variable
- origin: known pattern (dimensional analysis and scaling collapse, from physics and engineering); our instance
  came from colliding the aerodynamics frame (Reynolds number, boundary layer) with the hub's formula family
- trust: our instance is checked by script (decimals) and by hand
- field: method

## The move

When a quantity depends on two knobs, look for the one combination that decides the regime, and plot against
that. For a tower of gates under a random restriction the combination is x = p times the tower's total
influence: the expected number of surviving inputs that still matter. Below x of about 1 the formula is nearly
dead and its size is p times influence. Above it the bottom ln(1/p)/ln(slope) levels act as a boundary layer
that leaks size, and the levels above lose nothing.

## Reach for it when

Small cases at different depths give numbers that do not seem to line up, or an ask fixes a window and a
constant that look arbitrary.

## Used

- The hub's family M_k: size after restriction is 5^k * p^3.97 times one curve in x = p * 1.5^k; the columns
  agree as k grows (`tasks/475edf736ec8/mk.py`). It explains why the lead's fixed-window exponents 2.32, 2.64,
  2.89 keep moving with depth and settle at 3.14, not at the scaling value 3.97.

## Not tried

- Collapsing the exact small-case profiles of all 7,579 functions onto one curve.

## How it fails

- It needs self-similarity. A formula that is not built by repeating a block has no single x.
- A collapse seen at depth 14 to 20 says nothing certain about depth 2 or 3.

## Sources

- Our files above.

## Related

[tower-exponent-from-slope](tower-exponent-from-slope.md), [dial-between-open-and-proven](dial-between-open-and-proven.md)
