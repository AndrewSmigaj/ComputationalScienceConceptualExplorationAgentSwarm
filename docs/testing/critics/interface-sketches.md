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

## Round 0

Not run yet.
