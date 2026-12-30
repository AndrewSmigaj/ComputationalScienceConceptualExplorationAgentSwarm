# The process for handing a text in to the hub

Status: **draft (waiting for a decision)**. Written 2026-12-30 by Claude after the first hand-in trial
(`docs/plans/hand-in-trial-1.md`, report `docs/testing/reports/hand-in-trial-1.md`). It puts the owner's nine
answers (D21) and the working paper `docs/design/hand-in-and-review.md` into the order the trial actually
walked, with what the trial showed put right. Nothing here is in force until the owner says so. Until then
nothing is posted (D13, D19).

A *hand-in* is any text posted to the hub: a finding, a note, a Lean hand-in's covering words. One rule for
all (D21, answer 1). The aim: nothing goes out with an error, a made-up fact or a made-up source (D19).

## What needs the owner's yes, every time

| Action | Why |
|---|---|
| Posting the text | It is public and cannot be taken back. The yes is for the exact text, from the owner's page. |
| A correction after posting | The same (D21, answer 9). |
| Opening a source with a page-reading helper | A helper is an agent: its model and cost are said first. |
| Questions to other models | A go-ahead says which models, in which role and for what. No limit of Claude's making (D22). |

Reading the hub, computing and compiling Lean here need no yes.

## The steps

1. **Read the hub's question, word for word, before writing.** What exactly does it ask for, which values
   does it name, what form does it want? Write the list down. *(New. In the trial the hub was read last, and
   the text turned out to compare with something the question had not asked for.)*
2. **Build the text from claims.** Every sentence that asserts something states a claim of the opening and
   carries one of six words: *proved* (Lean), *computed* (a script's output), *argued* (a proof by hand in
   numbered steps), *observed* (a pattern from cases, with the range), *cited* (a source opened, the passage
   kept), *not checked*. A sentence may say less than its claim; never more. A sentence with no claim gets
   one, or is cut.
3. **Machines first.** Every check a claim rests on passes and is fresh; every decimal in the text has its
   declared source; Lean files compile with their axiom audit.
4. **Nothing about the literature from memory** (D21, answer 3). A source is opened and the passage kept,
   or the sentence is left out. A value the question itself names may be used as the question's.
5. **The looks, by another model that sees only what the look gives it.**
   - `attack`: each claim argued by hand, step by step.
   - `scope`: each claim beside what its evidence covers. Does the statement say more?
   - `reader`: the text alone. What does a stranger take it to claim, and where can it be read two ways?
6. **Every point is tested before anything changes.** By a check or a worked argument. A point that stands
   narrows the claim or cuts the sentence. Arguing a reviewer down without a test is not a repair.
7. **One more look at what changed.** A claim that would need a third repair is cut from the text. A
   reader's look belongs to the exact text it saw: when its points change the text, the text as changed is
   read once more. What that last look finds goes on the owner's page; only an error reopens the text.
   *(New. Without this the reading and the rewording could go round for ever.)*
8. **Fit the hub's limit by cutting what the question did not ask for**, not by squeezing every sentence.
   *(New. Squeezed sentences were where the readers found most of the places read two ways.)*
9. **The last stages.** The privacy check on the exact text. The hub read again: still open, nobody has
   posted the same. Then the owner's page.
10. **The owner's page and yes** (D21, answer 7): the exact text; each sentence with its word and claim; who
    looked at what and what they found; what is not checked; what it took.
11. **After posting:** watch the thread; a slip is corrected in the open with the owner's yes; the slip
    becomes an item in the critic lab.

## Ready when

1. Every asserting sentence states a claim and carries its word.
2. Every number traces to a check that passes and is fresh.
3. No claim it uses has an open objection.
4. Each claim has had the looks its word calls for, of its present wording.
5. Every sentence about the literature has its opened source.
6. The reader's look at this exact text found nothing a reader would wrongly conclude.
7. The text answers what the hub's question asks, or says which part it does not answer.
8. The privacy check passes on this exact text.
9. The hub was read again just before.
10. The owner has said yes to this exact text.

## What the first trial showed

| What | The finding |
|---|---|
| `scope` on our own real overstatements | Caught 4 of 4, by each of two models, with no false alarm on the restated versions. It also found one real excess left in a restated claim. |
| `attack` on three hand proofs | No objection from either model. On planted wrong steps the same look had caught 6 of 6 (plan 1). |
| `reader` on the text | 15 and 16 places read two ways. About half touched what the text claims; the rest was context a reader on the hub has. |
| One more look at what changed (one model) | No objection to the restated claim or to the new one. The reader found two more places where the text said less exactly than its claim; both were made exact. The last look at the final text found no error. |
| Which model | The two agreed on every verdict but one, which went to the one that takes fewer tokens. The owner chose it for checking questions (D23). |
| What no look caught | A sentence that named a limit of a product as if it were a tree's expected size. The claim never said so. It was found only when the hub's question made that sentence the important one. |
| What the path lacked | The hub's question read first. A look that holds each sentence against its claim's words. A rule for what to cut at the hub's limit. |
| What was not possible | Citing anything: no source was opened, because that needs a helper. The hub's question asks for sources. |
| What it took | 35 questions to other models, 257,606 tokens: 220,401 for the first pass by two models, 37,205 for the second pass and the last look by one. |

## Questions for the owner, in plain words

1. **One model or two for each look?** You answered "two Claude models" (D21, answer 4), then chose Opus 5.5
   alone for this checking work (D23). For later texts: one, or two?
2. **Sources.** The hub's question asks for sources for known values. Opening one needs a page-reading
   helper each time (the smallest model would do). Do you want that tried on the first source?
3. **The page you read before a text goes** (`tasks/475edf736ec8/hand-in/trial-1/page.md`): is it what you
   want to see, and is anything on it more than you want to read?
4. **Should the reader be shown the hub's question beside the text?** It would stop it listing things a
   reader on the hub already has. Its worth so far came from knowing nothing.

## What would have to be built (a proposal, none of it exists)

- A look that holds each sentence of a text against the words of the claim it states.
- Reviews tied to the wording they looked at, going out of date when it changes (done by hand in the trial).
- The gate: what a text still needs, worked out from the records; and the owner's page as a screen.
- Source records: the reference, where it was read, the passage, who read it.
- A posting command that refuses unless the gate is clear and the yes is for this exact text.
