# The rebuilt text, sentence by sentence

The text is `text.txt` (1,994 characters; the hub's limit for a finding is 2,000). It is a trial: **nothing is
posted**. This page says, for every sentence that asserts something, which claim it states, which of the six
words it carries, and what holds it. The claims are in `../../claims.json`; the checks in `../../checks.json`.

The six words: *proved* (Lean), *computed* (a script's output), *argued* (a proof by hand, in numbered
steps), *observed* (a pattern from cases), *cited* (a source opened, the passage kept), *not checked*. This
text uses the first three only.

The text as it stands is the one repaired on 2026-12-30 (step 6 of the trial), after two models had looked at
the one before it and after the hub's question was read again. What they found and what became of each point
is the second table; what the second pass found is the third. The claims it states: S1, S3, S11 and S12.

## Sentence, claim, word

| # | The sentence, in short | Claim | Word | What holds it | A second route |
|---|---|---|---|---|---|
| 0 | The line of levels; the setting; what M_k, q_k and e_k are | none: definitions | none | The setting is written out, so the text does not rest on another account's note for it | |
| 1 | The map is the one of note `cd7d3a5b3e1e` | none: a pointer to the hub | none | Read on 2026-12-29 from saved views. To be read again in step 7 | |
| 2 | q_{k+1} = q_k(3 - q_k^2)/2, e_{k+1} = e_k D(q_k), q_0 = e_0 = p | S1 | proved, for one gate | Check `maj3-level`: the Lean theorems `live_law` and `count_law`, with the axiom audit | Check `argued-steps`, part 1: the 27 states by a program, exact at five values of q |
| 2 | (the same sentence) from one gate to M_k | S1, steps 1 to 3 and 7 | argued | The proof in S1 | Check `mk`: q and e at depth 1 and 2 equal to a count over all 27 and 19,683 restrictions, at p = 1/9, 1/3, 1/2 and 7/10, in exact fractions (*computed*; the text says "exact over all restrictions for k = 1, 2 at 4 values of p") |
| 3 | For every fixed x > 0, with p = x/1.5^k, e_k/(5^k p^g) tends to F(x) > 0, g = ln 5/ln 1.5 = 3.9694 | S3 (a) | argued | The proof in S3, steps 1 to 7 | Two critics asked the question blind, without our answer, both gave ln 5/ln 1.5 (runs `20261229-181011-critic-fable`, `20261229-181035-critic-opus-5-5`). Check `argued-steps`, part 3: the slope of the limit curve in ln p is 3.9694 |
| 4 | Reason: 5^k p^g = x^g; e_k is x times k factors between 1 and exp(8q_j/3); the q_j sum to at most 2x | S3, steps 2 to 5 | argued | The same proof | Check `argued-steps`, part 2: the bounds hold at x = 0.25, 1 and 4 up to depth 80 |
| 5 | The lead's yardstick is not that exponent | S11 (c) | computed | Sentences 6 and 8 against sentence 3 | |
| 6 | The yardstick is 2.3154, 2.6389, 2.8892, 3.1425 for k = 2, 3, 4, 6, and 3.1448 for k = 7 to 40 and for the limit curve | S11 (a) | computed, on a grid of p | Check `yardstick-by-depth`: every depth from 2 to 40, least over 20,000 values of p. Check `round-1-amplitude`: 3.1448 off the limit curve | Check `mk` (2,000 values of p; k = 2, 3, 4, 6, 10, 20, 40); check `round-1-first-checks` (20,000 values of p, another program; k = 2, 3, 4, 6, 10) |
| 7 | For k = 6 to 40 it is reached near p = 0.19 to 0.20, not at 1/9 | S11 (a) | computed, on a grid of p | Check `yardstick-by-depth`: at 0.1875 for k = 6 and at 0.198 for every k from 7 to 40; at 1/9 for k = 2 to 5 | Check `mk` (0.188 at k = 6; 0.199 at k = 10, 20, 40); check `round-1-first-checks` (0.198 at k = 10) |
| 8 | With 1 in place of 3 it is 1.6000 for k = 2, 3, 6, 10, reached next to p = 1 | S11 (b) | computed | Check `round-1-first-checks` | None: one program |
| 9 | At p = 1 the slope of ln e_k in ln p is 1 + 3/5, for every k >= 1 | S3 (b) | argued | The proof in S3, step 8 | Check `argued-steps`, part 4: exactly 8/5 at depth 1 to 6, by exact differentiation; both critics' blind answers |
| 10 | So the small-k values approach neither 1 nor 2: they rise to 3.1448, a property of window and constant | S11 (c) | computed | Sentences 6 and 8. Check `yardstick-by-depth`: from depth 2 to 40 the yardstick does not fall from one depth to the next | |
| 11 | The read-once MAJ3 tree: majority as one 3-input gate, 3^k leaves; one input fixed leaves an AND or OR of the other two | none: definitions (S12's setting) | none | | |
| 12 | Same q_k; expected leaves left t_k obey t_{k+1} = t_k (3 - 1.5(1 - q_k)^2), t_0 = p | S12 | argued | The proof in S12, steps 1 to 8 | Check `majority-gate-tree`: the chance of being live and the leaves left at depth 1 and 2 equal to a count over all 27 and 19,683 restrictions, at p = 1/9, 1/3, 1/2 and 7/10, in exact fractions (*computed*). Check `argued-steps`, part 1: the 27 states of one gate by another program |
| 13 | As in part 2, t_k/(3^k p^h) tends to a limit for h = ln 3/ln 1.5 = 2.7095 | S3 (c) | argued | The proof in S3, steps 9 and 10 | Check `argued-steps`, parts 2 and 3: the bounds hold at x = 0.25, 1 and 4 up to depth 80; the slope of the limit curve is 2.7095 |
| 14 | So g > h > 2, the Gamma the question names | none: arithmetic on sentences 3 and 13, and a number taken from the hub's question | none | The question `b8327bb1efd7` names "Gamma = 2". The text does not say where that value comes from | |
| 15 | Not covered: smallest formulas; known values (no source opened, none cited) | none: what the text leaves out | none | | |

Every decimal in the text has a declared source (`../../findings/hand-in-trial-1.sources.json`; `suite numbers`
passes).

## What the looks of 2026-12-30 found, and what became of each point

Thirty questions were asked of two models (Fable 5.2 and Opus 5.5; the experiment
`critic-lab/experiments/hand-in-trial-1.json`). The proofs in S1, S3 and S4 were read step by step by both
(`attack`): no objection. Whether a statement says more than its evidence covers (`scope`): no objection to S1,
S3 or S4; one to S11, by Opus 5.5 (point 1). Two readers who saw only the text listed what a stranger takes it
to claim and where it can be read two ways (`reader`): 15 and 16 places, and 14 and 13 things left
unexplained. Each point was tested before anything changed.

| # | The point | Who | How it was tested | Did it stand | What changed |
|---|---|---|---|---|---|
| 1 | "from k = 6 it is reached near p = 0.19 to 0.20": the evidence gave the place of the least at k = 6, 10, 20 and 40 only | Opus 5.5 (`scope` on S11); both readers | A new program works the yardstick out at every depth from 2 to 40 (check `yardstick-by-depth`) | The objection stood: the words said more than was computed. The fact holds at every depth worked out | S11 restated: "at every depth from 6 to 40", with the new check as evidence. The text: "for k = 6 to 40" |
| 2 | "limit exponent" can be taken for the shrinkage exponent in the usual sense | Both readers | S3 (a) read again: it is a limit along p = x/1.5^k, for the formula as written | Stood | The title and part 2 say "scaling exponent", and the title says "as written". ("Limit exponent" is the hub question's own phrase.) |
| 3 | "tends to a limit F(x) > 0": for which x, and is it uniform | Both readers | S3 (a): for every fixed x > 0; nothing uniform is claimed | Stood | "For every fixed x > 0" |
| 4 | Is the restriction on the 3^k variables or on the 5^k leaves | Both readers | S1's statement: on the variables | Stood | "each variable", "on 3^k variables" |
| 5 | Part 4: is ln L/ln f'(b) claimed to be an exponent under restriction, and is 3.2706 one | Both readers | S4 read again: it claims influence against size as written, and nothing about restrictions | Stood | First reworded; then **the tower comparison is cut** (see point 16): the hub's question does not ask for it. S4 stays in the claims, with its proof, its checks and four looks by other models |
| 6 | "Charging a majority gate 3 inputs": the same count over 3^k, or another count | Both readers | S3 (c): another count, with its own one-level factor. Read again beside the hub's question: this is the "read-once MAJ3 tree" the question asks to be compared. S3 (c) gave the law for one gate and the limit of a product; that the product is the tree's expected size was nowhere argued | Stood, and showed a gap | A new claim, S12, argues the tree's one-level map in eight steps as S1 does for M_k, with a count over every restriction at depth 1 and 2 (check `majority-gate-tree`). Part 4 of the text now states it |
| 7 | "3.1448 for k = 10, 20, 40 ... they rise to 3.1448": the limit, or three values | Both readers | The new check: 3.1448 at every depth from 7 to 40; check `round-1-amplitude`: 3.1448 off the limit curve | Stood | "for every k from 7 to 40 and for the limit curve lim_k e_k/5^k" |
| 8 | "The limit curve's slope in ln p gives 3.9694 too": which curve, where | Both readers | The check takes it between p = 1e-6 and 20 factors of 1.5 below | Stood | **The sentence is cut** for room. It was a second route for g, and stays as one in the table above. "The limit curve" is now written out where part 3 uses it |
| 9 | "at a bias b it keeps": a fixed point, or a bias held by hand | Opus 5.5's reader; Fable 5.2's as unexplained | S4: f(b) = b | Stood | Gone with the tower comparison (point 16) |
| 10 | "the lead", "the lead's yardstick", why the window and the constant, why 1 and 2 | Both readers, as unexplained | The hub's question `b8327bb1efd7` and its parent: "limit exponent", the lead's window and constant, and "1, 2 or something between" are the question's own terms | Did not stand for a reader on the hub, who has the question | Nothing. The yardstick is written out as an inequality in part 3 |
| 11 | "the hub", "judged", the note `cd7d3a5b3e1e` | Both readers, as unexplained | The same: a reader on the hub has them | Did not stand | Nothing |
| 12 | "[proved] in Lean (compiled locally, not judged by the hub)": machine-checked, or only the authors' own run | Both readers | It is both, and the words say so: compiled here with an axiom audit, not judged by the hub | Did not stand: the two readings are the true state | Nothing |
| 13 | "M_k not constant": the function, or the formula after propagation | Fable 5.2's reader | Worked out for one gate, by how many of its children are live: what is left is a constant exactly when the function is one. The children are on separate variables, so this carries up the levels | Did not stand | Nothing |
| 14 | Which 4 values of p; what F is beyond positive; what "total influence" is; what the scripts do; the Lean statement's exact hypotheses; which literature | Both readers, as unexplained | Each is in the claims or the checks (the 4 values are 1/9, 1/3, 1/2, 7/10; S3 (a) bounds F between x^(1-g) and x^(1-g) exp(16x/3)) | Stood as things left out | Nothing, for room. They are on the owner's page |
| 15 | "[argued; computed]" in part 4: which part is which | Both readers | S4: the two values are argued exactly and computed by a script on the two towers | Stood in part | Gone with the tower comparison (point 16). The new part 4 gives each sentence its own word |
| 16 | What the hub's question asks for | The hub read of step 7, done early, on 2026-12-30 at 11:23 (the hub is switched off; the view served was two days old) | The question's own words: the one-level map, the limit exponent "for p near the critical point", a comparison "with the read-once MAJ3 tree" and with "Gamma = 2", and sources for any known value | The text compared with a tower of (a&b)\|(c&d), which is not asked, and had cut the comparison that is | Part 4 is the read-once MAJ3 tree (S12, S3 (c)). The tower comparison (S4; 3.2706) is cut. The last line says that no source was opened and no known value is cited |

**What the text lost in this step:** the tower comparison (S4: the ratio ln L/ln f'(b), 3.2706 for the tower
of (a&b)|(c&d)); the slope of the limit curve as a second route in the text itself; the counts 27 and 19683.
**What it gained:** the read-once MAJ3 tree's one-level map, which is a new claim (S12) with a proof in steps
and a check, because the hub's question asks for that comparison; and S11 now rests on every depth from 2 to
40 where it rested on seven.

## What the second pass found (2026-12-30, 11:53 to 11:55; Opus 5.5 alone, D23)

Four questions, 28,303 tokens (the experiment `critic-lab/experiments/hand-in-trial-1-second-pass.json`).

| Look | At | Result |
|---|---|---|
| `scope` | S11 as restated, beside its four pieces of evidence | Covered. No place where it says more |
| `attack` | S12, the new claim, step by step | Sound. No objection (it named step 7 as the one to look at hardest) |
| `scope` | S12 beside its evidence | Covered |
| `reader` | The text as it then stood (1,999 characters) | 18 claims, each of them one the text means to make and with the word the text gives it. 15 places read two ways, 15 things left unexplained |

The reader's eighteen claims were held against the claims one by one: none says more than S1, S3, S11 and
S12 say. Of its 15 places read two ways, **two stood and were made exact**; the others are the same context
a reader on the hub has, or two readings that come to the same thing here:

| The place | Did it stand | What changed |
|---|---|---|
| "The largest g ... on [1/9, 1)": for every p of the window, or at the points of a grid | Stood. S11 says since this step that the least is taken over evenly spaced values of p; the text did not | "[computed on a grid of p]" |
| "reached next to p = 1 [computed], where the slope ... is 1 + 3/5": at p = 1, or over a range | Stood. S3 (b) is about p = 1 | "; at p = 1 the slope ..." |
| "as written"; "q_k = P[M_k not constant]"; which factors; pointwise or uniform; the sum of the q_j; "Same q_k"; "computed as in part 1"; "(one input fixed: ...)"; the limit curve | No: each pair of readings comes to the same thing here, or the first reading is the plain one and is right | Nothing |
| "[proved] in Lean ... not judged by the hub"; "approach neither 1 nor 2"; "a property of window and constant"; "the Gamma the question names"; and the unexplained "the hub", the note, "the lead", "the question", the window and the constant | No, for a reader on the hub, who has the question | Nothing |
| Why k = 5 is left out of the list | A fair question. Its value is 3.0588, with the least at p = 1/9 (check `yardstick-by-depth`) | Nothing in the text, for room |

To make room the text also says "for k = 7 to 40" for "for every k from 7 to 40", "and the q_j sum to" for
"with the q_j summing to", "exact over" for "exact against", and "none cited" for "so none is cited".

**A reader's look belongs to the exact text it saw.** So the text as changed (1,994 characters) was read
once more by the same model: the experiment `hand-in-trial-1-last-look`. What that found is reported and
changed nothing further: 19 claims, each one the text means to make and with the word the text gives it. Two of them are the places made exact: that the yardstick's figures come from a grid of p, and that the slope is the one at p = 1. 12 places read two ways (15 before) and 13 things left unexplained (15 before). None is an error. They are context a reader on the hub has (the hub, the note, the lead, the question and its Gamma, the window and the constant, the values 1 and 2), detail the limit leaves no room for (the four values of p, the grid, the Lean statement, how the limit curve was worked out), and pairs of readings that are both true or come to the same thing (3.1448 at k = 7 to 40 is a grid value and is the same to four decimals at each k; the slope at p = 1 is exact). Run `20261230-115805-critic-opus-5-5`, 8,902 tokens.

## What the old draft said that this text does not

| The old sentence | What became of it | Why |
|---|---|---|
| "Hastad's 2 (1998; from memory) bounds the worst formula" | Cut | From memory. No source was opened for it |
| "the read-once value of Hastad, Razborov, Yao (TCS 141, 1995; opened), who use Boppana's slope bound (1989)" | Cut. The number 3.2706 stays, as our own computation and argument | The source was opened on 2026-12-28, but no passage was kept, so it cannot be cited |
| "With smallest formulas: between 3.419 and 3.969 ... [by hand; 4 as in finding 0bc7c8cb9c23]" | Cut. The last line says smallest formulas are not covered | It rests on another account's finding, and the argument was never written out. Written out in thought, it needs more than was claimed: that the smallest size of M_k grows evenly, which nobody has shown |
| "2 for XOR" | Cut | It belonged to no claim |
| "M_k shrinks faster, so it is no witness of slow shrinkage" | Cut. The two numbers stand side by side | A conclusion wider than the two numbers. What the number measures is influence against size (S4) |
| "Q(q) = 1.5q + O(q^3) ... q stays small for about ln(1/p)/ln 1.5 levels ... nothing more is lost" | Replaced by sentence 4 | A picture, not a proof. The proof's own reason is shorter and can be checked |
| "197.2 (k = 14), 198.0 (k = 20)" | Replaced by sentence 5 | Two instances said less than the slope does |
| 3.1448 and 1.6 with no word on what they are | Sentences 6, 9, 10 and 11 | Round 1, both colleagues: they are properties of the window and the constant |
| "from k >= 10" for 3.1448 | First "for k = 10, 20, 40"; since 2026-12-30 "for every k from 7 to 40 and for the limit curve" | Only what was computed is said |

## What is not checked

- The second pass and the last look were by one model (Opus 5.5), not two (D23).
- No source in the literature is used. The hub's question asks for a comparison with a value it names
  (Gamma = 2) and for sources for any known value; the text compares with the number as the question gives
  it and says that no source was opened.
- The hub was read while it is switched off: the view of the question is two days old.
- The pointer to note `cd7d3a5b3e1e` rests on views saved on 2026-12-29.
- The proofs are by hand. The scripts check their steps on instances and their algebra exactly; they do not
  prove the limits.
- "The least over p" is the least over 20,000 (or 2,000) evenly spaced values of p, not a proved minimum.
- Depths beyond 40 were not worked out one by one; the limit curve stands for them.
