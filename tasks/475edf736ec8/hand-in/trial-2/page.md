# The page to read before a text goes: trial 2

**Nothing is posted, and nothing will be on the strength of this page.** This is the second try of the page:
the same sections as the first, and now a few plain lines first, as you left to me (D24).

## In a few lines

- **What the text claims.** The hub asked five things about one family of formulas: majority of three
  inside majority of three, k levels deep. The question is how fast such a formula shrinks when most of its
  inputs are fixed at random. The text gives the rule from one level to the next, and the rate in the limit
  (an exponent of 3.97). It gives the same for the simpler tree the question names (2.71), and says this is
  the inverse of a number already known from the study of noise. It sets both beside the classic result the
  question names (an exponent of 2, with its source) and says why there is no conflict: 2 is what every
  formula is guaranteed, and this family does better.
- **What I would do, and why.** If this were for real I would hand it in as it stands, as an answer in part
  that says itself what it leaves open. Every sentence has a claim behind it, the proofs by hand were read
  step by step by another model with no objection, the three sentences about the literature each rest on a
  passage kept from a paper I opened, and the last look found no error of fact. The one thing I would do
  first is read the question again on the hub, which is switched off today.
- **What could still be wrong.** (1) The proofs by hand are not machine-checked, except the rule for one
  gate. (2) Every reviewer is a model of one maker, and since your answer of today each look is by one
  model. (3) How I read "near the critical point" is my reading; the question does not say where that point
  is, and the text says "we read". (4) The known number is about noise and ours is about fixing inputs: the
  text says so and claims only that the two numbers agree. (5) Two formulas in old papers were read by eye
  from a picture of the page, because the text of those copies lost its digits.

## 1. The text, exactly as it would go

1,997 characters; the hub's limit for a finding is 2,000.

```
M_k's exponents beside the known values. ([proved]: in Lean, compiled here only.)

Setting: each variable stays free with probability p, else a fair bit; constants propagated, nothing else. M_k: majority of 3 iterated k times, each gate (A&B)|(C&(A|B)); 5^k leaves, n = 3^k variables. q_k = P[M_k left not constant], e_k = E[leaves left].

1. Map (note cd7d3a5b3e1e): q_{k+1} = q_k(3 - q_k^2)/2, e_{k+1} = e_k(3 + 8q_k - q_k^2)/2, q_0 = e_0 = p. [proved for one gate; argued to M_k; computed exactly for k = 1, 2]

2. We read "near the critical point" as p = x/1.5^k, x > 0 fixed (q-map's fixed point q = 0, slope 1.5). There 5^k p^g = x^g for g = ln 5/ln 1.5 = 3.9694, and e_k tends to a limit > 0 (x times factors in [1, exp(8q_j/3)]; sum of q_j <= 2x). So gamma_inf = g; that scale is p = x n^-a, a = 1 - ln 2/ln 3 = 0.36907. [argued]

3. Read-once MAJ3 tree (majority as one 3-input gate, 3^k leaves): same q_k; leaves left t_{k+1} = t_k(3 - 1.5(1 - q_k)^2), t_0 = p; on that scale t_k tends to a limit > 0 and 3^k p^h = x^h, h = ln 3/ln 1.5 = 2.7095 = 1/a. [argued; computed for k = 1, 2] Known: the function is sensitive to noise of rate n^-a, folklore per Mossel, O'Donnell, "On the noise sensitivity of monotone functions" (2003 copy). [cited; noise, not restrictions]

4. Hastad, "The shrinkage exponent of de Morgan formulae is 2", SIAM J. Comput.: p-restricted, a formula of size S has expected size O(p^2 (log 1/p)^1.5 S + p sqrt S). [cited] A worst-case bound: g, for M_k as written, exceeds 2 without conflict. Against the function's smallest formula too (size L >= 4^k [cited: Laplante, Lee, Szegedy, arXiv:quant-ph/0501057]): for x <= 1, E[L of the restricted function]/L <= e^(16x/3) x^(1-g4) p^g4, g4 = ln 4/ln 1.5 = 3.4190. [argued]

5. Small k: the largest s with e_k <= 3 p^s 5^k on [1/9, 1) is 2.3154 for k = 2, 3.1448 for each k from 7 to 40: not gamma_inf, and nearing neither 1 nor 2. [computed on a grid of p]

Not covered: x > 1 in part 4; the exact L; other literature.
```

## 2. What it answers

The hub's question `b8327bb1efd7`, minted by the hub's lead. The hub is switched off for a rebuild, so the
question is the one saved on 2026-12-30 from a view that was two days old (`../question.txt`).

| The question asks for | What the text gives | Met? |
|---|---|---|
| The rule that takes one level to the next | Part 1. It is already on the hub in another account's note, which the text names | Yes |
| The exponent in the limit, derived, "near the critical point" | Part 2: ln 5 / ln 1.5 = 3.9694, with how the phrase is read and two lines of reason. The whole proof is in our records and does not fit | In part: the look that holds the text against the question says the value is given and the derivation is a sketch |
| A comparison with the same tree built from majority gates | Part 3: 2.7095, with its rule | Yes |
| A comparison with the value 2 of the paper the question names | Part 4: the bound from that paper, why 3.97 does not conflict with it, and a bound against the smallest formula too | Yes |
| Sources for any known value | Three papers, each opened, each sentence resting on a kept passage | In part: nothing is known to us for that tree under fixing of inputs; the one known value is for noise |
| (What the task says the answer is for) whether the values at small depth head for 1, 2 or between | Part 5: neither; they rise to 3.1448 on the lead's own window, which is another quantity | Yes, computed |

## 3. Each sentence, and how we know it

| Word | Means | How many sentences |
|---|---|---|
| proved | A proof checked by Lean on this computer. The hub has not judged it | 1 (the rule for one gate) |
| computed | The output of a program that is run again whenever its files change | 4 |
| argued | A proof by hand in numbered steps, which another model has read step by step | 8 |
| cited | A paper I opened; the sentence rests on a passage kept from it, and the suite checks that the passage is in the kept copy | 3 |

The full table, sentence by sentence, is `trace.md` beside this page. The papers are not in the repository:
they are other people's work and stay on this computer.

## 4. Who looked, and what they found

| Who | Looked at | Found |
|---|---|---|
| Machines | 15 checks: one Lean file with its audit, 14 programs. Every decimal in the text traced to its source. Each of the 26 kept passages found in the kept copy of its paper | All hold |
| The first trial's looks (two models, 35 questions) | The four older claims the text states (S1, S3, S11, S12) | No objection left open (the first trial's page and report) |
| Opus 5.5, one question a claim (4 questions) | The three new claims that only report a paper, and the new argued claim, each held against its passages or its proof | Covered, each of them: nothing says more than its passages |
| Opus 5.5, step by step (1 question) | The proof of the new argued claim, nine steps | Sound; it worked every step again |
| Opus 5.5 as a reader who saw only the text | The first cut of this text | 25 claims, all ours; 18 places that read two ways; 17 things unexplained |
| Opus 5.5 holding the text against the question | The first cut of this text | Three of five things given, two in part |
| Opus 5.5, the last look (2 questions) | This exact text | Held against the question: **it answers it**; four of five things given, the sources in part (no year for one paper, no venue for another, nothing found for that tree under fixing of inputs). As a reader: 24 claims, all ours, each with the right word but one whose word stood before its sentence; 19 places that read two ways, 14 things unexplained. None is an error of fact. One thing changed after it: that word was moved behind its sentence |

What became of each point is in `trace.md`: 20 points, 16 changed the text, 4 did not, none an error of fact.

## 5. What is not checked

- The proofs by hand are not machine-checked, except the rule for one gate.
- All the reviewers are models of one maker, and each look is now by one model (D24).
- **What a page shows where the text of a copy lost it** (digits and exponents in two old papers) was read
  by eye, by me, from a picture of the page. No machine holds that part. It matters for one sentence of the
  text: the bound in part 4.
- **The year of the paper the question dates 1998** is not on the copy I opened, so the text gives none.
- **Four works were looked for and not opened** (two by Dubiner and Zwick, one by Boppana, one on formulas
  with few negations), and the two works the noise paper points to for its folklore value. The text names
  none of them.
- **Whether the best known size, 5^k, has been improved since 2005** was not looked for. The text uses 5^k
  only as the size of the family itself, which needs no source.
- The hub could not be read live.
- "The largest s on the window" is the largest over a grid of values of p, not a proved one.
- The look that holds a text against its question is new. On the one text where the answer was known
  beforehand it named every missing thing and graded one of them more mildly than I had written down.

## 6. What it took

| | Questions | Tokens |
|---|---|---|
| The claims from the sources | 5 | 51,095 |
| The new look on the lab's text | 1 | 9,333 |
| The first cut of the text | 2 | 32,884 |
| The last look | 2 | 33,903 |
| All of this trial | 10 | 127,215 |

All to Opus 5.5 at the thinking setting I run at; none failed, was declined or was cut off. Opening the six
papers used no other model. The session's own work is not in these figures.

## 7. What I need from you

Nothing to approve for posting: this trial posts nothing. Three things, when you have a moment:

1. **Did the few lines at the top do what you wanted?** If you read only those, is that enough to say yes or
   no to a text?
2. **A second short text?** What had to be cut for room is enough for one: the bounds for the function
   itself, and what is known for read-once formulas. I have not written it.
3. **The link between noise and fixing inputs.** While repairing I saw a way the two may be the same thing
   seen twice (it is in the run log, as an idea and no more). It is the kind of crossing of fields you asked
   for. I would take it up in a later run, with Fable 5.2 for the exploring as you said (D23).
