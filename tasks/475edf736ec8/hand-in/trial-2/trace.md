# The text of the second trial, sentence by sentence

The text is `text.txt` (1,997 characters; the hub's limit for a finding is 2,000). It is a trial: **nothing is
posted**. This page says, for every sentence that asserts something, which claim it states, which of the six
words it carries, and what holds it. The claims are in `../../claims.json`, the checks in `../../checks.json`,
the opened sources and the passages kept from them in `../../references.json`.

The six words: *proved* (Lean), *computed* (a script's output), *argued* (a proof by hand, in numbered
steps), *observed* (a pattern from cases), *cited* (a source opened, the passage kept), *not checked*. This
text uses *proved*, *computed*, *argued* and *cited*.

It answers the hub's question `b8327bb1efd7` (`../question.txt`) in the order the question asks. The claims
it states: S1, S3, S11, S12 (looked at in the first trial) and S13, S15, S16 (new, from the opened sources,
looked at on 2026-12-30). What the looks found and what became of each point is the second table.

## Sentence, claim, word

| # | The sentence, in short | Claim | Word | What holds it |
|---|---|---|---|---|
| 0 | The title; "[proved]: in Lean, compiled here only"; the setting; what M_k, q_k and e_k are | none: definitions | none | The setting is written out. The Lean file compiled on this computer with its axiom audit; the hub has not judged it |
| 1 | The map is the one of note `cd7d3a5b3e1e` | none: a pointer to the hub | none | Read on 2026-12-29 from saved views; to be read again before anything is posted |
| 2 | q_{k+1} = q_k(3 - q_k^2)/2, e_{k+1} = e_k(3 + 8q_k - q_k^2)/2, q_0 = e_0 = p | S1 | proved, for one gate; argued, to M_k; computed, k = 1, 2 | Check `maj3-level` (Lean `live_law` and `count_law`, any q, independent inputs). The proof in S1. Check `mk`: equal to a count over all 27 and 19,683 restrictions at four values of p, in exact arithmetic |
| 3 | "Near the critical point" is read as p = x/1.5^k with x > 0 fixed; the q-map has the fixed point 0 with slope 1.5 | none: our reading of the question, said as ours; arithmetic on the map of S1 | none | Q(0) = 0 and Q'(q) = (3 - 3q^2)/2, so Q'(0) = 3/2 |
| 4 | There 5^k p^g = x^g for g = ln 5/ln 1.5 = 3.9694, and e_k tends to a limit > 0; so gamma_inf = g | S3 (a) | argued | The proof in S3, steps 1 to 7: the limit of e_k lies between x and x exp(16x/3). Check `argued-steps`, part 2. In the first trial two models asked the question without our answer both gave ln 5/ln 1.5 |
| 5 | The reason: e_k is x times factors between 1 and exp(8q_j/3), and the q_j sum to at most 2x | S3, steps 2 to 5 | argued | The same proof |
| 6 | That scale is p = x n^-a, a = 1 - ln 2/ln 3 = 0.36907 | S16 (a) | argued | S16, step 1. Check `sources-bridge`, part 1 |
| 7 | The read-once MAJ3 tree: majority as one gate of 3 inputs, 3^k leaves | none: definitions (the setting of S12) | none | |
| 8 | Same q_k; t_{k+1} = t_k(3 - 1.5(1 - q_k)^2), t_0 = p | S12 | argued; computed, k = 1, 2 | The proof in S12. Check `majority-gate-tree`: depth 1 and 2 over all restrictions |
| 9 | On that scale t_k tends to a limit > 0 and 3^k p^h = x^h, h = ln 3/ln 1.5 = 2.7095 | S3 (c) | argued | The proof in S3, steps 9 and 10: the limit lies between x and x exp(4x). Check `argued-steps`, parts 2 and 3 |
| 10 | h = 1/a | S16 (a) | argued | S16, step 1. Check `sources-bridge`: the product of the two numbers is 1 |
| 11 | Known: the function is sensitive to noise of rate n^-a, folklore per Mossel and O'Donnell | S15 (b) | cited | `mossel-odonnell-noise-sensitivity`, passage 3 (section 1.2, page 3): recursive majority of 3 "(folklore, see [BL90, BKS99])" satisfies Z(f, 1 - delta) <= 1 - Omega(1) for delta = n^-alpha, alpha = 1 - ln 2/ln 3 = 0.36907; passages 6, 7 and 2 say what the noise and Z are. The two works it points to were not opened. "Sensitive" is the source's own word there ("the best sensitivity") |
| 12 | "noise, not restrictions" | S15, its own limit | none | The source is about noise. That the two numbers agree is S16 (a) and no more |
| 13 | Hastad: p-restricted, a formula of size S has expected size O(p^2 (log 1/p)^1.5 S + p sqrt S) | S13 (b) | cited | `hastad-de-morgan-shrinkage`, passages 1 and 2 (the title and the abstract, page 1). The text of the copy lost its digits; they were read by eye from a picture of the page. The copy gives no year, so the text gives none |
| 14 | A worst-case bound: g, for M_k as written, exceeds 2 without conflict | S13, its closing limits; arithmetic on sentence 4 | none | The bound holds for every formula, M_k among them; what is left of M_k is far below it |
| 15 | The function's smallest formula has size L >= 4^k | S15 (a) | cited | `laplante-lee-szegedy-arxiv-0501057`, passages 3 and 5 (the introduction, page 2; Theorem 36, page 12); passages 1, 2 and 4 for what a formula, L and the function are |
| 16 | For x <= 1, E[L of the restricted function]/L <= e^(16x/3) x^(1-g4) p^g4, g4 = ln 4/ln 1.5 = 3.4190 | S16 (d), its upper bound | argued | The proof in S16, steps 2 to 9. Check `sources-bridge`: the bounds at x = 0.25, 0.5 and 1 to depth 80; what is left is constant exactly when the restricted function is, on all 27 and 19,683 restrictions |
| 17 | The largest s with e_k <= 3 p^s 5^k on [1/9, 1) is 2.3154 for k = 2 and 3.1448 for each k from 7 to 40 | S11 (a) | computed, on a grid of p | Checks `mk` and `yardstick-by-depth` (every depth from 2 to 40) |
| 18 | s is not gamma_inf, and nears neither 1 nor 2 | S11 (c) | computed | Sentence 17 beside sentence 4. Check `yardstick-by-depth`: from depth 2 to 40 the value does not fall |
| 19 | Not covered: x > 1 in part 4; the exact L; other literature | none: what the text leaves out | none | |

Every decimal in the text has a declared source (`../../findings/hand-in-trial-2.sources.json`; `suite numbers`
passes).

## What is in the claims and not in the text, for want of room

- The lower half of S16 (d): the same ratio is at least (11/15) x^(1-g) p^g, so the function's own exponent
  on that scale lies between 3.4190 and 3.9694.
- S13 (a) and (c): the exponent 2 as later papers state it (for the formula size of the restricted function,
  without the logarithm, and tight).
- S14: what is known for read-once de Morgan formulas (an exponent of about 3.27). M_k is not read-once and
  the tree's gates are not de Morgan gates, so it compares with neither.
- Which works were looked for and not opened: they are in the run log, `docs/hand-in-trial-2.md`. The text
  does not name them, because a work that was not opened is not named in a text (answer 3 of D21).

## What the looks of 2026-12-30 found, and what became of each point

Eight questions to Opus 5.5 before this text was final (`critic-lab/experiments/hand-in-trial-2.json` and
`hand-in-trial-2-text.json`). On the claims: no objection to S13, S14, S15 (`scope`) or S16 (`attack` and
`scope`); three remarks, none taken, each with its reason in the run log. On the first cut of this text, one
reader who saw the text alone (`reader`: 25 claims, 18 places that read two ways, 17 things unexplained) and
one look that held it against the hub's question (`asker`: the map, the tree and the comparison with Hastad
given; the limit exponent and the sources given in part). Each point was tested against the claims before
anything changed.

| # | The point | Look | How it was tested | Did it stand | What changed |
|---|---|---|---|---|---|
| 1 | The limit exponent is stated and not derived | `asker` | S3's proof read again: its core is two lines | Stood | The reason is in the text (sentence 5). The whole proof does not fit in 2,000 characters and stays in the claim |
| 2 | "gamma_inf = g": on this scale 5^k p^g is x^g, so the limit only says that e_k tends to a positive number | `reader` | True, and it is the argument: g is the one exponent for which that happens (S3 (a)) | Stood | The text now says it in that order: 5^k p^g = x^g, e_k tends to a limit > 0, so gamma_inf = g |
| 3 | The sources: no title for two of them | `asker`, `reader` | The records of the opened sources | Stood | Both titles are in the text. No year for Hastad: the copy gives none |
| 4 | No source for a known value under restrictions for the read-once MAJ3 tree | `asker` | The sources opened: none gives one | Stood | Nothing: the text says "noise, not restrictions", and "other literature" is under not covered |
| 5 | Two works named and not opened | `asker`, `reader` | Answer 3 of D21 | Stood | The names are out of the text |
| 6 | "x fixed": every x > 0, or a range | `reader` | S3 (a): every fixed x > 0; S16: x <= 1 | Stood | "x > 0 fixed"; part 4 says "for x <= 1" |
| 7 | The tree's limit: on which scale, and is it positive | `reader` | S3 (c) | Stood | "on that scale t_k tends to a limit > 0" |
| 8 | A and B are not given | `reader` | S16 (d) | Stood | The bound is written out with its constants |
| 9 | "E[L restricted]": of the restricted function, or of M_k restricted | `reader`, `asker` | S16: the smallest formula of the restricted function | Stood | "E[L of the restricted function]" |
| 10 | "Both exceed 2", "no conflict": which two, and why none | `reader` | Sentences 13 and 14 | Stood | "A worst-case bound: g, for M_k as written, exceeds 2 without conflict" |
| 11 | "the factor is O(p^2), tight": what is tight | `reader` | S13 (c) | Stood | The sentence is cut, for room; S13 keeps it |
| 12 | "3.1448 for k = 7 to 40": each k, or one value for the range | `reader` | Check `yardstick-by-depth`: each depth | Stood | "for each k from 7 to 40" |
| 13 | gamma_inf could be taken for the limit of the values of part 5 | `reader` | S11 (c) | Stood | "not gamma_inf" |
| 14 | "recursive MAJ3" in the cited sentence: the tree or M_k | `reader` | Both compute the same function | Stood | "the function" |
| 15 | The tags: what "not judged by the hub" means; the legend | `reader` | The Lean file compiled here with its axiom audit, and nowhere else | Stood | "[proved]: in Lean, compiled here only"; the other three words are left to speak for themselves, for room |
| 16 | "proved for one gate": the general step or the base case; "computed exactly": by symbols or at values of p | `reader` | S1: the general step; a count at four values of p | Stood | **Not changed, for room**; the table above says which. A reader can take the weaker meaning of each and the text stays true |
| 17 | The text counts leaves of M_k as written where the usual L is the formula size of the restricted function | `asker` | True; it is why part 4 has its second half | Stood | Part 4 says "g, for M_k as written" and then gives the bound "against the function's smallest formula too" |
| 18 | The text reads "near the critical point" its own way | `asker` | The question does not say where the critical point is | Stood | Nothing: the text says "we read" and gives its reason |
| 19 | Unexplained: the hub, the note, gamma_inf, Gamma, the formula model, the rules of propagation beside Hastad's, why the constant 3 and the window | `reader` | The question names gamma_inf, Gamma and the lead's window; the rest is the hub's own | Stands for a stranger, not for the hub's reader | Nothing, for room |
| 20 | F(x) is not given | `reader` | S3 (a) gives bounds for it | Stood | F is no longer named: the text speaks of the limit of e_k |
