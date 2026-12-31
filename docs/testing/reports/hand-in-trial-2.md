# The second hand-in trial: plan verification, 2026-12-30 18:33:59

**Result:** pass. **Commit verified:** `eff452c` (a clean tree; this report, the decision log and
the run log's last entry came after and are documents only). **Run log:** `docs/hand-in-trial-2.md`.
**Plan:** `docs/plans/hand-in-trial-2.md`.

## What changed

The first trial's text cited nothing, because no source had been opened. This trial opened the sources the
hub's question asks for, turned what they say into claims, tried a look that holds a text against the
question it answers, and brought the text up to date. **Nothing was posted, no task was taken, and no agent
was used.**

- **Sources as records.** A claim set may hold `references.json`: each opened work, where and when it was
  read, and the passages kept from it word for word. A piece of evidence from the literature names its
  source and passages. `suite sources` holds every passage against the copy kept on this computer and is
  part of every tier. The copies are other people's work and are not in the repository.
- **Six works opened, 26 passages kept**, all found in their copies. Four works were looked for and could
  not be had by direct download; they are listed and no helper fetched them.
- **Four claims from the sources** (S13 to S16) and one new check (`sources-bridge`): 16 claims and 15
  checks on the opening, all holding. Two older pieces of evidence that named a paper "with no passage
  kept" now rest on passages. A year our records gave one paper, from memory, was not on the copy and is
  gone.
- **A known technique found.** The exponent we worked out for the tree of majority gates, 2.7095, is the
  inverse of 0.36907, which one of the papers gives as folklore for when the same function becomes
  sensitive to noise. It is filed in `docs/techniques/tower-exponent-from-slope.md`.
- **The look `asker`** (Claude's design, D14): shown a text and the question it answers, it says which of
  the things asked for the text gives. An experiment's question names the file that holds the question.
- **The text**: `tasks/475edf736ec8/hand-in/trial-2/text.txt`, 1,997 characters, with `trace.md` (each
  sentence, its claim, its word, what holds it; each point of the looks and what became of it) and
  `page.md`, the page the owner reads, which now opens with a few plain lines (D24).

## The check decisions, and how each was carried out

| Step | Decision | Carried out | Result |
|---|---|---|---|
| 0 Records | none | The go-ahead's row, the plan, the run log | Done |
| 1 Source records | unit | Tests in the files of the new records (38 in all): a file read and written back unchanged; a link to a source or passage that is not there refused; a passage found, not found, changed, no copy; the passages in what `scope` is shown. The new rules shown to fail once | Pass |
| 2 Open the sources | measurement | Ten works looked for: six opened by direct download, four not. 26 passages, each found by `suite sources` (first try: 14 of 15, which showed that an old copy's text carries control signs where the page has digits). About 25 steps of the session, no other model | Done |
| 3 Claims from the sources | unit, through the records | `suite validate`, `suite status`, `suite sources`; the guard tests that count the real claims brought up to sixteen | Pass |
| 4 The look `asker` | unit; measurement | Tests: the question is made of the text, the question it answers and the recipe's words; it cannot be asked of a claim, of an empty text or without a question; no view reads the key. Shown to fail once with the look broken on purpose (6 of 12 failed, as they should). One text whose answer was written down beforehand | Pass; the measurement is below |
| 5 The text | measurement, and the guards | Ten questions in all, every point tested before anything changed; `suite numbers`; the tracing guard and a new guard over the three experiments | Done; pass |
| 6 The owner's page | capture (for the owner) | `tasks/475edf736ec8/hand-in/trial-2/page.md` | Waiting for the owner |

## What each stage found, and what it took

| Stage | What it found | Tokens to another model |
|---|---|---|
| Opening the sources | One of our numbers is the inverse of a known one. The function's own formula size is known to lie between 4^k and 5^k, which gave a new claim: against its smallest formula the family's exponent lies between 3.4190 and 3.9694. A date from memory was wrong | none |
| `scope` on the three claims that report a paper, 3 questions | Covered, each: nothing says more than its passages. Two remarks on wording, not taken | 24,218 |
| `attack` and `scope` on the claim argued from them, 2 questions | Sound; every step worked again. Covered. One remark, not taken | 26,877 |
| `asker` on the lab's text, 1 question | Named the four things the text does not give in full, the ones written down beforehand; graded one "partly" where "no" was written | 9,333 |
| `reader` and `asker` on the first cut of the text, 2 questions | 18 places that read two ways and 17 things unexplained; the limit exponent stated and not derived; two sources without a title. The best point: on the scale the text uses, "the ratio tends to a limit" says only that the expected size tends to a positive number, which is the whole argument and is now said in that order | 32,884 |
| The repair | Twenty points, sixteen changed the text, none was an error of fact. It did not all fit in 2,000 characters: three things the claims hold were cut | none |
| `reader` and `asker` on the repaired text, 2 questions | "Answers it": four of five things given, the sources in part. 19 places that read two ways, none an error of fact. One word that stood before its sentence was moved after it | 33,903 |

Ten questions, 127,215 tokens (38,902 read, 88,313 written), 795 s of answering: about 12,700 tokens a
question, where a question at the setting below took about 7,400 in the first trial. All to Opus 5.5 at the
thinking setting Claude runs at (D24). None failed, was declined, was cut off or was asked twice. The plan's
estimate was 6 to 9 questions and 100,000 to 250,000 tokens.

## The look `asker` on the one text whose answer was known

The first cut of the first trial's text, beside the hub's question; what it lacks was written down at 14:51,
before the look was asked anything (`critic-lab/keys/README.md`).

| The question asks for | Written beforehand | The look said |
|---|---|---|
| The map | yes | yes |
| The limit exponent | yes, or partly | partly |
| The read-once tree | no, or partly | partly |
| The comparison with the value 2 | no | **partly** |
| Sources | no | no |

By the rule written beforehand it did not catch the text in full: the rule wanted "no" for the fourth. What
it wrote there is what the key says is missing. So what this look is good for is its list of things not
given in full; its words "partly" and "no" are not firm enough to be counted on by themselves. On the two
real texts its ten answers were all as written down beforehand, where five of the ten places allowed either
of two words. One text with a known answer is a first look and no rate.

## How the plan's guesses came out

| The plan said | How sure | What happened |
|---|---|---|
| The papers can be had and read here without a helper | 85% | Six of ten. The four others sit behind publishers or as files that are programs, which are not run |
| The source records fit the suite | 85% | They did, with one field more than planned: what the page shows where the text of a copy lost it |
| Holding quoted words against a copy works on text from a PDF | 70% | 26 of 26, after white space and control signs were left out of the comparison. Digits and exponents of two old copies are not in their text at all |
| A critic at Claude's own setting answers, at a cost near the estimate | 65% | Ten of ten answered; 127,215 tokens, inside the estimate |
| The look `asker` finds a comparison that was not asked for | 60% | It did, on the lab's text |
| The sources change nothing in what the text claims | 50% | They changed it: one number is known, one claim is new, one date was wrong |
| The text with its citations fits 2,000 characters | 70% | Only by cutting what the question did not ask for |

## What ran

`python3 tools/verify.py --tier plan`, stamped 2026-12-30 18:33:59.

| Suite or check | Files / cases | Time | Result |
|---|---|---|---|
| Privacy of every file git would take | all of them | 2.1 s | pass |
| Format, lint, types, types of the tools | `src`, `tests`, `tools` | 1.1 s | pass |
| Fast tests | 765 | 77.8 s | pass |
| Slow tests (two real Lean compiles) | 2 | 9.6 s | pass |
| Command-line tests (the real program) | 5 | 19.8 s | pass |
| Records (`suite validate`) | 5 claim sets: 3 task folders, 2 of the lab | 6.8 s | pass |
| Research checks (`suite checks`) | 21 declared checks: 18 of the tasks, 3 of the lab | 1.7 s | all hold |
| Numbers (`suite numbers`) | 4 texts | 2.4 s | pass |
| Sources (`suite sources`) | 26 kept passages of 6 opened works | 2.6 s | all found |

The tier ran twice. The first run, on commit `3609e22` (steps 4 and 5), failed in one fast test (764 passed,
1 failed): a guard that counts the opening's texts with declared sources still said two, and this trial's
text is the third. Every other part of that run passed. The count was corrected in `eff452c` (a test only,
no code), and the tier was run again in full; the table is that second run. The times are this computer's
while other sessions were at work on it, so they are not measurements.

## Not tested, and why

- **What a page shows where a copy's text lost it** (digits and exponents in two old papers) was read by
  eye, by Claude, from pictures of the page. No machine holds it. One sentence of the text rests on it.
- **`tools/papertext.py` has no test.** It was run on the six papers; what it wrote is held passage by
  passage by `suite sources`.
- **`suite sources` is tested inside one process**, not as the real program started from a shell.
- **The look `asker`:** one text with a known answer. It is not shown what the task says its answer is
  for, so it lists the text's last part as beside the question. `attack` and `reader` still have no key.
- **No look holds a sentence of the text against the words of its claim.** That table is Claude's, by hand.
- **One model for each look**, and every reviewer is a model of one maker.
- **The text changed after its last look** in one place: a word moved behind its sentence.
- **The proofs by hand are not machine-checked**, but for the one-gate law. The new one (S16) was read step
  by step once, by one model; its check covers instances.
- **Works not opened:** two by Dubiner and Zwick, one by Boppana, one on formulas with few negations, and
  the two the noise paper points to for its folklore value. Whether the size 5^k has been improved since
  2005, and whether an exponent under restrictions is known for the tree of majority gates, were not looked
  for beyond the six works.
- **The idea that noise and restrictions are one thing seen twice** (the exploration log) is not checked
  and is in no claim.
- **The hub's side:** the question is from a saved view two days old; nothing was posted.
- **The gate is not built.** Every step was by hand.

## Deferred, flaky or set aside

- No flaky test. The step tier failed once, for three right reasons (a source listed in a way the privacy
  check refuses; two guards that counted twelve claims), and passed after.
- **Steps 0 to 4 were one commit and steps 5 and 6 one verification**, because each commit waits in this
  computer's queue for its own type check.
- **The subscription's usage limit was met once**, after the last question had been answered, while records
  were being written. The work stopped and went on when the owner said so.
- **Built otherwise than the plan's words:** the plan had `asker` also give what the reader gives. It was
  built as a look of its own, so that the reader still sees nothing but the text.
- **Seen and not mended:** a go-ahead that is used up stays in `config/yes.toml`, and the door would still
  accept it; only the decision log's row says it is used. For the next plan.
- **Suggestions waiting for the owner:** a status word "cited" for a claim that only reports a source (the
  suite now words it "idea only; known, with the source opened"); a second short text from what was cut;
  taking up the idea above in a later run.
- **Waiting for the owner:** the page `tasks/475edf736ec8/hand-in/trial-2/page.md` and its three questions.
