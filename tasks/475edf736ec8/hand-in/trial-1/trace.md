# The rebuilt text, sentence by sentence

The text is `text.txt` (1,991 characters; the hub's limit for a finding is 2,000). It is a trial: **nothing is
posted**. This page says, for every sentence that asserts something, which claim it states, which of the six
words it carries, and what holds it. The claims are in `../../claims.json`; the checks in `../../checks.json`.

The six words: *proved* (Lean), *computed* (a script's output), *argued* (a proof by hand, in numbered
steps), *observed* (a pattern from cases), *cited* (a source opened, the passage kept), *not checked*. This
text uses the first three only.

## Sentence, claim, word

| # | The sentence, in short | Claim | Word | What holds it | A second route |
|---|---|---|---|---|---|
| 0 | The line of levels; the setting; what M_k, q_k and e_k are | none: definitions | none | The setting is written out, so the text does not rest on another account's note for it | |
| 1 | The map is the one of note `cd7d3a5b3e1e` | none: a pointer to the hub | none | Read on 2026-12-29 from saved views. To be read again in step 7 | |
| 2 | q_{k+1} = q_k(3 - q_k^2)/2, e_{k+1} = e_k D(q_k), q_0 = e_0 = p | S1 | proved, for one gate | Check `maj3-level`: the Lean theorems `live_law` and `count_law`, with the axiom audit | Check `argued-steps`, part 1: the 27 states by a program, exact at five values of q |
| 2 | (the same sentence) from one gate to M_k | S1, steps 1 to 3 and 7 | argued | The proof in S1 | Check `mk`: q and e at depth 1 and 2 equal to a count over all 27 and 19,683 restrictions, at 4 values of p (*computed*) |
| 3 | With x = p 1.5^k fixed, e_k/(5^k p^g) tends to F(x) > 0, g = ln 5/ln 1.5 = 3.9694 | S3 (a) | argued | The proof in S3, steps 1 to 7 | Two critics asked the question blind, without our answer, both gave ln 5/ln 1.5 (runs `20261229-181011-critic-fable`, `20261229-181035-critic-opus-5-5`) |
| 4 | Reason: 5^k p^g = x^g; e_k is x times k factors between 1 and exp(8q_j/3); the q_j sum to at most 2x | S3, steps 2 to 5 | argued | The same proof | Check `argued-steps`, part 2: the bounds hold at x = 0.25, 1 and 4 up to depth 80 |
| 5 | The limit curve's slope in ln p gives 3.9694 too | S3 (a) | computed | Check `argued-steps`, part 3 | Check `round-1-amplitude`: the same curve to 40 digits, flat to 2 parts in a million over a period |
| 6 | The lead's yardstick is not that exponent | S11 (c) | computed | Sentences 7 and 10 against sentence 3 | |
| 7 | The yardstick is 2.3154, 2.6389, 2.8892, 3.1425 for k = 2, 3, 4, 6 and 3.1448 for k = 10, 20, 40 | S11 (a) | computed | Check `mk` (2,000 values of p) | Check `round-1-first-checks` (20,000 values of p; k = 2, 3, 4, 6, 10); check `round-1-amplitude` (3.1448 off the limit curve) |
| 8 | From k = 6 it is reached near p = 0.19 to 0.20, not at 1/9 | S11 (a) | computed | Check `mk` | Check `round-1-first-checks` (0.198 at k = 10) |
| 9 | With 1 in place of 3 it is 1.6000 for k = 2, 3, 6, 10, reached next to p = 1 | S11 (b) | computed | Check `round-1-first-checks` | None: one program |
| 10 | There the slope of ln e_k in ln p is 1 + 3/5, for every k >= 1 | S3 (b) | argued | The proof in S3, step 8 | Check `argued-steps`, part 4: exactly 8/5 at depth 1 to 6, by exact differentiation; both critics' blind answers |
| 11 | So the small-k values approach neither 1 nor 2: they rise to 3.1448, a property of window and constant | S11 (c) | computed | Sentences 7 and 9 | |
| 12 | A tower of a monotone gate with L leaves, at a bias it keeps, has L^k leaves and total influence f'(b)^k | S4 (i) to (iii) | argued | The proof in S4, steps 1 to 5 | Check `argued-steps`, part 5: counted input by input on two towers, depth 1 and 2 |
| 13 | ln L/ln f'(b) is 3.9694 for M_k at b = 1/2 and 3.2706 for (a&b)\|(c&d) at b = 0.6180 | S4, examples | argued | The proof in S4, steps 7 and 8 | Check `argued-steps`, part 5 (*computed*); check `towers`: 3.2706 is the lowest of its table |
| 14 | Charging a majority gate 3 inputs, not 5 leaves, turns the exponent into ln 3/ln 1.5 = 2.7095 | S3 (c) | argued | The proof in S3, steps 9 and 10 | Check `argued-steps`, parts 1 to 3 (*computed*): the 27 states, the bounds, the slope 2.7095 |
| 15 | Not covered: smallest formulas; the literature | none: what the text leaves out | none | | |

Every decimal in the text has a declared source (`../../findings/hand-in-trial-1.sources.json`; `suite numbers`
passes).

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
| "from k >= 10" for 3.1448 | "for k = 10, 20, 40" | Only those depths were computed |

## What is not checked

- No other model has looked at the claims as they stand now. That is step 5.
- No source in the literature is used, so the text does not say that 3.2706 is the known read-once value.
- The pointer to note `cd7d3a5b3e1e` rests on views saved on 2026-12-29.
- The proofs are by hand. The scripts check their steps on instances and their algebra exactly; they do not
  prove the limits.
