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
