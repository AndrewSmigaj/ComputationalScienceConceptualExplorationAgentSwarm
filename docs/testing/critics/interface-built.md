# Critic gate: the built pages, tried

The gate of step 10 of the plan `docs/plans/interface-1.md`: one fresh critic goes through the pages as they
are built, pressing their controls. **The owner is the gate.** The critic's result gets the pages ready for
their look; it decides nothing. The sketches' own gate and the two looks at the sketched opening are in
[interface-sketches.md](interface-sketches.md).

## The setup (written on 2027-01-01 before the critic started; not changed after)

**Where it comes from.** Choice 5 of the plan, approved as written on 2026-12-31, 15:05 (D30): one fresh
critic, as Opus 5.5, goes through the built pages at the end, pressing the controls, with the six tasks of
the two looks. The owner's message of 2027-01-01 that asks for step 10 is the yes for starting it. It is the
one agent the approval covers: no second round and no other agent without the owner's new yes.

**The piece.** The pages as built and committed at `c22c9ad`, served by the suite's own program:

- over the project's real records: the frame (side bar and top bar), "For you", "Marks and words" (the key)
  and every page of the opening "How slowly can a monotone formula shrink?": Summary, Exploration, Ideas
  (ranked, the map, by attempt), one idea, Statements, one statement, Evidence, Feedback, Text;
- over the made-up project of `tools/examples.py`: twelve pages that show the seven states which have not
  happened (a first day, a run going, a text posted, a point open, a check out of date, a check that fails,
  a search of hundreds).

**How the critic presses.** Through one command, `tools/browser.py`, which drives this computer's Edge
browser. It tells a page as a visitor meets it: the address, everything that can be pressed or written in,
each with a number, and the page's words; on request a picture of the whole page as it stands, folds open or
closed. A press is the browser's own press. By its number nothing can be pressed that the page does not show:
a fold is opened first, as a person would. These parts of the tool are new for this gate, and a test on the
made-up opening guards them (`tests/e2e/test_browser.py`; its rule about hidden controls was broken once on
purpose and the test failed).

**Whose desk.** The pages are served by `tools/tryout.py`: the real records on a desk made for the visit,
thrown away afterwards, and the examples beside them. The owner's own desk is never read and never written
(W-8). This is checked from outside: the times and sizes of the files of the owner's desk are compared before
and after, without reading them, and `git status` must show no change to a record of the project.

**What the critic does.** The three judgments of the two looks on every part of every real page (understood:
at once, with effort, not understood; use: as expected, works but surprised me, cannot tell what it would do,
cannot be used, nothing to use; worth: needed, useful, in the way, something is missing here). The six things
of the two looks, in the same words, now really pressed:

- a. Find out where this opening stands, what happens next and who acts.
- b. Choose the next step of the search: which exploration technique, with which domain.
- c. Find the idea that ranks first; see why it ranks there, where it came from and what became of it.
- d. Find out how far one statement can be trusted and what that rests on.
- e. Leave a note on one sentence of the text that waits, and change your mind about your yes to it.
- f. See what others said about the work and what was done about it.

Three scores from 1 to 10 over the real pages: understanding, use, worth, with the same meaning of a 10 and
of a 5 as in the two looks.

**What is new against the two looks, and why.** Each because the pages are now built and can be pressed.

| In the two looks | In this one | Why |
|---|---|---|
| Still pictures, with pictures "in use" and a list of where links lead | The critic presses, fills and follows links itself | The pages are built |
| The opening's 15 sketched pages; Today looked at once | The frame, "For you" and the key are judged too; Today is not built | They are built pages of this plan |
| Task b chooses a step; task e changes the yes | b also adds the step and takes it out; e also lets the yes stand again | So that each press is tried with its undo |
| No word for how a task went beyond done, stalls, cannot | The three words are defined in the brief | The bar counts stalls, so a stall has to mean one thing |
| Two examples (a first day, after posting), judged part by part | Seven states on twelve pages, judged only for what the state changes | Step 9 built them; part by part they would repeat the real pages |
| Nothing on "For you" | One more thing, g: answer a question, add a note, send, take one back | It is the page the owner opens first. It is told apart from the six and does not count for the bar |

**The bar** (set in the plan, at the approval): all six things done with no stall, and understanding, use and
worth each at 7 of 10 or more. "No stall" means the critic's word for each of the six is "done". Whether the
bar is met is reported as it falls; the owner is the gate either way.

**What it is set beside.** The second look at the sketches: understanding 6, use 7, worth 7 of 10 over 222
parts, six of six done. That look read pictures of sketched pages; this one presses built pages, over more of
them, with another reader. A difference between the two mixes all of that and is not a measure of the build.

**What it is given.** One brief, [interface-built/brief.md](interface-built/brief.md), and the two addresses.
It is told to read nothing else, to run no other command and to change no file but its report,
`interface-built/report.md`. It is told nothing of the sketches, of the earlier looks or of what Claude
thinks of the pages.

**The critic.** One fresh agent as Opus 5.5: judging a design wants a strong model by the owner's standing
rule, and Opus 5.5 did both looks.

**Cost, estimated before starting.** The plan said 300,000 to 600,000 tokens. That was too low, and Claude
says so before starting: it was worked out from the two looks (222,776 and 266,545), which read their
pictures in a handful of steps. A critic that presses takes a step for nearly every press, and every step
re-reads all that came before it. Counted the same way as the two looks, Claude now expects 2 to 5 million
tokens, nearly all of it re-reading. The brief asks for few steps (several visits in one command, pictures
only on first meeting a page). Both figures are Claude's estimates and no limit of the owner's (D22); what
it took is reported.

**What it cannot judge.** What a pointer over a drawing shows; use by the keyboard alone; another window
size or another browser; how fast a page feels; what Claude's side does after "Send" (nobody answers on the
desk of the visit); the pages that are not built. One critic is one reading: a point it makes is a lead, not
a measurement.

**After it.** Claude answers each point. Nothing of the design is changed without the owner's word, and what
comes after this round is the owner's to say.

## Claude's own look while the critic worked (from 17:06, written before its report was read)

Six built pages as reduced pictures (For you, Exploration in two parts, Ideas, Evidence, Summary), and the
Text page at full size after a press. The question, as the owner put it: is this useful, organised software
for working through an opening?

1. **Summary carries the first thing an owner comes for.** What was found, the eight stages, and "Next" with
   who acts on each line, on one screen. It is the strongest page.
2. **Summary gives two counts of points that do not plainly agree.** The top card says other models "raised
   20 points on the text"; the count card below says "10 points raised, every one is answered". They may
   count different things; the page does not say so.
3. **Exploration is four pages in one.** Nine figures in two rows, then the question with five choices, then
   the builder, then the tree. Choosing a step of one's own means going between the question and the builder
   further down; "Steps of my choice" is grey until something is built below.
4. **Exploration marks some collisions with a raised plus and slanted letters,** and the row does not say
   what that tells apart. The technique chips stand in rows called L1 to L7, which the page does not explain.
5. **Columns of equal buttons.** Every row of the tree ends in "Start a step here" (14 of them), every row of
   Ideas in an up and a down arrow. The two looks at the sketches said the same of "Note" in every cell.
6. **Ideas is still the densest page.** Five columns of prose a row, five ideas a screen; two column heads
   carry a tag inside them ("Claude's reading").
7. **Evidence is calm.** Four figures, what the owner can do, one table, and one line in place of a column
   that would say "pass" sixteen times. Every row has the same chip "its file and its last output".
8. **For you shows one question asked now and folds the other nine,** each with Claude's pick. The grey
   marks under "More on this" (D30, D27) lead nowhere until the Decisions page is built.
9. **On Text the three choices about the yes look like a list to choose from,** and each acts the moment it
   is pressed. The page says so underneath; the look promises a second press.

None of this was measured; it is one reading, mostly at reduced size.

## The result (2027-01-01, 17:05 to 17:15)

One critic, as claude-opus-5-5 by its own first line. The setup and the brief were committed at 17:04 as
`6751459`, before it started. 274,192 tokens, 52 uses of its tools and about ten minutes. Its report:
[report.md](interface-built/report.md).

**The round stopped early, and the bar is not met.**

| | Understanding | Use | Worth | Things done, of six |
|---|---|---|---|---|
| The bar | 7 | 7 | 7 | 6 |
| This round, as far as it got | 6 | 6 | 7 | 5 |
| The second look at the sketches, for comparison only | 6 | 7 | 7 | 6 |

- **What it judged:** the frame, For you, Summary, Exploration, Ideas (the ranked list and the map), one
  idea, Statements, one statement, Evidence, Feedback and Text: 11 pages, 137 parts, 32 presses.
- **What it did not reach:** Ideas by attempt, the key, and all seven states of the examples. Pressing an
  idea's box on the map broke the pressing tool twice, and the brief tells the critic to stop there. **The
  fault was in the tool, not in the page:** the boxes of the map are links drawn as shapes, and the tool could
  not press a shape. It is mended (below).
- **The six things:** a, b, c, d and f done. **e is "cannot", and not because of the page:** the note on a
  line of the text was kept, but the press of "Take my yes back" was refused by the permission check of the
  critic's own session before it reached the page. So the change of the yes was not tried by the critic.
  Claude did not make that press in its place. (Claude had pressed it once itself at 16:57 while trying the
  tool, on a desk made for that; and `tests/e2e/test_text.py` presses it on the made-up opening.)
- **The one thing more, on For you (g):** done.

| Parts | This round (137) | The second look at the sketches (222) |
|---|---|---|
| understood at once | 83 (61%) | 157 (71%) |
| understood with effort | 49 | 58 |
| not understood | 5 | 7 |
| cannot be used | 8 | — |
| cannot tell what it would do | 7 | 15 |
| works but surprised me | 6 | 9 |
| in the way | 6 | 3 |
| something is missing here | 7 | 6 |

The two columns are not the same piece or the same reader; they are side by side to be looked at, not to be
subtracted.

**The cost against the estimates.** The plan said 300,000 to 600,000 tokens; before starting, Claude said
that was too low and expected 2 to 5 million. Measured: 274,192 for the part that was done. The second
estimate was wrong, and the first was nearer: the count Claude Code reports for a helper does not grow with
every step re-reading what came before, as Claude had assumed.

**Checked from outside.** `git status` after the round showed the critic's report as the only file it made.
The desk made for the visit held what the critic sent (one note, one answer) and was thrown away. Of the
owner's own desk, the file of what is kept and sent and the line for Claude were untouched (same times and
sizes as before). One file there did change, and not through the pages: see the second mend below.

### The points, and the answer to each

"Fault" is something wrong that can be mended without changing the design. "For the owner" is a change to
what a page shows or how it works, which is theirs to decide. None of it is built; what comes after this
round is the owner's to say.

| # | The critic's point | Kind | Claude's answer |
|---|---|---|---|
| 1 | Below the Summary the pages fill with codes to guess: R-4, S7, D30, L1 to L7, hashes of the hub, names of scripts and files, "hand-in trial", "lab item L-13", and the marks ◌, †, the five squares, the ring | For the owner | Agreed, and it is the point both looks at the sketches made too. A name beside every number; hashes and file names behind "more". The largest single change on the list |
| 2 | Things that look pressable and do nothing: the decision numbers under "More on this", "its file and its last output", "the steps behind each stage", "This page as it stood when you were asked", "Your library: Domains" | Fault | Agreed. Each points at something this plan did not build; it should look like plain words that say "not built yet", not like a link |
| 3 | The Summary says "raised 20 points on the text" and the tile beside it "10 points raised" | Fault | Agreed; Claude saw the same. The 20 are from four looks at the text, the 10 from forty looks at statements, and the sentence runs them together |
| 4 | After sending, the bar says "8 when you like" and the page "When you like · 9" | Fault | Agreed. The bar counts what is not yet answered, the page counts the cards it shows. One count |
| 5 | The one question asked now cannot be answered from the page: 49 differences, none shown, a file path | For the owner | Agreed, and it is the question the owner has in front of them. It needs a page that shows the differences side by side, or the question is put in another way |
| 6 | Grey entries in the side bar: nothing says they are not built | Fault | Agreed in part: a pointer resting on one says "sketched, not built", which the critic could not see. It should be readable without a pointer |
| 7 | "Marks and words" in the side bar and "Key" in the bar are one page | Fault | Agreed. One name |
| 8 | The side bar's name of an opening is shorter than the page's | Polish | The short name is deliberate, for the width. Not changed unless the owner wants it |
| 9 | For you: a note taken back vanishes; it should come back to be changed | For the owner | Agreed that it surprises. Coming back to "Yours to send" is the better behaviour |
| 10 | For you: a sent row gives its time twice; a question's card shows no trace of a sent note; "Take Claude's pick for the rest" does not say how many | Polish | Agreed on all three |
| 11 | For you: "lifts your stop … counts for Claude only from your next message", "the tenth condition" are hard going | Polish | Agreed. Those are Claude's own lines and can be said more plainly |
| 12 | Exploration: "Steps of my choice" looks greyed out; it becomes chosen by building a step | For the owner | Agreed; Claude saw the same. The choice should look choosable and lead to the builder |
| 13 | Exploration, the builder: every press reloads the page and jumps; Frame Collision looks chosen before it is; a third domain stops being pressable and nothing says why; L1 to L7 are not explained | Fault (the reason for the third domain, the levels' names); for the owner (the rest) | The jump comes from pages that carry no script (a press is a new page). The emphasis on Frame Collision was meant to say "this one brings domains" and reads as "chosen" |
| 14 | Exploration, the tree: †, the slanted chips, "Our earlier work" shown as a domain | For the owner | Agreed; Claude saw the same. The legend is there and is not enough |
| 15 | The funnel: "kept after filtering" and "candidates" are both 12 | Polish | True of a search this small; the line under the tiles says why. Could be one tile until they differ |
| 16 | Ideas: "why it stands here" and "if it holds" often say the same thing | Fault, in Claude's own records | Agreed. The two lines are Claude's words in the record of ideas and can be written so that they differ |
| 17 | One idea: the sentence under "Known already?" is garbled | Fault, in Claude's own records | Agreed: it begins mid-thought ("agrees with the conjecture …"). To be rewritten in the record |
| 18 | The map: statements show only their numbers; the label "from no idea of the run" has a line through it | Fault (the label); for the owner (names on the boxes) | Agreed |
| 19 | One statement: the notation is the first large block; fold it under the plain reading; name the parts (a), (b), (c) in words | For the owner | Agreed. The plain reading and "what holds it" first |
| 20 | Evidence: a statement's name shows only when a pointer rests on its number | For the owner | Agreed: the same as point 1 |
| 21 | Statements and Evidence: "how a … looks when something is wrong" does not say that it leaves for the examples | Polish | Agreed |
| 22 | Feedback, the colleagues' round: a row shows the outcome and Claude's answer and not the suggestion | For the owner | Agreed. The suggestion's first line belongs in the row |
| 23 | Feedback and one idea: "It stood against the earlier wording", "hand-in trial", names of files | Polish | Agreed: part of point 1 |
| 24 | "Claude's reading" is a coined label, on every page | Polish | Agreed that it wants one line the first time. The label itself is needed: it tells Claude's words from the record |
| 25 | To keep as the pattern: the Summary's "Next" and its eight stages; For you's cards with Claude's pick, its reason and its cost; "Not sent · send" on every page; the Text page's "Ready when", "in plain words" and "How we know it, in short"; "picture borrowed" on an idea; a greyed press that gives its reason; the table of untried collisions | — | Kept |

**Counted.** 24 points to act on: 8 faults (two of them in Claude's own records), 9 for the owner, 7 polish.
Point 13 is counted once, as for the owner.

### Against Claude's own look

The critic made five of Claude's nine points: the two counts on the Summary (2), "Steps of my choice" greyed
(part of 3), the raised plus, the slanted chips and L1 to L7 (4), the chip "its file and its last output"
(part of 7) and the decision marks that lead nowhere (8). It agreed on the Summary (1). It did not make
three: the columns of equal buttons (5), Ideas as the densest page (6; it asked only for two lines to be
merged where they repeat), and the three choices about the yes that look like a list (9; it could not press
them). Claude did not see what the critic found by pressing: the taken-back note that vanishes, the two
counts after sending, the third domain that goes dead, and that the question asked now cannot be answered.

### Mended in the tools after the round (2027-01-01)

1. **The pressing tool could not press a link that is a shape of a drawing.** `tools/browser.py` now names
   such a link by the drawing's own words for it and presses it; a case in `tests/e2e/test_browser.py` presses
   a box of the made-up opening's map and arrives on the idea's page. This is the fault that stopped the
   round.
2. **A helper's report was taken for the owner writing.** The program that runs as a turn begins
   (`tools/turn_line.py`) notes the time of the owner's message, and tells a turn the owner began from one
   Claude Code began itself only by how the turn's first words look. It did not know the form in which a
   helper hands its report back, and noted 17:15, when the critic ended, as the owner writing. Nothing on the
   owner's desk was waiting for their message, so no yes was made to count by it; and Claude's own rule (W-7)
   does not rest on that note. The form is now known to the program, with three cases in
   `tests/store/test_desk.py` that failed before the mend. Claude did not alter the note on the owner's desk;
   the owner's next message sets it right.

The tool also has a limit the critic met once: the numbers of a page's controls shift when a press adds a
control, so a number read before the press can mean another control after it. The tool says `NOT DONE` in
that case; a person would not meet it.

### Not tested in this round

- Ideas by attempt, the key, and the seven states of the examples: not reached.
- The change of the yes on the Text page, by the critic: refused on its own side.
- What a pointer shows (names on Evidence, the grey entries of the side bar), use by the keyboard alone,
  other window sizes, another browser.
- What Claude's side does after "Send": nobody answers on the desk of a visit.
- One critic is one reading. Two readers can differ by a point for no reason.

## The second part: the setup (written on 2027-01-02 before it started; not changed after)

**Where it comes from.** At the end of the round Claude asked the owner whether the same critic, as Opus 5.5,
should go on through what it did not reach, and recommended yes. The owner said yes on 2027-01-02, 06:42
(the go-aheads table of `docs/DECISIONS.md`).

**It is the round going on, by another reader.** Claude Code no longer holds the agent of 2027-01-01, so it
cannot be taken up again. A fresh agent, as Opus 5.5, gets the same brief and one page more,
[interface-built/brief-2.md](interface-built/brief-2.md), which gives it only the part not reached. It is
not a second round: nothing on the pages has changed since the first part, none of the first part's points
is built, and no page is judged twice.

**The piece.** The pages as they stood for the first part (`c22c9ad`; the commits since changed tools, tests
and records, no page): Ideas by attempt and the key over the real records, and the twelve pages of the seven
made-up states. Served as before by `tools/tryout.py`, on a desk made for the visit.

**What it does.** The three judgments on every part of the two real pages; for each of the seven states, one
of plain, with effort, not plain, and the presses the brief names (pause a run and let it go on, stop it with
a reason and undo the stop; in the search of hundreds, find where to start next and open a folded branch).

**What it does not do, and what that means for the bar.** It gives no scores: the three scores are over all
the real pages and it sees two of them. It does not do the six things again. So the scores of the first part
(understanding 6, use 6, worth 7) and its five of six things stand as the round's, and the bar stays not met
whatever the second part finds. The change of the yes on the Text page stays untried by a critic. The second
part adds the counts for two pages and a word for each of the seven states.

**What differs from the first part, and why.** The pressing tool can press a box of a drawing (mended after
the first part; that fault stopped it). If the critic's own session refuses a press, it is told to say so
and go on, not to stop. Its report is a second file, `interface-built/report-2.md`, and its pictures go into
a folder of their own; it is told not to read the first report.

**Checked from outside,** as before: the owner's own desk by the times and sizes of its files before and
after, without reading them; `git status` after it must show the second report as the only new file.

**Cost, estimated before starting.** 150,000 to 300,000 tokens, from what the first part took (274,192 for
eleven pages and 52 uses of its tools). An estimate of Claude's and no limit of the owner's (D22); what it
took is reported.

## Claude's own look while the second part ran (from 06:52, written before its report was read)

Eight kept pictures of step 9, reduced, the top of each page: Ideas by attempt, the key, and six of the
twelve example pages (a first day, a run going, a point open on the Summary, a check that fails, the search
of hundreds on Exploration and on Ideas). Claude pressed nothing: the critic had the browser.

1. **Ideas by attempt is the calmest of the three ways to see the ideas.** Six columns for how far the work
   got; a card is a name, a domain and the dots of its statements. Two columns hold nothing and keep their
   width. The ideas never worked on stand in one column with those tried in the run, told apart only by two
   small words at the end of a card.
2. **The key draws every mark as the pages draw it,** and its first screen is plain. It is five screens long
   and has no list of its parts at the top.
3. **The strip on an example ends with a sentence that reads as a contradiction.** "Run 1 is going again, and
   a fifteenth step is in hand. No run is going." "The check was run once more and failed. Every check
   passes." The last sentence is about the real records and does not say so.
4. **A check fails: the tile says "all up to date", the card under it "1 check is not up to date".** The page
   says what can be run again. It does not say in a line what the failing check holds back; the chip at the
   top ("text approved · not ready") is the only sign.
5. **A point is open, on the Summary:** the chip, the last stage ("waits: 8 of 10 conditions met") and
   "Lately" ("1 point not answered yet") all show it. "Next" says "Get the text ready to go" and not that the
   open point is what holds it. The tile reads "1 points still open". "Every point was tested" still stands
   in the first card.
6. **A first day** is plain: every card says what is not there yet. One line is inward ("Claude has written
   no plain-words line on where this opening stands").
7. **A run going:** the card with "Pause after this step" and "Stop the run", each with what it does, is
   plain. It comes after two rows of figures; a line at the top points down to it.
8. **A search of hundreds:** the row from 312 found to 1 in a text reads well on both pages. On Ideas the
   tile says 6 candidates and the list under it "Candidates · 5"; nothing says where the sixth is.

None of this was measured; it is one reading of reduced pictures.

## The second part: the result (2027-01-02, 06:50 to 06:59)

One fresh critic, as claude-opus-5-5 by its own first line. The setup and the second brief were committed at
06:48 as `db720eb`, before it started. 225,185 tokens, 62 uses of its tools, about nine and a half minutes
(Claude's estimate was 150,000 to 300,000). Its report: [report-2.md](interface-built/report-2.md).

**It reached everything it was given.** Two real pages, 49 parts; the seven states on their twelve pages;
21 presses, none that the page did not take, none refused on the critic's own side.

| The two real pages | Parts | Understood at once | With effort | Not understood | Missing something | In the way |
|---|---|---|---|---|---|---|
| Ideas by attempt | 17 | 10 | 7 | 0 | 2 | 0 |
| The key | 32 | 25 | 6 | 1 | 2 | 1 |

Of the 49 parts, 42 have nothing to press; of the seven that do, four did what was expected and three
surprised the critic.

| The state | Is it plain what happened, what is wrong and what to do? |
|---|---|
| A search of hundreds of ideas | plain |
| An opening on its first day | with effort |
| A run of the search is going | with effort |
| A text has been posted | with effort |
| Another model's point is open | with effort |
| A check is out of date | with effort |
| A check fails | not plain |

**The bar stays as it was: not met.** The second part gives no scores, so the round's scores are the first
part's (understanding 6, use 6, worth 7, five of six things done). The change of the yes on the Text page is
still untried by a critic.

**Checked from outside.** `git status` showed the second report as the only file the critic made. The
owner's own desk has the same files with the same times and sizes as before the visit: the mend of
2027-01-01 held, and the critic's report coming back was not taken for the owner writing. The desk made for
the visit was empty at the end (the critic's presses were on the made-up project) and was thrown away.

### The points of the second part, and the answer to each

Numbered on from the first part. "Fault" and "for the owner" mean what they meant there.

| # | The critic's point | Kind | Claude's answer |
|---|---|---|---|
| 26 | After posting, the posted text cannot be read: the Text page opens with "No text of this opening is on its way out", the posted entry does not open, and the Summary's link to it lands on that page. The hub's question is gone from the Summary, and nothing says where the hub's answer will show | For the owner | Agreed, and the most serious point of this part. The pages treat "posted" as "no text". The state needs its own sketch: the text as it went, its question, and where the answer shows (the hub's pages, not built) |
| 27 | A point is open: the Summary still says "every point was tested", its last stage is dashed and not red, "Next" does not name the point, and a tile reads "1 points still open" | Fault (the sentence, the tile's word); for the owner (trouble named at the top of the Summary) | Agreed; Claude saw the same. The sentence ran two counts together (point 3) and is mended with it. The key promises that trouble shows on the Summary, and the Summary does not keep that promise |
| 28 | A check fails: the tile says "all up to date" beside "1 check is not up to date"; the failing output cannot be opened; the five statements it carries keep the word "partly checked" | Fault (the tile); for the owner (what a failing check does to a statement's word) | Agreed; Claude saw the tile. The output is the unbuilt page of point 2. Claude's pick for the word: while a check of a statement fails, the statement says so in place of its word of trust |
| 29 | A run going: after "Pause" or "Stop" the chip, the heading and both buttons stay as if nothing was pressed; a small violet line is the only sign | For the owner | Agreed. The run's record changes only when Claude carries the press out, and the page shows the record. It should show the press: "pausing after step 15", "stopped by you", with the undo in place of the button pressed |
| 30 | A run going: a row reads "aerodynamics ()" with empty brackets; "14 steps written" stands beside "14 ideas in 15 steps"; no time says when the step in hand began | Fault (the brackets); polish (the two counts); for the owner (the time) | Agreed on all three |
| 31 | A first day: the hub's question is not shown; "Next" says nothing waits, not what comes first or who acts | For the owner | Agreed, and known: handing an opening over was left out of this plan, and the question is kept only with a text. With the next plan |
| 32 | Ideas by attempt does not say what it is for beside the ranked list; "Attempts" can be taken for the search's steps; it has one filter where the ranked list has five, no line saying "4 of 14 shown", and the filter is lost between the views and on the way back from an idea | For the owner (the name, the line on what it is for, the filters); polish (the way back) | Agreed. What it adds is where the work piles up, and the page does not say so |
| 33 | Ideas by attempt, the cards: a statement's chip is no link of its own; "No statement yet" also holds the ideas not worked on; a column's count reads as a total ("Written as a statement · 0" while seven ideas are worked into a statement); the cards set aside lack the dead-end mark and "Bring back" | Polish | Agreed. Claude saw the column that holds two kinds |
| 34 | At 312 ideas one column of the board holds 60 cards and runs eight screens; the ranked list folds at 25 | For the owner | Agreed: fold it the same way |
| 35 | The key is four screens with no list of its parts and no way in from a mark; its 38 words stand in no order; words the pages use are missing (stage, set aside, the line, hold, steer, condition) | Polish (the list of parts, the order, the missing words: all Claude's own); for the owner (a way in from a mark) | Agreed; Claude saw the missing list of parts |
| 36 | The key says other than the pages: "Level 1 to Level 7" where the pages show L1 to L7; a sample "what it settles" that shows no mark; Claude "runs a check again by itself" where Evidence waits for a press; "waits, for you" under the dashed mark where violet means that; two names for the lead's measure; "objection" where every other page says "point"; "our earlier work is no domain" where the Domain filter lists it | Fault (each is Claude's own wording against itself); the Domain filter is part of point 14 | Agreed on each |
| 37 | A check out of date: which file changed, and when, is not shown; that the text is held is said only in the side bar; the strip at the top calls the check "mk" | Fault (the strip's name); for the owner (the file and the hold, on the page) | Agreed |
| 38 | A point is open: "1 statement has a point open" is no link and no filter; "S3: an open objection" cannot be pressed; no page says what Claude is doing about the point | Polish (the links); for the owner (what Claude is doing) | Agreed |
| 39 | Hundreds: the tile says 6 candidates and the list "Candidates · 5"; an opened branch of the tree does not mark its candidate; "Start from" lists 312 entries | Fault (the two counts); for the owner (the rest) | Agreed; Claude saw the two counts. The sixth is in a text |
| 40 | To keep: trust (the dots) apart from stage (the column), with "a column is a stage, not a verdict"; the key's marks for the hub's words, for Claude's reading and for red; the table of the mathematics in plain words; a pause or a stop in force at once, with its time, its reason and an undo; the Text page's "Ready when" with the statement named; at hundreds, "Where to start next", the counts on a folded branch, the line that can be moved, what is set aside folded by its reason; every example saying at its top what is made up | — | Kept |

**Counted.** 14 points to act on. Ten faults stand in them (one is mended with point 3); the changes that are
the owner's to decide are put to them grouped by page; the rest is polish.

### Against Claude's own look at the second part

The critic made five of Claude's eight points: the tile against the card where a check fails (4), the open
point that the Summary does not name, with "1 points" and "every point was tested" (5), the key without a
list of its parts (2), the 6 candidates against 5 (8), and the column of the board that holds two kinds of
idea (part of 1). It did not make three: the strip of an example that ends in a sentence about the real
records (3; it praised the strips), the inward line on a first day (6), and the run's card coming after two
rows of figures (7). Claude did not see what the critic found by pressing or by reading to the end: that a
posted text cannot be read, that the run's controls do not follow a press, the empty brackets, the board's
eight screens, and the places where the key says other than the pages.

### Not tested in the second part

- The change of the yes on the Text page, by a critic: not in this part.
- What a pointer shows, use by the keyboard alone, other window sizes, another browser.
- Whether a pause or a stop reaches Claude while a run is going: nobody answers on the desk of a visit.
- The scores over all the real pages with these two pages in them: the second critic saw two pages only.
- One critic is one reading.

## Mended after the round (2027-01-02; no critic has seen any of this)

The owner's yes of 2027-01-02, 06:42 covered mending the faults: what is wrong and can be mended without
changing what a page is for. Each is listed with what the page says now and the case that fails without the
mend. The pictures before and after are in `docs/screens/README.md`, under "Mended after the critic's round".
Nothing marked "for the owner" or "polish" is built.

| Point | What was wrong | What the page says now | The case that fails without it |
|---|---|---|---|
| 2 | Five things looked pressable and did nothing | Plain grey words that end in "· sketched, not built"; the decision numbers under "More on this" are plain numbers with that line; Evidence says it once above its table, not in every row | `tests/web/test_opening.py`, "what is not built says so in words and invites no press" |
| 3, 27 | The Summary ran two counts together, and said "every point was tested" while a point on a statement was open | "Other models looked at statements 40 times and raised 10 points; every one is answered. They looked at the text 4 times and raised 20 points; every one of those was tested." With a point open on a statement the first sentence ends "1 point not answered yet", and the second still speaks of the text's points alone. The browser test found that the first wording of this mend left "every point was tested" standing beside the open point; "of those" was added for it | `tests/views/test_summary.py`; over the example of an open point, `tests/e2e/test_links.py` |
| 4 | After sending, the bar said 8 and the page 9 | One count, the bar's: "8 · 1 answered" | `tests/views/test_for_you_page.py`, "the page and the bar count the questions that wait in one way" |
| 6 | Nothing said what grey means in the side bar | The side bar ends with "Grey: sketched, not built." | `tests/web/test_opening.py`, the same case as point 2 |
| 7 | "Key" in the bar and "Marks and words" in the side bar were one page | "Key: marks and words" in the side bar and as the page's heading; the bar keeps the short "Key" | `tests/web/test_pages.py`, "the key has one name" |
| 13 | L1 to L7 were not explained; a third domain could not be pressed and nothing said why | Each level carries its name, read from the owner's manual as the page is made; under the domains: "A frame collision collides one domain or two. Take one out to choose another." | `tests/domain/test_explorations.py`, `tests/views/test_exploration.py` |
| 16 | On Ideas, "why it stands here" and "if it holds" often said the same | Claude's line on what is gained is written anew for eleven ideas, each from the idea's own statement and result in the record | None: these are Claude's words in the record, read by eye; `suite validate` holds |
| 17 | "Known already?" on one idea began mid-thought | Whole sentences, the same facts | None, as for 16 |
| 18 | The map's label had a line through it | The label stands left of the first statement it speaks of | `tests/views/test_idea_map.py` |
| 27 | A tile read "1 points still open" | "1 point still open" | `tests/views/test_summary.py` |
| 28 | With a failing check, the tile said "all up to date" and the card "1 check is not up to date" | Both count what is out of date in one way: a failing check is up to date, and the press to run what is out of date says there is nothing to run. "Run all again" stays | `tests/views/test_evidence.py` |
| 30 | A row read "aerodynamics ()" | "aerodynamics (step 15, in hand)"; a step that ended with no idea says "made nothing" | `tests/views/test_exploration.py` |
| 36 | The key said other than the pages | L1 to L7, as the pages write them; a check's sample is a name, as Evidence shows one; Claude runs a check again when it next works on the opening, and the press on Evidence asks for it sooner; the dashed mark lists what waits (the hub, a check, what you kept, your yes to a text) and says that a question put to you is violet; on the Text page an open point is "a point is open", as everywhere else | `tests/web/test_pages.py`, "the key says what the pages say"; `tests/views/test_text.py`, "an open point is called a point here" |
| 37 | The strip of two examples called a check "mk" | The name the page under it shows: "The family against brute force" | `tests/e2e/test_links.py`, "the examples of trouble say it in the words of their pages" |
| 39 | At hundreds: "6 candidates" over "Candidates · 5" | The figure says "5 to work on · 1 in a text", and the list is headed "Candidates to work on · 5" | `tests/views/test_ideas.py` |

**Not mended, and why.** Point 36 also named two names for one thing: Claude's plain words say "the lead's
measure", and the statements and checks, in their own words, say "the lead's yardstick". A statement's own
words cannot be changed without putting the looks at it out of date, and the text that waits rests on those
statements. The key now says that the two are one thing. The line "our earlier work is no domain" against
the Domain filter is part of point 14, which is the owner's.

**How the cases were written.** Each was seen to fail before its mend, with three exceptions that were
written in one step with their mend, and would fail on the old code only for want of a new name: the map's
label, the open point on the Text page, and the example's strip.
