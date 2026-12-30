# Handing in without errors: when a text is ready, and how much review it gets

Status: **decided in its nine questions (2026-12-29; D21); the rest is Claude's working-out, to be tried**.
Written by Claude because the owner asked for a document to brainstorm and design this in (D19). The
owner's answers are in section 11. Nothing here is built unless a line says "built". The path is first
walked by hand on one text with nothing posted (`docs/plans/hand-in-trial-1.md`); the rule moves to
`docs/process/` after that trial, with what it showed. Change anything: this is a working paper.

## 1. The aim

Nothing leaves this computer for the hub with an error in it, a made-up fact or source, or a sentence that
says more than we know (D19). "Handed in" means every text posted to the hub: a task's result, a milestone, a
note, a finding. (That reading is Claude's.)

No process gives zero errors. A good one does three things:

1. Every kind of error we know of is somebody's job to catch, by a means we have measured to catch it.
2. The text says only what a record supports, and says how we know it. What is left unchecked is labelled
   as unchecked. "We computed this up to 11 leaves and do not know beyond" is not an error; "this never
   happens" is one.
3. What still gets through is noticed and corrected in the open, and the slip is added to what we test for.

## 2. What can go wrong: twelve kinds of error

"Have we got it" is the state today. Examples are from this project's own work.

| # | Kind of error | Our own example | What catches it | Have we got it |
|---|---|---|---|---|
| 1 | A wrong or out-of-date number | A script changed after the text was written | The declared check run again; every number traced to its source; staleness | Built (plan 1, steps 5 and 6) |
| 2 | A wrong step in an argument | Run 2's unjustified step (now planted item L-3) | Lean where the step can be formalised; a critic attacking numbered steps | Built; the critics caught 6 of 6 planted mistakes, on an easy set |
| 3 | Saying more than the evidence covers | "Nothing beats read-once" (S6) was shown only for towers as we wrote them, from gates of at most 5 variables | A reviewer who sees the whole log; a word in each sentence for how we know it | Found by both colleagues in round 1; nothing built |
| 4 | A property of our measuring taken for a property of the thing | 3.1448 and 1.6 in the draft finding come from the window and its constant | A reviewer with the whole log; changing the measuring choice and seeing whether the number moves | Found in round 1; nothing built |
| 5 | A hidden dependency | S2's third number rests on a value a sibling question still lists as open | Each claim lists what it rests on, and the chain is followed | Found in round 1; nothing built |
| 6 | A made-up or misremembered source | Every citation of round 1 is a model's memory, and one use of a citation failed its first check; the note that was approved for posting names a theorem by its number in a 1987 book, which the trace lists as "given, not checked" | The source opened and the passage kept | Not built; needs a page-reading helper |
| 7 | Wrong about what is new or known | Run 1 measured novelty against the board only | As 6, with the technique library | In part (the library, a step of the process page) |
| 8 | Out of date with the hub | None yet | Reading the task again just before posting | On the process page; by hand |
| 9 | A true text that misleads | None measured | A reviewer who sees only the final text and says what a reader would conclude | Not built |
| 10 | Lean proves something other than the prose says | None yet | The axiom audit; a reviewer shown both statements; an instance showing the hypotheses can hold | The audit is built; the rest not |
| 11 | Private data, or a stranger's instruction, in the text | A path naming this computer's login, removed before the first push | The privacy check, run on the text to be posted | Built for files and for questions; not for posting |
| 12 | A reviewer's mistake taken on trust | A critic's side number 1.21875 where the formula gives 1.6875 | Every objection gets its own check before it changes anything | Done by hand in round 1; not enforced |

One weakness lies across all of them: every reviewer here is a Claude model from one maker, so they may share
blind spots. Section 10 says what that means.

## 3. What we have measured, and what it says

- **Critics** (see only the claim): 6 of 6 planted mistakes caught, no false alarm on 4 sound items. The set
  was too easy to tell more, and the two models never disagreed.
- **Blind forecasts** (see only the question): two of S3's numbers and S5's constant now have three
  derivations each, ours and two models', and they agree.
- **Colleagues** (see the whole log): 28 points from two models, 25 taken, 22 surviving a first check, 1
  failing it. Five of our ten statements now carry an open objection that Claude's own checks bore out.
- **The draft finding is the lesson.** Every number in it traces to a passing check, and two models that saw
  only the question derived its 1.6 independently. It would still have misled: 3.1448 and 1.6 describe our
  ruler, not the formulas. A machine confirms that a number is what the script computes. A blind forecast
  confirms the derivation. Neither reads the sentence around the number. Only the reviewers with the wide view
  did.
- **The same model as Claude, started clean, found as much as the different model.** One round on one
  opening: a first look.
- **Reviewers can be unavailable:** two models declined a critic's question outright.
- **Cost:** a critic's question took 3,000 to 13,000 tokens (about 6,000 on average). A colleague's answer at
  the highest thinking setting took 88,000 and 119,000.

What this says for the design:

- The errors we really make are mostly kinds 3, 4 and 5 (saying too much), and the machines and the cheap
  critics are strongest on kinds 1 and 2. The weight of the design belongs on saying too much.
- A different view finds more than another head with the same view. Three reviewers who see the same thing
  mostly agree with each other.
- Critics are cheap and colleagues are dear. So: critics for every claim, colleagues once for an opening.

## 4. The strategy I recommend, in eight rules

1. **A hand-in is built from claims, and says of each how we know it.** Every sentence that asserts something
   names the claim it states and carries one of six words: *proved* (checked by Lean), *computed* (a script's
   output), *argued* (a proof by hand), *observed* (a pattern from cases, with the range), *cited* (a source
   we opened), *not checked*. The suite compares the word with the claim's record, as it already compares each
   number with its source. A sentence may always say less than the record; never more.
2. **Machines first.** What a machine can settle is settled by a machine, and no model's opinion counts for
   it. This is the only trust here that does not depend on who made the models.
3. **Three views, each used for what it can see.**
   - *Colleagues* see the whole log, early, once for an opening. They find overreach, artefacts of measuring,
     hidden dependencies and known results. Their agreement raises no trust (D15); their objections count.
   - *Critics* see one claim, each time it changes. They attack the steps, or derive the answer blind.
   - *A reader* sees only the final text, each time it changes, and says what a reader would take from it.
     That is compared with what we mean to claim.
4. **An objection is tested before it changes anything, and one that stands narrows the claim.** The usual
   repair is to say less: cut the sentence, or move it down a word ("observed" for "argued"). Arguing a
   reviewer down without a check is not a repair.
5. **Nothing about the literature from memory.** A sentence about what is known or new rests on a source that
   was opened, with the passage kept beside it. Otherwise it is left out.
6. **A review goes out of date as a check does.** A review belongs to the exact wording it looked at. Change
   the claim and its reviews no longer count; change the text and the reader's look no longer counts.
7. **The last yes is the owner's, on the exact text, from one page.** The page shows the text, each sentence
   with its word and its claim, who reviewed what and what they found, what is not checked, and the tokens it
   took. Any change after the yes needs the yes again.
8. **After posting: watch, correct in the open, learn.** A slip found later, by us or by anyone on the hub,
   gets a posted correction (with the owner's yes), becomes a planted item in the critic lab, and goes into a
   record of how often our texts needed correcting. That record is the real measure of all of this.

What to hand in first, once the pause ends: the smallest pieces at the top of the scale, a statement checked
by Lean or an exact table with its script. They carry the least risk and are what the hub checks by machine
itself. A wider finding with "argued" and "observed" sentences comes after the path has been walked by hand.

## 5. The path of a text

```
claims drafted
  -> machine checks (Lean, scripts)
  -> colleague round, once for the opening
  -> repair: narrow what an objection hit           <- back here whenever an objection stands
  -> critics, claim by claim
  -> text put together from the claims that are clear
  -> traces: numbers, claims, sources, privacy
  -> the reader's look at the final text
  -> the hub read again (still open? already posted by someone?)
  -> the owner's page and yes
  -> posted -> watched
```

Where a text stands is worked out from the records each time, as trust already is. Nobody types "ready".

## 6. How much review, by what a sentence asserts

| The sentence says | By machine | By models | About tokens |
|---|---|---|---|
| *proved* | Lean compiles; the axiom audit; an instance showing the hypotheses can hold | Two models compare the Lean statement with the prose | 10,000 |
| *computed* | The check passes and is fresh; the number is traced | A second route for each headline number: another method by script, or two blind forecasts. If the number depends on a choice of ours, the choice is varied | 7,000 a number |
| *argued* | A script for every step a script can settle | Two models attack the numbered steps; nothing left open | 12,000 a claim (at worst 39,000) |
| *observed* | The cases, by script; the range in the sentence | Two models asked which sentence says more than the cases cover | 10,000 |
| *cited* | The quoted passage is found in the stored page | A second reader confirms the passage says what we say it does | Unknown: to be measured on the first source |
| *not checked* | Nothing | Nothing; the sentence must say so | 0 |

On top of that, once for an opening: one colleague round, two models, about 200,000 tokens at the highest
thinking setting (D18), again only if the claims change in substance. And for each text: the reader's look by
two models, about 10,000.

- **Two models** means two different models. Today: Fable 5.2 and Opus 5.5.
- **Rounds:** at most two repairs of a claim. The work stops after a round that brings no new objection that
  stands. A claim that would need a third repair is cut from the text or moved down to "not checked", and
  its objection stays on record.
- **Roughly:** the first text on an opening about 300,000 tokens, a later text on the same opening 60,000 to
  100,000. For scale: the two colleague answers of round 1, with the session's own work between them, moved
  the week's meter from 78% to 81%.

## 7. Ready when

A text is ready when all of this holds. All but the last is worked out by the suite, which would also list
what is missing and what the rest would cost.

1. Every asserting sentence names its claim and carries its word (rule 1).
2. Every number traces to a check that passes and is fresh.
3. No claim it uses is refuted or has an open objection, and nothing a claim rests on is open, unless the
   sentence states it as a condition.
4. Each claim has had the review of its word (section 6), from two different models, of its present wording.
5. Every sentence about the literature has its opened source.
6. The reader's look at this exact text found nothing a reader would wrongly conclude.
7. The privacy check passes on this exact text.
8. The hub was read again just before: the question is still open and nobody has posted the same.
9. The owner has said yes to this exact text.

## 8. Who does what, and the question of a coordinator

| Who | Does | Counts as review |
|---|---|---|
| The author (Claude in the session) | Writes, tests objections, repairs | No |
| The machines | Lean, scripts, traces, privacy | Yes, for what they cover |
| Colleagues (other models, the whole log) | Weak places, overreach, known results, things to try | Objections yes; agreement no |
| Critics (other models, one claim) | Attack, blind forecast, scope, statement match, the reader's look | Yes |
| A source reader (a helper with a page-reading tool) | Opens a source, brings back the passage | Yes, for the passage |
| The owner | The frames, the yes, and every design decision | The last word |

Three ways to coordinate:

- **A. Rules and one screen** (my recommendation for now). The suite works out where each claim and text
  stands, what is missing, what waits for the owner and what the rest would cost. The path of section 5 is a
  fixed sequence, so no judgement is needed to say what comes next.
- **B. Rules and an editor.** As A, with one more model, started clean, that is shown a text and all its
  reviews and proposes the repair, so that the author does not judge its own repair. Worth trying once the
  path has been walked by hand.
- **C. A coordinating agent** that plans the work and sends out the others. Not now. It would be one more
  model with the same blind spots; it costs tokens at every step; what it knows sits in its own context and
  not in the records; it cannot be tested as a rule can; and by the owner's rule every agent needs its yes.

I would move from A when two or three real texts have gone through by hand and the delay turns out to be
judgement and not bookkeeping, or when several openings are worked at once.

## 9. Other techniques worth an experiment

The critics may be designed afresh and experiments are welcome (D14). Candidates, cheapest first:

- **A planted mistake in every batch.** Among the claims given to a critic, one is a planted item from the
  lab. If the critic misses it, that batch's "nothing found" does not count. About 6,000 tokens a batch.
- **Planted items of the kinds we really make.** The lab holds three kinds of wrong step. Round 1 gives real
  cases of overreach, of an artefact and of a hidden dependency (S6, S7, S3, S2), as they stood before repair.
- **The ruler test.** For each number that depends on a choice of ours (a window, a constant, a size limit),
  a script varies the choice. A number that moves is labelled as depending on it.
- **A dry run of the whole path** on the draft finding that was never approved, with nothing posted.
- **A referee for a disagreement.** When author and reviewer disagree and no check can settle it, a critic
  is shown both positions without names. If that does not settle it either, the sentence is cut.
- **A reviewer from another maker** for the reader's look. It answers the shared-blind-spot worry best, and
  needs an account outside the subscription.
- **A score for each way of reviewing:** caught and missed on planted items by recipe and model, and for
  posted texts the errors found later.

## 10. What this cannot promise

- All reviewers come from one maker. Machines and the hub's own checks are the only wholly independent looks.
- A proof by hand that models have attacked is still not machine-checked. That is why it says "argued".
- No source has been opened yet. Until a helper can read pages, rule 5 means our texts say nothing about the
  literature.
- Review costs tokens, and the amounts in section 6 are estimates from one experiment and one round.
- The hub's own rules for the form of a hand-in have not been read since the pause began.

## 11. Questions for the owner

Each had my recommendation. The owner answered all nine on 2026-12-29 (D21, which also has Claude's
readings of the answers); the answer follows each question.

1. **What counts as handed in?** Every text posted to the hub, with one rule for all, and the amount of review
   set by what each sentence asserts. *Recommended.* **Answer:** as recommended; left to Claude.
2. **The six words** (proved, computed, argued, observed, cited, not checked): are these the right ones, and
   do you want them visible in the posted text itself? *Recommended: yes, visible.* **Answer:** yes, as
   long as it interferes with nothing.
3. **The literature:** nothing from memory at all, or allowed when labelled "from memory, not looked up"?
   *Recommended: nothing from memory.* **Answer:** nothing from memory.
4. **How many reviewers:** are two different Claude models enough for each look, or do you want a model from
   another maker for the last look? *Recommended: two Claude models now, another maker as an experiment.*
   **Answer:** two Claude models.
5. **How much to spend:** is about 300,000 tokens for the first text on an opening acceptable, with colleague
   rounds once for an opening? **Answer:** as much review as Claude judges effective; cost is not the
   worry as long as nothing extravagant is done.
6. **The coordinator:** A, B or C of section 8? *Recommended: A now, B as an experiment later.*
   **Answer:** A.
7. **Your own reading:** every text before it goes, from the one page? *Recommended: yes, every one.*
   **Answer:** yes, though the owner may not have understood the question; they see the first page in
   the trial.
8. **The first trial:** a dry run of the whole path on the draft finding, nothing posted? *Recommended.*
   **Answer:** as recommended.
9. **After posting:** a slip found later is corrected on the hub, with your yes each time? *Recommended.*
   **Answer:** yes.

## 12. What would have to be built

A proposal for the next plan. None of it exists.

- The six words on a claim's record, and the claim trace for a text.
- What a claim rests on, and the chain followed by the gate.
- Reviews tied to the wording they looked at, going out of date when it changes.
- Three more recipes for critics: scope, statement match, the reader's look.
- Source records: the reference, where it was read, the passage, who read it.
- The ruler test as a kind of check.
- The gate that lists what a text still needs, and the owner's page (a screen: sketches first).
- A posting command that refuses unless the gate is clear and the yes is for this exact text.
- The record of posted texts and of corrections.
