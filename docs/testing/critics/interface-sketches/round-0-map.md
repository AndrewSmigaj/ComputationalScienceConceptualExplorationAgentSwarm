claude-opus-5-5

```json
{"critic": "map",
 "scores": {"A": 7, "B": 5, "C": 6, "D": 7, "E": 5, "F": 6},
 "tasks": {"1": "done", "2": "done", "3": "done", "4": "done", "5": "done", "6": "done", "7": "stalls", "8": "done"},
 "faults": [
  {"q": 1, "page": "lab.png", "what": "Named 'Critics and questions' under CHECKING, the page is in fact a ledger of tokens per yes and per model; the name suggests hub questions or checks."},
  {"q": 1, "page": "hub-question.png", "what": "The title 'A question on the hub' is generic; the question itself is only in the grey box, unlike the opening pages, whose title is the question."},
  {"q": 2, "page": "hub-board.png", "what": "The card '3,462 open questions nobody holds: these are the openings' gives 'opening' a second meaning beside the side bar's three Openings of ours."},
  {"q": 2, "page": "lab.png", "what": "'question' means a hub task kind, the problem we work on, and a prompt to another model ('67 questions')."},
  {"q": 2, "page": "attempts.png", "what": "Idea and attempt are the same 14 R-items under two names and three tabs ('Every idea from the lenses is an attempt')."},
  {"q": 2, "page": "statements.png", "what": "The 'Attacked?' column, the kanban's 'Attacked by a critic', the tab 'Feedback' and the side bar's 'Critics' all name one act (a look), and 'attack' is also one particular kind of look on lab.png."},
  {"q": 2, "page": "checks.png", "what": "The tab 'Checks and sources' means scripts and Lean, but the side-bar group 'CHECKING' holds only the questions to other models."},
  {"q": 2, "page": "hub-map.png", "what": "'a question in the library' means the hub's library of settled results while techniques.png calls our technique list 'The library', and side, direction and line of attack are three words with no stated difference."},
  {"q": 2, "page": "hub-board.png", "what": "'locked: needs tier 2', 'Level 3' and the 'POINTS' column are never explained."},
  {"q": 3, "page": "text.part1.png", "what": "Task 7 stalls: the statement references in the sentence table (S3 (a), S16 (a)) are not links, so the owner cannot open the basis of a sentence from the page where the yes is given, and the state before a yes is not drawn."},
  {"q": 4, "page": "lenses.png", "what": "'Yours to choose: the next step through the lenses, Run this next' contradicts the Summary's 'Next ... Nothing is needed from you' (which names R-4), and it is not counted in '1 needs your word'."},
  {"q": 4, "page": "index.png", "what": "The S17 look appears as a request with Yes/Not now under 'Needs your word' (tagged EXAMPLE) and again as a real item under 'Waiting, not urgent'; the header counts 1 while decisions.png counts 12 waiting."},
  {"q": 4, "page": "index.png", "what": "The 'Hub switched off' pill does not say whether the hub is down or the owner paused taking part; the banner on hub-board.png says paused by your decision."},
  {"q": 5, "page": "attempt.png", "what": "'Stop it' and 'Change its rank' do not say what becomes of the attempt's statements, or whether they act like the up/down arrows on ideas.png."},
  {"q": 5, "page": "lenses.png", "what": "'Choose another step...', 'Start run 2...' and '+ Add a lens' (this opening or all?) have no stated effect, nor do 'Not now' on index.png and 'Take my yes back' on text.part1.png."},
  {"q": 6, "page": "hub-map.png", "what": "The navy/slate/pale/beige ramp means kind of task on hub-board.png, availability on hub-map.png, and which model on index.png and lab.png."},
  {"q": 6, "page": "idea-map.png", "what": "Green means both 'checked' and the Aerodynamics lens, and amber means partly checked, waiting for the hub, hub switched off, EXAMPLE and the paused banner."},
  {"q": 6, "page": "feedback.png", "what": "The purple-topped 'yours' card marks pending decisions and also standing controls (Your notes here, Your lenses, Steer this attempt, Always yours on process.png)."},
  {"q": 7, "page": "idea-map.png", "what": "The lens-to-idea curves cross into a tangle that the ranked list's lens column states faster, and the 'Ideas by lens' bars repeat counts already printed in the lens boxes."},
  {"q": 8, "page": "feedback.png", "what": "The 'THE POINT' column does not say whether it holds the other model's words or Claude's summary of them."},
  {"q": 9, "page": "feedback.png", "what": "The tab's 'Feedback 63', the card '26 looks by critics', '10 points from 35 looks', and the Summary's '26 looks, 28 points' and '35 looks' do not reconcile, and no basis is given for any of them."},
  {"q": 9, "page": "ideas.png", "what": "'cost: small / medium / large' has no unit (tokens? time?)."},
  {"q": 10, "page": "lenses.png", "what": "The 26-row operator grid is mostly dots, its 13 untried rows in grey, and it pushes the run log about 1,700 px down the page."},
  {"q": 11, "page": "process.png", "what": "The chip 'the monotone-formula text waits here' and every step lead nowhere; likewise techniques.png has no 'where we used it' column or link back, decisions.png's 12 waiting items have no control or link, and lab.png's yes names do not link to their Allowed once rows."},
  {"q": 12, "page": "hub-board.png", "what": "The right panel's heading 'The question picked on the left' wraps beside its id; many cells (ideas.png Known already?, index.png Waiting not urgent, feedback.png points) are cut mid-word with no visible way to read the rest; R-6's statement chips on ideas.png stack unevenly."}
 ],
 "top3": [
  "Names collide: 'opening', 'question', 'checks/CHECKING', 'library' and 'map' each mean two things, while idea/attempt, look/attack/feedback and fresh/up to date name one thing twice; the side bar and the tabs inherit these collisions.",
  "What waits for the owner is said in nine ways and counted twice (1 in the header, 12 on Decisions); the purple 'yours' card marks both pending decisions and standing controls; the Lenses tab offers a pending choice that the Summary says does not exist.",
  "Nine tabs, three of them views of the same 14 ideas (Ideas, Map, Attempts), with feedback spread over six places and the text's own looks missing from Feedback; six pages have no links onward, so Texts, Process, Techniques and Decisions are dead ends."
 ]}
```

## 1. One name, two things; one thing, two names
The vocabulary is the weakest part of the organisation, and the side bar and the tabs carry its faults.
- **opening**: in the side bar, our three pieces of work; on hub-board.png, "3,462 open questions nobody holds: these are the openings"; on hub-map.png, "a second kind of opening".
- **question**: a kind of hub task ("Kind: question", 3,462), the problem we work on ("A question on the hub"), and a prompt to another model ("67 questions"; the side bar's "Critics and questions").
- **idea = attempt**: attempts.png says so outright. The same 14 R-items fill Ideas, Map and Attempts. Clicking R-6 on Ideas lands on a page whose tab and breadcrumb say Attempts, while its body says "rank 3 of 14" and "Why it ranks here".
- **look / attack / feedback / critic**: one act under four words (statements.png "Attacked?", the kanban's "Attacked by a critic", the tab "Feedback", the side bar's "Critics"), and "attack" is also one of the five kinds of look on lab.png.
- **checks**: the tab "Checks and sources" holds scripts and Lean; the side-bar group CHECKING holds only the ledger of questions to other models. A newcomer looking for the checks opens the wrong place.
- Also: **library**, **map**, **open** (open tasks, open objections, a yes not yet used), **fresh / up to date**, **Worked out / Worked out by hand**, **side / direction / line of attack**, and **"switched off"** (the pill) against **"paused by your decision"** (the board's banner). In running text, raw hub ids (b8327bb1efd7) stand in for names.

## 2. What waits for you is told nine ways and counted twice
The header and Today say "1 needs your word"; decisions.png says "Waiting for you · 12" and has a tab "Waiting · 12"; Today also has "Waiting, not urgent", with 4 shown. The labels vary: Needs your word, Yours to decide, Yours to choose, Yours to do, Yours, Always yours, Waiting for you. The purple-topped card looks the same everywhere, but it marks pending decisions and also standing controls (Your notes, Your lenses, Steer this attempt, and the reference list Always yours on process.png), so the strongest mark no longer means "act now". Worse, lenses.png offers "Yours to choose ... Run this next" (collide machine learning with aerodynamics), while opening.png's Next says "Nothing is needed from you" and names R-4. One opening has two next steps, and the lens choice is not in the count.

## 3. Too many tabs, and feedback in six places
An opening has nine tabs: Summary, Lenses, Ideas, Map, Attempts, Statements, Checks and sources, Feedback, Texts. Three of them show the same 14 items, and ideas.png has its own Ranked list | Map switch that repeats the Map tab. The operator grid on the Lenses tab repeats lenses-operators.png, since only one opening is recorded in that form. Feedback appears on the Summary, Feedback, attempt, statement, Texts and lab pages. The text's 20 points from the asker and reader looks are on Texts only, not on Feedback, and Feedback's own counts do not reconcile.

## 4. Dead ends
According to walk.txt, the text, feedback, process, techniques, lab and decisions pages have no links of their own. On text.part1.png the owner cannot open the statement behind a sentence ("S3 (a)") on the page where the yes is given, so task 7 stalls there. On process.png the chip "the monotone-formula text waits here" leads nowhere. techniques.png promises "where we used it" but has no such column and no link back to R-6. decisions.png lists 12 waiting items with no control and no link, and the D-numbers quoted on other pages are not links. After "Hand this to Claude" (hub-question.png), nothing says where the new opening will appear.

## 5. Side bar
Six headings over ten entries; CHECKING and THE RECORD hold one entry each. "Board" and "+ Find a new problem" are two names for one page. The openings with their status lines work well.

## Colour
The navy/slate/pale/beige ramp means kind of task (hub-board.png), availability (hub-map.png) and which model (index.png, lab.png). Amber means partly checked, waiting for the hub, hub switched off, EXAMPLE, and the paused banner. Green is both "checked" and the Aerodynamics lens, and the two meet on idea-map.png.

## Keep
The header pills on every page; the opening's header with its lenses and status; the "From the hub: other people's words" boxes; the you / Claude / another model marks on the process steps; Today's split into what needs you, what moves without you, and the openings; the text page's Ready-when list and its sentence table; the trust words defined on process.png; the breadcrumbs.

## Missing
One queue of what waits. A list of texts across all openings. One place for notes and Claude's replies: "Note to Claude" is on five pages with two different promises, answered "in the conversation" on one and "answered here" on another. Definitions of opening, tier, points, cost and an idea's standing. The state of a text before a yes. A link from an opening to where it stands in the process.

## Proposed grouping
Side bar:
- Waiting for you (n): the one queue, at the top of Today
- Openings: one entry per opening · + Start from the hub
- The hub: Board · Directions
- The method: Process · Lenses and operators · Techniques
- The record: Decisions · Asked of other models (now "Critics and questions")

Tabs of an opening (7): Summary · Lenses · Ideas (shown as ranked, map, or by stage) · Statements · Evidence (checks and sources) · Feedback (every look, the text's included) · Texts.

Words: "idea" only; "look", with "attack" kept for that one kind; "opening" for ours only ("unheld question" on the board); "up to date", not "fresh".

What I cannot judge from still pictures: whether the cut-off cells open out, and whether pointing at the map shows the reason for a rank.
