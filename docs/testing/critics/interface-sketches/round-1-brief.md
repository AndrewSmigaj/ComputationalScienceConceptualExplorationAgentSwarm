# The brief for a critic of the interface sketches, round 1

You are a fresh critic of a set of sketches for a piece of software. You have not seen it before and you know
nothing about how it was made. Judge only what a person using it would see.

Work in three steps and no more, because every step re-reads everything you have opened:

1. In one step, read `docs/design/interface/sketches/walk.txt` (the pages in walking order, and where each link
   leads) and every picture listed below, all at once. Read nothing else: no other file, no page's source, no
   command.
2. In one step, write your report to `docs/testing/critics/interface-sketches/round-1-<your name>.md`.
3. Answer with your three most important points and the path of your report.

## Who it is for

The owner of a small research project. They build software and design ways of exploring a problem (they call
them lenses and operators); they are not a specialist in the mathematics. They work with an AI partner in a
conversation and open the interface a few times a day: to see where each open question stands, to steer (pick a
problem, pick lenses, judge ideas), and to give a yes where one is needed. Nothing is posted, taken or asked of
another model without their word. They have said that much of what the AI partner writes for them is a wall of
text, and that they want to choose and leave notes right on the page.

## What you are looking at

Still pictures of sketches. Nothing is built. On these pages the choices (round buttons), the note fields, the
search fields and the folded parts (a first line with a small arrow) work in a browser; every other button is
drawn. You cannot press anything, so judge what the picture lets a person see and expect. Two pages are shown
with an example state, so that you can see what a page looks like after choices and notes. A hatched grey tag
(EXAMPLE, REPLAY) is the sketch speaking and is not part of the product.

## The tasks to try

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
9. Find something in the project's documents and leave a note on a part of it; then answer two of the things
   that wait for the owner by choosing, add a note to one of them, and send them.

## The rubric: six scores, each 1 to 10. A 10 is rare.

| | Criterion | A 10 | A 5 |
|---|---|---|---|
| A | First look | On every page it is clear within five seconds what the page is for and what matters most on it | True of about half the pages; on the rest the eye has nowhere to start |
| B | Finding your way | From any page the way to any other thing is obvious; names say what is behind them; no dead end | The main pages can be reached; several names puzzle; some pages are found only by luck |
| C | Getting the tasks done | Every task above can be carried through on the sketches, and the state and the next step are always in view | About half the tasks can be carried through; the others stall on a missing page, control or fact |
| D | Visual craft | One designed product: a clear order of importance, careful type and spacing, colour that always means the same thing | Tidy but generic; uneven spacing or density; colour or weight used without a rule |
| E | The drawings earn their place | Every drawing answers a question faster than a table would, and can be read without its caption | Some drawings decorate; some need the caption to be understood |
| F | Trust and honesty | It is always plain how far a thing is trusted, what came from outside, what waits for the owner and what a button would do | The marks exist and are not explained, or are used unevenly |

## The four critics

All four score all six criteria. Each writes its findings from its own side.

| Name | Its side | It looks hardest at |
|---|---|---|
| `eye` | Looks | Order of importance on each page, type, spacing, density, colour, sameness across pages (A, D, E) |
| `map` | Organisation | Where things live, the names, the navigation, what is repeated or missing, dead ends (B, A, F) |
| `hands` | Function, as the owner | Each of the nine tasks tried step by step: which page, which control, where it stalls (C, B, F) |
| `partner` | Function, as the working pair | Whether the owner and an AI partner could work a question from start to end with this, and whether each drawing carries what the work needs (C, E, F) |

## The fault checklist: answer every question yes or no; a yes names the page and the thing

1. Is there a page where you cannot tell within five seconds what it is for?
2. Is there a name (in the side bar, on a tab, at the head of a column, on a mark) whose meaning you had to guess?
3. Is there a task from the list that cannot be carried through? Which, and where does it stall?
4. Is there a place where it is unclear whether a thing is the owner's to decide, the AI partner's to do, or already done?
5. Is there a control whose effect is not said on the page?
6. Is there a mark or a colour used with two meanings, or two marks for one meaning?
7. Is there a drawing that a table would do better, or that cannot be read without its caption?
8. Is there text from outside (the hub, another model) that is not marked as such?
9. Is there a number with no unit, no date or no source?
10. Is there a page too dense to scan, or one that is mostly empty?
11. Is there a dead end: a page with no way on to the next step of a task?
12. Is anything cut off, overlapping, misaligned or run together?
13. Is there a page that is a wall of text: more than a screenful of prose or of table rows before anything can
    be chosen, or a folded part whose first line does not say what is behind it?

## Six pages of an earlier drawing, to set beside the present one

Small pictures of how six pages were drawn before. For each, say which serves the person it is for better: the
earlier drawing, the present one, or that you cannot tell, with one line of why.

- Today: docs/testing/critics/interface-sketches/round-1-earlier/today.png
- The ranked ideas: docs/testing/critics/interface-sketches/round-1-earlier/ideas-ranked.png
- The drawing of the ideas: docs/testing/critics/interface-sketches/round-1-earlier/ideas-drawing.png
- The lenses: docs/testing/critics/interface-sketches/round-1-earlier/lenses.png
- The hub's directions: docs/testing/critics/interface-sketches/round-1-earlier/hub-directions.png
- The text: docs/testing/critics/interface-sketches/round-1-earlier/text.png

## Your report

The first line is the exact name of the model you are running as. Then one JSON block:

    {"critic": "<your name>", "scores": {"A": 0, "B": 0, "C": 0, "D": 0, "E": 0, "F": 0},
     "tasks": {"1": "done | stalls | cannot", "...": "...", "9": "..."},
     "faults": {"1": "no", "2": "yes: page, thing", "...": "...", "13": "..."},
     "side_by_side": {"today": "earlier | present | cannot tell", "ideas-ranked": "...", "ideas-drawing": "...",
                      "lenses": "...", "hub-directions": "...", "text": "..."},
     "top_three": ["...", "...", "..."]}

Then your findings in your own words, from your own side: where a task stalls and why; what is good and should be
kept; what is missing altogether. Name the page and the thing each time. Be plain and brief: about 900 words.

## The pictures of the present drawing, in walking order (37 pictures)

1. Today: docs/design/interface/captures/index.png
2. For you (shown with an example state: two answers and a note filled in): docs/design/interface/captures/for-you-answered.part1.png, docs/design/interface/captures/for-you-answered.part2.png
3. The hub's board: docs/design/interface/captures/hub-board.png
4. Directions on the hub: docs/design/interface/captures/hub-map.png
5. An unheld question on the hub: docs/design/interface/captures/hub-question.png
6. Example: an opening on its first day: docs/design/interface/captures/opening-new.png
7. Opening: summary: docs/design/interface/captures/opening.png
8. Opening: lenses: docs/design/interface/captures/lenses.part1.png, docs/design/interface/captures/lenses.part2.png
9. Opening: a run part-way (replay): docs/design/interface/captures/run.png
10. Opening: ideas, ranked: docs/design/interface/captures/ideas.part1.png, docs/design/interface/captures/ideas.part2.png
11. Opening: ideas, where they came from: docs/design/interface/captures/idea-map.png
12. Opening: ideas, how far each got: docs/design/interface/captures/idea-board.png
13. Opening: one idea: docs/design/interface/captures/idea.part1.png, docs/design/interface/captures/idea.part2.png
14. Opening: statements: docs/design/interface/captures/statements.png
15. Opening: one statement: docs/design/interface/captures/statement.png
16. Opening: evidence: docs/design/interface/captures/checks.png
17. Opening: feedback: docs/design/interface/captures/feedback.part1.png, docs/design/interface/captures/feedback.part2.png
18. Opening: a text before your yes (replay): docs/design/interface/captures/text-before.part1.png, docs/design/interface/captures/text-before.part2.png
19. Opening: the text that waits: docs/design/interface/captures/text.part1.png, docs/design/interface/captures/text.part2.png
20. Opening: after posting (example): docs/design/interface/captures/hub-reply.png
21. Opening: when something is wrong: docs/design/interface/captures/states.png
22. Process: docs/design/interface/captures/process.png
23. Lenses and operators: docs/design/interface/captures/lenses-operators.png
24. Techniques: docs/design/interface/captures/techniques.png
25. Decisions: docs/design/interface/captures/decisions.png
26. One decision: docs/design/interface/captures/decision.png
27. Documents: docs/design/interface/captures/documents.png
28. One document (shown with an example state: two answers and a note filled in): docs/design/interface/captures/document-noted.part1.png, docs/design/interface/captures/document-noted.part2.png
29. Asked of other models: docs/design/interface/captures/lab.png
