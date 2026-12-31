# Critic gate: the sketches of the interface

The owner asked for this round (D26, 2026-12-31): four UI/UX critics look at the sketches of the whole
interface and try a list of tasks on them. The owner is the gate; the round gets the sketches ready for their
look. How a gate runs is in the development protocol (`critic.md`, `iteration.md`).

## The setup (written on 2026-12-31 before any critic looked; not changed after)

**The piece.** The 20 sketches of `docs/design/interface/sketches/`, as pictures
(`docs/design/interface/captures/`). A critic sees the pictures, the order of the pages and which page a link
leads to. It does not see the builder, the design page, the decision log, an earlier score or what Claude
meant.

**The audience.** The owner of a small research project. They build software and design ways of exploring a
problem (they call them lenses and operators); they are not a specialist in the mathematics. They work with
an AI partner in a conversation and open the interface a few times a day: to see where each open question
stands, to steer (pick a problem, pick lenses, judge ideas), and to give a yes where one is needed. Nothing
is posted, taken or asked of another model without their word.

**The tasks a critic tries.** The first six are the owner's; the last two are Claude's additions.

1. Get a new problem: from the hub, find a question worth working on and start work on it.
2. Go through the lenses: for one open question, see which lenses and operators were tried, what each gave,
   and choose the next step.
3. Look at the ideas: in the ranked list and on the drawn map; see why one outranks another, where an idea
   came from and what became of it.
4. Look at the hub: its strategies and directions, and where our work sits among them.
5. Look at the processes and steps: what a piece of work goes through, and who acts at each step.
6. Look at the attempts that came from the lenses: where each stands now, and the feedback on it.
7. Decide about a text before it is posted.
8. Find what is waiting for the owner, and what was decided before.

**The rubric.** Six criteria, each 1 to 10. A 10 is rare.

| | Criterion | A 10 | A 5 |
|---|---|---|---|
| A | First look | On every page it is clear within five seconds what the page is for and what matters most on it | True of about half the pages; on the rest the eye has nowhere to start |
| B | Finding your way | From any page the way to any other thing is obvious; names say what is behind them; no dead end | The main pages can be reached; several names puzzle; some pages are found only by luck |
| C | Getting the tasks done | Every task above can be carried through on the sketches, and the state and the next step are always in view | About half the tasks can be carried through; the others stall on a missing page, control or fact |
| D | Visual craft | One designed product: a clear order of importance, careful type and spacing, colour that always means the same thing | Tidy but generic; uneven spacing or density; colour or weight used without a rule |
| E | The drawings earn their place | Every drawing answers a question faster than a table would, and can be read without its caption | Some drawings decorate; some need the caption to be understood |
| F | Trust and honesty | It is always plain how far a thing is trusted, what came from outside, what waits for the owner and what a button would do | The marks exist and are not explained, or are used unevenly |

**The threshold.** Every task can be carried through according to both critics of function; a mean of 8 or
more over the six criteria; no criterion under 7; no fault of the kind "stops a task" left open.

**The critics.** Four agents, each a fresh one on Opus 5.5, each with one way of looking. All four score all
six criteria, so that the spread can be told; each writes its findings from its own side.

| Critic | Its side | It looks hardest at |
|---|---|---|
| `eye` | Looks | Order of importance on each page, type, spacing, density, colour, sameness across pages (A, D, E) |
| `map` | Organisation | Where things live, the names, the navigation, what is repeated or missing, dead ends (B, A, F) |
| `hands` | Function, as the owner | Each of the eight tasks tried step by step: which page, which control, where it stalls (C, B, F) |
| `partner` | Function, as the working pair | Whether the owner and an AI partner could work a question from start to end with this, and whether each drawing carries what the work needs (C, E, F) |

**The fault checklist.** Each critic answers every question yes or no; a yes names the page and the thing.

1. Is there a page where you cannot tell within five seconds what it is for?
2. Is there a name (in the side bar, on a tab, at the head of a column, on a mark) whose meaning you had to
   guess?
3. Is there a task from the list that cannot be carried through? Which, and where does it stall?
4. Is there a place where it is unclear whether a thing is the owner's to decide, the AI partner's to do, or
   already done?
5. Is there a control whose effect is not said on the page?
6. Is there a mark or a colour used with two meanings, or two marks for one meaning?
7. Is there a drawing that a table would do better, or that cannot be read without its caption?
8. Is there text from outside (the hub, another model) that is not marked as such?
9. Is there a number with no unit, no date or no source?
10. Is there a page too dense to scan, or one that is mostly empty?
11. Is there a dead end: a page with no way on to the next step of a task?
12. Is anything cut off, overlapping, misaligned or run together?

**What a critic returns.** A report written to `docs/testing/critics/interface-sketches/round-0-<critic>.md`:
the exact name of the model on the first line, then one JSON block (the six scores, each task as done,
stalls or cannot, the faults by checklist number, the three most important points), then its findings in
its own words, with what is good and should be kept, and what is missing altogether.

**What a critic is given.** The pictures (the tallest page in two parts), a list of the pages in walking
order with where each link leads (`docs/design/interface/sketches/walk.txt`), and the audience, the tasks,
the rubric and the checklist above. It is told to read nothing else.

**The loop round the round** (`iteration.md`, section 1).

- *Goal and measure.* The sketches meet the threshold. Round 0 takes the scores of the sketches as they are;
  later rounds, if there are any, are side by side against the best so far, and by the list of faults.
- *Baseline.* Round 0, below. The first five sketches of 2026-12-30 are not a baseline: the owner judged
  them not good enough, which is the one judgment of the owner's that the rubric can be held against.
- *The smallest gain that counts.* A new version preferred in at least 3 of 4 judgments, with no loss on
  criterion C.
- *Limits.* Patience 4. Every round needs agents, and agents need the owner's yes: this round is the one
  they asked for, and a further round is theirs to allow.
- *The ceiling.* A critic judges still pictures: what happens on a click, a pointer over a drawing or a
  change of filter cannot be judged, and is the owner's to judge once something moves. The pages show the
  project's real statements, which are long and mathematical; if the critics find the content itself too
  dense for the audience, that is a finding about the content (plain-words summaries would have to be
  written), not one that restyling can mend.
- *The preview.* `docs/design/interface/sketches/index.html`, opened in a browser.

## Round 0 (2026-12-31, 07:57 to 08:07): the sketches as first drawn

Four critics, each a fresh agent, each running as `claude-opus-5-5` (it wrote its own name on the first line
of its report, and the run's record says the same). Each read the 21 pictures and the list of links once, in
four steps, and nothing else. Their reports are in `docs/testing/critics/interface-sketches/`.

Cost: 380,951 + 373,061 + 374,671 + 370,466 = **1,499,149 tokens**. About a third is the pictures read once,
most of the rest the same pictures read again at each later step, and about 117,000 are what the critics
wrote. The first critic was measured before the other three were started together.

| Critic | A first look | B finding your way | C the tasks | D visual craft | E drawings | F trust | Mean |
|---|---|---|---|---|---|---|---|
| `hands` | 7 | 6 | 6 | 7 | 5 | 6 | 6.2 |
| `eye` | 6 | 6 | 7 | 6 | 5 | 7 | 6.2 |
| `map` | 7 | 5 | 6 | 7 | 5 | 6 | 6.0 |
| `partner` | 7 | 6 | 6 | 7 | 4 | 7 | 6.2 |
| **Mean** | 6.75 | 5.75 | 6.25 | 6.75 | 4.75 | 6.5 | **6.1** |

**The threshold is not met** (a mean of 8, nothing under 7, every task carried through). Tasks 1, 5 and 6
were carried through by all four. Task 2 stalls for `partner` (only Claude's one suggestion can be chosen),
task 3 for `hands` (no rule says why one idea outranks another), task 4 for `eye` and `partner` (our place
among the hub's lines is a badge; lines are named by an id), task 7 for `map` (a sentence does not lead to
its statement), task 8 for `hands` (what waits is counted three ways; a decision's row often names a topic).

The four agree with each other, and with Claude's own look written before reading them
(`docs/design/interface.md`), on the main things. The spread between critics is small (6.0 to 6.2), so the
scores are a fair baseline.

### The points, and the answer to each

Kind: **fault** (something is wrong or contradicts itself: mend it), **polish**, or **structural** (the design
itself changes; drawn in the next version as a proposal, and the owner's to accept). Every point below is
taken unless the answer says otherwise.

| # | The point | Who | Kind | Answer |
|---|---|---|---|---|
| 1 | Steering goes one way: a button leaves a request "for the conversation" and no page shows what was asked, whether Claude picked it up, or the answer | partner, hands, map; Claude's own look | structural | Taken. One list of the owner's requests to Claude with three states (sent, picked up, answered), on Today and on the page the request was made from |
| 2 | What waits for the owner is told many ways and counted three ways (1, 4, 12); the purple card marks both "act now" and controls that are always there | map, hands, eye, partner | fault | Taken. One queue, one count, the same on Today, in the top pill and on Decisions; each item urgent or not. The purple card is kept for what waits; standing controls get a plain card |
| 3 | Only finished, clean states are drawn: no run part-way, no open objection, no check out of date or failing, no text before the yes, no reply from the hub, no second round, no opening on its first day | partner; Claude's own look | structural | Taken. Version 2 draws these states, tagged EXAMPLE where the records hold no such state |
| 4 | Trust is told in several vocabularies (the marks on statements, the six words of a text, the kinds of evidence, free text on Techniques), and an idea with no statement is marked "partly checked" | hands | structural, and a fault in it | Taken. An idea with no statement says "no statement yet" and nothing more. One table shows how a statement's evidence gives its mark and which of the six words a sentence resting on it may use; Techniques uses the same marks |
| 5 | Names collide: "opening" (ours, and any unheld question), "question" (three things), idea and attempt (one thing), look, attack, feedback and critic (one act), the Checks tab against the side bar's Checking, "library", "level", "points", frames against lenses, fresh against up to date | map, hands, partner | structural | Taken, with one exception. "Attempt" is the owner's word, so it is kept, for the work done on an idea; the 14 things are called ideas everywhere. The rest as the critics propose: "opening" only for ours, "look" for the act, "up to date", "lens" on every page with the manual's "frame" named once |
| 6 | Nine tabs is too many; three show the same 14 ideas; feedback is in six places and the text's own looks are not on the Feedback tab; two side-bar groups hold one entry each | map, hands; Claude's own look | structural | Taken. Seven tabs: Summary, Lenses, Ideas (ranked, where they came from, how far each got), Statements, Evidence, Feedback (every look, the text's included), Texts. Side bar regrouped as `map` lays out |
| 7 | Six pages lead nowhere, and the links the work needs are missing: a sentence to its statement, a decision to its content, a line of attack to its questions, a technique to the ideas that used it, a yes named on the questions page to its row in Decisions | hands, map, eye, partner | fault | Taken. The links are added; a page for one decision is sketched. Not taken in one part: the page of a decision does not show the owner's message, because their words are not kept in the repository; it shows the decision as recorded and what it touches |
| 8 | The map of ideas: the curves cross into a knot and say only what the lens column says; where an idea came from (which idea, by which operator) is in the run's log and not drawn | all four | structural | Taken. Redrawn as a line of descent: the target, then ideas, an arrow from the idea a step started from, the operator on the arrow, each idea filled by how far it got and tagged with its lens. Not taken: deleting the drawing (`partner`'s first choice); the owner asked for it |
| 9 | The grid of operators against lenses is very tall for 14 marks, half its rows empty, and it cannot show which pairing paid off | eye, partner, hands, map | structural | Taken. Untried operators fold to one line for each level; each idea's mark is filled by how far it got and carries its title; a small table of lens pairs (which have met, and what came of it) sits beside the suggestion that rests on it. Not taken: replacing the grid by the plain list of operators (`eye`); the crossing of operator and lens is the owner's method |
| 10 | The hub's map is a table of counts: lines named by an id or a cut-off ask, our place a badge, bars that do not add up to their parent, no way from a line to its questions | all four | structural | Taken in part. Our openings are drawn as marks on the tree, the remainder ("other directions") gets its row so the bars add up, a line opens the board filtered to it. What a line is about in plain words cannot come from the saved board; it needs a line written by Claude for each (marked as Claude's reading), or the hub's threads read. Version 2 shows each line's first ask in full, in the hub's words, and says on the page that the plain-words line is not written yet (corrected 2026-12-31: this answer first said such lines were proposed for the twelve largest; none was written) |
| 11 | Colour has no single meaning: amber is "partly checked" and also waiting, hub off, paused and EXAMPLE; green is checked, pass, can be taken, taken, answered; the dark-to-pale ramp is kind of task, whether we can take it, and which model; lens orange and green sit beside trust amber and green; a mark's pill and its bar segment differ | eye, hands, map, partner | fault | Taken. Trust colours for trust only; waiting and blocked shown with a dashed outline and no colour; a lens has no colour at all in version 2, it is a black tag with its name (corrected 2026-12-31: this answer first said the lens colours were moved and checked; taking them away was simpler and leaves colour to trust alone); the three trust colours were checked with the palette validator; one neutral ramp for plain counts, said in each legend; pill and bar segment made the same |
| 12 | On an opening's pages a tall repeated header comes before the page's subject; on the pages of one idea and one statement the subject's title is smaller than the opening's; on Today the biggest number is the token total | eye | polish | Taken. A compact bar for the opening; the subject as the page's title; the token total leaves Today for the questions page |
| 13 | Columns whose value never changes (3,000 points, "fresh", "pass", "Stood", "answered") fill the tables, while what must be judged is cut off mid-word | eye, hands, map, partner | fault | Taken. A column that is the same in every row becomes one line above the table, and only exceptions are marked; nothing the owner judges by is cut: it wraps or opens in place |
| 14 | No rule says why one idea outranks another, and the list mixes work to do with what is finished or filed | hands, partner | structural | Taken. The list is split in three (to work on, in a text, filed or closed), and each idea to work on shows the same few lines: what is gained if it holds, the cost with a unit, and Claude's reason. "What is gained" is not in the records today; it is new content, written by Claude and marked so |
| 15 | A person who is not a specialist cannot judge an idea from its title and statement | partner; Claude's own look | structural | Taken. One line in plain words for each idea (what it says, what the lens added), written by Claude and marked as Claude's. The loop's ceiling named in the setup: restyling cannot do this, the lines have to be written |
| 16 | Numbers that do not reconcile: 26, 35 and 63 looks; 25,627 against its three parts; 1,656 against 2 that can be taken; "other 383" | hands, eye, map, partner | fault | Taken. Each count says what it counts (looks by critics, looks in all, points by colleagues; tasks against questions), and the tree gets its remainder row |
| 17 | The Summary says nothing is needed from the owner while the Lenses tab asks them to choose; the S17 look is both an example request and a waiting item; "all three openings have been through it" is wrong for the first | hands, map, partner | fault | Taken. The Summary's Next shows any choice that waits; the example request is of another thing; the sentence is corrected |
| 18 | "Hub switched off" against "taking part is paused by your decision": which one holds the approved post | hands, map | fault | Taken. The post waits for the hub only, by the go-ahead of 30 Dec; the pause holds everything else. Said on Today, the board and the text's page |
| 19 | Unexplained words and numbers: tier 2, points, level 3, "line", the R- and S- marks, "Own", cost with no unit, "failed", "Did it stand?", the names of the looks, the process's step names, a yes named by an internal id | all four | fault | Taken. A short key on the pages that use them; the hub's own terms explained once on the board; a yes shown by its date and what it allowed |
| 20 | Words from outside not marked: the hub's direction and line names, the asks in the shortlist, a model's point in the feedback tables (its own words or Claude's summary?), a hub note listed as support with no trust of its own | hands, eye, partner, map | fault | Taken. One mark for the hub's words wherever they appear; a model's point is shown as its words; a hub note is listed as "says the same, by another account, not checked by us" and does not count as support |
| 21 | Controls whose effect is not said: Stop it, Take my yes back, Choose another step, Start run 2, Add a lens, Not now, Change its rank; "Note to Claude" promises two different things | all four | fault | Taken. Every control gets its one line of effect; a note is always answered in the one list of requests (point 1) |
| 22 | Things that are visibly wrong: raw `**` marks on the text's page, lens labels doubled ("Biology biology"), a link and a heading that wrap badly, dates written four ways, a switch on Decisions that contradicts what is shown, empty columns on the board of attempts, a blank block on the Summary | eye, hands, map | fault | Taken |
| 23 | The text's page: sentences are not numbered in the text itself; it never says plainly, above the text, that the headline result is argued by hand and not checked by a machine; no state before the yes and no comparison with the earlier trial | hands, eye, partner | fault and structural | Taken. A plain summary above the text of what in it is proved, computed, argued and cited; numbers beside the sentences; the state before a yes drawn with what changed since the earlier text (point 3) |
| 24 | Decisions: many rows name a topic and not the decision; nothing opens | hands, eye, partner | fault | Taken. The row shows the decision's first sentence under its title and opens its page (point 7). The titles in the decision log itself are Claude's and will be reworded there where they name only a topic |
| 25 | Techniques promises "where we used it" and has no such column | hands, map | fault | Taken |
| 26 | Nobody would use: the bars that repeat four numbers printed beside them, "What the map says", the 13 steps repeated on the hub question's page | partner, eye | polish | Taken; the hub question's page keeps the next three steps and a link to the process |
| 27 | Missing: a view across openings, a list of texts across openings, a time line | eye, map | structural | Not taken now, and said so on the design page: three openings fit on Today. It returns when there are more |

What the critics said to keep, and is kept: the box round the hub's words; the cards for what is the owner's;
the line under a button saying what it does; the rows of steps on the Summary and on an idea's page; "Ready
when" and the sentence-by-sentence table on the text's page; what holds a statement, part by part; numbered
proof steps; the marks for you, Claude and another model; Today's order; the request card with model,
reason and cost; one frame on all pages.

### What the second version did, set against these answers (2026-12-31)

The second version is drawn: 26 pages, in `docs/design/interface/sketches/`, with the first kept in
`docs/design/interface/v1/`. Every point marked taken was drawn. Where the drawing differs from the answer
above, it is said here and not changed silently in the table (the two cells marked "corrected" excepted):

- **Point 5.** "Attempt" is kept as the name for the work on an idea, on the view "How far each got" and on
  an idea's own page. The tab is called Ideas.
- **Point 7.** A technique's "where we used it" is the text of the entry's own page, not links to ideas: the
  library does not record which idea used an entry. The idea sketched (R-6) links to its entry.
- **Point 8.** The operator is written inside each idea's box ("by …"), not on the arrow; the arrows were too
  short to carry words.
- **Point 20.** A model's point is shown as **Claude's record of it**, and labelled so, not as the model's own
  words: the opening's records hold Claude's wording, and a model's own answer is kept on this computer and
  is not in the repository. The answer above said "shown as its words"; that was wrong.
- **Point 23.** The sentences are not numbered inside the text. The trace records each sentence in short, not
  word for word, so a number cannot be placed from the records. The page says so. The summary above the text
  and the state before the yes are drawn.
- **Point 24.** The titles in the decision log were not reworded. A row now shows the decision's first
  sentence under its title, which carries it. For the two decisions written as running text (D25, D26) the
  row shows the opening of the entry.
- **Point 26.** The hub question's page keeps the next five steps, not three.

Also changed, beyond the points: seven entries of the waiting list in `docs/DECISIONS.md` were reworded in
plain words with their file names in brackets, because that list is shown to the owner as it is written; the
frozen summary of the hub's board now holds each line's first ask in full.

**Not tested.** No critic has seen the second version. Claude looked at the picture of every page once at
reduced size, mended what it saw (a style name used for two things, which squeezed the step lists; titles
cut short in the drawing; lens labels doubled; a narrow column in the feedback tables; two decisions with no
first sentence) and looked again at the pages that changed. Nobody has clicked through the pages in a
browser; the builder checks that every link leads to a page and a place that exist.

### What this round says about the loop

- The lowest criterion is the drawings (4.75): three of the four drawings do not carry what steering needs.
  The next version changes what each drawing shows, not how it is styled.
- Two of the ceilings named in the setup were met: content too dense for the audience (point 15), and
  stillness (three critics said they could not judge what pointing at a drawing shows).
- Nothing in the round says the approach (pages filled from the records, an opening as the unit) cannot
  reach the threshold. The faults are many and most are plain to mend.
- A second round needs new agents and so the owner's yes.

## Round 1 (2026-12-31): the third version

### What was added to the setup before this round, and why

The owner said yes to a second round and in the same message asked for a change (D27, 2026-12-31, 09:12):
documents and decisions are to be read and answered on a page made for a person, with things to select and
notes to leave, and without walls of text. Claude drew that change first (the third version), so that the
round judges it. The setup above stands as written. Added, from the owner's message:

- **Task 9 (the owner's).** Find something in the project's documents and leave a note on a part of it; then
  answer two of the things that wait for the owner by choosing, add a note to one of them, and send them.
- **Checklist question 13.** Is there a page that is a wall of text: more than a screenful of prose or of
  table rows before anything can be chosen, or a folded part whose first line does not say what is behind it?
- The threshold's "every task" now counts nine tasks.

**The piece.** The 29 sketches of the third version, as 37 pictures: every page once, a page taller than 2,400
points in two parts. Two pages (For you, One document) are shown with an example state that the page's own
script fills in (two answers and a note); their plain pictures are left out, since the filled ones show the
same page.

**Side by side.** The setup asks for a later round to be set beside the best so far. That is the first
version, the only one measured. The owner named no ceiling for this round. It is Claude's own choice, to save tokens, that each critic is given six
pages of the first version as small pictures (Today, the ranked ideas, the drawing of the ideas, the lenses,
the hub's directions, the text) and says for each which serves the audience better, or that it cannot tell.
Two critics are told to look at the earlier pictures first, two last.

**What a critic is given.** One brief, the same for all four, which each reads from the repository:
`docs/testing/critics/interface-sketches/round-1-brief.md`. It holds the audience, the nine tasks, the rubric,
the thirteen questions, the six earlier pictures and the list of the 37 pictures. A critic is told its name
and to read nothing else.

**What a critic cannot judge.** As before, it sees still pictures. The choices, the notes, the search fields
and the folds work in a browser, and a critic is told so, but it cannot press them: whether they feel right
is the owner's to judge.

**Cost, estimated before starting.** The pictures of this version add up to about the same area as round 0's
(about 93 million points, against a measured 125,000 tokens for one reading of round 0's pictures), so about
375,000 tokens for each critic and 1.5 million together. That is the estimate Claude gave the owner when asking; it is an estimate and not a limit of theirs (D22). The first critic
is measured before the other three start.


### The result (2026-12-31, 09:35 to about 09:47)

Four critics, each a fresh agent, each running as `claude-opus-5-5` (each wrote its model on the first line
of its report, and each run's record says the same). `hands` was started first and measured; `eye`, `map` and
`partner` were then started together. The reports are in `docs/testing/critics/interface-sketches/`
(`round-1-hands.md`, `round-1-eye.md`, `round-1-map.md`, `round-1-partner.md`), word for word.

Cost: 448,418 + 255,128 + 259,157 + 260,323 = **1,223,026 tokens** (Claude's estimate beforehand: 1.5
million). `hands` wrote its own report file, in four steps. The other three handed their report back as their
answer, in three steps, and Claude saved it from the run. That was Claude's choice, to save each of them one
more reading of the pictures; what a critic sees and judges is the same either way.

| Critic | A first look | B finding your way | C the tasks | D visual craft | E drawings | F trust | Mean |
|---|---|---|---|---|---|---|---|
| `hands` | 7 | 7 | 7 | 7 | 6 | 8 | 7.0 |
| `eye` | 7 | 7 | 7 | 7 | 6 | 8 | 7.0 |
| `map` | 7 | 7 | 8 | 7 | 6 | 8 | 7.2 |
| `partner` | 8 | 8 | 8 | 7 | 7 | 8 | 7.7 |
| **Mean** | 7.25 | 7.25 | 7.5 | 7.0 | 6.25 | 8.0 | **7.2** |
| Round 0 | 6.75 | 5.75 | 6.25 | 6.75 | 4.75 | 6.5 | 6.1 |

**The threshold is not met.** The mean is 7.2 where 8 was asked; the drawings are at 6.25 where nothing was to
be under 7; and two tasks stall:

- task 4 (the hub) for `hands`, a critic of function: our side's lines are named by a hash, and the
  plain-words reading of a line is not written;
- task 9 (decisions and documents) for `eye` and `map`: a note left on a document was not in the list to
  send. This one was a fault of the example picture and is mended (point 1).

Every criterion rose. Tasks 1 to 3 and 5 to 8 were carried through by all four.

**The earlier drawing beside the present one.** `hands` and `map` were shown the six earlier pictures last,
`eye` and `partner` first; the order made no visible difference.

| Page | Present better | Earlier better |
|---|---|---|
| Today | 4 | 0 |
| Lenses | 4 | 0 |
| The text | 4 | 0 |
| Ideas, ranked | 1 (`partner`) | 3 |
| The drawing of the ideas | 1 (`map`) | 3 |
| The hub's directions | 2 (`eye`, `partner`) | 2 |

So two pages went backwards for most critics: the ranked list grew into a wall while gaining its reasons, and
the drawing of where ideas came from says less than the map it replaced.

### The points of round 1, and the answer to each

Kinds as in round 0. Points 1 to 8 are in the pages the owner asked for in D27 or are plain contradictions,
and were mended on 2026-12-31 before this was reported. Points 9 to 34 were open when this was reported; what
the fourth version did with them is in the table after this one.

| # | The point | Who | Kind | Answer |
|---|---|---|---|---|
| 1 | A note left on a document was not in "Yours to send", and the top bar and the list counted notes differently, so sending looked broken (task 9) | eye, map, partner; hands asked | fault | Taken, mended. The page itself always listed every note from every page; the example picture did not, because its state was typed into the script by hand and left the document's note out. The example now comes from one place for every page, the bar counts a note on an answer as the list does, the list says it gathers notes from every page, and the note field says where a note goes |
| 2 | "Clear" does not say what it clears | hands, map, partner | polish | Taken, mended: "Clear all", with its effect said; it still asks first |
| 3 | "unopened" in the lead, "the rest" on the button | hands | polish | Taken, mended: the lead says "every question you have not answered" |
| 4 | Documents marks the design page "waits for you", and For you has no item by that name | map | fault | Taken, mended: the mark leads to its question |
| 5 | A dashed outline on "draft, in use" on Documents, where dashed is said to mean "waits" | map | fault | Taken, mended on Documents; the other uses of dashed are point 11 |
| 6 | Other pages send the owner to "Waiting for you" or "Needs attention"; Today calls it "For you now" | hands | polish | Taken, mended in three places |
| 7 | Evidence says nothing is cited from memory; two ideas say "cited from memory" | map | fault | Taken, mended: the sentence is about the text; an idea's note on what is known is from memory and says so |
| 8 | What helper agents cost shows nowhere, and "every yes you gave is used" stands beside two yeses still open | partner, map | fault | Taken, mended: Asked of other models lists helper agents with model and tokens, read from the loop records; the sentence now speaks of questions to other models only |
| 9 | Ideas, ranked is a wall: four cells of prose a row, three to six rows a screen where the first version held fourteen; the reason for a rank in pale grey; "Claude's reading" twice a row; ideas called "not ranked" carry ranks 3, 12 and 13 | all four | fault | Taken. One line a row (what is gained, what the next check costs) in full colour, "Claude's reading" once in the column head, the rest on the idea's page; the work list numbered 1 to 11 |
| 10 | Feedback is a wall: "What became of it" is 100 to 150 words in every row, and the only control comes after two screens | all four | fault | Taken. One word and one line a row, the account folded, the control first |
| 11 | One mark, several meanings: dashed (waits, locked, not met, from memory, a dead end, an empty column); a violet chip (it only has a page in the sketch, and reads as a status); small squares (stage and trust); "in a text" shown four ways | all four | fault | Taken. One meaning a mark, said once in a key reached from the top bar. The violet "has a page" mark is the sketch's own and goes |
| 12 | "Checked" names an idea's stage and a statement's trust: R-1 sits under "Checked by machine" while its statement is "partly checked" | map, partner | fault | Taken. The stage gets another name; the trust words belong to statements alone |
| 13 | One thing, several names: Board twice in the side bar; six labels for leaving a note; "side" for two things; "all checks" opens Evidence; "Claude's first read" beside "Claude's reading"; "looks" beside the stage "Looked at"; one waiting state with four names; "the lead", "W, S, T", "Own" and "points" not explained | hands, map, partner, eye | polish | Taken |
| 14 | The owner's word "attempts" is in no tab | hands, eye, map | polish | Taken: the view is named with it |
| 15 | The choose-and-note card is missing where the owner decides elsewhere: the next step on Lenses, the yes on a text, After posting, and "Choose another step…", whose list is not drawn (the grid's empty cells could be where a step is picked) | hands, partner | structural | Taken as a proposal for the next version. It changes how the yes on a text is given, so the owner sees it before it counts |
| 16 | No note on one sentence of a text, one numbered step of a proof, or one cell of the grid | hands, partner | structural | Taken as a proposal for the next version |
| 17 | A request shows only on Today: Lenses still offers "Run this next" for a step Today lists as sent, and no page lists every request | map, partner | fault | Taken. A request's state shows where the request starts |
| 18 | Directions: our side's lines are named by a hash; every ask is printed in full, about three screens; the legend of the bars is at the bottom (task 4 stalls for `hands`) | all four | fault | Taken: an ask shows two lines with the rest folded, the legend on top. A line's plain-words name has to be written from the hub's own text; Claude writes them for the lines our openings sit on and for the largest lines first |
| 19 | Directions says 461 lines, the Board's filter 462 | hands, map | fault | Taken. Which is right is not yet looked up |
| 20 | "Where they came from" is a fan from one box, two-thirds empty, and says what one sentence says; three of four prefer the first version's map of lens, idea and statement | eye, partner, hands (map prefers the present one) | structural | Taken. Lens, idea, statement and text are drawn again in one picture, without the crossing curves round 0 faulted; "started from" becomes a column of the ranked list |
| 21 | An opening on its first day is not in the side bar, though the page before promises it; its breadcrumb "Openings" leads nowhere | hands, map, partner | fault | Taken |
| 22 | Techniques is a dead end: an entry does not open, and "Where we used it" is not a link | hands, map, partner | fault | Taken |
| 23 | "When something is wrong" sits in an opening's frame with no tab lit, and no example leads to a real row | map, partner | polish | Taken: it moves beside Process, with the key of point 11 |
| 24 | Process marks "where work waits" on step 11; the text's own "Ready when" shows it waiting at step 9 | partner | fault | Taken |
| 25 | For R-9, R-13 and R-14 "If it holds" repeats "Why this rank" and names no gain | partner | fault | Taken: Claude's lines for the three are rewritten, or say that no gain is named yet |
| 26 | Layout slips: the "CLAUDE'S READING" tag breaks in the R-13 row; names in monospace break over three lines on Evidence and Techniques; two headings squeezed; the Board's grey "Open" buttons look switched off; cards stretched and mostly empty; empty columns squeeze their headings on How far each got | all four | polish | Taken |
| 27 | Counts with no date on Feedback, Techniques, and Lenses and operators | map, partner | polish | Taken |
| 28 | Today: the openings sit low in the narrow column; a whole card holds EXAMPLE requests | eye | polish | Taken in part: the openings move up. The requests are examples because none has yet been made from a page |
| 29 | Opening summary: "Next" is two paragraphs with its one key fact in the middle; "14 ideas" is a sentence beside a bar | eye | polish | Taken |
| 30 | On One document a folded part's line gives its form ("11 numbered points"), not its gist | eye (map and partner count the same line as a strength) | polish | Taken in part: a gist has to be written for each part, and only one document has a summary so far. Claude's own look says the same |
| 31 | Folding differs between the text's page and its replay | eye | polish | Taken |
| 32 | The lens counts are lists of numbers; the first version's bars of ideas by lens and its chart of open work are gone | eye | polish | Taken in part: bars for the lens counts. The two charts return only where they answer one of the tasks |
| 33 | The "Not sent yet" mark should open the list from any page | map, partner | polish | It already leads there and does not look like it. Taken: it is drawn as a link |
| 34 | The five boxes repeat the word printed beside them | eye | polish | Not taken: `partner` and `hands` read the stage from them at a glance. They stay, explained once in the key |

### What the fourth version did with the open points (2026-12-31)

Drawn by Claude after the owner's change of 10:10 (D28), in the order D28 records. No critic has seen any of
it, so nothing here is scored: "mended" means drawn and looked at by Claude, not judged.

| # | What was done | State |
|---|---|---|
| 9 | Ranked: one line a row, numbered 1 to 11 in the order to work on; "Claude's reading" once, in the column head; the next check as its cost and one sentence; ideas in a text or filed carry no rank | mended |
| 10 | Feedback: one sentence a row with the rest one press away ("in full"); the note control and the date in the head | mended |
| 11 | One meaning a mark, in a key reached from the top bar of every page (Marks and states). Dashed means waiting and nothing else; trust is a round dot, a stage is five boxes; what opens is an underlined link, with no violet chip | mended |
| 12 | An idea's stages are: not worked on, no statement yet, written as a statement, a check passes, looked at, in a text, on the hub. No stage borrows a trust word | mended |
| 13 | One name for the waiting text ("text approved, waits for the hub"); "Note on …" for every note control; "Claude's reading" on the board; "at its own end" for the hub being off; the key explains a look, a point, the lead, a run and an opening | mended |
| 14 | The view of attempts is named Attempts | mended |
| 15 | The next step on the opening's search is a working question on Exploration (D28's version). The yes on a text is a question with three choices and a note: shown as it was answered on the replay, and working on the text's page, where the yes can be taken back. The example of a correction after posting stays drawn: an answer to an invented correction would land in the owner's real list | mended in part |
| 16 | A working note on each sentence of the text, each numbered step of a proof, each cell of the domain-by-domain grid and each technique's row | mended |
| 17 | The step is chosen in one place, the question on Exploration, whose card shows its state; For you lists every answer and note not yet sent. The example rows on Today no longer name a step | mended |
| 18 | Directions: each of the largest lines has a name in plain words, Claude's reading of its first ask, marked as such; the ask is folded under it; the legend is on top. Two lines have no name: their first task is closed and the saved board holds no ask | mended |
| 19 | 461 is right: the saved board lists 462 groups on our side, and the first is the tasks asked directly, in no line. The Board's filter now says 461 | mended |
| 20 | The map is drawn again in four columns, domain to idea to statement to text, with no line crossing another | mended |
| 21 | The opening on its first day is in the side bar; its breadcrumb leads to Today | mended |
| 22 | One entry of Known techniques opens on a page of its own, with where it came from, how far it is trusted and where we used it, each a link. The other fourteen are marked as not drawn | mended in part |
| 23 | "When something is wrong" is under The method, on one page with the key | mended |
| 24 | Process says that the text waits at step 11, posting, and that the text's own list shows the same wait at its ninth condition | mended |
| 25 | The gain lines of R-9, R-13 and R-14 are rewritten; two say that no gain is named yet | mended |
| 26 | Names in monospace stay on one line on Evidence and Known techniques; the Board's "Open" is drawn as a link without a page; the reading tag no longer sits in the rows of Ranked. Not looked for again: the two squeezed headings and the stretched cards | mended in part |
| 27 | Counts carry "counted on" and the date on Feedback, Exploration, Exploration techniques, Domains and Known techniques | mended |
| 28 | Today: the openings sit under what waits for the owner; the example requests are last | mended |
| 29 | Summary: "Next" is three short lines (now; then, in the search; then, on the ideas); the ideas tile gives three figures | mended |
| 30 | A folded part of a document shows how it begins, in the document's own words, before its form. A gist written by Claude exists for one document only | mended in part |
| 31 | The sentences are open on the text's page and on its replay alike | mended |
| 32 | Four figures on Exploration and one card a domain; the first version's two charts are not back | as answered |
| 33 | The mark is drawn as a link | mended |

Checks run on it: the builder refuses a broken link or a missing place; the self-test presses the working
controls in Edge on eight pages (41 checks, all passed), with new checks for a note on one row, step or cell
and for a question shown as answered. Not tested: the new checks were not broken on purpose; no person and
no critic has tried any of it; the names of the hub's lines are Claude's reading of one ask each.

What the critics said to keep, and is kept: For you as one list, with Claude's pick showing while a question
is folded; Documents as the pattern for a list (one line, a state, a date, the minutes to read) and the one
document page's folding; a sentence of effect beside every button; the marks HUB, Claude's reading, EXAMPLE
and REPLAY; one colour for each trust word; the stage line, the trust bar and the board "How far each got";
Process with who acts at each step; "Your requests to Claude"; "What changed since the text you read before";
the start form on a hub question; one frame on all pages; counts that agree across pages.

### Round 0's points in round 1

Of round 0's 27 points, 14 were not raised again (2, 3, 4, 6, 9, 12, 13, 15, 18, 20, 23, 24, 26, 27). 13 came
back in some form, most of them smaller: 1 (requests, now point 17), 5 (names, 12 to 14), 7 (dead ends, 21 to
23), 8 (the drawing of the ideas, 20), 10 (the hub's lines, 18), 11 (marks, 11), 14 (the ranked list, 9), 16
(numbers, 19), 17 (a page contradicting another, 17), 19 (words not explained, 13), 21 (a control's effect, 2),
22 (things visibly wrong, 26), 25 (Techniques, 22).

### What round 1 says about the loop

- The mean rose from 6.1 to 7.2, and no criterion fell. The gap to the bar is 0.8.
- The lowest criterion is again the drawings (6.25), and it is the one criterion under 7. One drawing, where
  the ideas came from, is the cause in all four reports.
- Three kinds of fault make up most of what is open: pages that are still walls (9, 10, 18), a mark or a word
  with more than one meaning (11 to 14), and a decision or a note that cannot be made where the work is
  (15 to 17). None of them asks for a different approach.
- `partner`, who judges it as the pair who would use it, is the highest at 7.7; the three others are at 7.0
  to 7.2. The pages work better than they read.
- The pages added for D27 were judged the best of the sketches by three of four (For you and Documents), and
  the critics ask for their pattern on the other pages.
- A third round needs new agents and so the owner's yes (D26).

### Not tested in round 1

- A critic sees still pictures: no critic pressed a choice, a note, a fold or a search field.
- Since the round, the controls are pressed by a script in this computer's Edge
  (`docs/design/interface/builder/selftest.py`: 22 checks on three pages, all passing, and shown to fail when
  the keeping of a note is broken on purpose). A person has still not pressed them; copying to the clipboard
  is not tested, only the text that would be copied.
- The eight points mended after the round have been seen by no critic.
- The reading pages for the other 18 documents were built after the round; no critic saw them, and Claude
  looked at one. The page of the owner's own exploration manual names the file and does not copy its text: the
  privacy check refused the first build, which did.

## A look at one opening (2026-12-31): one critic, part by part

This is not a round of the gate above: it is one critic on one part of the sketches, with a way of looking
the owner named. Its scores are not set beside the rounds' means.

### The setup (committed at 11:13 as 61f2876, before the critic started; not changed after)

**Where it comes from.** The owner looked at the fourth version, said it is better, and asked for one more
critic: on the opening's page, looking at the user experience while trying to understand and to use each
part (their message of 2026-12-31, 11:05; the go-aheads table in `docs/DECISIONS.md`).

**The piece.** The fourth version, the pages of one opening: the summary and what its seven tabs lead to (15
pages with the example of a first day and the example after posting), as 31 pictures of which 13 show a page
in use, and Today looked at once for the way in. That "the opening's page" means the summary together with its tabs is Claude's reading.

**How a critic uses a part without pressing it.** A critic sees still pictures. So that "use" can be judged at
all, three things are given: the list of where every link leads (`sketches/walk.txt`), with leave to open the
picture of the page a link leads to; a second picture of eight pages *in use*, which the page's own script
fills in (every fold open, the first choice of each question taken, one note kept and one being written; new
for this look, `#used` in `sketches/app.js`); and the key to the marks, opened when a mark cannot be read.
Where none of these says what pressing a thing would do, the critic reports that as a finding.

**What the critic does.** Every part of every page (heading, card, table, column, drawing, mark, tab, link,
control) gets three judgments: understood (at once, with effort, not understood), use (as expected, works but
surprised me, cannot tell what it would do, cannot be used, nothing to use) and worth (needed, useful, in the
way, something is missing here). Along the way it tries six things an owner would come to do; those six are
Claude's additions. Three scores from 1 to 10: understanding, use, worth.

**What it is given.** One brief, `docs/testing/critics/interface-sketches/opening-look-brief.md`, which holds
all of the above, and the pictures. It is told to read nothing else and to run nothing.

**The critic.** One fresh agent as Opus 5.5 (a review of a design wants a strong model by the owner's standing
rule; the same model as the two rounds). Its report: `interface-sketches/opening-look-ux.md`.

**Cost, estimated before starting.** 250,000 to 400,000 tokens: Claude's estimate from the two rounds (about
300,000 to 375,000 a critic), with fewer pictures and more to write. An estimate, and no limit of the
owner's (D22).

**What it cannot judge.** How a control feels, what a pointer over a drawing shows, and anything the in-use
pictures do not show. One critic is one reading: a point it makes is a lead, not a measurement.

### Claude's own look while the critic worked (between 11:13 and 11:22, written before its report was read)

Five pages as reduced pictures, in use: Summary, Exploration, A run, One statement, Feedback.

1. **Summary says where the work stands, not what it found.** Eight stages, the next step and the counts are
   there; a plain line of the answer so far is not.
2. **Summary, "Latest feedback".** Four rows that say nearly the same thing (a look, nothing found). One line
   would carry it.
3. **Exploration, the two grids.** An idea appears as its number alone (R-2, R-11). One has to remember which
   idea that is, or leave the page.
4. **Exploration, the notes.** A "Note" control in every cell and on every row, 20 on the page: the grid reads
   as a form.
5. **Feedback, "in full".** The fold opens nearly the same words as the short line above it; it earns little
   where the short line is already the whole point.
6. **The note boxes when open.** The page's note opens over the opening's title; the note at the head of
   Feedback and the small note beside a proof step open so narrow that their own hint is cut.

None of this was measured; it is one reading at reduced size.

### The result (11:13 to 11:22)

One critic, as claude-opus-5-5, by its own first line. 222,776 tokens and about 9 minutes; Claude's estimate
was 250,000 to 400,000. Its report: [opening-look-ux.md](interface-sketches/opening-look-ux.md).

| | Understanding | Use | Worth |
|---|---|---|---|
| Score, 1 to 10 | 5 | 6 | 7 |

It judged 204 parts on 15 pages and the frame every page shares.

| Understand | Parts | Use | Parts | Worth | Parts |
|---|---|---|---|---|---|
| at once | 125 | as expected | 73 | needed | 65 |
| with effort | 71 | works but surprised me | 11 | useful | 120 |
| not understood | 8 | cannot tell what it would do | 21 | in the way | 10 |
| | | cannot be used | 0 | something is missing here | 9 |
| | | nothing to use | 99 | | |

Of the six things to get done, four were done (where the opening stands, how far a statement is trusted, a
note on a sentence and a change of mind on the yes, what others said). Two stalled: choosing the next step
of the search (only Claude's pick or an order can be chosen, never one technique with one domain), and
finding why the first idea ranks first (no reason is given for a row).

Four of Claude's own six points are in its report as well (an idea shown as its number alone, the block of
looks that found nothing, the fold that repeats the line above it, the note boxes when open). It did not
make Claude's first point, that the Summary does not say what the work found; and it did not count the
notes on Exploration as clutter.

### The points, and the answer to each

Nothing below was drawn when this was written. Taken means Claude agrees and would draw it in a fifth version.
What was then drawn is in "What the fifth version did with the points", after the tables.

The critic's ten changes, in its order:

| | The point | Answer |
|---|---|---|
| 1 | Numbers stand in for names on every page (ideas, statements, decisions, checks, the hub's long ids), and the key explains none | **Taken.** A number shows its short name wherever it is the subject of a row, and on pointing at it elsewhere. The two grids on Exploration list ideas by name. The hub's long ids leave the running text. |
| 2 | Words the interface made up still carry the meaning (about 20; the key explains 5) | **Taken.** What became of a point is said in plain words: the point was right, right in part or not right, and what changed. Every made-up word that stays, and every kind of number, gets its line in the key. |
| 3 | A choice or a note stays not sent, and no page says how it is sent; on the text a yes on record reads as not answered, and nothing says whether a note holds the post | **Taken.** What is kept says where it goes and leads there. The yes on record shows as standing, and the choice that changes nothing goes. A note alone does not hold the post, and the page says so (Claude's choice). |
| 4 | One technique with one domain cannot be chosen; an untried pairing is a dot that cannot be pressed | **Taken.** A further choice, a technique and a domain of the owner's own, and each untried pairing in the table fills it. |
| 5 | No reason for an idea's place in the ranking; the one idea page drawn is not ranked and still shows why it ranks and a control to move it | **Taken.** One line a row, set against the row below it. An idea that is in a text shows why it is in the text and has no control to move it. |
| 6 | No plain line on a statement or a check; nothing says what is left to make a statement checked; two pages disagree on whether a trust word is typed | **Taken in part.** Each statement gets a line of Claude's reading, marked as unchecked. A check leads with what it settles, its file name small. The disagreement is removed. Not taken now: what is left to check, since the records say what covers a part and not what remains; that needs a field in the records first. |
| 7 | The text has no sentence numbers and a note lands on a paraphrase far below it; before a yes the question sits above the text and the points are on another page | **Taken.** Small numbers beside the text, said not to be part of it, and a note on the sentence itself. On the page before the yes: the text, then the points, then the question. |
| 8 | Repetition: four looks that found nothing as a block, two cards that say the same, a fold that repeats before it adds, suggestions not taken left out | **Taken.** The fold shows only what is new. Suggestions not taken come first. File names inside a recorded answer stay under the fold: that text is the record, word for word. |
| 9 | One form for each thing: stage names, the name of Evidence, counts on tabs, one way to answer, one note button a part, three views of the ideas | **Taken in part.** One list of stage names; one name for Evidence; counts on every tab or on none; the example after posting answers as every other question does. The note at the head of Feedback stays and is renamed: it is the owner's own feedback on the opening, not a note on the page. Not taken: folding the three views of the ideas into one. The ranked list, the drawing and the attempts are what the owner asked to see (D26); that is theirs to change. |
| 10 | In use, a note box runs off the page, squeezes a column or pushes a line down | **Taken.** A note opens over the page without moving it, and inside its column. |

What the critic found missing altogether, where the table above does not already answer it:

| The point | Answer |
|---|---|
| What changed since the owner last looked, on the opening's own pages | **Taken in part.** The Summary gets the dated lines of this opening, newest first, where the four looks now stand. Not taken: since you last looked, since nothing records when the owner last looked. |
| The owner's own requests on the Summary | **Taken.** The card the first-day page has. |
| A sense of time on a run | **Taken in part.** The step in hand names its technique and domain. When it began is a field the replay cannot fill: the log does not record it. |

Points on single parts, where the tables above do not already answer them:

| Page | The point | Answer |
|---|---|---|
| Every page | The chip for the hub looks like a button; the foot of the side bar repeats it | **Taken.** The chip leads to what waits for the hub; one of the two goes. |
| First day | A long id as the title; 13 steps over 8 stages; step names not in the owner's words; a tier with no explanation | **Taken.** |
| Summary | The four tiles: are they links, and their small counts overlap | **Taken.** Each tile leads to its page; its small counts add up to its number. |
| Summary | The hub's question: which box is ours is in small type | **Taken.** Our question first, the one it hangs under folded. |
| Exploration | 14 of 78 pairings: drop it, since a pairing can be tried again | **Not taken.** How much is untried is what the owner is after (D28). It is reworded to say what is untried. |
| Exploration | The triangle of domains, with its hatched half | **Taken.** A list of six rows: each domain alone, each pair. |
| A run | 2, 2 and 3 for 6 ideas | **Taken.** It says which idea counts twice. |
| Ideas, ranked | A sentence says a row opens, and no row opens; the unit of small, medium and large is in the footer; notes on how the page was made stand in a fold | **Taken.** |
| Ideas, the map | Every title is cut; the lines tangle; no rings on what the text uses | **Taken in part.** Titles wrap and the rings are added. Fewer crossings: not now. The drawing was laid out again once for that, and lighting one path on pointing needs a page that moves. |
| Ideas, the attempts | A place in the ranking reads as a count of tasks; a closed idea sits among the live ones; the reason for closing is not on the card | **Taken.** |
| One idea | Two chips say the same; the recorded mathematics stands above the fold; an account in a narrow column | **Taken.** |
| Statements | The order of the trust words is nowhere | **Taken.** In the key. |
| One statement | What holds each proof step is not marked at the step; the Lean card repeats | **Taken in part.** The card is folded in. Per step: not now, since the record says it in a sentence and not step by step. |
| Evidence | A button offered while it has nothing to do; a time in seconds; a source without the statement it holds up or its passage | **Taken in part.** The passage is not shown in the sketches: no text of a paper is kept in the repository. The built page would show it from this computer. |
| The texts | The ten conditions are in made-up words; two of three texts have no page | **Taken** for the wording. The two texts are marked as not drawn, as the key says. |
| The key | Eight marks met on these pages that it does not explain | **Taken.** Each gets its line, or loses its second form. |

What the critic said it could not judge: the sending itself (on For you, outside its pages), any idea's page
but the one drawn, what pointing at the map shows, whether a kept note appears under Feedback, and whether
the mathematics is right.

### What the fifth version did with the points (2026-12-31, finished 12:19)

The owner said yes to a fifth version at 11:38 and left its choices to Claude. No agent took part. Each row is
**changed (waiting for a decision)**. Before and after, page by page: `docs/design/interface.md`, "The fifth
version", with the fourth version's pictures in `docs/design/interface/v4/`.

| | The point | What was drawn |
|---|---|---|
| 1 | Numbers for names | Drawn. A short name (Claude's reading) beside ideas, statements and checks, a decision by its title, the name on pointing at a bare number; the hub's long ids out of running text. |
| 2 | Made-up words | Drawn. The key has every mark, six kinds of number and 27 words. What became of a point is one plain sentence. |
| 3 | Not sent; the yes on record | Drawn. A line beside what is kept leads to where it is sent from. The yes stands, with two choices that change it. |
| 4 | One technique with one domain | Drawn. All 26 techniques in rows; each pairing not tried is "+ try" and fills "Pairings of my choice". |
| 5 | No reason for a place | Drawn, differently: the record's own reason for each idea, word for word. The idea in the text says why it is in the text and has no control to move it. |
| 6 | No plain line on a statement or a check | Drawn in part, as answered. |
| 7 | Sentence numbers; the order before a yes | Drawn. The text is cut into its sentences, each with how it is known and a note of its own. |
| 8 | Repetition | Drawn. What opens never repeats what shows; suggestions not taken come first. |
| 9 | One form for each thing | Drawn in part, as answered: one list of stage names, no counts on tabs, one name for Evidence, the example answered as any other question. Three views of the ideas stay. |
| 10 | A note box that moves the page | Drawn. A note in a bar or on a row opens over the page; no column grows with its content. |

The points on single parts were drawn as answered, with three differences: the map shows short names whole in
place of wrapped titles; the list of domains has seven groups (each domain alone, each pair, our earlier
work), not six rows; the run page names the idea that counts twice.

Claude's own points from its look of 11:13 to 11:22 went in with these. Added beyond both lists: "What it
found so far" and the next three ideas on the Summary; "What it says, in plain words" on the text; the
requests card as a list.

Not tested: no critic and no other reader has seen the fifth version, so the scores of 5, 6 and 7 stand as the
last measurement. Claude ran the self-test (46 checks on eight pages, all pass) and looked at the opening's 16
pages and two pages in use at reduced size. A fresh critic with the same brief would say whether understanding
moved; that needs the owner's yes.

### Not tested in this look

- One critic, one reading. No second reader, no order effect, no comparison with an earlier version.
- It saw pictures. The in-use pictures show one state the sketch filled in, not what the critic would have
  pressed.
- The pictures in use have not been looked at by the owner. Claude looked at five of them at reduced size.
- No point is drawn yet, so nothing says the answers above would mend what was found.

## A second look at the opening (2026-12-31): the fifth version, one fresh critic

The same look as the one above, on the fifth version, so that the two can be set side by side. Like the first
it is not a round of the gate at the top of this page.

### The setup (committed at 12:34 as 609c16a, before the critic started; not changed after)

**Where it comes from.** The fifth version was drawn from the first look's points and no reader had seen it.
Claude asked whether one fresh critic should look at it; the owner said yes (2026-12-31, 12:31; the go-aheads
table in `docs/DECISIONS.md`).

**The piece.** The fifth version as committed (`87aad7c`): the same 15 pages of one opening, as 36 pictures of
which 14 show a page in use, and Today looked at once for the way in.

**Kept from the first look.** The three judgments on every part, the six things to get done, the three scores
and what a 10 and a 5 mean, the three ways of using a part without pressing it, one critic, the model (Opus
5.5, a review of a design wants a strong model by the owner's standing rule), and that the critic reads only
its brief, the pictures and the list of links. It is told nothing of the first look or of an earlier version.

**What differs in the brief, and why.** Four things, each because the pages changed. The brief:
`interface-sketches/opening-look-2-brief.md`.

| In the first brief | In this one | Why |
|---|---|---|
| The key is reached by "Key to the marks" | By "Key" | The label in the top bar changed |
| In use: every fold open, the first choice taken, one note kept, one begun | The same, and the first "+ try" pressed | Exploration has that control now, and its picture in use shows it pressed |
| Ideas, Statements and Evidence each as one picture; the earlier text in two parts | Each in two parts; the earlier text in three | The pages' heights changed, and a tall page is cut into parts |
| The report is `opening-look-ux.md` | `opening-look-2-ux.md` | The first report is kept |

**What it is set beside.** The first look: understanding 5, use 6, worth 7 of 10 over 204 parts; two of the six
things stalled (choosing a technique with a domain; finding why the first idea ranks first).

**What counts as better (Claude's choice, set before the look).** Understanding at 6 or more, neither other
score lower than before, and both stalled things done. Anything less is written down as "not shown to be
better". Two readers can differ by a point for no reason, so the two stalled things and the counts of parts
(not understood; cannot tell what it would do) weigh more than a score.

**Cost, estimated before starting.** About 220,000 to 280,000 tokens: the first look measured 222,776, and this
one has five more pictures. An estimate, and no limit of the owner's (D22).

**What it cannot judge.** As in the first look. And one thing more: the two looks have two different readers,
so a difference between them mixes the change in the pages with the change of reader.

**After it.** Claude answers each point. What is drawn or built next is the owner's to say.

### Claude's own look while the critic worked (from 12:35, written before its report was read)

Five pages as reduced pictures, chosen because Claude had not looked at them since their last change: a run
part-way, Feedback, the second half of the key, the middle of the earlier text, and the ranking in use.

1. **The ranking is still the densest page.** Each idea has three paragraphs (Claude's reading of it, why it
   stands there, what is gained if it holds) and a fourth cell on the next check. Five ideas fill a screen.
   The reason is there now, which the first look asked for; the page did not get lighter.
2. **Feedback says ten times the same thing.** Every point on a statement ends "The point was right. The
   statement was reworded on 29 Dec." What changed is one press away on each row, so the column that should
   tell the rows apart does not. The point itself is in the mathematics' own words, with no plain line.
3. **The earlier text numbers one sentence twice.** A sentence that is split over two rows shows its number on
   both ("sentence 4 goes on here"), and two rows carry two numbers ("9, 10"). It is explained on the row, and
   it still makes the eye stop.
4. **The key is long.** 27 words in one table, then the examples of trouble on the same page. A word is found
   by reading down; nothing on a page leads to its own word in the key.
5. **A run part-way reads well.** The step in hand is named, what the owner can do is three buttons with what
   each does, and the ideas so far carry their names.

None of this was measured; it is one reading at reduced size.

### The result (12:35 to 12:47)

One critic, as claude-opus-5-5, by its own first line. 266,545 tokens and about 13 minutes; Claude's estimate
was 220,000 to 280,000. Its report: [opening-look-2-ux.md](interface-sketches/opening-look-2-ux.md).

**By what was set before the look, the fifth version is better:** understanding is at 6, no score is lower,
and both things that stalled were done.

| | Understanding | Use | Worth | Things done, of six |
|---|---|---|---|---|
| First look, fourth version | 5 | 6 | 7 | 4 |
| Second look, fifth version | 6 | 7 | 7 | 6 |

| Parts | First look (204) | Second look (222) |
|---|---|---|
| understood at once | 125 (61%) | 157 (71%) |
| understood with effort | 71 | 58 |
| not understood | 8 | 7 |
| cannot tell what it would do | 21 | 15 |
| works but surprised me | 11 | 9 |
| in the way | 10 | 3 |
| something is missing here | 9 | 6 |

Choosing a technique with a domain was done by pressing "+ try". Finding why the first idea ranks first was
done "the long way": four pages, and two names for the same idea. The seven parts not understood are all the
mathematics as recorded (the hub's questions, a statement, its proof, one idea's record).

**What became of the first look's ten changes.** Four did not come back (how a kept choice is sent, a pairing
of the owner's own, the reason for a place in the ranking, the text by sentence). Two came back smaller (words
the key does not explain: about 10 where there were about 15; one word for Evidence and for the texts). Four
came back: names (each thing now has two names where it had none), the trust word that does not tell
statements apart, repetition, and note boxes in use.

**Against Claude's own look.** The critic made two of Claude's five points (Feedback's ten equal outcomes, the
sentence numbers) and part of a third (the ranking's tags on every row). It did not find the key too long. On
the run page, which Claude read as fine, it found a note box that runs past the edge and a mark that
contradicts the key.

### The points of the second look, and the answer to each

Written before anything was drawn. Taken means Claude agreed to draw it in a sixth version; what was drawn is in the section after these tables.

The critic's ten changes, in its order:

| | The point | Answer |
|---|---|---|
| 1 | Taking back the yes is only kept in the browser until it is sent; the heading still says the yes stands; nothing leads back to keeping it | **Taken, and first.** Taking a yes back, or holding it, is a safeguard: it is in force on the press, the heading says so, and "Keep my yes" undoes it. Only a request for new work waits to be sent. |
| 2 | Every idea and statement has two names, sometimes on one screen | **Taken.** The short name everywhere; the record's long title on the thing's own page only. The second name was Claude's doing in the fifth version. |
| 3 | "Partly checked" covers 12 of 17 statements; the Summary counts "by hand" in sentences beside a bar that counts it in statements | **Taken in part.** One unit on the Summary. Beside the trust word, what holds the statement (Lean for a part, a script on instances, by hand), which the record has. No new trust word, and not "steps 5 to 6 of 7": the records say it step by step for one statement only. |
| 4 | The same material repeats: the ideas listed six times, the requests card three times, the reading tags on every row, long accounts behind the folds | **Taken.** One list of ideas a page; a tag once in a table's heading; the requests card on the Summary and a link elsewhere; the Summary's first three as a name and one reason. The three views of the ideas stay (the owner asked for them). |
| 5 | In use, note boxes run past the page edge or cover the heading or the text being noted; the step in hand is dashed where the key says violet | **Taken.** Faults of the sketch. Claude had looked at two pages in use and not at these. |
| 6 | Ids of the suite on the owner's pages (run ids, file names, labels of answers); words the key lacks (technique codes, part letters, objection, in part, the states of a request) | **Taken.** The fifth version left file names inside a recorded account because the account is the record; that was the wrong call for the owner's page. The account is shown with names, the record word for word stays in its file. |
| 7 | A drawn button with a consequence does not show what comes after the press (stop an idea, stop the opening, change the domains, move a row, close the opening) | **Taken.** Each shows its next step: a reason asked, and whether the press is in force at once or waits to be sent. |
| 8 | Exploration: no cost on a choice; the chosen pairings are far from the question; "+ try" 64 times; a press changes the choice without saying so | **Taken in part.** The chosen pairings beside the question, a line when the choice changes, the label faint until pointed at. Cost as a count of steps; a time only where the log holds one. |
| 9 | A finding starts with a number; three of the hub's questions are shown with no plain line | **Taken.** One plain sentence first; a line of Claude's reading above each of the hub's questions. |
| 10 | Feedback: nothing of the owner's under "Yours"; "Add your own feedback" opens a note; a link lands on a closed fold; the map has no key to its colours | **Taken.** |

What the critic found missing altogether, where the table above does not already answer it:

| The point | Answer |
|---|---|
| A line on every page saying what it asks of the owner | **Taken in part.** On a page that asks something. A page that asks nothing says nothing. |
| A history of the owner's answers and moves, with a way to take one back after it is sent | **Taken.** The requests card is that history; each row gets a way to take it back. |
| The steps still to come in a run | **Not taken.** A run has no list of steps ahead: it ends when the techniques stop giving anything new. The page says what was asked for and how much of it is done. |
| Plain meanings for the words of the mathematics that recur | **Taken.** In the key, as words of this opening, marked as Claude's reading. |
| A way to open a check's file and its last output | **Taken for the built page.** In the sketch, a link marked as having no page. |
| What happens by itself when the hub is back | **Taken.** One line in the Summary's "Next". |
| Search across the whole opening | **Not taken now.** Each list has its own search; one for the whole opening belongs to the build. |

Points on single parts, where the tables above do not already answer them:

| Page | The point | Answer |
|---|---|---|
| Every page | The crumb wraps to two lines when something is not sent; the chip for the hub does not look like a link; the key should open beside the page | **Taken.** The chip already leads to the text that waits. The key beside the page: for the built page. |
| Every page | The tab says "Texts" for one text; links call Evidence "checks" | **Taken.** |
| First day | What the lead declined; why a held idea touches the question; no card for the texts | **Taken.** |
| Summary | "Now" stands on something that waits; who acts is left to infer; an example request disagrees with the list beside it | **Taken.** "Waiting"; the marks for you, Claude and the hub; the example mended. |
| Exploration | "14 pictures" beside 14 ideas; decision titles cut short; a column with nothing to choose | **Taken.** The count goes; whole titles. The column of earlier work stays, with a plainer heading. |
| A run | The page is titled as Exploration | **Taken.** |
| Ideas, ranked | What "How far" filters by; a moved row is never shown | **Taken.** |
| Ideas, the map | The lines of one idea cross others | **As before.** Lighting one idea's lines on pointing: for the built page. |
| Ideas, the attempts | Cards look as if they could be dragged | **Taken.** It says they do not move. |
| One idea | A second crumb; "Limits" as a second summary of trust; "the owner's yes" for "your yes"; the step of the run does not open | **Taken.** |
| Statements | "Looked at in part"; "(a part only)" | **Taken.** Said in full. |
| One statement | Lead with the one line; mark at a proof step what holds it | **Taken in part.** The one line first. A mark at the step needs a field in the records, as answered before. |
| Evidence | The heading "Holds up"; "to a pointer"; long accounts of what a check settles | **Taken.** |
| Feedback | A column that is 0 in every row; "20 more" leads nowhere | **Taken.** |
| The texts | No way to jump to the question; a sentence number does not jump to its row; rows numbered 4, 5, 4, 6 | **Taken.** Rows in reading order. |
| After posting | The bar still says the hub is switched off; "points" for the hub's score | **Taken.** A fault in the example; another word. |

What the critic said it could not judge: what the drawn buttons and lists do when pressed, what pointing at a
thing shows, whether a number without a page would open, whether the key opens as a panel, the keyboard,
narrow screens, and whether the mathematics is right.

### What the sixth version did with the points of the second look (2026-12-31, finished 13:41)

The owner said yes at 13:10 to a sixth version from these points and then a plan to build. No agent took part.
Each row is **changed (waiting for a decision)**. Before and after, page by page: `docs/design/interface.md`,
"The sixth version", with the fifth version's pictures in `docs/design/interface/v5/`.

| | The point | What was drawn |
|---|---|---|
| 1 | Taking back the yes | Drawn. In force from the press; the heading, the bar, the list of texts, "Ready when", the side bar and the Summary follow it; "My yes stands" undoes it. The sketch can only keep it in the browser, and says so in a note |
| 2 | Two names | Drawn. The short name everywhere, the record's title on the thing's own page |
| 3 | "Partly checked" | Drawn in part, as answered. One unit on the Summary; what holds a statement beside the word |
| 4 | The same material repeats | Drawn in part. The reading tag once in a heading; the account of requests once; the top three ideas on the Summary; "Limits" folded in. A run still lists its ideas beside its log |
| 5 | Note boxes; the step in hand | Drawn. Notes open in the flow of the page; the step in hand has the key's violet mark |
| 6 | Ids of the suite; words the key lacks | Drawn. A check found 0 such ids left in what the pages show; the key has the words |
| 7 | What comes after a press | Drawn, on every drawn button with a consequence |
| 8 | Exploration | Drawn in part, as answered. Cost in steps (the log holds no times); the chosen pairings in a line that stays in view, saying what changed; a quiet "+" |
| 9 | A finding starts with a number; the hub's questions raw | Drawn |
| 10 | Feedback | Drawn. "From you"; the note button named as a note; a link opens the fold it lands in; a key to the map's colours |

Of what was missing altogether: the line on what a page asks is drawn on the two pages that ask something
(Exploration, the text before the yes); each request has a way to take it back; the words of the mathematics
are in the key; what happens by itself when the hub is back is on the Summary; a check's file and output is a
link marked as having no page. Not taken, as answered: the steps to come in a run; search across the opening.

Of the points on single parts, every one answered "Taken" is drawn. Left for the built page, as answered: the
key beside the page; lighting one idea's lines on the map; a mark at a proof step for what holds it.

**Found while drawing:** five looks of the second trial (at S13 to S16) are in the trial's log and not in the
record of looks, so the Statements page shows those four as not looked at; a note on the page says so.

### Not tested in the sixth version

- No critic and not the owner has seen it. Nothing says these changes mend what the second look found.
- Claude looked at ten pictures at reduced size, six of them in use.
- The self-test presses the controls that work (choices, notes, the pairings, the yes); the drawn buttons do
  nothing, so what follows a press is still only said, not shown.
- The pages outside the opening are in their fourth version.

### Not tested in the second look

- One critic, one reading, and a different reader from the first look: one point of difference in a score is
  within what two readers differ by. The counts of parts and the two things that stalled are the firmer part.
- It saw pictures, and one state in use that the sketch filled in.
- The owner has not looked at the fifth version.
- Nothing of this look is drawn, so nothing says the answers above would mend what it found.
- The pages outside the opening are in their fourth version and were not part of either look.
