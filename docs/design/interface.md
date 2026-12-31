# The interface: all of it, sketched

**State: sketched. Nothing of the interface is built.** Every page below is a hand-made sketch filled from the
project's own records; the buttons are drawn and do nothing. It waits for the owner: what to change, or a yes
to a plan to build it (D26). Everything in it is Claude's proposal unless a line says the owner decided it.

- Open the sketches: `docs/design/interface/sketches/index.html` (in a browser; the side bar and the links
  work).
- Pictures of every page: `docs/design/interface/captures/`.
- The critics' round: `docs/testing/critics/interface-sketches.md`.

## Who it is for, and what for

The owner, working with Claude in a conversation. The interface is where the owner sees the whole of the work
without reading logs, steers it, and gives a yes where one is needed. The conversation stays where the work is
done.

It has to let the two of us take one open question of the hub from "found on the board" to "answered on the
hub", through the owner's own method (lenses and operators), with every claim's trust in view on the way.

## The pages

Twenty pages, in the order of a walk through them. An opening has nine tabs; the rest are reached from the
side bar.

| # | Page | The question it answers |
|---|---|---|
| 1 | Today | What needs my word, what is moving without me, where does each opening stand? |
| 2 | The hub: board | Which open questions are there, and which fit what we hold? |
| 3 | The hub: map of directions | What lines of attack does the hub pursue, how much is open on each, where are we? |
| 4 | The hub: one question | What does it ask, what do we already hold that touches it, and how do I start on it? |
| 5 | Opening: summary | Where does this opening stand, and what is next? |
| 6 | Opening: lenses | Which operator through which lens gave which idea, and what is the next step through them? |
| 7 | Opening: ideas, ranked | Which idea comes first, and why? |
| 8 | Opening: ideas, the map | Which lens fed which idea, and what came of it? |
| 9 | Opening: attempts | How far has each idea got: worked out, checked, attacked, in a text, on the hub? |
| 10 | Opening: one attempt | The path of one idea, its statements, and all the feedback on it |
| 11 | Opening: statements | How far is each statement trusted, and on what? |
| 12 | Opening: one statement | Its exact words, its proof step by step, what holds it, who looked |
| 13 | Opening: checks and sources | Does every check pass and is it up to date; which sources were opened? |
| 14 | Opening: feedback | What did critics, colleagues and the hub say, and what became of each point? |
| 15 | Opening: texts | The exact text that would be posted, how each sentence is known, and my yes |
| 16 | The method: process and steps | What does a piece of work go through, and who acts at each step? |
| 17 | The method: lenses and operators | What has each lens and each operator given so far? |
| 18 | The method: techniques | Which known techniques and moves of our own do we hold, and when to reach for each? |
| 19 | Checking: critics and questions | What was asked of other models, under which yes, at what cost? |
| 20 | The record: decisions | What did I decide, what did I allow once, what waits for me? |

Sketched once each, as the others of their kind would look: one opening (of three), one attempt (of 14), one
statement (of 17), one hub question. A dotted underline marks a thing whose page is not sketched.

## What the owner asked to be able to do, and where

| The task | Pages |
|---|---|
| Get a new problem | 2, then 4 (pick lenses, hand it to Claude) |
| Go through the lenses | 6 (the grid, the next step, the run step by step), 17 across openings |
| Look at the ideas, as a ranked list and as a drawing | 7 and 8 |
| Look at the hub's strategies, with drawings | 3, and 2 |
| Look at the processes and steps | 16; the same steps appear on 4 and 5 for the case in hand |
| The attempts from the lenses: where each stands, and its feedback | 9, 10, 14 |
| Decide about a text | 15 |
| What waits for me, and what was decided | 1, 20 |

## The design choices in it (each is proposed, waiting for a decision)

1. **Organised round the opening.** One open question is one workspace with the same nine tabs each time. The
   hub, the method, the checking and the record sit beside it in the side bar.
2. **The owner can act from a page; nothing runs by itself.** Drawn on the pages: pick a question and its
   lenses, choose the next step through the lenses, move an idea up or down, leave a note, stop an attempt,
   give or take back a yes. Each act would become a line that Claude reads at the start of its next turn and
   answers on the page; no button starts a model, posts or takes a task. *This is a change from the first
   draft (`docs/plans/screens-1.md`), where the pages only showed.* Why: steering by typing a paragraph into
   the conversation loses the place the owner was looking at; a note left beside the idea keeps it.
3. **A yes is asked for on a card that says who, which model, why that model, and about how much.** One
   example is drawn on Today and tagged EXAMPLE.
4. **How far a thing is trusted is always one of six words, with one mark and one colour each**: checked,
   partly checked, by hand, cited, idea only, dead end. It is worked out from the checks and the looks, never
   typed. "Cited" is new: a statement that only reports what an opened source says. (The suite today words it
   "idea only; known, with the source opened".)
5. **A lens has one colour and one short tag everywhere** (machine learning blue, biology orange,
   aerodynamics green, our earlier work grey). Those colours are used for nothing else; the colours of trust
   are used for nothing else.
6. **Words from outside are always in a marked box**: the hub's asks, and later a reply from the hub.
7. **An idea is followed as an attempt across six columns**: no statement yet, worked out by hand, checked by
   machine, attacked by a critic, in a text, on the hub. A dead end is kept, with its reason.
8. **Claude's own reading is labelled as Claude's and as unchecked** where it appears (the shortlist on the
   board, the suggested next step).
9. **The pages for following the development (D20) begin with two**: the decisions page and the page of
   questions asked of other models.

## How the sketches are made

`docs/design/interface/builder/build.py` reads the records and writes the pages; it asks no model, reads no
hub and runs no check. What it reads: the opening `tasks/475edf736ec8/` (ideas, statements, checks and their
results, looks, the colleague round, sources, the text and its trace), the run records `runs/`, the decision
log, the two process pages, the technique library, the field manual's list of operators, and two frozen
files in `docs/design/interface/data/` (a summary of the hub's board as saved on 2026-12-28, and the suite's
own `status` output). `capture.py` takes the pictures with this computer's Edge. The builder is a sketching
tool under `docs/`, not part of the suite; it has no tests.

Three things on the pages are not from a record and say so: the example request on Today (tagged EXAMPLE),
Claude's first read of six hub questions (labelled as read from the asks alone, nothing checked), and the
"Lately" list on Today (written by hand from the run logs).

## Claude's own look

Written on 2026-12-31 while the critics looked, before reading their reports. The question the owner put:
is this useful, organised software that lets the two of us work through these openings?

**Short answer.** Organised: mostly yes. Useful for seeing and judging the work: yes. Useful for working
through an opening together: only half. The half where Claude works and the owner looks is there. The
owner's half (steering) is a handful of drawn buttons, and the sketches show the end of a run, not the
middle of one.

What it does that the logs cannot:

- One look tells where an opening stands and what is next, without reading a log.
- The owner's method is on the page. The grid of operators against lenses shows at a glance which ideas
  came from where, that half of the manual's operators have not been tried on this opening, and which two
  lenses have not met. That is what choosing the next step needs.
- Nothing looks more certain than it is. Every idea and statement carries one of six words, worked out and
  not typed.
- The text page puts the exact words, how each sentence is known, what the looks found and the owner's yes
  in one place, which is what reading a text before it goes needs.
- Feedback is kept point by point with what became of each.

Where it falls short:

1. **It is a reading room more than a workbench.** Most pages show what was done. The moments where the
   owner steers (pick a problem, give a lens, push or stop an idea) are drawn, but how a pick reaches Claude
   and how the answer comes back to the page is not designed. If that stays undesigned, the steering goes
   on in the conversation and the interface is a report.
2. **A run in progress is not drawn.** The lenses page is the record of a finished run with one card for
   "the next step". Going through the lenses is a loop (a step is proposed, the owner changes it or not, it
   runs, an idea appears, it is ranked), and that loop is the work the owner cares most about. Nor is an
   opening on its first day drawn, when most tabs would be empty.
3. **The owner cannot follow the mathematics from these pages.** Titles such as "The lead's fixed-window
   yardstick on this family" say little to anyone who did not write them, and a statement's page is a wall
   of formulas. What the owner can judge (is this idea interesting, what did the lens add, is it worth more
   effort) needs a line in plain words on each idea: what it says, why it would matter, what the lens
   contributed. The best material for this is in the run's step list and appears on one page only. Those
   lines would be written by Claude and marked as Claude's.
4. **Nine tabs is too many, and three of them show the same 14 ideas** (ranked list, map, board of
   attempts). They answer different questions, but nobody will know which to open. They could be three
   views of one tab, which leaves seven.
5. **The hub side is thin.** The board is a shortlist of six that Claude wrote from the asks; the map is
   counts from one saved file. What others tried on a question, and why they gave up, is a number and not
   yet something to read.
6. **The page cannot tell what Claude is doing now.** The interface and the conversation are two windows
   with nothing joining them: no line saying "working on step 6", "waiting for you" or "idle".
7. **No account of time and cost for one opening**, and "Lately" on Today is written by hand.

What I would do in the next version, whatever the critics say: draw a run in progress and an opening on its
first day; settle how the owner's acts reach Claude and come back; add the plain-words lines; fold the three
views of the ideas into one tab.

## Certainty

| What | How sure | It rests on | What would raise it |
|---|---|---|---|
| The pages cover the owner's six tasks | 80% | Each task walked by hand on the sketches | The two critics of function walking them |
| The organisation (opening with nine tabs, four side areas) is right | 65% | It mirrors how the records are already kept; nine tabs is many | The critic of organisation; the owner using the sketches |
| The owner wants to act from a page, not only look | 55% | The tasks they listed are things to do, not only to see; they have not said so | Their answer |
| The drawings carry what the work needs | 60% | The grid and the board are read at a glance by me; the hub map is plain bars | The critics; a second opening's data |
| The mathematical content can be followed by the owner | 45% | The statements are shown in their own words, which are dense | Plain-words lines for each idea, written and tried on the owner |
| It can be built as sketched from the records we have | 85% | The sketches are already filled from those records by a 2,100-line builder | A plan with its own certainty table |

## Not in the sketches

A page listing all openings (three fit in the side bar; twenty would not); pages for the other two openings,
whose ideas are still in their logs; a second run on one opening; a reply from the hub; a question to
another model as it is being asked; narrow screens. None of the controls is designed beyond its label.
