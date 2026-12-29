import Mathlib

/-!
# Adding one layer to a window (W-1 of the exploration log)

Function level only: no circuits here. Same conventions as `WindowJoin.lean`.

For a monotone `g`, with `z^j` = `z` with bit `j` cleared and `a ≤ b < n`:

    window g a (b + 1) z  ↔  (at least n - b of the j have window g a b (z^j))  ∨  slice g (b + 1) z.

This is Dunne's step from one slice to the next (1984), stated for a window.
-/

namespace WindowGlue

variable {n : ℕ}

/-- Number of true bits, written as in the hub's slice statements. -/
def wt (x : Fin n → Bool) : ℕ := (Finset.univ.filter (fun e : Fin n => x e = true)).card

/-- `g` clamped to layers `a..b`. -/
def window (g : (Fin n → Bool) → Prop) (a b : ℕ) (x : Fin n → Bool) : Prop :=
  if wt x < a then False else if b < wt x then True else g x

/-- The slice at layer `l`. -/
def slice (g : (Fin n → Bool) → Prop) (l : ℕ) (x : Fin n → Bool) : Prop :=
  if wt x < l then False else if l < wt x then True else g x

theorem slice_eq_window (g : (Fin n → Bool) → Prop) (l : ℕ) : slice g l = window g l l := rfl

theorem window_of_lt (g : (Fin n → Bool) → Prop) (a b : ℕ) (y : Fin n → Bool)
    (h : wt y < a) : ¬ window g a b y := by
  unfold window
  rw [if_pos h]
  exact not_false

theorem window_of_gt (g : (Fin n → Bool) → Prop) (a b : ℕ) (y : Fin n → Bool)
    (ha : a ≤ wt y) (h : b < wt y) : window g a b y := by
  unfold window
  have h2 : ¬ wt y < a := by omega
  rw [if_neg h2, if_pos h]
  exact True.intro

theorem window_of_mem (g : (Fin n → Bool) → Prop) (a b : ℕ) (y : Fin n → Bool)
    (ha : a ≤ wt y) (hb : wt y ≤ b) : window g a b y ↔ g y := by
  unfold window
  have h2 : ¬ wt y < a := by omega
  have h3 : ¬ b < wt y := by omega
  rw [if_neg h2, if_neg h3]

/-- Clearing a bit that is already off changes nothing. -/
theorem update_of_false (z : Fin n → Bool) (j : Fin n) (h : z j = false) :
    Function.update z j false = z := by
  funext e
  by_cases he : e = j
  · subst he
    simp [h]
  · simp [Function.update_apply, he]

/-- Clearing a bit that is on lowers the weight by one. -/
theorem wt_update_of_true (z : Fin n → Bool) (j : Fin n) (h : z j = true) :
    wt (Function.update z j false) + 1 = wt z := by
  unfold wt
  have hset : Finset.univ.filter (fun e : Fin n => Function.update z j false e = true)
      = (Finset.univ.filter (fun e : Fin n => z e = true)).erase j := by
    ext e
    by_cases he : e = j
    · subst he
      simp
    · simp [Function.update_apply, he]
  have hmem : j ∈ Finset.univ.filter (fun e : Fin n => z e = true) := by
    simp [h]
  have hpos : 0 < (Finset.univ.filter (fun e : Fin n => z e = true)).card :=
    Finset.card_pos.mpr ⟨j, hmem⟩
  rw [hset, Finset.card_erase_of_mem hmem]
  omega

/-- The bits that are off, and the weight, add up to `n`. -/
theorem card_off_add_wt (z : Fin n → Bool) :
    (Finset.univ.filter (fun j : Fin n => z j = false)).card + wt z = n := by
  unfold wt
  have hc : Finset.univ.filter (fun j : Fin n => z j = false)
      = (Finset.univ.filter (fun j : Fin n => z j = true))ᶜ := by
    ext j
    simp
  have hle : (Finset.univ.filter (fun j : Fin n => z j = true)).card ≤ Fintype.card (Fin n) :=
    Finset.card_le_univ _
  rw [hc, Finset.card_compl]
  rw [Fintype.card_fin] at hle ⊢
  omega

open Classical in
/-- W-1. A window with one more layer on top, from the window below it evaluated with one bit
cleared, for each bit. -/
theorem window_glue (g : (Fin n → Bool) → Prop)
    (hmono : ∀ x y : Fin n → Bool, (∀ i, x i = true → y i = true) → g x → g y)
    (a b : ℕ) (hab : a ≤ b) (hbn : b < n) (z : Fin n → Bool) :
    window g a (b + 1) z ↔
      (n - b ≤ (Finset.univ.filter
          (fun j : Fin n => window g a b (Function.update z j false))).card
        ∨ slice g (b + 1) z) := by
  -- clearing a bit only goes down
  have hle : ∀ j : Fin n, ∀ i, Function.update z j false i = true → z i = true := by
    intro j i hi
    by_cases hij : i = j
    · subst hij
      simp at hi
    · simpa [Function.update_apply, hij] using hi
  have hdown : ∀ j : Fin n, g (Function.update z j false) → g z :=
    fun j => hmono _ _ (hle j)
  have hwt : ∀ j : Fin n, wt (Function.update z j false) ≤ wt z := by
    intro j
    cases hj : z j with
    | false => rw [update_of_false z j hj]
    | true =>
      have := wt_update_of_true z j hj
      omega
  have hoff := card_off_add_wt z
  rw [slice_eq_window]
  rcases Nat.lt_or_ge (wt z) a with hA | hA
  · -- below layer a: everything says no
    have hL : ¬ window g a (b + 1) z := window_of_lt g _ _ z hA
    have hS : ¬ window g (b + 1) (b + 1) z := window_of_lt g _ _ z (by omega)
    constructor
    · intro h
      exact absurd h hL
    · rintro (h | h)
      · exfalso
        have hpos : 0 < (Finset.univ.filter
            (fun j : Fin n => window g a b (Function.update z j false))).card := by omega
        obtain ⟨j, hj⟩ := Finset.card_pos.mp hpos
        have hw := (Finset.mem_filter.mp hj).2
        exact window_of_lt g a b _ (lt_of_le_of_lt (hwt j) hA) hw
      · exact absurd h hS
  · rcases Nat.lt_or_ge (wt z) (b + 1) with hB | hB
    · -- inside the lower window: layers a..b
      have hLg : window g a (b + 1) z ↔ g z := window_of_mem g _ _ z hA (by omega)
      have hS : ¬ window g (b + 1) (b + 1) z := window_of_lt g _ _ z hB
      constructor
      · intro h
        have hg : g z := hLg.mp h
        left
        -- every bit that is off is counted
        have hsub : Finset.univ.filter (fun j : Fin n => z j = false)
            ⊆ Finset.univ.filter
              (fun j : Fin n => window g a b (Function.update z j false)) := by
          intro j hj
          have hzj : z j = false := (Finset.mem_filter.mp hj).2
          apply Finset.mem_filter.mpr
          refine ⟨Finset.mem_univ j, ?_⟩
          rw [update_of_false z j hzj]
          exact (window_of_mem g a b z hA (by omega)).mpr hg
        have hcard := Finset.card_le_card hsub
        omega
      · rintro (h | h)
        · -- some counted j exists; it forces g z
          have hpos : 0 < (Finset.univ.filter
              (fun j : Fin n => window g a b (Function.update z j false))).card := by omega
          obtain ⟨j, hj⟩ := Finset.card_pos.mp hpos
          have hw := (Finset.mem_filter.mp hj).2
          apply hLg.mpr
          cases hzj : z j with
          | false =>
            rw [update_of_false z j hzj] at hw
            exact (window_of_mem g a b z hA (by omega)).mp hw
          | true =>
            have h1 := wt_update_of_true z j hzj
            rcases Nat.lt_or_ge (wt (Function.update z j false)) a with h2 | h2
            · exact absurd hw (window_of_lt g a b _ h2)
            · exact hdown j ((window_of_mem g a b _ h2 (by omega)).mp hw)
        · exact absurd h hS
    · rcases Nat.lt_or_ge (b + 1) (wt z) with hD | hD
      · -- above layer b + 1: everything says yes
        constructor
        · intro _
          right
          exact window_of_gt g _ _ z (by omega) hD
        · intro _
          exact window_of_gt g _ _ z hA hD
      · -- on layer b + 1
        have he : wt z = b + 1 := by omega
        have hLg : window g a (b + 1) z ↔ g z := window_of_mem g _ _ z hA (by omega)
        have hSg : window g (b + 1) (b + 1) z ↔ g z :=
          window_of_mem g _ _ z (by omega) (by omega)
        constructor
        · intro h
          right
          exact hSg.mpr (hLg.mp h)
        · rintro (h | h)
          · -- the count can only reach n - b if a bit that is on is counted
            apply hLg.mpr
            by_contra hng
            have hsub : Finset.univ.filter
                (fun j : Fin n => window g a b (Function.update z j false))
                ⊆ Finset.univ.filter (fun j : Fin n => z j = false) := by
              intro j hj
              have hw := (Finset.mem_filter.mp hj).2
              apply Finset.mem_filter.mpr
              refine ⟨Finset.mem_univ j, ?_⟩
              cases hzj : z j with
              | false => rfl
              | true =>
                exfalso
                have h1 := wt_update_of_true z j hzj
                exact hng (hdown j ((window_of_mem g a b _ (by omega) (by omega)).mp hw))
            have hcard := Finset.card_le_card hsub
            omega
          · exact hLg.mpr (hSg.mp h)

end WindowGlue
