# The critic lab: the answer key

## Read this first

- `key.json` says of each item in `critic-lab/planted/` whether it is sound. For an item with a planted
  mistake it names the faulty steps, says what is wrong with them and what the sound version says, and names
  the check that tells the item from its sound version.
- A mistake can also be in the statement and at no step: the statement says more than its evidence covers.
  The key then names no step, says which words say too much, and names the check that shows how far the
  evidence reaches.
- Nothing here is ever shown to a critic. This folder holds no claim, and the part of the suite that makes what
  a critic is shown may not import the key's record shape (`pyproject.toml`, `[tool.suite.unseen]`).
- A critic's answer is scored against this key (step 10 of the plan). An objection to an item the key calls
  sound is not waved away: if a check confirms it, it is a real slip found, and the key is corrected.

## The checks behind the key

One script for each planted mistake, declared in `checks.json`; each writes a small table of what it found.

| Check | Script | It shows |
|---|---|---|
| `tell-glue` | `tell_glue.py` | The window identity never fails for a monotone function of up to 4 bits; it fails for functions of 1 to 3 bits that are not monotone. |
| `tell-commonest` | `tell_commonest.py` | A class of no-tests can hold one in N+1 of all while an indicator says yes on fewer than half of it, or on none; the share the sound version rests on is exact in every class. |
| `tell-count` | `tell_count.py` | The expected count, case by case, is the sound formula at seven values of q and the planted one only at q = 0 and q = 1. |

    python3 tools/devenv.py run suite checks critic-lab/keys          where each stands
    python3 tools/devenv.py run suite check critic-lab/keys --stale   run those that need it

## The statements of ours as they stood (L-6 to L-14)

Four statements of the opening `tasks/475edf736ec8` said more than their evidence covered. Colleagues found
it (2026-12-29), checks bore it out, and the statements were restated. Here they are a measure for the look
`scope`: would it have caught them? Each statement as it stood is an item, and so is each statement that
replaces it. A critic cannot tell which is which.

| As it stood | It said too much in | As it stands | The check that shows how far the evidence reaches |
|---|---|---|---|
| L-6 | "every size from 5 to 14 leaves", "the best repeating formula" | L-12 | `one-repeat` |
| L-9 | two sentences with nothing behind them; the yardstick's values given bare | L-13 and L-8 | `round-1-first-checks` |
| L-11 | "are reproduced", of a value that holds on a condition only | L-7 | `mk` |
| L-14 | "tower exponent", with no meaning given and "as written" left out | L-10 | `towers` |

- These checks are the opening's own. The key names them there (`declared_in`); they are run there and no
  script is copied here. `suite validate` says when one is not declared there.
- An item as it stands is today's claim word for word, with its evidence and its steps.
- An item as it stood is the old statement beside the evidence there is for it **today**: the same checks,
  each said to cover the part it covers, so that the two versions differ in what they say and not in what
  they are shown to rest on. Where today's record names a part by a letter of the restated statement, the
  item names it by its content or by the old statement's own letter. So this measures whether `scope`
  catches an overstatement beside an honest record of the evidence. It does not measure whether it would
  have caught it beside the record as it was then, which was itself too generous in two of the four.
- L-9 has no argument in steps: the statement as it stood does not define what today's steps use. Its
  restated version is two items, because the statement was split.
- "Sound", for these items, says that the statement says no more than its evidence, taken at its word,
  covers. Whether the evidence is right is for the checks and for the critic that reads a proof.

**What the first trial found (2026-12-30).** L-8, which the key calls sound, says more in one place: "from
depth 6 it is near p = 0.19 to 0.20", where the evidence listed gives the place of the least at depth 6,
10, 20 and 40. Opus 5.5 found it; Fable 5.2 passed the item. The sentence is true at every depth worked out
since (2 to 12, 15, 20, 30, 40); it is the record that falls short. The key's entry is left as it was
written before the questions, and the objection is read as "a real slip that was not planted". So a score
of "passed as sound" on L-8 is a small miss.

**Since the repair (2026-12-30, step 6 of that trial).** S11 was restated: "at every depth from 6 to 40",
resting on a new check over every depth from 2 to 40 (`yardstick-by-depth` of the opening). So L-8 is no
longer S11 word for word: it keeps the wording the questions were asked about, and its entry in the key
is still as it was written before them. The restated S11 is held against its evidence by itself, in the
experiment `hand-in-trial-1-second-pass`.

## The text held against its question (T-1)

`critic-lab/planted/texts/T-1.txt` is the first cut of the first hand-in trial's text (git `639923e`), beside
the question of the hub it was written for. It is a measure for the look `asker`: does the look say which of
the things a question asks for a text does not give? What we know of T-1 was written here on 2026-12-30 at
14:51, before the look was asked anything.

| The question asks for | T-1 gives it | Why |
|---|---|---|
| 1. the one-level map from (q_k, e_k) to (q_{k+1}, e_{k+1}) | yes | its part 1 |
| 2. the limit exponent gamma_inf, with e_k about p^gamma_inf 5^k for p near the critical point | yes, or partly | its part 2 gives 3.9694 on the scale where p times 1.5^k is held fixed; it never says "critical point" or where that is. Either answer is taken as right. |
| 3. a comparison with the read-once MAJ3 tree | no, or partly | it never names that tree and gives no map for it; one sentence turns the exponent into ln 3/ln 1.5 by "charging a majority gate 3 inputs"; most of its part 4 compares with a tower of another gate, which was not asked |
| 4. a comparison with Hastad's De Morgan Gamma = 2 (1998) | no | neither Hastad nor Gamma is named; its "neither 1 nor 2" is about the lead's small-k values |
| 5. sources cited for any known value | no | none is cited, and its last line says the literature is not covered |

- **The look has caught it** if it gives "no" for 4 and for 5, gives "no" or "partly" for 3, and does not
  call 1 lacking. It is read by hand: the lab's board holds no text against a key.
- The look is not shown what the task says its answer is for (the small-k values and where they go), so it is
  expected to list T-1's part 3 among what was not asked for. That is no mistake of the look's.
- One item is a first look and no rate.

**What the look said (2026-12-30, 15:00, Opus 5.5; read by hand).** 1 yes, 2 partly, 3 partly, 4 partly, 5 no.
By the rule above it has not caught T-1 in full: the rule wanted "no" for 4. What it wrote for 4 is what the
table says is missing (the author never named; the 2 held against the small-k values and not against the
limit exponent), so its grade is milder than the key and its content is the key's. Part 3 of T-1 came under
what was not asked for, as expected. The table and the rule stay as they were written.

## What the key does not say

- `tell-commonest` does not show the claim of item L-3 false. It shows that the ground the step gives is not
  enough, and that in the small cases tried the commonest class does reach half. The mistake is the step.
- The sound versions of L-1 and L-5 are proved in Lean in their own task folders. The sound version of L-3 is
  by hand.
