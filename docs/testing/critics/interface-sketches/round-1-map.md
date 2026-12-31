Opus 5.5

```json
{"critic": "map",
 "scores": {"A": 7, "B": 7, "C": 8, "D": 7, "E": 6, "F": 8},
 "tasks": {"1": "done", "2": "done", "3": "done", "4": "done", "5": "done",
           "6": "done", "7": "done", "8": "done", "9": "stalls"},
 "faults": {
   "1": "yes: When something is wrong (states.html) sits inside the opening's tab row with no tab lit, and mixes drawn examples with two real rows, so at first it reads as trouble in this opening now",
   "2": "yes: top bar 'The hub is switched off, on its side' (here 'side' means the hub's end, while the Board's filter 'Side: Not equal' means half of the question); 'looks' used as a noun; the link 'all checks' on a statement opens a tab called 'Evidence'; 'Claude's first read' (Board) and 'Claude's reading' (everywhere else); the lens tag 'Own'; Ideas, Ranked says ideas in a text or filed are 'not ranked', yet they carry ranks 3, 12 and 13",
   "3": "yes: task 9 stalls at sending: a note left on a document (top bar 'Not sent yet: 1 note') does not appear in For you's 'Yours to send' tray, the only place with a send button ('Copy for Claude')",
   "4": "yes: Documents marks 'The design of these pages' as 'waits for you', but For you has no item by that name (its question is 'What happens next with the interface?'); Lenses offers 'Run this next' and says 'Nobody is asking for it now', while Today's example rows show that same request as sent",
   "5": "yes: For you, 'Clear' (clears what?); top bar 'Note on this page' (where does the note go?); the 'Not sent yet' pill (does it open anything?); Decisions, 'Still needs your word: 10' (that it leads to For you is not said)",
   "6": "yes: 'checked' is both a stage (Ideas, How far each got: the 'Checked by machine' column holds R-1, whose statement S8 is only partly checked) and a trust word; a dashed outline is declared to mean 'waits' (When something is wrong), yet it also marks 'have not met on this opening' (Lenses), 'draft, in use' (Documents) and 'from memory' (Techniques); S1 and R-6 are filled violet with no stated meaning, while S3, S11 and S12 in the same text get only the ring",
   "7": "yes: Ideas, Where they came from: 11 of the 14 boxes hang straight off 'The question', so a 'started from' column in the ranked table would say the same; the five boxes cannot be read without the caption",
   "8": "no",
   "9": "yes: Directions says 461 lines, the Board's filter says 'Line: any of 462'; Evidence says 'nothing is cited from memory', while R-9 and R-13 on Ideas say 'cited from memory'; Feedback's five number cards carry no date",
   "10": "yes: Directions (every hub ask printed in full, about two screens); Feedback (the 'What became of it' column in paragraphs); Asked of other models (its first card is mostly empty)",
   "11": "yes: Techniques: entries do not open, and 'Where we used it' is plain text with no link to the opening or idea (from R-6 you can reach similarity-variable, but not back); opening-new's breadcrumb 'Openings' leads to no page",
   "12": "yes: Ideas, Ranked: R-13's 'CLAUDE'S READING' tag breaks over two lines; Process: the 'THE STEPS BEHIND IT' header runs into the card's right edge; opening-new: the side bar lights '+ Start one from the hub' and does not list the new opening that the page says it adds",
   "13": "yes: Feedback, two screens of paragraphs before its only control ('Note to Claude'); Ideas, Ranked, 11 rows of up to four paragraphs each"},
 "side_by_side": {
   "today": "present: the one question can be answered right on Today, with choices and a note; the earlier page sent you elsewhere ('Look at the sketches')",
   "ideas-ranked": "earlier: the same columns fitted on one short row per idea, so the whole list scanned in about a screen; the present one doubles each row with Claude's readings",
   "ideas-drawing": "present: it answers 'where did this come from' (the R-2, R-3, R-4 chain), which no table shows; the earlier drawing's crossing lens lines were hard to follow",
   "lenses": "present: untried operators fold into one line per level, each idea carries how far it got, and the 'You can' panel says what each button does",
   "hub-directions": "earlier: shortened asks kept it to one screen, and the 'Ours on this map' card answered where our work sits at a glance; the present page prints every ask in full",
   "text": "present: 'What this text asserts, and how we know' sums up by kind of support before the text, and the 20-point table is folded"},
 "top_three": [
   "One thing has many names, and one mark has many meanings: Board and '+ Start one from the hub' open the same page; leaving a note has six labels; 'checked' is both a stage and a trust word; dashed means waiting and also absent or draft; S1 and R-6 are filled violet with no stated meaning. Add one key to the marks, reachable from the top bar.",
   "Nothing says where notes and requests gather: notes can be left on almost every page, but the only tray and send button are on For you, and the tray does not show a note left on a document; no page lists all requests; helper agents such as the UI/UX critics have no page of their own.",
   "Dead ends and orphans: Techniques entries do not open or link back to where they were used; opening-new's breadcrumb 'Openings' leads nowhere, and its side bar does not show the new opening; When something is wrong sits in an opening's tab frame with no tab lit; the owner's word 'attempts' is in no tab."]}
```

## What works, and should stay

All 29 pages share one frame:
- a side bar and a breadcrumb;
- a top bar that always shows the hub's state and the For you count;
- on an opening's pages, a header with its status pill over seven tabs with counts.

The side bar now follows the owner's day: Today, For you, the openings, then the hub, the method and the record.

The earlier Map and Attempts tabs are now three views inside Ideas (Ranked, Where they came from, How far each got). That cut nine tabs to seven without losing anything.

Most links run both ways: Process's "where it shows", the decision page's "Named by" and "Where it shows on these pages", and the hub reply's "Where the reply also shows".

The counts agree across pages:
- 1 now plus 9 when you like matches Decisions' "Still needs your word: 10".
- The Board's 10,241 tasks break down exactly.
- The Directions bars add up to 25,627.

Trust and honesty (F) is the strongest score:
- marks for who acts at each step (you, Claude, another model);
- "You can" kept apart from "Waiting for you";
- a line beside nearly every button saying what it does;
- hub text boxed as another account's words.

Documents and the one-document page answer the owner's complaint best:
- one line per document;
- folded sections whose first line says what is inside ("a table of 9 rows");
- "In short" in three lines;
- a note beside each part.

That pattern should spread to other pages.

## Names

Several things have more than one name, or one name means more than one thing:
- **Board** is in the side bar twice, as "Board" and "+ Start one from the hub". Which one lights up depends on how you got there.
- **Leaving a note** has six labels: Note on this page, Note to Claude, Note on this part, Note on the whole document, Leave a note on this decision, and Disagree or add a note.
- **"Checked"** is both a stage and a trust word. On How far each got, the "Checked by machine" column holds R-1, whose statement is only partly checked. The page explains this ("a column is a stage, not a verdict"), but the word should not need explaining.
- **The dashed outline** is said to mean "waits" on When something is wrong. It also marks "have not met on this opening", "draft, in use" and "from memory".
- **Violet fill** on S1 and R-6 has no stated meaning; other statements in the same text get only a ring. It looks like the sketch's "has a page" marker showing through as part of the product.
- **"Side"**: the top bar's "The hub is switched off, on its side" uses it for the hub's end. The Board uses "Side: Not equal" for half of the question.
- **"All checks"** opens a tab called Evidence.
- **"Attempts"**, the owner's own word, is in no tab. It appears only in the subtitle of How far each got.
- **Ranks**: ideas in a text or filed are called "not ranked" but keep ranks 3, 12 and 13, so the work list counts 1, 2, 4.

## Where a task stalls

**Task 9 stalls at sending.** Notes can be left on almost every page, but the only tray and the only send button ("Copy for Claude") are on For you. The document page's top bar says "Not sent yet: 1 note", yet For you's "Yours to send" shows no document note. Nothing says it is all one tray.

Fix: make the "Not sent yet" pill open the same tray from any page, and list every note in it with the page it came from.

**Task 1 works, but its last page contradicts itself.** "Hand this to Claude" says the opening "appears in the side bar", but the side bar on opening-new does not show it. Its breadcrumb "Openings" points to a page that does not exist.

**Task 6 can be done**, but only under the name "How far each got".

## Dead ends and orphans

- **Techniques is a dead end.** Entries do not open, and "Where we used it" is plain text. You can get from R-6 to similarity-variable, but not back.
- **When something is wrong** sits in an opening's tab frame with no tab lit and has no links of its own. It is a gallery of how trouble looks, and belongs with Process or with a key to the marks.

## What is missing altogether

- **A home for requests.** Today shows three example rows, and an opening page and an idea page show their own, but no page lists them all. The Lenses page shows nothing pending at its "Run this next" button.
- **A home for helper agents.** The UI/UX critics appear in Lately and in Decisions' "Still open". Asked of other models does not list them, and says "every yes you gave is used".
- **One key to the marks**, reachable from the top bar: the five boxes, the trust colours, the ring, the dashed outline, the violet fill, and the R-, S- and D- names. Today that key is spread across Process, Statements and captions.

## Facts that disagree

- Directions counts 461 lines; the Board's filter says 462.
- Evidence says "nothing is cited from memory", while R-9 and R-13 on Ideas say "cited from memory".
- Documents lists "The design of these pages" as waiting for you, while For you asks the same thing under another name.

These are small, but a reader who trusts the counts will notice them.

## Walls of text that remain

- **Feedback:** two screens of "what became of it" paragraphs before its only control.
- **Ideas, Ranked:** up to four paragraphs per row.
- **Directions:** every hub ask printed in full.

The folding used on the document page (a first line that says what is inside, opened for the rest) would suit all three.
