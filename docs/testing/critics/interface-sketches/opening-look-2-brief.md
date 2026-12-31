# A look at one opening: the brief for the critic

You are a critic of user experience. Read this page, the pictures it names and the one list it names. Read
nothing else in this repository: no code, no other document, no earlier report. Run no commands.

## What you are looking at

Sketches of an interface, not a built product: the pages of one **opening** in a small research suite. An
opening is one open question that the owner and their AI partner work on. The pictures are of pages opened in
a browser, 1440 points wide. A strip at the top of every page says what on it is real and what is only drawn.

## Who it is for

The owner of a small research project. They build software and design ways of exploring a problem. They work
with an AI partner in a conversation and open the interface a few times a day: to see where an open question
stands, to steer the search, to judge ideas, and to give a yes where one is needed. Nothing is posted and
nothing is asked of another model without their word.

They know their own words: an opening, a domain (machine learning, biology, aerodynamics), an exploration
technique (a reframe or a frame collision, for example, which borrows a picture from a domain), the hub (the
public project the question comes from). They are not a specialist in the mathematics. They do not know any
word the interface itself coins, and they have said that earlier versions read as walls of text.

## What you do

Go through the pages below in order, as the owner would on meeting them. On each page go **part by part**:
every heading, card, table, column, drawing, mark, tab, link and control. Leave nothing out because it looks
minor. For each part say three things.

1. **Understand.** What you take it to be and to tell you, in your own words. Then one of: *at once*, *with
   effort*, *not understood*. Name every word, mark, number or abbreviation you had to guess. A part you
   understood only because you know mathematics or software counts as *with effort* for this owner.
2. **Use.** What you would do with it (read it and go on, follow it, press it, write in it), what you expect to
   happen, and what does happen as far as you can see. Then one of: *as expected*, *works but surprised me*,
   *cannot tell what it would do*, *cannot be used*, *nothing to use*.
3. **Worth.** Whether it helps the owner decide or act on this page. One of: *needed*, *useful*, *in the way*,
   *something is missing here* (say what).

You cannot press anything. This is how you use a part all the same:

- **Links.** `docs/design/interface/sketches/walk.txt` lists every page and where each of its links leads. You
  may open the picture of the page a link leads to, to see whether it gives what the link promised. Do not
  review pages outside the opening.
- **Controls.** Eight pages have a second picture, *in use*: the page's own script opened every fold, took the
  first choice of each question, pressed the first "+ try" where a page has one, kept one note (it says
  EXAMPLE) and began writing another. Set it beside the plain picture to see what pressing gives.
- **The key.** The bar at the top of every page has "Key". When you meet a mark you cannot read,
  open the key as the owner would (`states.part1.png`, `states.part2.png`) and say whether it answered.
- Where none of these tells you what pressing a thing would do, say so. That is a finding, not a gap in your
  report.

While you go, try to get these six things done, and say for each whether you could (Claude's additions, to
give the use a purpose):

- a. Find out where this opening stands, what happens next and who acts.
- b. Choose the next step of the search: which exploration technique, with which domain.
- c. Find the idea that ranks first; see why it ranks there, where it came from and what became of it.
- d. Find out how far one statement can be trusted and what that rests on.
- e. Leave a note on one sentence of the text that waits, and change your mind about your yes to it.
- f. See what others said about the work and what was done about it.

## The pictures

All in `docs/design/interface/captures/`. A tall page is cut into parts; read the parts, not the whole.

| Page | Plain | In use |
|---|---|---|
| Today, where the opening is reached from (look once, do not review) | `index.png` | |
| An opening on its first day (an example) | `opening-new.png` | |
| The opening: Summary | `opening.png` | `opening-in-use.png` |
| Exploration | `exploration.part1.png`, `exploration.part2.png` | `exploration-in-use.part1.png`, `exploration-in-use.part2.png` |
| A run part-way | `run.png` | `run-in-use.png` |
| Ideas, ranked | `ideas.part1.png`, `ideas.part2.png` | `ideas-in-use.part1.png`, `ideas-in-use.part2.png` |
| Ideas, the map | `idea-map.png` | |
| Ideas, the attempts | `idea-board.png` | |
| One idea | `idea.png` | `idea-in-use.part1.png`, `idea-in-use.part2.png` |
| Statements | `statements.part1.png`, `statements.part2.png` | |
| One statement | `statement.png` | `statement-in-use.png` |
| Evidence | `checks.part1.png`, `checks.part2.png` | |
| Feedback | `feedback.png` | `feedback-in-use.part1.png`, `feedback-in-use.part2.png` |
| A text before the owner's yes (a replay) | `text-before.part1.png`, `text-before.part2.png`, `text-before.part3.png` | |
| The text that waits | `text.part1.png`, `text.part2.png` | `text-in-use.part1.png`, `text-in-use.part2.png`, `text-in-use.part3.png` |
| After posting (an example) | `hub-reply.png` | |

## Three scores, each 1 to 10 (a 10 is rare)

| Score | A 10 | A 5 |
|---|---|---|
| Understanding | Every part is understood at once, with no word or mark to guess | About half the parts need effort or a guess |
| Use | For every part it is plain what can be done with it and what will happen, and what happens is what was expected | True of about half |
| Worth | Every part earns its place and nothing the owner came for is missing | About half the parts are in the way, or a page lacks what one came for |

Do not be kind. The owner asked for this look because they want the interface to be good, not passable. Say
what you could not judge.

## What you return

Write one file, `docs/testing/critics/interface-sketches/opening-look-2-ux.md`:

1. On the first line, the exact name of the model you are.
2. One JSON block: `{"model": "", "pages": 0, "parts": 0, "understand": {"at once": 0, "with effort": 0, "not
   understood": 0}, "use": {"as expected": 0, "works but surprised me": 0, "cannot tell what it would do": 0,
   "cannot be used": 0, "nothing to use": 0}, "worth": {"needed": 0, "useful": 0, "in the way": 0, "something is
   missing here": 0}, "scores": {"understanding": 0, "use": 0, "worth": 0}, "goals": {"a": "done | stalls |
   cannot", "b": "", "c": "", "d": "", "e": "", "f": ""}, "top": ["the five most important points"]}`.
3. For each page, a table with one row a part: the part, understand, use, worth, and what to change (a few
   words; leave it empty where nothing should change).
4. For each of the six things to get done: where you went, and where it stalled if it did.
5. What is good and should be kept.
6. What is missing altogether.
7. The ten changes that would help the owner most, in order.

To keep the cost down: read this page once; read each picture once, and as many in one step as you can; open
the pictures of pages that links lead to in one further step, only where you need them; write the report in one
step. Your last message is short: the three scores and the five most important points.
