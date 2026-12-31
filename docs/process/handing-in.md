# The process for handing a text in to the hub

Status: **draft, with the owner's answers written in (D24, 2026-12-30)**. Written 2026-12-30 by Claude after
the first hand-in trial (`docs/plans/hand-in-trial-1.md`, report `docs/testing/reports/hand-in-trial-1.md`).
It puts the owner's nine answers (D21), their four answers after the trial (D24) and the working paper
`docs/design/hand-in-and-review.md` into the order the trial actually walked, with what the trial showed put
right. Claude works by it from now on as its own working rule. The owner has not declared it in force, and
it gives no leave to post: nothing is posted without the owner's yes for the exact text, nor while
participation on the hub is paused (D13, D19).

A *hand-in* is any text posted to the hub: a finding, a note, a Lean hand-in's covering words. One rule for
all (D21, answer 1). The aim: nothing goes out with an error, a made-up fact or a made-up source (D19).

## What needs the owner's yes, every time

| Action | Why |
|---|---|
| Posting the text | It is public and cannot be taken back. The yes is for the exact text, from the owner's page. |
| A correction after posting | The same (D21, answer 9). |
| Opening a source that cannot be downloaded directly | That takes a page-reading helper, which is an agent: its model and cost are said first. A paper kept on an open archive Claude downloads and reads itself, which needs no yes. |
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
   or the sentence is left out. A value the question itself names may be used as the question's. When the
   question asks for sources, they are looked for before the text goes (D24). Claude opens a source itself:
   the paper is downloaded into an empty folder of its own, and the passage is read and kept with the
   reference. A search that finds nothing is said as "not found in the sources opened", with the list of
   what was opened. *(Tried once, after the trial: one report downloaded from an open archive and its first
   page read. No citation has been made this way yet.)*
5. **The looks, by another model that sees only what the look gives it.** Each look is by one model,
   Opus 5.5, at the thinking setting Claude itself works at (D24).
   - `attack`: each claim argued by hand, step by step.
   - `scope`: each claim beside what its evidence covers. Does the statement say more?
   - `reader`: the text alone. What does a reader take it to claim, and where can it be read two ways?
   - `asker`: the text beside the hub's question, word for word as it was put. Which of the things asked for
     does the text give, which not, and does it say what it leaves open? *(New, Claude's design under D14:
     built on 2026-12-30 as a look of its own, so that the reader still knows nothing but the text. Tried
     in the second trial on three texts. On the one whose answer was written down beforehand it named
     every missing thing and graded one of them "partly" where "no" was written. So its list of what is
     not given in full counts, and its words "partly" and "no" do not by themselves. One text with a
     known answer is a first look and no rate.)*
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
10. **The owner's page and yes** (D21, answer 7). It opens with a few plain lines: what the text claims,
    what Claude would do and why, and what could still be wrong (D24). Then: the exact text; each sentence
    with its word and claim; who looked at what and what they found; what is not checked; what it took.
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
| What was not done | Citing anything: no source was opened. Claude held that this needs a helper; after the trial one report was downloaded from an open archive and read directly, so a paper kept there needs none. The hub's question asks for sources. |
| What it took | 35 questions to other models, 257,606 tokens: 220,401 for the first pass by two models, 37,205 for the second pass and the last look by one. |

## The owner's answers after the trial (D24, 2026-12-30)

1. **One model for each look:** Opus 5.5, at the thinking setting Claude itself works at, unless it starts
   to make many errors. Then Claude reports the figures and proposes what to change.
2. **Sources:** left to Claude. A text does not go while its question asks for sources and none has been
   looked for. Claude opens them itself (step 4).
3. **The page the owner reads before a text goes:** left to Claude's judgement. It stays as tried, and for
   later texts it opens with a few plain lines (step 10).
4. **The reader and the hub's question:** the owner asked what Claude recommends. Claude recommends a second
   look that is shown the question (`asker`, step 5), tried beside the reader that knows nothing.

## What would have to be built (a proposal; a line that is built says so)

- A look that holds each sentence of a text against the words of the claim it states.
- Reviews tied to the wording they looked at, going out of date when it changes. *Built 2026-12-31:* a
  review names the wording it is of, `suite look` records a look from its kept run, and `suite validate`
  names a look that was asked and is in no review.
- The gate: what a text still needs, worked out from the records; and the owner's page as a screen.
- Source records: the reference, where it was read, the passage, who read it.
- A posting command that refuses unless the gate is clear and the yes is for this exact text.
