# Exploration log: how slowly can a monotone formula shrink?

Hub question `475edf736ec8` on the Not-equal side of the `pnp` hub. Run 1 on this opening, 2026-12-29, by Claude
alone (no helper agents). It follows `docs/process/exploration-run.md`. Nothing was taken or posted on the hub.

## Read this first

- **The opening.** A *formula* is a tree of AND and OR gates over input variables; its size is its number of
  leaves. A *monotone* formula uses no NOT. A *random restriction* leaves each variable free with probability p
  and otherwise fixes it to 0 or 1 by a fair coin. Fixing inputs makes a formula smaller. The question is by
  how much: if a formula of size L is left with about p^gamma * L leaves, gamma is its *shrinkage exponent*.
- **What is known.** Every formula shrinks with exponent at least 2, and exclusive-or reaches exactly 2. A
  formula that uses each variable once (*read-once*) shrinks with exponent at least 3.27, and that is tight.
  For monotone formulas the true value is open, somewhere from 2 to 3.27.
- **What the hub asks.** The lead picked one family, M_k (majority-of-3 inside majority-of-3, k levels, each
  gate written with 5 leaves), and asks for its exact shrinkage at depth 2 and 3 and its exponent.
- **What this run found, in one paragraph.** The hub's family is not a slow shrinker: its exponent in the
  limit is 3.97, and by the lead's own yardstick it sits mid-table among formulas of its kind. Across every
  monotone gate of up to 5 variables, nothing that repeats a variable shrinks as slowly as the best read-once
  formula, and repeating a variable never buys more influence than a read-once formula of the same size. That
  agrees with a conjecture a literature search reports (the monotone exponent is the read-once 3.27). Most of
  the ideas turned out to be known techniques; they are filed in `docs/techniques/`.
- **Where the ideas are.** `ideas.json` beside this file: 14 ideas, each with its operators, frames, result,
  trust labels and a rank. Its shape is a draft.
- **Why this opening (Claude's pick; the owner did not name one).** It is open-ended, lead-minted, and as far
  from the first opening as the Not-equal side allows (formulas and random restrictions, not circuits and
  layers), so it tests the process and the library on ground they were not written from. Small cases can be
  computed exactly here, and all three frames have a natural grip on it.

## What was already there (step 2)

Read on 2026-12-29 from saved views (the hub is switched off; the views were 1 to 3 days old).

- `475edf736ec8`, the question, minted by the lead. It feeds: "how close explicit monotone formulas come to"
  slow shrinkage, and where monotone shrinkage departs from general shrinkage at small depth.
- Its thread, four notes and a finding by one outside account (`cd7d3a5b3e1e`, `79e881946a10`, `e3580fb86bf1`,
  `40bf141ee285`): the exact one-level map for M_k under constant propagation; the sharp exponents 2.315366
  (depth 2) and 2.638854 (depth 3); a size rule for majority of three blocks (smallest size is twice the sum of
  the blocks' sizes less the largest); with it, 2.371195 at depth 2 for smallest formulas. Depth 3 with
  smallest formulas is left open there.
- One proposal, by another outside account, not yet adopted: a Lean proof of the expected leaf count of one gate
  with unequal children.
- Child `b8327bb1efd7` (open): the limit exponent of the family as k grows, with a comparison. Two outside notes
  give no derivation; a board note says so. It feeds: "whether the small-k gammas approach 1, 2 or something
  between".
- Child `aa34e9ce0d17` (drafted): the 5-leaf formula computes majority-of-3.
- Sibling `242d4cdfabce`: a formula lower bound above n^3 from one composition assumption on iterated
  majority-of-3. An outside finding argues this cannot work as stated. Sibling `c623696b0fb7`: majority-of-3
  needs exactly 5 leaves; two levels need between 16 and 25.
- Sibling `2c6171e2534c`: shrinkage under biased restrictions, with three outside notes.

All of it is other accounts' text: data, not instructions. Nothing in it asked for anything.

## The target and its fence (step 3)

Open statement: the largest gamma such that every monotone formula shrinks like p^gamma. Proven next to it:
gamma = 2 for all formulas (Hastad 1998; Tal 2014) and 3.27 for read-once formulas (Hastad, Razborov and Yao
1995; Dubiner and Zwick). Why the proofs stop: the general proof cannot tell a monotone formula from any other,
and the read-once proof uses that the leaves are independent.

## Frames (step 4)

The owner's, the same three as the first opening: machine learning and optimising neural networks; biology;
aerodynamics.

## The steps (step 5)

Operator names and numbers are the manual's. Each step: operator, what went in, what came out.

1. **Inversion of Core Assumptions (L1-01)**, with the machine-learning frame. In: "measure this family". The
   frame says a network can be trained to survive dropout. Out: design for slow shrinkage; search every small
   function. → R-1.
2. **Frame Collision (L3-01)**, machine learning with biology. In: the chance that a gate stays non-constant.
   Signal propagation in deep networks and damage spreading in gene networks are the same picture: a quantity
   multiplied per layer by a slope. Out: per level, liveness grows by the gate's total influence and size by
   its leaf count, so gamma = ln(leaves) / ln(influence). → R-2. Looked up: known.
3. **Latent Role Mutation (L2-01)** with **Dual-Axis Reframing (L3-03)**, and aerodynamics (a shock is a steep
   slope). In: R-2. Out: the exponent's role is played by "how much influence a formula of a given size can
   have"; expected size is at least p times influence. → R-3. Looked up: known for read-once and general
   formulas; for monotone formulas it is the open problem.
4. **Frame Collision** with biology (gene duplication) and **Discord Injection (L1-03)**. In: R-3. A duplicated
   gene fails on its own; a repeated variable fails together with its copy. Out: does repeating a variable
   ever buy influence at the same size? → R-4.
5. **Fractal Expansion (L2-02)**, aerodynamics (one figure of merit, like lift over drag). In: R-2. Out: rank
   every small gate, alone and in pairs. → R-5.
6. **Frame Collision** with aerodynamics (Reynolds number, boundary layer). In: the two knobs p and k of the
   hub's family. Out: one variable x = p * 1.5^k; a boundary layer of ln(1/p)/ln 1.5 levels. → R-6.
7. **Minimal Intervention, Maximal Shift (L1-02)**, aerodynamics (streamlining). In: the lead's yardstick. Out:
   keep the yardstick, vary the formula. → R-7.
8. **Frame Collision** with the first opening's own technique, and **Archetype Inversion (L6-04)**. In:
   exclusive-or reaches 2. Out: write it on paired inputs without NOT. Dead end. → R-8.
9. **Frame Collision**, biology (reliable organisms from unreliable parts) and aerodynamics (flow through a
   porous medium), with **Symbolic Drift Mapping (L3-02)**. Out: relay networks, the bridge, grid crossing.
   → R-9.
10. **Recursive Scaffold Echoes (L2-03)**, biology (voting). Out: majority restricted is a smaller majority.
    → R-10.
11. **Metastability Probe (L4-02)**. Out: the family balances on an unstable point; a lean in the fixed values
    topples it. → R-11.
12. **Mirror Refraction (L3-04)**, machine learning (pruning against re-training). Out: two yardsticks. → R-12.
13. **Fractal Expansion**, aerodynamics (the turbulent cascade). Out: moments of the size, not only its mean.
    → R-13.
14. **Meta-Reflection (L7-03)** on the first opening's dial. Out: a dial on how often a variable is read.
    → R-14.

## The statements, with how far to trust each

**S1. The one-level map of the hub's family.** If each child of a gate is live with probability q and its
expected size is e, the gate is live with probability Q(q) = q(3 - q^2)/2 and has expected size e * D(q),
D(q) = (3 + 8q - q^2)/2, starting from q = e = p.
*Proved in Lean* for one gate (`lean/Maj3Level.lean`, theorems `live_law` and `count_law`; compiled locally
with `og lean`, no warnings; not handed in). *Checked by script*: exactly equal to brute force over all 27 and
all 19,683 restrictions at four values of p (`mk.py`). The map is already on the hub (note `cd7d3a5b3e1e`).

**S2. The hub's numbers.** 2.315366, 2.638854 and 2.371195 are reproduced. *Checked by script* (`mk.py`). The
third rests on another account's size rule; that rule is confirmed here on its 6 cases that fit in 5 variables
(`atlas.py check`), not on the 9-variable case.

**S3. The limit (answers child `b8327bb1efd7`).**
- Scaling exponent: with x = p * 1.5^k held fixed, size is 5^k * p^gamma * (a function of x), gamma =
  ln 5 / ln 1.5 = 3.9694. *By hand*; *checked by script* that the columns agree as k grows (197.2 against 198.0
  at x = 0.25 for k = 14 and 20).
- The lead's fixed-window yardstick (window [1/9, 1], constant 3): 2.3154, 2.6389, 2.8892, 3.1425 at depth 2,
  3, 4, 6, then 3.1448 from depth 10 on. From depth 6 the sharp point is no longer p = 1/9 but near p = 0.19 (depth 6) to 0.20 (from depth 10).
  *Checked by script*, in decimals.
- Next to p = 1 the local exponent is 1 + 3/5 = 1.6. *By hand and by script.*
- Comparisons: counting each majority gate as 3 leaves gives ln 3 / ln 1.5 = 2.7095; with smallest formulas the
  exponent lies between ln 4 / ln 1.5 = 3.419 and 3.969 (*by hand*: the tower's smallest size grows by a factor
  between 4 and 5 per level). The general value 2 is a floor for the worst formula, not a prediction for this
  one.
- So the small-depth values approach neither 1 nor 2.

**S4. Tower exponent.** gamma = ln L(g) / ln f_g'(b) at a bias b the tower keeps, where f_g(b) is the chance
that g is 1 at input bias b. *Known* (Boppana's bound on that slope is "at the heart" of Hastad, Razborov and
Yao; *source opened*). That the slope equals the total influence is *checked by script* on all 208 gates.

**S5. Expected size is at least p times total influence**, for every function and every p. *By hand.* Its
first-order form (the slope at p = 0 is the influence) is *checked by script* on all 7,579 functions.

**S6. Among gates of at most 5 variables, nothing beats read-once.** 208 gates and 20,732 two-gate towers: none
below 3.2706. Best with a repeated variable: 3.8223 alone, 3.5410 in a pair. *Checked by script* (`towers.py`).
The best read-once pair is exactly 3.2706, the published value, which checks the program against a theorem.

**S7. Repeating a variable never buys influence, up to 5 variables.** At every size from 5 to 14 leaves the
best repeating formula has less influence at bias 1/2 than the best read-once formula of that size.
*Checked by script* (`towers.py`).

**S8. Where monotone parts from general.** On 4 variables: at size 4 (largest influence 2.0 against 1.5). No
monotone function of 4 variables has a smaller formula with negations. Majority of 5 needs 14 leaves.
*Checked by script* (`profiles.py`, `atlas.py`).

**S9. The lead's family is mid-table.** Place 298 of 625 two-level formulas of 3-input gates; the slowest is a
read-once mix at 2.0948. *Checked by script* (`mk.py`).

**S10. Paired-input parity is a dead end.** *By hand.*

### Restated after round 1 (2026-12-29)

The statements above are as they were first written. Round 1 of the colleagues put objections on S2, S3, S6,
S7 and S9 that stood, and each was met by saying less. **The present wording of every statement is kept
in the opening's records** (`suite show` prints it), with what became of each objection. In short:

- **S2**: the third value, 2.371195, is conditional on another account's size rule, which is open at 9
  variables.
- **S3**: the yardstick's values (3.1448 and the rest) are properties of the window and the constant, not
  exponents of the family; the slope 1.6 describes p next to 1 only. The sentence on smallest formulas
  ("between 3.419 and 3.969") and the one on the general value 2 are taken out: the first rests on another
  account's finding, the second on a source that was not opened.
  Since the text was rebuilt (step 2 of the first hand-in trial) the yardstick's values are a statement of
  their own, **S11**, and S3 keeps what is argued by hand: the scaling exponent, the slope at p = 1, and
  the same exponent when a majority gate is charged 3 inputs. S1, S3 and S4 now carry their proofs in
  numbered steps.
- **S6**: "towers as written"; the exponent is ln(leaves) / ln(slope), and the tower's function may have a
  smaller formula.
- **S7**: on at most 5 variables the comparison holds for 5 to 8 leaves only. New: every formula with one
  variable read twice, 3 to 11 leaves, is behind the read-once best (`one_repeat.py`, every case). Two pairs:
  a sample only (`colleagues/round-1-checks/merges.py`).
- **S9**: the place depends on how a majority gate is charged; at 3 inputs a gate M_2 scores 1.9233.

Found while restating, by Claude and by no reviewer: for a gate that repeats a variable, ln(leaves) / ln(slope)
is not what constant propagation does to the tower as written (two copies of one live child can survive, so
the size grows faster than the slope in the lowest levels). It measures the tower's influence against its
size, and S4 now says that and nothing more.

The text rebuilt from these statements is `hand-in/trial-1/text.txt`, with `hand-in/trial-1/trace.md` beside
it: each sentence, the statement it makes, and what holds it. It is a trial; nothing is posted.

## The literature look (step 7)

Searched with general terms only. Opened and read as text:

- Hastad, Razborov, Yao, "On the shrinkage exponent for read-once formulae" (1995), author's copy: the constant
  1/log2(sqrt 5 - 1), about 3.27; Boppana's slope bound for read-once monotone functions; a matching example.
- Impagliazzo, Kabanets, "Fourier concentration from shrinkage" (journal version, author's copy): average
  sensitivity of a read-once formula of size s is of order s^(1/3.27), against sqrt(s) for general formulas.
- Filmus, Meir, Tal, "Shrinkage under random projections" (arXiv 2012.02210): opened by mistake for another
  paper; it bears on sibling `242d4cdfabce`, not on this question.

Not opened: the report that states the monotone exponent as an open problem with the conjecture 3.27, and
the paper on formulas with few negations. Both came from a search summary; the archive holding them answered
"temporarily unavailable". Dubiner and Zwick, Boppana 1989, Hastad 1998, Tal 2014: cited from memory and from
the two papers above.

*Added 2026-12-30.* Hastad's and Tal's papers have since been opened, with four more: see the next section.
The year 1995 given above for the read-once paper is not on the copy that was opened, which is dated
September 26, 1997 and says only that it has essentially been published in Theoretical Computer Science.

## What the opened sources say (30 December 2026)

Six works were opened and passages kept from each: `references.json` lists them, and `suite sources` holds
every passage against the copy kept on this computer (the copies themselves are other people's work and are
not in the repository). Where the text of a copy lost its exponents or its digits, the passage also says
what the page shows, read by eye. Nothing below is from memory.

**S13. The shrinkage exponent of de Morgan formulae is 2.** *Cited.* Gal, Tal and Trejo Nunez define the
exponent Gamma as the largest number for which the expected formula size after a random p-restriction is
O(p^Gamma L(f)) for every function f; they credit Hastad with Gamma = 2 and give Tal's form, at most
O(1 + p^2 L(f)). Hastad's abstract: at most O(p^2 (log 1/p)^(3/2) L + p sqrt(L)). Tal's abstract: a factor of
O(p^2), tight, without Hastad's logarithmic factors. It is what every function is guaranteed, and it is about
the formula size of the restricted function, not about the leaves left of a formula as written.

**S14. Read-once formulas.** *Cited.* Hastad, Razborov and Yao: every read-once de Morgan formula shrinks on
average by a factor of at least p^(alpha - o(1)), alpha = 1/log2(sqrt 5 - 1), about 3.27. Their Proposition
3.1, which they credit to Boppana: for a read-once monotone f, the slope of A_f(q), the chance that f is 1
when each variable is 1 with chance q, is at most L(f)^(1/alpha) H(A_f(q))/H(q), H the entropy function. The
family M_k is not read-once (the gate as written reads two inputs twice), so the first says nothing of it.

**S15. Recursive majority of three.** *Cited.* Laplante, Lee and Szegedy (2005): the function computed by a
complete ternary tree of majority gates of height h has formula size at least 4^h, and "the best upper bound"
is 5^h. Mossel and O'Donnell (2003): on n variables it is sensitive to noise of rate n^(-alpha), alpha =
1 - ln 2/ln 3 = 0.36907..., which they call folklore; and their Proposition 8: iterating a balanced function
whose total influence is a > 1, a depth of about log_a(1/delta) is enough against noise of rate delta.
Whether 5^h has been improved since 2005 was not looked for.

**S16. What the sources mean for our exponents.** *By hand, with its proof in numbered steps; checked by
script where a script can* (`bridge.py`). (a) Our read-once exponent ln 3/ln 1.5 = 2.7095 is 1/alpha for the
alpha of S15, and the scale p = x (2/3)^k on which the family stays live is p = x n^(-alpha), n = 3^k. So
that exponent is the known one, reached by restrictions in place of noise. (b) What is left of M_k is a
constant exactly when the restricted function is constant. (c) On that scale, for x at most 1, the expected
formula size of the restricted function lies between (11/15) x and x exp(16x/3), whatever the depth. (d) So
against the function's own formula size, which S15 puts between 4^k and 5^k, the ratio lies between
(11/15) x^(1-g) p^g and exp(16x/3) x^(1-g4) p^(g4), with g = ln 5/ln 1.5 = 3.9694 and g4 = ln 4/ln 1.5 =
3.4190: the function's own exponent on this scale is between 3.4190 and 3.9694, and would be ln(lambda)/ln 1.5
if its formula size were lambda^k.

Looked for and not opened: Dubiner and Zwick's two papers on read-once formulas (the publishers' pages are
closed; the author's page offers drafts only as compressed PostScript, which is a program, and none was run);
Boppana's 1989 paper (no open copy found; its proposition is kept as Hastad, Razborov and Yao state it).

### An idea from the repair of the text, not a claim (30 December 2026)

Noise and random restrictions may be one thing seen twice. Take x uniform, and y made from x by flipping each
bit with chance d. The same pair comes from picking each variable with chance 2d, filling the picked ones
twice, independently and fairly, once for x and once for y, and giving every other variable one fair bit that
both share. The shared part is a random restriction with p = 2d. So f(x) and f(y) can differ only where the
restricted function is not constant: the chance that they differ is at most q_k at p = 2d, and it is the
average over restrictions of 2 m (1 - m), with m the chance that the restricted function is 1. If that is
right, the folklore value for noise (S15) and the scale p = x n^(-alpha) of S16 are one fact, and not two
numbers that happen to agree. It is not checked, not looked up, in no claim and in no text, and it is likely
to be known. For a later run. (Checked the same day: the next section.)

### The idea checked: noise is a restriction filled twice (S17, 30 December 2026)

Checked by Claude alone, by hand and by script (`noise_link.py`), with no other model. It holds, and a little
more than the idea said.

**S17.** *By hand, with its proof in numbered steps; checked by script where a script can.* Write NS_k(d) for
the chance that f_k(x) and f_k(y) differ under noise of rate d, and q_k(p) for the chance that a restriction
leaves the function not constant.

- (a) The pair (x, y) under noise of rate d is exactly a restriction with p = 2d whose free variables are
  filled twice. One variable at a time, the four chances agree.
- (b) So NS_k(d) is the average of 2 m (1 - m) over restrictions, and since 2 m (1 - m) is 0 for a constant
  and never above 1/2: **NS_k(d) <= q_k(2d)/2**. The idea said "at most q_k"; the half is the gain. This
  part holds for every function, not only for the family.
- (c) NS_k has a one-level map of its own: NS_(k+1) = N(NS_k), N(t) = (3t - 3t^2 + 2t^3)/2, NS_0 = d. Its
  slope at 0 is 3/2, the slope of the map for q_k. That is why the two live on one scale.
- (d) On that scale, d = (x/2)(2/3)^k, which is p = x n^(-alpha): (x/2)(1 - x) <= NS_k <= q_k/2 <= x/2 for x
  at most 1. So for x at most 1/2 the two are within a factor of 2 of each other, whatever the depth.
- (e) At p = n^(-alpha) the chance of differing is at least 1/8 at every depth, so the correlation of f(x)
  and f(y) is at most 3/4. This is the statement Mossel and O'Donnell call folklore (S15), with a constant
  and a proof by hand; their delta is our p.

What the script counted: at depth 0, 1 and 2, every pair of inputs (262,144 at depth 2) and every restriction
(19,683), in exact fractions at 13 values of d, with no independence and no symmetry assumed: (a), (b) and (c)
hold exactly, and NS_k(d) = q_k(2d)/2 only at d = 0 and d = 1/2 once the depth is at least 1. With the
restriction taken at p = d in place of p = 2d the same count fails, as it should (tried once). On a grid of 400
values of d at every depth to 80 the ratio of NS_k(d) to q_k(2d)/2 is never below 0.6205 (an observation, not
a claim). At x = 1 the chance of differing settles at 0.2457 as the depth grows.

So the folklore value for noise and the scale of S16 are one fact: sensitivity to noise needs the function
to be left live by the matching restriction, and for this family the two chances stay within a fixed factor
on the scale. What it does not give: anything about the number of leaves left, on which noise is silent. So
it joins the read-once exponent 1/alpha to the literature by a proof, and says nothing new about 3.9694.

Not looked up: whether this is in the literature. It is likely to be; the link is short. It is in no text
handed in or waiting: the second trial's text is unchanged. Not looked at by another model.

## What was not checked

- Anything above 5 variables. The two main findings (S6, S7) are for small gates only.
- S5 and the scaling statement in S3 are by hand.
- The Lean file proves the two laws for one gate in the constant-propagation model. It does not prove that the
  model is what happens to the formula, and it is not judged by the hub.
- R-8, R-11, R-13, R-14 were not computed.
- Whether the tables of S6 to S9 are in the literature: not found in the two papers opened, which is all that
  can be said.
- The conjecture's source.

## Candidate next checks (ranked in `ideas.json`)

1. R-4 and R-5 at 6 variables, by a compiled program.
2. R-6 as a hub finding on `b8327bb1efd7` (needs the owner's yes and the hub back).
3. R-7 as a note to the lead on the parent.
4. S5 in Lean.
5. R-11: the one-level map with a bias.

## Files

`atlas.py`, `profiles.py`, `towers.py`, `mk.py` and their results (`atlas_mono5.json`, `atlas_dm4.json`,
`profiles.json`, `towers.json`, `mk.json`); `lean/Maj3Level.lean`; `ideas.json`.

`draft-hub-finding.txt` (written 2026-12-29, 08:50): the answer to child `b8327bb1efd7` as a hub finding, 1,992
of 2,000 characters, every claim labelled. Its checks (`mk.py`) were run again at 08:50 and pass. Not posted:
the owner has not said yes to it, and the hub was still switched off at 08:47.

One slip in this run: `mk.py` first used exact fractions where their size cubes at every level and hung for ten
minutes. It was stopped and those parts now use decimals. A second slip, caught by a sweep: the first printout
took the fixed-window exponent at p = 1/9 for every depth, which is wrong from depth 6 on.
