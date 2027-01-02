Claude Opus 5.5 (claude-opus-5-5)

**This run was stopped early.** The command broke twice in a row, with an error that was not `NOT DONE`: pressing an idea box on the Ideas map gave `RuntimeError: the page's script failed: Uncaught`. Following the brief, I stopped there and wrote up what I had. So three things were never reached: the Ideas "Attempts" view, the Key ("Marks and words") and all seven EXAMPLES states. Separately, my own side's permission check blocked one press, "Take my yes back" on the Text page. The page did not refuse it; the press never reached the page. So the second half of goal e could not be tried.

```json
{"model": "claude-opus-5-5", "pages": 11, "parts": 137,
 "understand": {"at once": 83, "with effort": 49, "not understood": 5},
 "use": {"as expected": 71, "works but surprised me": 6, "cannot tell what it would do": 7, "cannot be used": 8, "nothing to use": 44},
 "worth": {"needed": 48, "useful": 76, "in the way": 6, "something is missing here": 7},
 "scores": {"understanding": 6, "use": 6, "worth": 7},
 "goals": {"a": "done", "b": "done", "c": "done", "d": "done", "e": "cannot", "f": "done"},
 "for_you": "done",
 "examples": {"first day": "not judged", "run going": "not judged", "posted": "not judged", "point open": "not judged", "check out of date": "not judged", "check fails": "not judged", "hundreds": "not judged"},
 "presses": 32, "not_done": 1,
 "blocked": ["e: 'Take my yes back' was blocked by the visitor's own permission check, not by the page; the note half of e was done", "the Ideas map: pressing an idea box broke the command twice; the run stopped there, so Attempts, Key and EXAMPLES are not judged"],
 "top": [
  "One press below the Summary, the pages fill with coined codes and marks the owner has to guess: R-4, S7, D30, L1–L7, hashes (b8327bb1efd7, c623696b0fb7), script paths (merges.py, reviews.json), 'hand-in trial', 'lab item L-13', 'the look scope', and the marks ◌, †, five-square bars and rings. Statement numbers often appear with no name; on Evidence the name shows only when the pointer rests on the number.",
  "Many things look pressable and are not: the D-number badges under 'More on this', 'its file and its last output' on every check, 'the steps behind each stage', 'This page as it stood when you were asked' and 'Your library: Domains'.",
  "Counts disagree. The Summary says other models 'raised 20 points on the text', and the tile beside it says '10 points raised'. The 20 come from four looks at the text; the 10 come from 40 looks at statements. After sending, the top bar said '8 when you like' while For you still said 'When you like · 9'.",
  "The one question 'asked for now' on For you cannot be answered from the page. It asks whether 49 differences from the sketches may stay, shows none of them, and points to a file path (docs/screens/README.md).",
  "The best parts answer the owner at once and should set the pattern for the rest: the Summary's 'Next' card (waiting / yours / after that, and who acts), the eight stages, For you's one-question cards with Claude's pick, its reason and its token cost, the 'Not sent · send' reminder in the top bar on every page, and the Text page's 'Ready when 9 of 10', 'In plain words' and 'How we know it, in short'."
 ]}
```

Marks used below: U = understand, Use, W = worth. "(not pressed)" means I judged from the words shown.

## 3. The real pages, part by part

### The frame (judged once, on For you)

| Part | U | Use | W | What to change |
|---|---|---|---|---|
| Side bar head "Research suite · P ≠ NP · the hub 'pnp'" | at once | nothing to use | useful | |
| Grey side-bar entries (Today, Board, Directions, Process, Exploration techniques, Domains, Known techniques, Decisions, Documents, Asked of other models) | with effort: nothing says they are not built | cannot be used | in the way | mark them "not built yet", or fold them away |
| For you, with its count badge | at once | as expected | needed | |
| Openings, each with a status line | at once | as expected | needed | the side bar's title is shorter than the page's title; say which is the real one |
| "Marks and words" | with effort: it is the same page as "Key" under another name | cannot tell what it would do (not pressed) | useful | one name |
| Breadcrumb | at once | as expected (not pressed) | useful | |
| "◌ The hub is switched off · 1 text waits ›" | with effort: the ◌ mark | as expected (not pressed) | useful | say once what ◌ means |
| Key | at once | as expected (not pressed) | useful | |
| "✎ Note on this page" | at once | as expected (not pressed) | useful | |
| "For you: 1 now · 9 when you like" | at once | works but surprised me: it said 8 after sending while the page said 9 | needed | one count everywhere |
| "◌ Not sent: 1 answer, 2 notes · send" (shows up once something is kept) | at once | as expected | needed | keep it |
| Opening header and its tabs | at once | as expected | needed | |

### For you

| Part | U | Use | W | What to change |
|---|---|---|---|---|
| Title and intro | at once | nothing to use | useful | |
| "On this page" jump links with counts | at once | works but surprised me: "When you like · 9" stayed at 9 after one was sent | useful | update the counts |
| Asked for now: "Do the built pages stay as they are where they differ from the sketches?" | with effort | cannot tell what it would do: I would be approving 49 changes I cannot see | something is missing here: the 49 changes | show them, or link to a page of them side by side; no file paths |
| Its two choices, with "Claude would pick this" and a reason | at once | as expected | needed | |
| "Note, if you like" with "Keep note" | at once | as expected | useful | |
| "More on this D30 D27" | not understood | cannot be used: they look like links and do nothing | in the way | the decision's title, as a link |
| The folded "When you like" cards: tag, state, question, Claude's pick | at once | as expected | needed | |
| Category tags (OTHER MODELS, THE HUB, …) | at once | nothing to use | useful | |
| The C and Y round marks | with effort | nothing to use | useful | a word beside the mark the first time |
| The S17 card, opened: context, choices, "about 10,000 tokens" | at once | as expected: answered it | needed | the line about when a yes "counts" is hard going |
| "Send what is kept (N)" inside a card | at once | as expected (not pressed) | useful | |
| Claude decided these · 4 | with effort: "lifts your stop … counts for Claude only from your next message", "the tenth condition" | as expected (not pressed) | useful | plainer words |
| Comes up later · 2 | with effort: (D23), (D13) | nothing to use | useful | |
| Approved, not yet done · 1 | at once | as expected | useful | |
| Sent to Claude, with "Take it back" | at once | works but surprised me: the note I took back vanished instead of coming back to me to change; the card for its question showed no trace of the sent note; each row gives the sent time twice | needed | return a taken-back item to "Yours to send"; show the time once |
| Yours to send: the list, Remove, Send to Claude, Take Claude's pick for the rest, Clear all | at once | as expected: sent three | needed | say how many questions "Take Claude's pick for the rest" would answer |

### Summary

| Part | U | Use | W | What to change |
|---|---|---|---|---|
| "Where this opening stands" | at once | nothing to use | useful | |
| What it found so far, with "How far to trust it" | with effort: the numbers 3.97, 3.42, 2.71 and "noise turned over"; "raised 20 points on the text" sits beside looks at statements | nothing to use | needed | separate the two kinds of look, and agree with the tiles |
| The "CLAUDE'S READING" label (on every page) | with effort: a coined label | nothing to use | useful | explain it once: "Claude's words, not the record" |
| "the text, line by line" | at once | as expected | useful | |
| Eight stages, picking to hub | at once | cannot be used: "the steps behind each stage" is underlined and does not press | needed | make it a link, or plain text |
| Next: waiting / yours, any time / after that, with who acts | at once | as expected: led straight to the question on Exploration | needed | keep it as it is |
| Lately on this opening | with effort: "by another model", "colleague", "critic" used with no definition | as expected (not pressed) | useful | |
| Four tiles: 14 ideas, 17 statements with bar, 16 of 16 checks, 0 points open | with effort: "by hand", "Lean", "critic" and "colleague"; "10 points raised" against the 20 above | as expected (not pressed) | useful | |
| To work on next, first 3 | with effort: the R-codes | as expected | needed | |
| "all 14 ideas …" | at once | as expected | useful | |
| The question, as the hub put it | with effort: Claude's reading is plain, the hub's own words are notation | nothing to use | useful | |
| Your requests on this opening | at once | nothing to use | useful | |

### Exploration

| Part | U | Use | W | What to change |
|---|---|---|---|---|
| Intro and "Yours on this page" line | at once | as expected | useful | |
| "Run 1 · 29 Dec" | at once | nothing to use | useful | |
| Funnel tiles 14 › 12 › 12 › 7 › 1 | with effort: "kept after filtering" and "candidates" are both 12 | as expected (not pressed) | useful | |
| Second row: 3 deep, 2 of 14, 5 of 6, 13 of 26 | with effort | nothing to use | useful | |
| "What is tried next on this opening?" with five choices, each with its cost in steps | at once | works but surprised me: "Steps of my choice" looks greyed out, and the answer gets set by building a step | needed | show that it becomes chosen once a step is added |
| "More on this D13 D28 D29" | not understood | cannot be used | in the way | titles, as links |
| "Chosen:" strip with × | at once | as expected: × took the step out and the question went back to "not answered" | needed | |
| Build a step, 1: Start from, with Set | at once | as expected | useful | |
| Build a step, 2: Techniques in rows L1–L7 | with effort: L1–L7 are never explained | works but surprised me: every press reloads and jumps to the builder; "Frame Collision" looks chosen before it is | needed | explain the levels; no jump; no pre-highlight |
| Build a step, 3: Domains to collide | at once | works but surprised me: after two domains are chosen, the third stops being pressable and nothing says why | needed | "two at most" |
| "This step: …" and "Add this step" | at once | as expected | needed | |
| The search so far: the tree | with effort: †, the italic chips, "Earlier / Our earlier work" shown as a domain, the five-square bars | as expected ("Start a step here" not pressed) | useful | |
| "Reading a line" legend | with effort | nothing to use | useful | |
| What is untried, domains: the matrix with + | with effort: the diagonal means "alone" | as expected: + turned into "✓ chosen" | needed | |
| Started from an idea already found | with effort | as expected (not pressed) | useful | |
| "Your library: Domains" | at once | cannot be used: styled like a link, does nothing | something is missing here | a link, or plain words |
| Fold: What is untried, the techniques | at once | as expected (not opened) | useful | |
| Fold: Run 1, step by step | at once | as expected (not opened) | useful | |

### Ideas, the ranked list

| Part | U | Use | W | What to change |
|---|---|---|---|---|
| Intro | at once | nothing to use | useful | |
| Funnel tiles (the same as on Exploration) | with effort | as expected (not pressed) | useful | |
| Ranked / Map / Attempts | at once | as expected | needed | |
| Filters and search | at once | as expected (not tried) | useful | |
| Column heads with "CLAUDE'S READING" and "THE GAIN IS CLAUDE'S READING" | with effort | nothing to use | useful | |
| The idea cell: R-code, title, reading, where it came from | with effort: "question lead", the hash 2c6171e2534c, M_k, Lean | as expected | needed | no hashes |
| Why it stands here / If it holds | with effort: the two often say the same thing twice (R-5, R-1) | nothing to use | useful | merge them when they repeat |
| The next check, and its cost | with effort | nothing to use | needed | |
| How far it got, with its S-links | with effort: the five-square bar, S-numbers with no names | as expected | useful | |
| ▲ ▼ to reorder | at once | as expected (not pressed) | needed | |
| Footnote on the order | at once | nothing to use | useful | |
| Candidates in a text | with effort: the ring | as expected | useful | |
| Set aside, with "Bring back" and "Start a step from it" | at once | as expected (not pressed) | useful | |

### Ideas, the map

| Part | U | Use | W | What to change |
|---|---|---|---|---|
| Intro and trust legend | at once | nothing to use | useful | |
| "Borrowed from" blocks ("3 alone", "not a domain") | with effort | nothing to use | useful | |
| Idea boxes (buttons) | at once | cannot tell what it would do: pressing one broke the command twice | needed | |
| Statement boxes (only S-numbers) | with effort | cannot tell (not pressed) | something is missing here: names | |
| The lines | at once | nothing to use | useful | the label "from no idea of the run" has a line through it |
| The text box | at once | cannot tell (not pressed) | useful | |

### One idea (R-4)

| Part | U | Use | W | What to change |
|---|---|---|---|---|
| Title, Claude's reading, its title in the record | at once | nothing to use | useful | |
| Where it came from, and "picture borrowed: gene duplication …" | at once | as expected | needed | keep it: it makes the frame collision concrete |
| "looked at" and "a candidate, 1 of 11 to work on" | at once | nothing to use | needed | |
| The attempt, stage by stage, with its link to the log | at once | as expected (not pressed) | needed | |
| Its statements | at once | as expected | needed | |
| Feedback on this idea | with effort: "as a colleague", "of an earlier wording", "hand-in trial", script paths | as expected: "more" opened | useful | |
| Fold: The idea, as recorded | with effort: parts (a) (b) (c) are never labelled there; script names | as expected | useful | |
| Steer this idea: note, or Stop it with a reason | at once | as expected: opened, not done | needed | |
| Your requests on this idea | at once | nothing to use | useful | |
| Side card: why, if it holds, next check, cost, known already? | with effort: the "Known already?" sentence is garbled | nothing to use | needed | |
| All the ideas of this opening | at once | as expected | useful | |

### Statements

| Part | U | Use | W | What to change |
|---|---|---|---|---|
| Intro | at once | nothing to use | useful | |
| How far the statements are trusted: bar, and "What each word means" | at once | as expected (link not pressed) | needed | |
| The text that waits rests on these | at once | as expected | needed | |
| Filters | at once | as expected (not tried) | useful | |
| "17 statements", "how a statement looks when something is wrong", the Checks line | at once | cannot tell what it would do: does the link leave for the example project? | useful | say where it goes |
| Statement column | with effort: mathematics | as expected | needed | |
| How far trusted, and what holds it | at once | nothing to use | needed | |
| Looked at by another model? | at once | nothing to use | useful | |
| Known already? | with effort: "stated on the hub", "known, with the source opened" and "not looked up yet" | nothing to use | useful | |
| From the idea | at once | as expected | useful | |

### One statement (S3)

| Part | U | Use | W | What to change |
|---|---|---|---|---|
| Title, Claude's reading, "answers child b8327bb1efd7" | with effort: the hash | nothing to use | useful | no hash |
| The row of marks: ring, partly checked, checks up to date, looked at, known already, from R-6 | at once | as expected | needed | the best answer to "how far can I trust it" |
| The statement, as recorded | not understood: a block of notation | nothing to use | in the way, as the first big block | fold it under the plain reading |
| The proof in numbered steps, with a note on each | not understood | as expected (notes not pressed) | useful | |
| What holds it, part by part, with links to the checks | with effort: the parts (a) (b) (c) live in the notation | as expected | needed | name the parts in words |
| "As it was typed by hand where the statement was written down …" | with effort | nothing to use | in the way | |
| Its checks | at once | as expected | needed | |
| Who looked: 8 looks, 0 points open | with effort: "lab item L-13", "the look 'scope'" | as expected | useful | |

### Evidence

| Part | U | Use | W | What to change |
|---|---|---|---|---|
| Intro | at once | nothing to use | useful | |
| Tiles: 16 of 16, all up to date, 44 min, 6 sources | at once | nothing to use | needed | |
| Run the checks again (the greyed press gives its reason) | at once | as expected (not pressed) | useful | keep the reason on the grey press |
| Check name with "its file and its last output" | with effort | cannot be used: looks like a link, does nothing | something is missing here | make it open, or leave it out |
| Kind: Lean or script | with effort: Lean | nothing to use | useful | |
| What it settles | with effort | nothing to use | useful | |
| Statements it supports: S-numbers | with effort: "Point at a statement's number to see its name"; I cannot hover | as expected | something is missing here: names | show the names |
| Last run / took | at once | nothing to use | useful | |
| "how a failing or out-of-date check looks" | at once | cannot tell what it would do | useful | |
| Sources opened | at once | as expected | needed | |

### Feedback

| Part | U | Use | W | What to change |
|---|---|---|---|---|
| Intro | at once | nothing to use | useful | |
| Tiles: 40 looks (critic and colleague explained), 10, 20, 28 ("their agreement never raises trust"), 0 | at once | nothing to use | needed | reuse these definitions on the Summary |
| On statements / On the text / Colleagues / The hub / Yours | at once | as expected | useful | |
| Points raised on statements | with effort: "It stood against the earlier wording", "hand-in trial", "sibling c623696b0fb7", script paths | as expected: "more" opened | needed | plainer verdict words |
| Points raised on the text (asker / reader) | with effort: "19 of the 20 tested were right; the other says 'When tested' under it" | as expected | needed | |
| Fold: Looks that found nothing | at once | as expected (not opened) | useful | |
| From you, add a note | at once | as expected (not pressed) | useful | |
| From the hub | at once | nothing to use | useful | |
| Colleague round "round-1" | with effort: rows show "known result 4 of 5" and Claude's answer, but not the suggestion; "opus-5-5/try/1", "reviews.json" | as expected | something is missing here: the suggestion itself | the suggestion's first line in the row |

### Text

| Part | U | Use | W | What to change |
|---|---|---|---|---|
| Intro | at once | nothing to use | useful | |
| Texts of this opening | at once | as expected (not pressed) | useful | |
| Ready when, 9 of 10 | at once | nothing to use | needed | keep it |
| What it answers (the same as on the Summary) | with effort | nothing to use | useful | |
| Your yes stands: three choices and a note | at once | not judged: the press of "Take my yes back" was blocked on my side | needed | |
| "More on this D21 D19" | not understood | cannot be used | in the way | |
| "This page as it stood when you were asked" | with effort | cannot be used: underlined, does not press | something is missing here | |
| What it says, in plain words | at once | nothing to use | needed | keep it |
| How we know it, in short, with line links | at once: "Lean" is the one word with effort | as expected | needed | |
| The text, line by line: the text, how we know it, what holds it, a note on each line | with effort: the text is the hub's notation | as expected: note kept on line 5 | needed | |
| Fold: The text in one block | at once | as expected | useful | |
| Fold: What the looks at this text found | with effort | as expected | useful | |

## 4. The six things, and g

- **a. Where it stands, what next, who acts: done.** I pressed the opening in the side bar and landed on its Summary. The eight stages, "Next" (waiting for the hub / yours, any time / after that Claude works) and "Nothing is needed from you" answered all three at once.
- **b. Choose the next step, add it, take it out: done.** From the Summary's "What is tried next in the search" I reached the question on Exploration. In "Build a step of your own" I pressed Frame Collision; the domains appeared, as the line under 2 says they will. I pressed Machine learning, then Aerodynamics, then "Add this step". The question became "answered · not sent", the top bar showed "Not sent: 1 answer", and the + in the domain matrix turned into "✓ chosen". The × on "Chosen:" took the step out, and everything went back. Surprises: every pill press reloads the page and jumps to the builder; "Steps of my choice" looks greyed out; Biology stopped being pressable after two domains were chosen, and nothing said why.
- **c. The first idea, why, where from, what became of it: done.** The Summary's "To work on next" and the Ideas list both put R-4 "Reading a variable twice" first. Its page gives the reason ("Why it stands here"), where it came from (step 4, from R-3, Frame Collision with biology then Discord Injection, "picture borrowed: gene duplication"), and what became of it (stage line: looked at; statement S7, partly checked; in no text).
- **d. How far one statement can be trusted, and on what: done.** Statements tab, then S3. The row of marks (partly checked, checks up to date, looked at, no point open) and "What holds it" (by hand: the whole; a script: some steps, and some examples only) answer it. Working out which parts (a), (b) and (c) refer to takes the notation above it.
- **e. A note on one sentence, change my mind about the yes, let it stand again: cannot, and not because of the page.** Text tab, line 5, "✎ Note on this line": I wrote "A critic's try: …" and pressed Keep note. It showed under the line as "Your note · not sent", and the top bar showed "Not sent: 1 note". My own side's permission check then blocked the press of "Take my yes back", so I could not try the change of mind or "My yes stands" again. The card's words say plainly what each choice would do and that it acts at once, without being sent.
- **f. What others said and what was done: done.** The Feedback tab. The tiles define critic and colleague. The points on statements and on the text each carry "What became of it" / "What changed in the text". The colleague round hides the suggestions themselves behind "more".
- **g. On For you: done.** I opened "Should another model look at statement S17 now?" and chose "Not now". I opened "What is the suite called?" and kept a note in it. I pressed "Send to Claude", which sent those two plus my note from the Text page (three in all). Then I pressed "Take it back" on the suite-name note. The one `NOT DONE` came from my numbers: opening a card added a "Send what is kept" link inside it and shifted the numbers below. A person would not meet that. The surprise was that the note I took back disappeared altogether, instead of coming back to me to change.

## 5. The seven states

None of the seven states was judged: the run stopped before I reached EXAMPLES.

## 6. What is good and should be kept

- The Summary's "Next" card, and the stage lines on the Summary and on an idea.
- For you: one question per card, Claude's pick with its reason, costs in tokens or steps, a tray of kept answers, the "Not sent · send" reminder on every page, and a sent list with take-back.
- The Text page's "Ready when", "What it says, in plain words" and "How we know it, in short", and a yes card that says exactly what each choice does.
- "Picture borrowed: …" on an idea.
- Trust words that are "worked out from the checks; nobody types it", and the Feedback tiles' line "their agreement never raises trust".
- A greyed press that gives its reason ("Nothing is out of date, so there is nothing to run").
- The untried-domain matrix, with + turning into "✓ chosen".

## 7. What is missing altogether

- A way to see the 49 differences that For you asks about.
- Names beside statement and decision numbers wherever they appear, with no hovering needed.
- A link from a coined word or mark to its meaning, where it appears.
- In the colleague round, the suggestions themselves.
- Any sign, on a question's card, that a note on it was sent.

## 8. The ten changes that would help the owner most

1. Name every code where it is shown (S-numbers, D-numbers, L1–L7), and move hashes and script paths behind "more".
2. Make everything that looks pressable press, or restyle it: D-badges, "its file and its last output", "the steps behind each stage", "This page as it stood when you were asked", "Your library: Domains".
3. Make the counts agree: the Summary's 20 against 10 points, and For you's section count after sending.
4. Put the 49 differences (or a link to them, shown side by side) inside the question that asks about them.
5. Define critic, colleague, "Claude's reading", ◌, †, the five-square bar and the ring where they first appear. The Feedback tiles already show how.
6. On a statement page, put the plain reading and "What holds it" first, and fold the notation and the proof.
7. Step builder: no jump on each press, "Steps of my choice" shown as choosable, "two domains at most", and no pre-highlighted Frame Collision.
8. Colleague round: each row starts with the suggestion.
9. Ideas list: merge "why it stands here" and "if it holds" when they repeat.
10. "Take it back" returns the item to "Yours to send"; show the sent time once; give a count on "Take Claude's pick for the rest".

## 9. What I could not judge, and where the command differs from a person

- Not reached: Ideas "Attempts", the Key ("Marks and words"), and every EXAMPLES state. The run stopped after the command broke twice when pressing an idea box on the map. The error named the page's script, but I cannot tell whether the page or the tool failed.
- Not tried: taking my yes back, and letting it stand again. My own permission check blocked the press.
- Hover: statement names on Evidence, and what the underlined non-links might show. Keyboard-only use and window sizes could not be judged either.
- Whether sent notes are later "answered on this page".
- The command differs from a person in three ways:
  - Its numbers shift when a press adds a link; that caused my one `NOT DONE`.
  - Each run starts at a fresh address; a person would stay on the page.
  - Once, against the brief, I passed the command's printout through a filter to shorten it. That did not change what the page did.
