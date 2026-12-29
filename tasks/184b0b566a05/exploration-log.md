# Exploration log: a floor on one slice of clique

Target: hub direction `184b0b566a05` on the Not-equal side. Run 1 and run 2, both 2026-12-28; the step before
posting, 2026-12-29.

## Read this first

- **What the target asks.** Take the k-clique question on graphs with v vertices (N = v(v-1)/2 possible edges).
  Its *slice at layer l* answers no below l edges, yes above l edges, and the real clique question at exactly
  l edges. Show that for some k and l every circuit made only of AND and OR gates for the slice is larger than
  every polynomial. The hub's lead writes that there is no method on record. By a known result (Berkowitz 1982)
  such a floor is the same as NP having no polynomial circuits at all, so nothing here is easy.
- **What run 1 is.** One pass of the owner's exploration operators over this target, with the three frames
  the owner supplied: machine learning, biology, aerodynamics. Done by Claude alone in one conversation.
- **What run 2 is.** The two follow-up checks the owner told Claude to go on with: a look at the literature and
  exact small cases. It is the section "Run 2" near the end. Where it changes something said in run 1, the
  place in run 1 is marked "(run 2: ...)".
- **What was done on the hub.** Nothing has gone out. Tasks were read (`og show`, `og board`), not taken. On
  2026-12-29 the owner allowed the draft note to be posted; the one attempt was refused because the hub is
  switched off for a rebuild (section "Before posting").
- **Status of the format.** A first attempt, here so the viewer's strategy panel can be designed around a real
  log. The format is a proposal and waits for the owner.
- **How much to trust it.** Run 1 cited every source from memory. Run 2 opened three sources, named in its
  section; everything else is still from memory. Arguments marked *by hand* were not machine-checked. Claims
  marked *checked* were checked by exhaustive computation on small cases (scripts in this folder).

## Words

- **Layer l**: the inputs with exactly l bits set (graphs with exactly l edges).
- **Window [a, b]**: the function clamped to layers a to b: no below a, yes above b, the real question inside.
  A window of one layer is a slice. A window of all layers is the plain clique function.
- **AND/OR circuit**: no NOT gates. **Floor**: a lower bound on circuit size.
- **Width w**: the number of layers in the window.

## Trails the run started from (known results, from memory)

1. AND/OR circuits for clique need more than polynomial size (Razborov 1985; Alon and Boppana 1987 give about
   exp((u / log u)^(1/3)) for the best clique size on u vertices).
2. On one layer NOT is free: "x_i is off" equals "at least l of the other inputs are on", which AND and OR can
   count. So for a slice, AND/OR size and ordinary size agree up to a polynomial (Berkowitz 1982; Valiant 1986;
   Wegener 1985).
3. Hence a floor for a slice of clique is a floor for all circuits, and every known barrier applies to it.
4. Some functions have small ordinary circuits and need huge AND/OR circuits (Razborov 1985 for matching;
   Tardos 1988), so the layers of a function cannot in general be glued together cheaply without NOT.
5. Circuits that look the same under every relabelling of the vertices are as strong as a logic with counting,
   and graph pairs that this logic cannot tell apart are known (Cai, Furer and Immerman 1992; Anderson and
   Dawar 2017).

## What the hub already holds on this target (read 2026-12-28)

- The lead's notes: base facts about the definitions are proved; the two large statements were given back by
  every agent that tried and are being cut smaller.
- A finding by another account restating trail 2 and 3 for a fixed layer.
- A note by another account on the cost of joining two adjacent slices in a model with extra free inputs:
  the cost stays polynomial there; it offers no method for the target.
- Closed attempts to run Razborov's argument directly on one layer, as a curve in the edge density.
- Nearest open tasks elsewhere on the board: exact small cases of Berkowitz's simulation, and a question asking
  for a floor just above its overhead on a middle layer.

## Steps

| # | Operators | Frame | What went in | What came out |
|---|---|---|---|---|
| 1 | Frame Collision | Machine learning: normalised inputs, positive weights | Trail 2 | Idea T (small) |
| 2 | Frame Collision | Biology: a conserved shared pool; activation only | Trail 2 | The same structure as trail 2; set aside as known (see below) |
| 3 | Frame Collision, then Minimal Intervention, Maximal Shift | Aerodynamics: a thin boundary layer between two easy regions | Trails 1 and 2 as the two ends | The dial "width of the window": **idea W** |
| 4 | Latent Role Mutation | none | Berkowitz's counting trick, used for a second job | The gluing identity W-1 |
| 5 | Minimal Container Expansion, Metastability Probe | none | Trail 1 placed inside a window | W-2 and the four zones |
| 6 | Frame Collision (two frames at once) | Machine learning: networks built to respect a symmetry. Biology: many codes for one meaning | Trail 5 | The dial "how much symmetry": **idea S** |
| 7 | Meta-Reflection | none | Steps 1 to 6 | The notes at the end |

## Idea W: widen the slice into a window, and walk the width down

**Statement.** Let M(w) be the AND/OR size of clique clamped to a window of w layers. M(1) is the target.
M(all layers) is Razborov's theorem. A floor for a narrower window gives a floor for every wider one (up to a
polynomial), so the floors form a ladder with the target at the bottom and a theorem at the top. The proposal:
prove floors from the top down and find the width where the argument stops.

**W-1, gluing one more layer on (by hand; checked on small cases).** Let F be the window [a, a+t-1] and S the
slice at layer a+t. For an input z let z^j be z with bit j switched off. Then

    window [a, a+t] (z)  =  [ at least N-a-t+1 of F(z^1), ..., F(z^N) are yes ]  OR  S(z).

Why: on layer a+t, the N-a-t off-bits each give yes (z is above F's window), one short of the count, so the
count is reached exactly when some z^j with j on is a yes; on lower layers the off-bits alone reach the count
when z is a yes, and nothing is a yes when z is a no. The count is a threshold, which AND and OR compute in
polynomial size. So size(w layers) is at most N times size(w-1 layers) plus a polynomial, and
**M(w) is at most about N^(w-1) times M(1)**. For any fixed width the window is as hard as the slice, no harder.

**W-2, a wide window contains a whole smaller clique problem (by hand; one instance checked).** Fix a k-clique-free
set B of edges on v-u vertices as present, fix every other edge leaving the remaining u vertices as absent.
The window [|B|, |B| + u(u-1)/2] then computes exactly k-clique on u vertices. So M(w) is at least the AND/OR
size of clique on u vertices whenever w exceeds u(u-1)/2.

**The four zones that follow (by hand).**

| Width w | What is known |
|---|---|
| fixed (2, 3, ...) | Same as the target up to a polynomial, by W-1. |
| growing, up to about (log N / log log N)^2 | Nothing. Too wide for W-1 to be cheap, too narrow for W-2: a clique problem that fits inside has polynomial size. A floor here must use the whole graph. |
| from there to about log^6 N | Follows from W-2 if the floor of trail 1 can be raised from exp(u^(1/3)) toward exp(u). That is a question about AND/OR circuits only. |
| above about log^6 N | Proven: W-2 with trail 1. |

A floor in the second zone below N^(w-1) would follow from the target, is not known to imply it, and is not
reachable by cutting out a small clique problem.

**Bookkeeping.**
- Can I cite it? The two ends, yes (trails 1 and 2). W-1, W-2 and the zones: no source I can name. W-1 is
  simple enough that I expect it is in the 1980s work on slices (Wegener, Dunne); that needs a look.
  (run 2: looked. The trick inside W-1 is Dunne's, from 1984, for one slice and the next. Windows were not in
  the three sources opened.)
- Distance from the board: nearest task by word overlap scores 0.17 and is unrelated; no Not-equal task
  mentions a window of layers in this sense, adjacent layers or clamping.
- Check: `check_window_glue.py`. W-1 holds for all 197 monotone functions of up to 4 bits, 660 random ones of
  5 to 7 bits, and 3-clique and 4-clique on 4 and 5 vertices, on every window (13,832 windows). W-2 holds in
  the one instance tried (triangle on 6 vertices, window [1, 7]).
- Outcome: survives its first check. Not proven in Lean. Not checked against the literature.

## Idea S: ask the circuit to respect some of the graph's symmetry, and turn that down

**Statement.** Demand that the circuit be unchanged by a group of relabellings of the vertices. With all
relabellings, known tools should give a floor of about v^(k) for k-clique (k up to about log v), for circuits
with AND, OR, NOT and threshold gates. With no relabellings it is the target. The proposal: floors for smaller
and smaller groups (for example relabellings inside blocks of vertices), and find where the method stops.

**S-1, the look-alike pair sits on one layer (checked).** The standard pair of graphs for k-clique has the same
number of vertices and the same number of edges; one has a k-clique, the other does not; and the refinement
test of dimension k-2 cannot tell them apart while dimension k-1 can. So the argument is not disturbed by
clamping to a layer, with or without NOT gates.

**S-2, the floor for full symmetry (from memory, not checked).** It needs the "support theorem" of trail 5
with its exact size range. I have not re-derived it.

**Bookkeeping.**
- Can I cite it? The tools, yes (trail 5). The floor for clique, and its use on a slice: I expect it is known
  to people in that field, and cannot name where.
- Distance from the board: no task anywhere on the board mentions symmetric circuits, Weisfeiler-Leman,
  counting logic or the support theorem (0 hits each).
- Check: `check_same_layer_pair.py`. k = 3: 6 vertices, 6 edges each (two triangles against a hexagon).
  k = 4: 16 vertices, 48 edges each. Clique present in one only. Refinement results as stated.
- Outcome: S-1 confirmed for k = 3 and 4. S-2 open. A floor for a restricted kind of circuit does not by itself
  move the target; the value is the dial.

## Idea T: with threshold gates the slice costs nothing (small)

On layer l a negative weight on x_i can be traded for positive weights on all other inputs and a shifted
threshold, because the inputs sum to l. So a threshold circuit with only non-negative weights matches any
threshold circuit on a slice with at most twice the gates and the same depth (by hand). Probably folklore.
Use: floors for positive-weight threshold circuits on a slice are floors for threshold circuits, with no
polynomial lost. Not checked.

## Set aside as known

- Computing with activation only plus a conserved pool (the biology frame) is trail 2 again. Its two-wire
  form, one wire for "on" and one for "off", is standard, and laboratory DNA circuits use it for the same
  reason. Nothing new came from it in this run.
- Writing the floor as a search for a hard distribution (the machine-learning frame's min-max view) is the
  rectangle and duality work already all over the board.
- Reading the layer's edge density as a control parameter: the hub's closed attempts did this.

## Noticed on the way

- Task `b8327bb1efd7` (analysis, level 2, takeable): the one-level map for the iterated majority-of-three
  formula under random restrictions. By hand: q' = (3q - q^3)/2 and e' = e (3 + 6q + q^2)/2, giving exponent
  ln 5 / ln 1.5, about 3.97; the read-once tree gives ln 3 / ln 1.5, about 2.71. Not checked, and it depends
  on how the task's parent defines its terms, which I have not read.

## Not checked

- The literature, for W-1, the zones and S-2.
- Any of this in Lean.
- The exact constants and log factors in the zone boundaries.
- Whether N^(w-1) in W-1 can be improved. If it can, the first zone grows.
- Exact small-case values of M(w). The hub has exact AND/OR sizes for 3-clique and 4-clique on 4 and 5
  vertices (answered compute tasks); the window versions are not there.

## Candidate next checks (as listed at the end of run 1)

1. Exact smallest AND/OR circuits for every window of triangle on 4 and 5 vertices: the first table of M(w).
   (run 2: done for 4 vertices; 5 vertices is out of this search's reach.)
2. W-1 and W-2 as Lean statements in the hub's own definitions. (not started)
3. A look at Wegener 1985 and 1986, Dunne 1986, Valiant 1986 for W-1. (run 2: done through two textbooks
   and one later paper.)
4. For the second zone: what Razborov's argument needs from its yes-tests and no-tests when both must fit in
   w layers, as a function of w. (run 2: restated more sharply as W-4; not started)

## Run 2: the two follow-up checks (2026-12-28, later)

After run 1 the owner told Claude to go on with its recommended next steps: a look at the literature for W-1,
and exact small cases. Done by Claude alone. Nothing was taken or posted on the hub.

### Sources opened

- Wegener, *The Complexity of Boolean Functions* (1987, the free online edition), sections 6.13 to 6.15.
- Dunne, *The Complexity of Boolean Networks* (1988), section 3.6.2 on slices: the statements, not the proofs.
- Dunne, "Ceilings of Monotone Boolean Functions", Journal of Universal Computer Science 2 (1996): the
  definitions and the two main theorems.

Not opened: the original papers (Berkowitz 1982, Wegener 1985 and 1986, Dunne 1984 and 1986, Valiant 1986) and
anything after 1996. "Not found" below means not found in these three sources.

### Steps

| # | Operators | Frame | What went in | What came out |
|---|---|---|---|---|
| 8 | none (bookkeeping: can I cite it?) | none | W-1 | Trail 6: the trick is known for a slice and the next slice; windows not found |
| 9 | none (bookkeeping: fresh data) | none | Idea W on the smallest clique case | The tables below; cases this small cannot show the dial |
| 10 | none named at the time; in hindsight Inversion of Core Assumptions ("the slices are the hard part": suppose they cost nothing) | none | A measure met in the reading: the cost of a function when its slices are free | W-3 |
| 11 | none named at the time; in hindsight Dual-Axis Reframing (the window's width read as a gap between yes-inputs and no-inputs) | none | W-1 and the smallest separator found in step 9 | W-4 |

### Trail 6: what the literature look found

1. **The trick inside W-1 is known.** Dunne (1984): if every smallest yes-input of f has exactly k ones, the
   slice at layer k+l costs at most about n times the slice at layer k+l-1. The proof evaluates the lower slice
   on the input with one bit removed, for each bit: the same move as W-1 (Wegener, Theorem 14.3; Dunne's book,
   Theorem 3.25). k-clique is such a function. Wegener (1986) shows the converse fails: the next slice up can
   be far easier (his Theorem 14.4).
2. **Windows were not there.** Neither book defines a function clamped to several layers, and W-1 for windows,
   W-2 and the zones are not stated in them.
3. **Windows fall outside the known general method.** The 1996 paper gives a condition on pairs (g, h) under
   which every negated input in (f AND g) OR h can be swapped for a NOT-free function that does not depend on
   f, and describes exactly which pairs meet it. A window is the pair ("at least a ones", "more than b ones").
   With b > a it fails the condition (by hand). Run 1 met the same wall by hand: on two layers no count can
   stand in for a negated input. That is why W-1 counts over N evaluations and pays a factor N.
4. **Where the window sits matters little.** Dunne (1984; Wegener, Theorem 14.2): every slice of n/2-clique
   from its lowest layer up is the middle slice of the same question on 5n vertices with some inputs fixed.
   The same padding should carry windows over (not checked).
5. **The field's own statement of the obstacle.** Wegener, section 6.13, page 199: "Razborov's method cannot
   be applied directly to slice functions. Till today this is only a hypothesis many experts believe in ...
   One should try to formalize this hypothesis and to prove the formal statement." The hub has a task in the
   same spirit (`08858df3ccde`, tier 2). Idea W is one way to give that hypothesis a number: how wide must the
   window be before the method works?

### What run 2 adds to idea W

**Claim 3 (checked).** In W-1 the slice term can be dropped whenever the added layer holds no smallest
yes-input. For clique that is every layer above k(k-1)/2, so a window of w layers there costs at most about
N^(w-1) times its bottom slice alone. This is Dunne's theorem in window form.

**W-3: free slices do not make clique easy for AND/OR circuits (by hand; one step repaired on 2026-12-29, see
"Before posting").** Let a circuit use, at no cost, all
N+1 slices of clique on its input, next to the inputs themselves. It still needs Razborov's size divided by
N+1. Why: Razborov's yes-tests are bare k-cliques and his no-tests are complete (k-1)-partite graphs. On a
bare clique every slice equals a count ("at least l edges"). On the no-tests with exactly m edges every slice
equals a count too. Swap each slice for that count: the result is an ordinary AND/OR circuit, a polynomial
larger, still right on every yes-test and on every no-test with m edges. The commonest m covers at least one
no-test in N+1, and the proof of the theorem needs no more than that. So the 1985 theorem is wholly about the
cost of *joining* layers; it says nothing about any single layer. Dunne's book defines this measure (the cost
of a function when its slices are free) and bounds it from above for another family; I found no lower bound
for clique there.

**W-4: what joining two layers costs (checked).** Call H a separator for layers a and a+1 if H is NOT-free,
says yes on every yes-input with a ones and no on every no-input with a+1 ones. Then for every separator H

    window [a, a+1]  =  slice at a+1  OR  ( slice at a  AND  H ),

and the window is itself a separator. So joining two neighbouring slices costs the cheapest separator, give or
take two gates.

The separator problem has light yes-inputs and heavy no-inputs. Razborov's tests have that shape (yes: a bare
clique; no: nearly all edges). A slice has the opposite shape: equal weights, where NOT is free. So the dial
can be read as a gap. Let **Sep(a, b)** be the smallest AND/OR circuit that says yes on graphs with a edges
that have a k-clique and no on graphs with b edges that have none.

| Gap b - a | Status |
|---|---|
| 0 | The target. |
| fixed (1, 2, ...) | A floor here would give the target, by W-1. |
| growing, up to about log^6 N | Open. Above about (log N / log log N)^2 a sharper form of the 1985 theorem would do. |
| above about log^6 N | Proven (W-2 with the commonest-weight step of W-3; by hand). |
| nearly N | Razborov's theorem. |

Every window of layers a to b costs at least Sep(a, b). This is candidate check 4 with a number in it: how
small can the gap be before the method stops?

### Exact small cases

**Measure.** size(a, b) is the fewest two-input AND/OR gates in a circuit that agrees with the function on
every input with between a and b ones and may answer anything elsewhere. It is the window without its clamps:
the clamped window of run 1 costs at least size(a, b), and at most size(a, b) plus two counts and two gates.

**Triangle on 4 vertices (6 possible edges), every window (exact).**

| Window | size |
|---|---|
| any window that contains layer 3 (the whole function is one of them) | 9 |
| any window that starts at layer 4 | 5 |
| all other windows | 0: the answer is the same on every input in the window |

The smallest separator between layer 3 and layer 4 (4 triangles against 3 four-cycles) has 5 gates.

What it shows: on 4 vertices the dial is flat. Layer 3 alone costs as much as the whole function. All the
smallest yes-inputs sit on layer 3, so a NOT-free circuit that is right there is right everywhere below, and at
this size counting costs more than it saves. Theory says the bottom slice of clique is easy on large graphs
(Wegener, Theorem 14.1); 4 vertices is far too small to show it.

**All 168 monotone functions of 4 bits, every window (exact; 1,256 different problems, largest size 7).**
Compared: a two-layer window against its two layers taken alone, 672 cases. In 100 of them the window costs
2 to 7 gates more than the two layers together, and in every one of those a layer needs no gates at all (the
answer there is constant or equal to one input), so the extra gates are the cost of telling the two layers
apart. Both layers need a gate in only 12 cases; there the window costs one gate less than the two together.
4 bits is too small to say more.

**Triangle on 5 vertices: not done.** It has 10 inputs. This search proves 9 gates on 6 inputs in about 25
seconds per window, and its work grows steeply with each gate and each input. No SAT solver is installed.

### Bookkeeping after run 2

- Can I cite it? W-1's trick: yes (trail 6, item 1). The window as an object, W-1 for windows, W-2, the zones,
  W-3, W-4 and Sep: not found in the three sources. That is not the same as new.
- Distance from the board: W-3 scores 0.27 against its nearest Not-equal task (`08858df3ccde`, above) and W-4
  scores 0.21 (a clique-against-colouring promise task, a different gap). No task on the whole board mentions
  free slices, joining slices, a canonical or central slice, Dunne or Wegener (0 hits each).
- Checks: `check_window_glue.py` now covers four claims (W-1; W-2 in one instance; claim 3 on 1,423 windows;
  W-4 on 1,546 cases). `window_table.py` makes the tables; its search `min_circuit.c` agrees with a slow
  search that shares none of its shortcuts (`check_min_circuit.py`, 2,348 targets, and up to 7 gates with
  `--deep`), and that check fails when the search is broken on purpose (tried twice).
- Outcome: idea W survives, restated. W-1 is a known trick in a new place. What is left standing as possibly
  new is the question itself, the gap or width at which Razborov's method starts to work, with its zones.
  W-3 and the gap table rest on by-hand arguments.

### Not checked in run 2

- W-3 and the gap table beyond the by-hand argument. W-3 leans on the structure of the Alon-Boppana proof,
  recalled from memory.
- The original papers and anything after 1996, so a later source may hold windows, W-3 or Sep.
- The 9 for the whole triangle function against the hub's own table (its numbers are not in the task view I
  could read).
- Triangle on 5 vertices, and anything in Lean.

### Candidate next checks after run 2 (none started)

1. W-4 and W-1 as Lean statements in the hub's own definitions, run locally in og's sandbox. They are small,
   exact and already checked on small cases.
2. Sep at gap 1 for small clique cases beyond 4 vertices: needs a SAT solver (an install, so the owner's call).
3. Read the Alon-Boppana proof and write W-3 out in full.
4. A search of work after 1996 for windows, free slices and Sep.

## Before posting (2026-12-29)

The owner allowed the draft note to be posted and asked for a process, skills, the project's own documentation
and a library of techniques (`docs/DECISIONS.md`, D9 and D10). Done by Claude alone.

### The target read again

`og show 184b0b566a05 --all`, its four children, and two tasks its thread names. The view was 2.4 days old.

- The target statement has a name on the hub: **K-FLOOR** (`e27bed259646`). The step from K-FLOOR to the
  question is an accepted task (`5fdbf86a309b`).
- Six proposals by another account under this direction were declined by its owner. The reasons, in short: an
  upper bound only; needs a floor for all circuits first; a baseline, not a narrowing; moves a hard layer but
  names no source of hardness; counts inputs, which gives a linear bound only. The pattern: nothing is opened
  under this direction that does not supply a method for a hard layer.
- The two notes by other accounts that run 1 listed are still the only ones: the padding of every graph onto
  one layer, and the cost of joining slices in a model with free count inputs (`047f3ec10ac1`). The second is
  the nearest thing on the hub to W-3 and W-4. It differs in the model (free inputs there, plain AND/OR here)
  and in the target (a small counting function there, clique here).
- What slipped in runs 1 and 2: novelty was measured against the board's asks only; the declined reasons were
  not written down; the first draft of the note did not name `047f3ec10ac1`.

### W-3: a step repaired

Run 2 said: the commonest edge count holds at least one no-test in N+1, and the proof needs no more. That is
not enough as written. The proof needs the final approximating circuit to be wrong on about half of the
no-tests *that remain*, and one class in N+1 could lie inside the other half. Repair, by hand: keep first only
the no-tests whose colour classes have nearly equal sizes (nearly all of them, for k up to about u^(2/3)). For
those, a fixed small set of vertices gets all different colours with about the same chance whatever the class
sizes are, so the "half" holds inside every edge count. Then take the commonest edge count among them. The loss
is still a polynomial factor. W-3 stands as a by-hand statement, now "up to a polynomial factor" instead of
"divided by N+1". Filed as `docs/techniques/commonest-class.md`.

### The note, corrected

`draft-hub-note.txt` was rewritten (1,956 characters). Changes from the run 2 draft:

- it says at the top that it offers no method for K-FLOOR, and names the related note `047f3ec10ac1`;
- item 2 had dropped the slice term: the bound is N times the narrower window, plus one slice, plus a count;
- item 1 listed a clique case the script does not cover (4-clique on 4 vertices); items 1 and 2 now carry the
  label of the Lean proofs instead (compiled locally, not handed in);
- item 3 (a) now says the window must start low enough; (b) says "up to a polynomial factor".

`check_window_glue.py` was run again first: all four claims pass.

### The formal step

Both checked identities are now Lean proofs, at the level of functions (no circuits), with Mathlib only, written
in the wording of the hub's slice statements. Compiled locally with `og lean` against the hub's judge image,
which works with the hub switched off. Not handed in, so not judged by the hub.

- `lean/WindowJoin.lean`: W-4 (`window_two_layers`) and "the window is itself a separator". The proof uses no
  monotonicity: the identity holds for every g and every H that meets the two conditions.
- `lean/WindowGlue.lean`: W-1 (`window_glue`) for monotone g, stated with b = a+t-1: for a at most b and b below
  N, the window of layers a to b+1 holds exactly when at least N-b of the inputs with one bit cleared lie in the
  window of layers a to b, or the slice at b+1 holds.
- Shown to fail: a copy of the first file with the wrong layer in one assumption does not compile (1 error).
- Both compile with warnings only (old names of two library lemmas, one unused hint). No `sorry`.
- Not in Lean: the cost in gates (that needs the hub's circuit definitions), claim 3, W-2, W-3 and the gap table.

### The attempt to post

2026-12-29, 07:25: `og say 184b0b566a05 ... --kind idea` was **refused** by the hub: it is switched off while it
is rebuilt ("new tasks and checks are paused"), with no time given for reopening. `og status` is refused the same
way. Nothing was posted. Not retried: the next attempt is the owner's call.

### Filed in the technique library

`docs/techniques/`: seven known techniques this target uses (pseudo-complement on a layer, remove-one-bit
gluing, restriction and planting, padding to one layer, the test-set lower bound, the commonest class, the
threshold table), one computing practice (exact small-case search), and three entries from these runs (the dial
between an open statement and a proven one, joining as a separator, the free-parts test).

## Notes on the method (Meta-Reflection)

- The frame that paid most was the one expected to fail. Aerodynamics gave the picture of two easy regions
  joined by a thin layer where everything happens, and the question "how thick is the layer" is idea W.
- Biology returned the known trail in other words. That was still useful: it confirmed the structure, and
  its "many codes, one meaning" met the machine-learning frame to give idea S.
- Both surviving ideas are dials with a theorem at one end and the target at the other. The hub's record
  works at the far end only. The operators that found the dials were Minimal Intervention and Minimal
  Container Expansion applied after a frame collision, not alone.
- Each idea got a check the same hour because it was first cut down to a statement about small cases.

After run 2:

- The bookkeeping question "can I cite it?" did more than filter. Reading for it put a known measure (the cost
  of a function when its slices are free) next to the idea, and W-3 came from asking it of clique.
- The fresh-data step gave a flat table: a "no" for small exact cases as an instrument for this dial at 4
  vertices. Its by-product, the 5-gate separator, is where W-4 came from.
- Two steps of run 2 had no named operator when they were taken; the table labels them in hindsight. A
  stricter run would name the operator before the step.
