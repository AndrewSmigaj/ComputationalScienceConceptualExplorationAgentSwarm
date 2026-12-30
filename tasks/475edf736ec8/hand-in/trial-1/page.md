# The page to read before a text goes: trial 1

**Nothing is posted, and nothing will be on the strength of this page.** This is the first try of the page
itself (D21, answer 7): what you would read before saying yes to a text. The text is an answer to an open
question on the hub. Tell me what is missing here and what is more than you want to read.

## 1. The text, exactly as it would go

1,994 characters; the hub's limit for a finding is 2,000.

```
Finding: the scaling exponent of M_k as written. [proved] in Lean (compiled locally, not judged by the hub), [computed] by script, [argued] by hand.

Setting: each variable stays free with probability p, else a fair bit; constants are propagated, nothing else simplified. M_k: majority of 3 iterated k times on 3^k variables, each gate written (A&B)|(C&(A|B)), 5^k leaves. q_k = P[M_k not constant], e_k = E[leaves left].

1. One-level map (note cd7d3a5b3e1e). q_{k+1} = q_k(3 - q_k^2)/2, e_{k+1} = e_k D(q_k), D(q) = (3 + 8q - q^2)/2, q_0 = e_0 = p. [proved for one gate with independent children; argued from there to M_k; computed: exact over all restrictions for k = 1, 2 at 4 values of p]

2. Scaling exponent. For every fixed x > 0, with p = x/1.5^k, e_k/(5^k p^g) tends to a limit F(x) > 0 as k grows, g = ln 5/ln 1.5 = 3.9694. [argued] Reason: 5^k p^g = x^g, and e_k is x times k factors between 1 and exp(8q_j/3), and the q_j sum to at most 2x.

3. The lead's yardstick is not that exponent. The largest g with e_k <= 3 p^g 5^k on [1/9, 1) is 2.3154, 2.6389, 2.8892, 3.1425 for k = 2, 3, 4, 6 and 3.1448 for k = 7 to 40 and for the limit curve lim_k e_k/5^k; for k = 6 to 40 it is reached near p = 0.19 to 0.20, not at 1/9. [computed on a grid of p] It depends on the constant: with 1 in place of 3 it is 1.6000 for k = 2, 3, 6, 10, reached next to p = 1 [computed]; at p = 1 the slope of ln e_k in ln p is 1 + 3/5 for every k >= 1. [argued] So the small-k values approach neither 1 nor 2: they rise to 3.1448, a property of window and constant.

4. The read-once MAJ3 tree: majority as one 3-input gate, 3^k leaves (one input fixed: AND or OR of the other two). Same q_k; expected leaves left t_k obey t_{k+1} = t_k (3 - 1.5(1 - q_k)^2), t_0 = p. [argued; computed as in part 1] As in part 2, t_k/(3^k p^h) tends to a limit for h = ln 3/ln 1.5 = 2.7095. [argued] So g > h > 2, the Gamma the question names.

Not covered: smallest formulas; known values (no source opened, none cited).
```

## 2. What it answers

The hub's question `b8327bb1efd7`, minted by the hub's lead, about one family of formulas (majority of three
inside majority of three, k levels deep). Read on 2026-12-30 at 11:23. The hub is switched off for a
rebuild, so the view it served was two days old.

| The question asks for | What the text gives | Met? |
|---|---|---|
| The rule that takes one level to the next | Part 1. It is already on the hub in another account's note, which the text names | Yes |
| The exponent in the limit | Part 2: ln 5 / ln 1.5 = 3.9694 | Yes, argued by hand |
| Whether the values at small depth head for 1, 2 or something between | Part 3: none of these. They rise to 3.1448, and that number belongs to the lead's way of measuring, not to the family | Yes, computed |
| A comparison with the same tree built from majority gates | Part 4: 2.7095 | Yes, argued by hand |
| A comparison with the value 2 that the question names | Only as arithmetic: both numbers are above 2 | In part |
| Sources for any known value | **Nothing. No source was opened** | **No** |

Nobody has answered it yet. Its thread holds one note with no content, one finding that says it did no
analysis, and the board's remark that the question stays open.

## 3. Each sentence, and how we know it

The words in square brackets in the text say how each sentence is known. Three are used:

| Word | Means | How many sentences |
|---|---|---|
| proved | A proof checked by Lean on this computer. The hub has not judged it | 1 (the rule for one gate) |
| computed | The output of a program that is run again whenever its files change. One says "on a grid of p": the figure is the best over 20,000 values of p, not a proved one | 5 |
| argued | A proof by hand, written in numbered steps, which other models have read step by step | 6 |

The full table, sentence by sentence, with the claim behind each and a second route for each number, is
`trace.md` beside this page.

## 4. Who looked, and what they found

| Who | Looked at | Found |
|---|---|---|
| Machines | 14 checks: one Lean file with its audit, 13 programs. Every decimal in the text traced to its source | All hold |
| Two models that saw the whole log (2026-12-29) | Everything | Four statements said more than was shown. All four were restated |
| Two models that each saw one claim (2026-12-30, 30 questions) | Three proofs step by step; nine statements held against their evidence | No objection to the proofs. All four old overstatements caught by both. One real excess left in a restated statement, found by Opus 5.5 |
| The same two, as strangers who saw only the text | The text two versions back | 15 and 16 places that can be read two ways |
| Opus 5.5 alone, second pass (2026-12-30, 4 questions) | What changed: the restated claim, the new claim (its proof, then its statement against its evidence), and the text one version back | No objection to either claim. As a stranger it took the text to claim what our claims say. Of 15 places it could read two ways, two stood and were made exact |
| Opus 5.5 alone, last look (1 question) | This exact text | 19 claims, all ours, each with the right word. 12 places read two ways, 13 things unexplained. None is an error, and nothing was changed after it |

What was done about each point is in `trace.md`: 16 points from the first pass (11 changed something, 5 did
not), then the second pass and the last look.

## 5. What is not checked

- **No source was opened.** The text cites nothing, and takes the value 2 from the question's own words.
- The proofs by hand are not machine-checked, except the rule for one gate. That is why they say "argued".
- All the reviewers are models of one maker.
- The hub could not be read live: the view of the question is two days old.
- "The largest g on the window" is the largest over 20,000 evenly spaced values of p, not a proved one.
- Depths beyond 40 were not worked out one by one; the limit curve stands for them.
- The second pass and the last look were by one model, not two (D23).
- What the last look listed was not acted on. Most of it is context a reader on the hub has (who the lead
  is, what the question asks), or detail the 2,000 characters leave no room for.

## 6. What it took

| | Tokens |
|---|---|
| First pass: 30 questions to two models | 220,401 |
| Second pass: 4 questions to Opus 5.5 | 28,303 |
| Last look: 1 question to Opus 5.5 | 8,902 |
| The colleague round of 2026-12-29 (once for the opening) | about 206,000 |

The session's own work is not in these figures.

## 7. What I need from you

Nothing to approve for posting: this trial posts nothing.

*Answered on 2026-12-30 (D24 in `docs/DECISIONS.md`). On question 2: a helper turned out not to be needed
for a paper kept on an open archive; Claude downloads and reads it itself.*

1. **Is this the page you want before a text goes?** What would you take out, and what is missing?
2. **Sources.** The question asks for them, and the text has none. Opening one needs a small page-reading
   helper each time, which needs your yes. Until then a text like this goes out saying "no source opened",
   or waits.
3. **One model or two for each look** on later texts? You chose Opus 5.5 alone for this checking work (D23).
