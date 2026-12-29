-- A TRIAL, not a result (2026-12-29). It is meant to be refused in two places: see the comments at the end.
-- It shows that an axiom audit can be made to fail the offline compile, since `og lean` hides printed output.

import Mathlib

/-!
One level of the iterated majority-of-3 formula under a random restriction.

The gate is written `(A ∧ B) ∨ (C ∧ (A ∨ B))`. Each child is, independently, still live with probability `q`
and otherwise the constant 0 or 1 with probability `(1 - q) / 2` each. Constants are propagated through the
gate and nothing else is simplified. `maj a b c` is what is left: a constant, or the number of occurrences of
live children that survive.

`live_law`:  the chance that the gate is still live is `q (3 - q²) / 2`.
`count_law`: the expected number of surviving occurrences is `q (3 + 8 q - q²) / 2`.

Because a live child has expected size `e / q` when `e` is its unconditional expected size, the second law says
that the expected size is multiplied by `(3 + 8 q - q²) / 2` at each level.
-/

namespace Maj3Level

/-- A child after the restriction: a constant, or still live. -/
inductive St
  | zero
  | one
  | live

/-- A node after constant propagation: a constant, or a count of surviving occurrences. -/
inductive Out
  | c (b : Bool)
  | f (n : ℕ)

def leaf : St → Out
  | .zero => .c false
  | .one => .c true
  | .live => .f 1

def andO : Out → Out → Out
  | .c false, _ => .c false
  | .c true, y => y
  | .f _, .c false => .c false
  | .f m, .c true => .f m
  | .f m, .f n => .f (m + n)

def orO : Out → Out → Out
  | .c true, _ => .c true
  | .c false, y => y
  | .f _, .c true => .c true
  | .f m, .c false => .f m
  | .f m, .f n => .f (m + n)

/-- `(A ∧ B) ∨ (C ∧ (A ∨ B))` after constant propagation. -/
def maj (a b c : St) : Out :=
  orO (andO (leaf a) (leaf b)) (andO (leaf c) (orO (leaf a) (leaf b)))

def count : Out → ℚ
  | .c _ => 0
  | .f n => n

def isLive : Out → ℚ
  | .c _ => 0
  | .f _ => 1

/-- The weight of a child's state. -/
def w (q : ℚ) : St → ℚ
  | .zero => (1 - q) / 2
  | .one => (1 - q) / 2
  | .live => q

def all : List St := [.zero, .one, .live]

/-- The expectation of `g (maj a b c)` over the 27 independent triples of states. -/
def expect (q : ℚ) (g : Out → ℚ) : ℚ :=
  (all.map fun a => (all.map fun b => (all.map fun c =>
    w q a * w q b * w q c * g (maj a b c)).sum).sum).sum

theorem live_law (q : ℚ) : expect q isLive = q * (3 - q ^ 2) / 2 := by
  simp only [expect, all, List.map_cons, List.map_nil, List.sum_cons, List.sum_nil, w, maj, leaf, andO, orO,
    isLive]
  ring

theorem count_law (q : ℚ) : expect q count = q * (3 + 8 * q - q ^ 2) / 2 := by
  simp only [expect, all, List.map_cons, List.map_nil, List.sum_cons, List.sum_nil, w, maj, leaf, andO, orO,
    count]
  push_cast
  ring

end Maj3Level

open Lean Elab Command in
elab "#assert_axioms " id:ident : command => do
  let name := id.getId
  unless (← getEnv).contains name do
    throwError "no declaration named {name}"
  let axs ← collectAxioms name
  for a in axs do
    unless a == ``propext || a == ``Classical.choice || a == ``Quot.sound do
      throwError "{name} rests on the axiom {a}, which is not on the allowed list"

-- expected to pass quietly
#assert_axioms Maj3Level.live_law
#assert_axioms Maj3Level.count_law

-- expected to fail: a statement left unproved
theorem auditBad : (1 : ℕ) = 2 := by sorry
#assert_axioms auditBad

-- expected to fail, and in failing to show the real listing
/-- info: wrong on purpose -/
#guard_msgs in
#print axioms Maj3Level.live_law
