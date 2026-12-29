import Mathlib

/-!
# Joining two neighbouring layers (W-4 of the exploration log)

Function level only: no circuits here. Layers are counted the way the hub's slice statements
count them: the weight of `x : Fin n → Bool` is the number of `e` with `x e = true`.

`window g a b` is `g` clamped to layers `a..b`: no below `a`, yes above `b`, `g` inside.
`slice g l` has the shape of the middle of the hub's K-FLOOR statement.

Main statement, `window_two_layers`: for every `H` that says yes on the yes-inputs of weight `a`
and no on the no-inputs of weight `a + 1`,

    window g a (a + 1) x  ↔  slice g (a + 1) x ∨ (slice g a x ∧ H x).

Neither `g` nor `H` needs to be monotone for the identity itself.
-/

namespace WindowJoin

variable {n : ℕ}

/-- Number of true bits, written as in the hub's slice statements. -/
def wt (x : Fin n → Bool) : ℕ := (Finset.univ.filter (fun e : Fin n => x e = true)).card

/-- `g` clamped to layers `a..b`. -/
def window (g : (Fin n → Bool) → Prop) (a b : ℕ) (x : Fin n → Bool) : Prop :=
  if wt x < a then False else if b < wt x then True else g x

/-- The slice at layer `l`. -/
def slice (g : (Fin n → Bool) → Prop) (l : ℕ) (x : Fin n → Bool) : Prop :=
  if wt x < l then False else if l < wt x then True else g x

/-- A slice is a window of one layer. -/
theorem slice_eq_window (g : (Fin n → Bool) → Prop) (l : ℕ) : slice g l = window g l l := rfl

/-- W-4. A window of two layers is the upper slice, or the lower slice and any separator. -/
theorem window_two_layers (g H : (Fin n → Bool) → Prop) (a : ℕ)
    (hyes : ∀ x, wt x = a → g x → H x)
    (hno : ∀ x, wt x = a + 1 → ¬ g x → ¬ H x) (x : Fin n → Bool) :
    window g a (a + 1) x ↔ (slice g (a + 1) x ∨ (slice g a x ∧ H x)) := by
  unfold window slice
  rcases lt_trichotomy (wt x) a with h | h | h
  · -- below layer a
    have h1 : wt x < a + 1 := by omega
    simp only [if_pos h, if_pos h1]
    tauto
  · -- on layer a
    have h1 : wt x < a + 1 := by omega
    have h2 : ¬ wt x < a := by omega
    have h3 : ¬ a < wt x := by omega
    have h4 : ¬ a + 1 < wt x := by omega
    have hy := hyes x h
    simp only [if_pos h1, if_neg h2, if_neg h3, if_neg h4]
    tauto
  · rcases Nat.lt_or_ge (a + 1) (wt x) with h5 | h5
    · -- above layer a + 1
      have h2 : ¬ wt x < a := by omega
      have h6 : ¬ wt x < a + 1 := by omega
      simp only [if_neg h2, if_neg h6, if_pos h5, if_pos h]
      tauto
    · -- on layer a + 1
      have he : wt x = a + 1 := by omega
      have h2 : ¬ wt x < a := by omega
      have h4 : ¬ a + 1 < wt x := by omega
      have h6 : ¬ wt x < a + 1 := by omega
      have hn := hno x he
      simp only [if_neg h2, if_neg h4, if_neg h6, if_pos h]
      tauto

/-- The window of two layers is itself such a separator. -/
theorem window_is_separator (g : (Fin n → Bool) → Prop) (a : ℕ) :
    (∀ x, wt x = a → g x → window g a (a + 1) x) ∧
    (∀ x, wt x = a + 1 → ¬ g x → ¬ window g a (a + 1) x) := by
  refine ⟨?_, ?_⟩
  · intro x h hg
    unfold window
    have h2 : ¬ wt x < a := by omega
    have h4 : ¬ a + 1 < wt x := by omega
    simp only [if_neg h2, if_neg h4]
    exact hg
  · intro x h hg
    unfold window
    have h2 : ¬ wt x < a := by omega
    have h4 : ¬ a + 1 < wt x := by omega
    simp only [if_neg h2, if_neg h4]
    exact hg

end WindowJoin
