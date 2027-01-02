# The interface: all of it, sketched (seventh version)

**Kept as it stood on 2026-12-31, 15:05,** when the owner approved the plan to build the opening's pages
(D30, `docs/plans/interface-1.md`). From here on this page and the sketches are the record of the design
that is being built; where they say that something waits for the owner or that nothing is approved, that
was so at that time. The sketch builder reads the project's live records and refuses to build once its
list of what waits for the owner (`data/desk.json`) no longer matches the decision log, so it is not run
again unless a sketch has to change; then that list is brought up to date first. Pictures of the built
pages go to `docs/screens/`.

**State: sketched; Exploration and Ideas are in their seventh version, the opening's other pages in their sixth, the others in their fourth. Nothing of the interface is built.** Every page below is a hand-made
sketch filled from the project's own records. The choices and the notes work in a browser; every other button
is drawn and does nothing. It waits for the owner:
what to change, whether critics look again, or a yes to a plan to build it (D26). Everything in it is Claude's
proposal, so every part has the status **changed (waiting for a decision)**; nothing here is approved.

- Open the sketches: `docs/design/interface/sketches/index.html` (in a browser; the side bar and the links
  work).
- Pictures of every page: `docs/design/interface/captures/`.
- The first version, kept to set beside the second: `docs/design/interface/v1/sketches/index.html` and
  `docs/design/interface/v1/captures/`.
- The critics' round on the first version, with the answer to each point:
  `docs/testing/critics/interface-sketches.md`.

Four UI/UX critics looked at the first version on 2026-12-31 and scored it 6.1 of 10 on average, where 8 was
the bar set beforehand. The second version is drawn on every point taken. **No critic has seen the second
version**, and a further round needs the owner's yes.

## Added beside the seventh version: the page of a posted text (2027-01-02)

**Changed (waiting for a decision).** The critic that pressed through the built pages found that a posted
text cannot be read: the pages treat "posted" as "no text" (point 26 of
`docs/testing/critics/interface-built.md`). The sketches had the state after the hub has answered
(`hub-reply.html`) and none for the time between the post and a reply. The owner chose to have this state
sketched first (D32).

- The sketch: `sketches/text-posted.html`; its picture: `captures/text-posted.png`.
- What it shows: the text exactly as it went, with its size and since when it is on the hub; how it went
  (the yes, the fresh look at the question, the post); the owner's yes, as used; where the hub's answer
  will show, with a way to the example of a reply; what the text answers; what it says in plain words and
  how it is known; a place to say that something in it reads wrong. The ten conditions as they stood, the
  text line by line and what the looks found are folded under it.
- What it leaves out against the page before posting: the choices on the yes (it is used), and the line
  that a note holds nothing (the text is on the hub).
- How it is made: `builder/posted.py` puts it together from two sketches as they were approved, the Text
  page and the page after a reply. `build.py` no longer reads today's records (the record of ideas has
  changed its shape since, and the list of what waits has moved on), and the other sketches are kept as
  they stood, so this one page is drawn beside them.
- Nothing of it is built. It is asked on the page For you.

## The seventh version: Exploration and Ideas, by the owner's account of the search (2026-12-31)

The owner read the draft plan and said that the Exploration page's table of every technique against every
domain does not fit how the search goes (D29, 14:04): a domain comes in through a frame collision, a frame
collision can be chained with other techniques, the search goes on from the ideas it finds, and hundreds of
ideas are filtered down to a handful. Claude's view was that the table goes; the owner said yes to drawing the
two pages again (go-ahead of 14:11). No agent took part and no critic has seen it. **Every row below is
changed (waiting for a decision).** Nothing is built.

Before and after: the sixth version's pictures are kept in `docs/design/interface/v6/`, the seventh version's
are in `docs/design/interface/captures/`, under the same file names.

| Where | Before (sixth version) | Now (seventh version) | Why |
|---|---|---|---|
| What a step is | One technique with one domain | A start (the opening, or an idea already found), a chain of one or more techniques and, with a frame collision, the domains it collides | D29 |
| Exploration (`exploration.png`): the table | Every technique against every domain: 78 places, "64 of 78 not tried" | Gone. In its place the search as a tree: the opening at the root, each idea under the step that made it, and under an idea the steps that started from it | The table drew one thin slice of the search and counted it as the whole, and had no place for a step that starts from an idea |
| Exploration: choosing a step (`exploration-in-use.png`) | "+" in a place of the table | "Build a step of your own": 1 start from, 2 techniques in the order pressed, 3 domains, which appear only once Frame Collision is in the chain. Every place in the tree has "Start a step here" | A domain cannot be chosen without the collision that brings it in |
| Exploration: what is untried | Pairings of a technique with a domain | The owner's domains against the owner's domains, from one start (a domain alone is set against the start itself); the starts used so far with the collisions tried from each; the techniques as a list by level | The one job of the old table that is kept |
| Exploration: the four figures | Domains gone through, pairs met, techniques used, pairings not tried | How deep the furthest line went, how many ideas were a start, the collisions tried from the opening, the techniques used in a chain; and a line saying that none is a share of the whole | A share of a table made the search look nearly bounded |
| Exploration and Ideas: the count | None | One strip on both pages: ideas found, kept after filtering, candidates, worked into a statement, in a text. Each opens its list | Hundreds down to a handful is the shape of the work |
| Exploration: the question | A pair of domains not met; pairings of my choice; work down the table; a new domain; nothing | The one collision not tried from the opening; steps of my choice; go deeper (one step from each idea still to work on); a new domain; nothing | Going on from the ideas found is a choice of its own |
| Ideas (`ideas.png`) | "To work on", "In a text", "Filed or closed"; each idea with its domain and technique | "Candidates to work on", "Candidates in a text", "Set aside"; each idea with the step that made it (start, chain, domains); an idea set aside can be brought back or be the start of a step | The owner's words; and in run 1 an idea that was set aside did start two steps |
| One idea, a run, the first day, Domains, Exploration techniques, the key | "Technique with domain", "reframes and frame collisions first", "a pairing" | Each says the step; the key has "a step" and "a candidate" | The same words everywhere |
| New: `exploration-many.png`, `ideas-many.png` | None | Two EXAMPLE pages at the size of hundreds (312 ideas; the figures are made up and the ideas named are real): the tree folded with what lies under a branch, "Where to start next", the candidates above a line that can be moved, the kept ideas below it, and the ideas set aside grouped by reason | To see whether the pages hold the size the search is meant to reach |

**How the record is read (Claude's reading, marked with a dagger on the pages):** twelve of the fourteen ideas
borrowed a picture from a domain; four name a frame collision and eight name only another technique. The pages
show those eight as a frame collision chained with that technique, in italics with a dagger, and say that the
log does not write it. The log is not changed.

**Proposed with it, for the owner to change:** how the filter works at the size of hundreds (the card "How the
filter works" on `ideas-many.png`). Claude sets an idea aside alone as each step ends, with one line of reason;
nothing is deleted; a known technique is filed as a result; another model looks only at candidates; the owner
can bring any idea back, set one aside, or move the line. The five reasons named there are Claude's.

**Found while drawing:** (1) in the sixth version the ranked table of ideas was wider than its card, so its
last two columns ("How far it got" and "Yours") were cut off (`v6/ideas.png`); a heading that could not wrap
caused it, and it is mended. (2) Claude told the owner that every idea was recorded as starting from the
opening. The run's log says three steps started from an idea already found; this is corrected in D29, and the
tree draws it.

**What Claude checked:** the builder writes all 33 pages with no broken link; the sketches' self-test passes
in a browser on eight pages (76 checks). Nine checks are new: no domain is offered without a frame collision,
a frame collision waits for a domain, two domains close the third, the step is said in the order pressed, a
place in the tree becomes the start, a built step goes into the owner's choice and comes out again, and taking
the frame collision out takes its domains out. Claude looked at reduced pictures of Exploration, Exploration
in use, both example pages, Ideas, the techniques page, and the tops of one idea and of Domains.

**Not tested:** no critic and not the owner has seen it. The drawn buttons ("Bring back", "Move the line",
"Make it a candidate", the filters) do nothing. The example pages' figures are made up. Whether the filter's
reasons are the right ones is untried: no run has made hundreds of ideas. The pictures of the pages whose
words alone changed (a run, the first day, the key) were retaken and not looked at one by one.

## The sixth version: the opening's pages, after the second look (2026-12-31)

The owner said yes to a sixth version drawn from the second look's points, and then a plan to build the first
pages (go-ahead of 2026-12-31, 13:10). No agent took part and no critic has seen it. **Every row below is
changed (waiting for a decision).** Nothing is built.

Before and after: the fifth version's pictures are kept in `docs/design/interface/v5/`, the sixth version's are
in `docs/design/interface/captures/`, under the same file names.

| Where | Before (fifth version) | Now (sixth version) | Why |
|---|---|---|---|
| The text (`text-in-use.png`) | Taking the yes back was kept in the browser until sent; the heading still said the yes stands | A choice that stops the post is in force from the press. The heading, the bar, the list of texts, "Ready when", the side bar and the Summary all say the yes does not stand; "My yes stands" undoes it | The critic's first point: a safeguard must not wait to be sent |
| Every page | Two names for an idea or a statement, sometimes on one screen | The short name everywhere; the record's title once, on the thing's own page | One name to learn |
| Every page | Run ids, file names and answer labels in running text | Said in words ("the look of 30 Dec, 09:19", "the check ..."); 0 such tokens are left in what the pages show | Ids of the suite are not the owner's words |
| Every page | A note box opened over the page and could run past its edge or cover what it was about | A note is written under the thing it is about, inside its card; a note on the page opens in a strip under the bar | A fault of the sketch, seen in use |
| Every page | The crumb wrapped to two lines; the hub's chip did not look like a link; the tab said "Texts" | One line; the chip ends in an arrow; the tab says "Text" | Small faults |
| Drawn buttons (`run.png`, `idea.png`, `opening-new.png`) | A button with a consequence did not say what follows the press | Each says it under its label: whether a reason is asked, when it is in force, how it is undone | The critic could not tell what a press would do |
| Summary (`opening.png`) | A finding that began with a number; "Now" on something that waits; who acts left to infer | One plain sentence first; "Waiting", "Yours, any time", "After that", each with a mark for who acts; a line on what happens by itself when the hub is back; trust counted in one unit | Understanding |
| Exploration (`exploration-in-use.png`) | No cost on a choice; the chosen pairings far from the question; "+ try" 64 times; a press changed the answer without saying so | A cost in steps on each choice; a line above the table that stays in view and says what is chosen and what that did to the answer; a quiet "+" | The critic's eighth point |
| A run (`run.png`) | Titled as Exploration; the step in hand dashed | "Run 1, going"; the step in hand carries the violet mark of the key | The key and the page disagreed |
| Ideas (`ideas.png`, `idea-map.png`, `idea-board.png`, `idea.png`) | A filter named "How far"; no moved row to see; the map without a key to its colours; cards that looked draggable; a second crumb and a card "Limits" on one idea | "Stage reached"; one EXAMPLE of a moved row with "Put it back"; a key; a line saying cards do not move; one crumb, and the limits folded into "The idea, as recorded" | Points on single parts |
| Statements (`statements.png`, `statement.png`) | "Partly checked" on 12 of 17 with nothing beside it | Beside the word, what holds the statement: by machine, by hand, an opened source | The word alone did not say enough |
| Evidence (`checks.png`) | File names as the names of checks; long accounts | A short account of each; the file and its output as a link marked as having no page | For the built page: open the file and the output |
| Feedback (`feedback.png`) | Nothing of the owner's; a column that was 0 in every row; "20 more" led nowhere | A card "From you"; the column goes when it is empty; all suggestions in the fold | The critic's tenth point |
| The text (`text.png`, `text-before.png`) | Rows numbered by the record (4, 5, 4, 6); a sentence number did not jump | Lines in reading order, 1 to 19; a line's number jumps to it; a way to jump to the question | The numbering was the record's, not the reader's |
| The hub's questions | Shown raw | A line of Claude's reading above each | Three questions had no plain line |
| The key (`states.png`) | No words of the mathematics; no "in hand" mark | A table "Words of the mathematics on this opening", marked as Claude's reading; the marks and words the pages use | Words that recur were nowhere explained |
| After posting (`hub-reply.png`) | The bar still said the hub is switched off | The bar says the hub is back | A fault in the example |

**Found while drawing, and not a matter of design:** the second trial's five looks at S13 to S16 are written in
that trial's log and not in the record of looks the pages read (`tasks/475edf736ec8/reviews.json`), so those
four statements show as "not looked at". The Statements page says so in a note. The record is to be completed
before that page is built; it is in the plan.

**Not taken, as answered before:** a list of the steps to come in a run (a run has none); search across the
whole opening (for the build). **For the built page, not drawn:** opening a check's file and its last output;
the key beside the page; lighting one idea's lines on the map.

**What Claude checked:** the builder writes all 31 pages with no broken link; the sketches' self-test presses
the controls on eight pages in a browser and passes (67 checks), with new checks that a choice which stops the
post is in force from the press, is not counted with what waits to be sent, changes everything on the page that
says how the yes stands, and is undone by "My yes stands". Claude looked at ten of the pictures at reduced
size. **Not tested:** no critic and not the owner has seen it; the drawn buttons still do nothing.

## The fifth version: the opening's pages, after one critic's look (2026-12-31)

The owner said yes to a fifth version and left its choices to Claude: whatever gives the best experience for
the person using it (go-ahead of 2026-12-31, 11:38). The critic's points were the starting list; Claude took,
changed or left each by its own judgment and added its own. **Every row below is changed (waiting for a
decision).** Nothing is built.

**One fresh critic has looked at it since (2026-12-31, 12:35 to 12:47), with the first look's tasks.**

| | Understanding | Use | Worth | Things done, of six |
|---|---|---|---|---|
| Fourth version | 5 | 6 | 7 | 4 |
| Fifth version | 6 | 7 | 7 | 6 |

Its first point: taking back a yes is only kept until it is sent, where it should be in force on the press.
Its points and Claude's answer to each are in `docs/testing/critics/interface-sketches.md`, "A second look at
the opening". None of them is drawn.

What the critic stalled on, before and after:

| | Before (fourth version) | Now (fifth version) |
|---|---|---|
| The search: choosing what is tried next | ![Exploration, fourth version](interface/v4/exploration.png) | ![Exploration, fifth version](interface/captures/exploration.png) |
| The ranking: why an idea stands where it does | ![Ideas, fourth version](interface/v4/ideas.png) | ![Ideas, fifth version](interface/captures/ideas.png) |
| The text, and the owner's word on it | ![The text, fourth version](interface/v4/text.png) | ![The text, fifth version](interface/captures/text.png) |
| Where the opening stands | ![Summary, fourth version](interface/v4/opening.png) | ![Summary, fifth version](interface/captures/opening.png) |

The other twelve pages, before and after under the same names in `interface/v4/` and `interface/captures/`:
`idea`, `idea-map`, `idea-board`, `statements`, `statement`, `checks`, `feedback`, `text-before`,
`opening-new`, `run`, `hub-reply`, `states`. Pictures in use (a choice taken, a note kept, a note being
written): `interface/captures/exploration-in-use.png`, `text-in-use.png` and six more.

What changed, by what it does for the person using it:

| What was wrong | Now | Where |
|---|---|---|
| A number stood in for a name | A short name beside every idea, statement and check; a decision by its title; pointing at a bare number says its name. The hub's long ids are gone from running text | Every page |
| Made-up words carried the meaning | One page explains every mark, every kind of number and 27 words. What became of a point is one plain sentence ("The point was right. The statement was reworded on 29 Dec."), with Claude's recorded account one press away | Marks and words; Feedback; One idea |
| One technique with one domain could not be chosen | All 26 techniques against the domains; every pairing not tried is a "+ try" that goes into a choice of the owner's own | Exploration |
| No reason for an idea's place | The record's own reason on every row, what is gained if it holds, and the cost of the next check with its unit | Ideas, ranked; Summary |
| A kept choice or note did not say how it reaches Claude | A line right there: kept in this browser, not sent, with the way to where it is sent from; the same in the top bar | Every page |
| A yes on record read as "not answered" | It shows as standing, with the two choices that change it. A note alone does not hold the post, and the page says so | The text |
| The text had no sentence numbers, and a note landed far from its sentence | The text cut into its sentences, word for word, each with how it is known and a note of its own; the whole text in one block under a fold | The text |
| Before the yes, the question sat above the text | The text, then what the looks found, then the question | The text, before the yes |
| The triangle of domains, with a hatched half | A list: each domain alone, each pair, our earlier work, naming each idea with the picture it borrowed | Exploration |
| Thirteen steps over eight stages; a long id as a title | One scale of eight stages with the same names on every page; a working title; what a tier is | First day; Summary; After posting; Process |
| Tiles that were not links, with counts that overlapped | Each tile opens its page, and its small counts add up to its number | Summary |
| Nothing on the opening's own page said what it had found | "What it found so far" in plain words, what is next, and the dated lines of the opening | Summary |
| In use, a note pushed the page about | A note in a bar or on a row opens over the page; no column grows with what is put into it | Every page |
| Titles cut on the map; no mark on what the text uses | Short names, whole; a dark outline on the statements the text rests on | Ideas, the map |

Claude's own additions, not from the critic: "What it found so far" and the three ideas to work on next, on
the Summary; "What it says, in plain words" on the text; the idea counted twice named on the run page; a
number inside running text says its name to a pointer; the requests card as a list, so that it reads in a
narrow column.

Drawn differently from the answer given before drawing:

- The reason for a place in the ranking is the record's own line for that idea, word for word, and not a new
  line set against the row below: the record already holds one for each of the 14 ideas.
- The map shows each idea's short name whole instead of wrapping its title.
- What became of a point shows the outcome alone; all of Claude's recorded account is one press away. It was
  first drawn with the account's first sentence showing, which was too long for its column.

Left as answered, each with its reason in `docs/testing/critics/interface-sketches.md`: what is left to make
a statement "checked"; one view of the ideas in place of three; fewer crossings on the map; what holds each
proof step; a source's passage; "since you last looked".

Not tested: no critic and no other reader has seen the fifth version, so nothing yet says the pages are
understood better than at 5 of 10. Claude pressed the controls through the self-test (46 checks on eight
pages, all pass) and looked at the 16 pages of the opening and two pages in use at reduced size. The owner
has not looked.

## The fourth version: domains are not lenses (D28, 2026-12-31)

The owner looked at the third version, said it looks a lot better, and named one change before anything else.
A field such as aerodynamics is a **domain**. It is not an exploration technique: reframes and frame
collisions are the techniques, and a domain is what they borrow from. Domains are one of the project's main
tools, a library of them is to come so that all can be gone through, and the search on the first opening has
barely begun.

The fourth version is the third with that change. Each row is **changed (waiting for a decision)**.

| Before, in the third version | Now, in the fourth | Why |
|---|---|---|
| The word "lens" for a domain | "Domain" wherever it stood. What a step takes from a domain is "the picture borrowed" | The owner's correction (D28) |
| "Operator" | "Exploration technique"; "the operators of your field manual" is said once where it helps | The owner's word for them, and one name for one thing |
| The library page "Techniques" | "Known techniques" | So that "technique" does not name two things. Claude's choice of words |
| An opening's tab "Lenses": which lenses met, a grid, and drawn buttons for the next step | The tab "Exploration": four counts of how far the search has gone, a table domain by domain, a grid technique by domain, the pictures borrowed, and the next step as a question with choices and a note, which works | The owner: the space of solutions has barely been searched. The page now shows what is untried |
| One method page, "Lenses and operators" | Two. "Exploration techniques": the manual's 26 by level, used or not, with which domains. "Domains": the library, with the pictures borrowed from each domain, what it met, and the openings it was gone through on | Domains get a library page of their own |
| "Our earlier work" stood as a fourth lens | It stands apart, with a hollow tag and the words "not a domain" | It is not a domain |
| "Lenses run" as a stage of an opening | "Explored" | The word |

| | Third version | Fourth version |
|---|---|---|
| The opening's search | ![Lenses, third version](interface/v3/lenses.png) | ![Exploration, fourth version](interface/v4/exploration.png) |
| The method: techniques | ![Lenses and operators, third version](interface/v3/lenses-operators.png) | ![Exploration techniques, fourth version](interface/captures/exploration-techniques.png) |
| The method: domains | the same page as above | ![Domains, fourth version](interface/captures/domains.png) |

The four counts on the Exploration page are counted from the ideas' own record: domains gone through (3 of
3), pairs of domains set against each other (2 of 3), exploration techniques used (13 of 26), and pairings
of a technique with a domain tried (14 of 78). The last understates what is untried: a pairing can be tried
again with another picture, and chains of techniques are not counted.

Claude's choices in it, for the owner to overrule:

- The techniques on level 3 of the manual carry the word "reframing": it is the level a domain is lent to
  first. The record pairs a domain with techniques of other levels too, and the grid shows that as recorded.
- The domains are the owner's (D8). The Domains page has a place to add one; Claude adds none.
- The record of ideas keeps its shape. It said "operators" and "frames" all along; the word "lens" came in
  with the sketches.

### After the change: the critics' open points (2026-12-31)

With the change drawn, Claude went on to the 25 points round 1 left open (D28 records that order). Each is
answered in `docs/testing/critics/interface-sketches.md`, in the table "What the fourth version did with the
open points": 20 are mended, 4 in part, 1 stays as it was answered. Every one is **changed (waiting for a
decision)**; no critic has seen any of it.

| What a critic could not do or read | Now | Picture |
|---|---|---|
| The ranked list was a wall | One line a row, numbered in the order to work on | ![Ideas, ranked](interface/captures/ideas.png) |
| The drawing of where ideas came from said little | A map from domain to idea to statement to text | ![Ideas, the map](interface/captures/idea-map.png) |
| Feedback was a wall | One sentence a row, the rest one press away | ![Feedback](interface/captures/feedback.png) |
| One mark had several meanings | A key on one page, reached from every page's top bar | ![Marks and states](interface/v4/states.png) |
| The hub's lines were named by a hash | A name in plain words, marked as Claude's reading | ![Directions](interface/captures/hub-map.png) |
| The yes on a text was a drawn button | A question with choices and a note, as everywhere else | ![The text](interface/captures/text.png) |
| A known technique did not open | One entry has its page | ![One known technique](interface/captures/technique.png) |
| Today put the openings low | Openings under what waits for the owner | ![Today](interface/captures/index.png) |

Claude's choices in it, for the owner to overrule: the names of an idea's stages; the names of the hub's
lines (Claude's reading of each line's first ask, nothing checked); a note on a single sentence, proof step
or grid cell is a small quiet button; on the text's page the owner's yes is a standing choice they can take
back.

Not tested: no person has pressed the controls. The self-test presses the working controls on eight pages in
Edge; its newest checks were not broken on purpose.

### One critic's look at the opening, part by part (2026-12-31, 11:13 to 11:22)

The owner said the fourth version is better and asked for one more critic on the opening's page, trying to
understand and to use each part. The critic went through the opening's 15 pages: 204 parts, each judged for
understanding, use and worth.

| Understanding | Use | Worth |
|---|---|---|
| 5 of 10 | 6 of 10 | 7 of 10 |

What it found, most important first:

1. A number stands in for a name on every page (an idea, a statement, a decision, a check).
2. About 20 made-up words carry the meaning, and the key explains 5 of them.
3. One technique with one domain cannot be chosen: only Claude's pick, or an order.
4. No row of the ranking says why it stands where it does.
5. A choice or a note stays "not sent", and no page says how it is sent.

Since a critic cannot press anything, eight pages now have a second picture **in use**: every fold open, the
first choice taken, one note kept and one being written, filled in by the page's own script.

| Page | Plain | In use |
|---|---|---|
| Summary | ![](interface/captures/opening.png) | ![](interface/captures/opening-in-use.png) |
| Exploration | ![](interface/captures/exploration.png) | ![](interface/captures/exploration-in-use.png) |
| One statement | ![](interface/captures/statement.png) | ![](interface/captures/statement-in-use.png) |

The other five in use: `interface/captures/run-in-use.png`, `ideas-in-use.png`, `idea-in-use.png`,
`feedback-in-use.png`, `text-in-use.png`.

Each point and Claude's answer to it: `docs/testing/critics/interface-sketches.md`, "A look at one opening".
The points are drawn in the fifth version, above. The pictures in this section's table now show the fifth version; the fourth version's plain pictures are in `interface/v4/`, and its pictures in use are in git at `3b64b45`.

## The third version: a desk for decisions and documents (D27, 2026-12-31)

The owner asked for a better organised, easier way of looking at the documentation and of making decisions:
things to select and notes to leave right on the page, made for a person, without walls of text. The third
version is the second with that change. The rest of this page describes the second version and still holds
for the pages the change did not touch.

| Page | What it is now | Status |
|---|---|---|
| For you (new) | Everything that needs the owner's word, as one short question each, with choices to select and a place for a note. Each shows what Claude would pick and why. Below: what Claude decided itself, what comes up later, what is approved and waits. One button takes Claude's pick for every question left unopened; one copies the answers and notes. | changed (waiting for a decision) |
| Documents (new) | The project's 21 documents by what they are for: one line each, where each stands, when it changed, how long it takes to read. | changed (waiting for a decision) |
| One document (new) | One real document, the process for handing a text in: three lines of summary, its sections folded, a note beside each. | changed (waiting for a decision) |
| Decisions | The 27 decisions by subject, one line each; what was allowed once, the used ones folded. A third of its earlier length. | changed (waiting for a decision) |
| One decision | The decision in full; where it comes from and what it binds folded; a place for a note. | changed (waiting for a decision) |
| Today | The question asked for now can be answered there. | changed (waiting for a decision) |
| Every page | "Note on this page" in the bar at the top. The four drawn "Note to Claude" buttons now work. The long detail tables on the text and feedback pages are folded. | changed (waiting for a decision) |

| Second version | Third version |
|---|---|
| ![Today, second version](interface/v2/index.png) | ![Today, third version](interface/captures/index.png) |
| ![Decisions, second version](interface/v2/decisions.png) | ![Decisions, third version](interface/captures/decisions.png) |
| ![One decision, second version](interface/v2/decision.png) | ![One decision, third version](interface/captures/decision.png) |

The new pages, the first and the third with an example state filled in:

| For you | Documents | One document |
|---|---|---|
| ![For you](interface/captures/for-you-answered.png) | ![Documents](interface/captures/documents.png) | ![One document](interface/captures/document-noted.png) |

**What works, and how an answer reaches Claude.** The choices, the notes, the search fields and the folds work
in a browser (`sketches/app.js`, hand-written). What the owner chooses or notes is kept in that browser and
nowhere else. "Copy for Claude" writes it out as a short text; the owner pastes it into the conversation and
Claude records each answer in the decision log. That is a sketch's way round a backend that does not exist. In
the built suite an answer would be written where the suite reads it at the start of Claude's next turn, and
shown as sent, picked up and answered (the requests list on Today). That part is not designed further; it
belongs to the plan to build.

**Where the questions come from.** `data/desk.json` holds Claude's wording of the waiting list as questions
with choices, Claude's pick and its reason; a subject for each decision; and one line for each document. The
builder refuses to build when an entry of the waiting list has no question, a decision has no subject, or a
document under `docs/` is not listed. Nobody has checked the wording. By D25, three entries of the waiting
list are shown as decided by Claude (the owner can disagree in a note) and two as coming up later.

**Not tested.** Nobody has pressed the controls by hand. The two pictures with an example state are made by
the page's own script pressing a choice, typing a note and keeping it, which shows that those paths run in
Edge. Copying to the clipboard, clearing, taking Claude's picks and the search fields were not run.

## Who it is for, and what for

The owner, working with Claude in a conversation. The interface is where the owner sees the whole of the work
without reading logs, steers it, and gives a yes where one is needed. The conversation stays where the work is
done.

It has to let the two of us take one open question of the hub from "found on the board" to "answered on the
hub", through the owner's own method (exploration techniques and the domains they use), with every claim's trust in view on the way.

## The pages

Twenty-six pages, in the order of a walk through them. An opening has seven tabs; the rest are reached from
the side bar. A page marked EXAMPLE shows a state that has not happened, with invented or placeholder content
that says so on the page; a page marked REPLAY shows a real earlier moment, read from the records.

| # | Page | The question it answers | From |
|---|---|---|---|
| 1 | Today | What waits for me, what did I ask for, what is moving without me, where does each opening stand? | records; the requests are example rows |
| 2 | The hub: board | Which unheld questions are there, which fit what we hold, what do the hub's words mean? | the board saved on 2026-12-28 |
| 3 | The hub: directions | Where are the open tasks, which lines of attack are largest, where do our openings sit? | the same |
| 4 | The hub: one question | What does it ask, what do we hold that touches it, and how do I start on it? | the same |
| 5 | An opening on its first day | What do I see right after handing a question over, when nearly everything is empty? | EXAMPLE |
| 6 | Opening: summary | Where does this opening stand, and what is next? | records |
| 7 | Opening: exploration | How far has the search gone: which domains were gone through, which met, which exploration techniques were used, what is untried, what is next? | records |
| 8 | A run part-way | What does a run look like while it is going, and how do I steer it? | REPLAY of run 1 after step 6 |
| 9 | Ideas: ranked | Which idea comes first, what is gained if it holds, what does the next check cost? | records; the plain lines are Claude's |
| 10 | Ideas: where they came from | Which idea grew from which, by which exploration technique, with which domain? | the run's log |
| 11 | Ideas: how far each got | The attempts: how far has the work on each idea got? | records |
| 12 | One idea | Its path, its statements, all feedback on it, and how I steer it | records |
| 13 | Statements | How far is each statement trusted, and on what? | records |
| 14 | One statement | Its exact words, its proof step by step, what holds it, who looked | records |
| 15 | Evidence | Does every check pass and is it up to date; which sources were opened? | records |
| 16 | Feedback | What did looks, colleagues and the hub say, and what became of each point? | records |
| 17 | A text before my yes | What am I asked, what does the text claim, what changed since the one I read? | REPLAY of 2026-12-30, about 22:20 |
| 18 | The text that waits | The exact text, how each sentence is known, what the looks found, my yes | records |
| 19 | After posting | What does a reply from the hub look like, and a correction that needs my yes? | EXAMPLE, placeholders only |
| 20 | When something is wrong | How do an open objection, a check out of date and a failing check look, and where? | three EXAMPLES, two real cases |
| 21 | The method: process | What does a piece of work go through, who acts at each step, what do the trust words mean? | the two process pages |
| 22 | The method: exploration techniques | Which techniques of the manual have been used, with which domains, and what did each give? | records |
| 22a | The method: domains (new in the fourth version) | Which domains are in the library, which pictures were borrowed from each, which have met, on which openings? | records |
| 23 | The method: known techniques | Which known techniques do we hold, how far is each trusted, where did we use it? | the technique library |
| 24 | The record: decisions | What waits for me, what did I decide, what did I allow once? | the decision log |
| 25 | The record: one decision | What exactly was decided, where does it come from, what does it bind? | the decision log |
| 26 | The record: asked of other models | What was asked of other models, under which yes, at what cost? | the run records |

Sketched once each, as the others of their kind would look: one opening (of three), one idea (of 14), one
statement (of 17), one hub question, one decision (of 26). A dotted underline marks a thing whose page is not
sketched.

## What the owner asked to be able to do, and where

| The task | Pages |
|---|---|
| Get a new problem | 2, then 4 (pick domains, hand it to Claude), then 5 (what comes back) |
| Go through the domains and the exploration techniques | 7 (domain by domain, the next step, technique by domain, the run step by step), 8 (a run while it is going), 22 and 22a across openings |
| Look at the ideas, as ranked lists and as a drawing | 9 and 10 |
| Look at the hub's strategies, with drawings | 3, and 2 |
| Look at the processes and steps | 21; the same steps appear on 4, 5 and 6 for the case in hand |
| The attempts the search gave: where each stands, and its feedback | 11, 12, 16 |
| Decide about a text | 17 (before the yes), 18 (after it), 19 (after posting) |
| What waits for me, and what was decided | 1, 24, 25 |

## What changed from the first version, and why

Each row is a change Claude proposes. The number is the critics' point it answers
(`docs/testing/critics/interface-sketches.md`).

| In the first version | In the second | Point |
|---|---|---|
| A button left a request "for the conversation"; no page showed what became of it | One list of the owner's requests to Claude with three states (sent, picked up, answered), and a line under every button saying what pressing it does | 1, 21 |
| What waits for the owner was counted three ways (1, 4, 12) | One list, one count (1 now, 11 when you like), the same on Today, in the bar at the top and on Decisions | 2 |
| The violet card marked both "act now" and controls that are always there | Violet only for what waits; standing controls sit in a plain card tagged "You can" | 2 |
| Only finished, clean states | An opening's first day, a run part-way, a text before the yes, a text after posting, and trouble are drawn | 3 |
| Six marks used for ideas and statements alike | A statement has one of five trust words; an idea has a stage (five boxes) and never a trust word; one table ties the trust words to the six words a text may use | 4 |
| Nine tabs, three of them showing the same 14 ideas | Seven tabs; Ideas has three views (ranked, where they came from, how far each got) | 6 |
| The map of ideas: curves from domain to idea to outcome, crossing | A line of descent read from the run's log: the question, then each idea joined to the idea its step started from | 8 |
| The exploration technique grid: every exploration technique a row, half of them empty | Tried exploration techniques only, the untried folded to one line a level; beside it a small table of which domains have met | 9 |
| The hub's map: bars that did not add up, lines named by a cut-off ask | A tree whose rows add up, with our openings marked on it; each line named by its first ask in full, in the hub's words | 10 |
| Domain colours beside trust colours; amber for five things | Colour for trust only (green, amber, blue); a domain is a black tag; waiting is a dashed outline; red only where something is wrong | 11 |
| A tall header for the opening on every page | One compact line for the opening; the page's own subject is the title | 12 |
| Columns that say the same in every row; judged text cut mid-word | The constant is said once above the table; nothing the owner judges by is cut | 13 |
| One ranked list mixing work to do with what is finished | Three lists (to work on, in a text, filed or closed); each idea to work on shows what is gained, the next check and its cost, and why it ranks there | 14 |
| An idea shown by its title and its formulas | One line in plain words on every idea, written by Claude and marked as Claude's, unchecked | 15 |
| Counts that did not reconcile | Each count says what it counts; the tree has its remainder row | 16 |
| "Hub switched off" and "taking part is paused" told as one thing | Said apart wherever either shows: the approved post waits for the hub only; the pause holds everything else | 18 |
| Hub terms, look names, step names and a yes's internal name unexplained | The hub's words explained on the board; each look, each step and each yes said in plain words | 19 |
| A model's point shown with no word on whose wording it is | Marked as Claude's record of the point; the model's own answer is kept with the run | 20 |
| The text: no plain word above it on what is by hand | A summary above the text of what is proved, computed, argued and cited | 23 |
| Decisions named a topic and opened nothing | Each row shows the decision's first sentence; one decision's page is sketched | 7, 24 |
| Techniques promised "where we used it" and had no such column | The column is there, read from each entry's own page | 25 |

The same pages in both versions, side by side (first version left, second right):

| Page | First version | Second version |
|---|---|---|
| Today | ![Today, first version](interface/v1/captures/index.png) | ![Today, second version](interface/captures/index.png) |
| Ideas, ranked | ![Ideas, first version](interface/v1/captures/ideas.png) | ![Ideas, second version](interface/captures/ideas.png) |
| Ideas, the drawing | ![Map of ideas, first version](interface/v1/captures/idea-map.png) | ![Where the ideas came from, second version](interface/captures/idea-map.png) |
| Exploration (called Lenses until the fourth version) | ![Lenses, first version](interface/v1/captures/lenses.png) | ![Exploration, fourth version](interface/captures/exploration.png) |
| The hub's directions | ![Map of directions, first version](interface/v1/captures/hub-map.png) | ![Directions, second version](interface/captures/hub-map.png) |
| The text | ![The text, first version](interface/v1/captures/text.png) | ![The text, second version](interface/captures/text.png) |

## The design choices in it (each is proposed, waiting for a decision)

1. **Organised round the opening.** One open question is one workspace with the same seven tabs each time:
   Summary, Exploration, Ideas, Statements, Evidence, Feedback, Texts. The hub, the method and the record sit
   beside it in the side bar.
2. **The owner can act from a page; nothing runs by itself.** Every drawn button says under it what pressing
   it does. Each press leaves a request that Claude reads at the start of its next turn; the request shows as
   sent, picked up or answered, with what came back. No button starts a model, posts or takes a task.
3. **One list of what waits for the owner**, read from the decision log, with one count shown everywhere. An
   item is either wanted now or can wait.
4. **A statement is trusted as one of five words** (checked, partly checked, by hand, cited, idea only),
   worked out from its evidence and never typed. **An idea has a stage, not a trust word**: no statement yet,
   worked out by hand, checked by machine, looked at, in a text, on the hub; or a dead end, kept with its
   reason. The owner's word "attempt" is used for the work done on an idea.
5. **Colour means one thing.** Green, amber and blue are for trust and nothing else, and each comes with its
   word. Waiting or blocked is a dashed outline. Violet is what is the owner's. Red appears only where
   something is wrong. A domain is a black tag with its name.
6. **Words from outside are always marked**: the hub's asks and names, and later a reply from the hub.
7. **Claude's reading is labelled as Claude's and as unchecked** wherever it appears: the plain line on each
   idea, what is gained if it holds, the shortlist on the board, the suggested next step. These lines are new
   content. They are kept apart from the opening's records (`docs/design/interface/data/readings.json`).
8. **The ranking is Claude's proposal and the order is the owner's to change.** The cost of a next check has a
   unit, proposed here: small is under an hour of Claude's work with no other model, medium is one working
   session, large is several sessions or a tool we do not have yet.
9. **Trouble shows in three places at once**: on the row, on the opening's summary, and on Today above
   everything else.
10. **The pages for following the development (D20) begin with three**: the decisions, one decision, and the
    questions asked of other models.

## How the sketches are made

`docs/design/interface/builder/build.py` reads the records and writes the pages; it asks no model, reads no
hub and runs no check. It refuses to write if a link leads to a page or a place that is not there. What it
reads: the opening `tasks/475edf736ec8/` (ideas, statements, checks and their results, looks, the colleague
round, sources, both trial texts and the second one's trace), the run records `runs/`, the decision log, the
two process pages, the technique library, the field manual's list of exploration techniques, and three files in
`docs/design/interface/data/` (a summary of the hub's board as saved on 2026-12-28, the suite's own `status`
output, and Claude's plain-words lines). `capture.py` takes the pictures with this computer's Edge. The
builder is a sketching tool under `docs/`, not part of the suite; it has no tests.

What on the pages is not from a record, and says so where it stands: the example rows of requests; the pages
and cards tagged EXAMPLE (the first day, the reply from the hub, the three cases of trouble); Claude's
plain-words lines and first read of six hub questions; the plain wording under each process step, each look
and each yes; and the "Lately" list on Today (written by hand from the run logs).

## Claude's own look at the first version

Written on 2026-12-31 while the critics looked, before reading their reports. The question the owner put: is
this useful, organised software that lets the two of us work through these openings?

Organised: mostly yes. Useful for seeing and judging the work: yes. Useful for working through an opening
together: only half. Seven things fell short: it was a reading room more than a workbench (steering was a
handful of buttons with no way back); a run in progress and an opening's first day were not drawn; the owner
could not follow the mathematics from the pages; nine tabs were too many and three showed the same ideas; the
hub side was thin; the page could not tell what Claude was doing; there was no account of time and cost for
one opening. The critics found the first four as well, independently.

## Claude's own look at the second version

Written on 2026-12-31 after looking at the picture of every page. The same question.

**Short answer.** Organised: yes, and clearly more than before. Useful for seeing and judging the work: yes.
Useful for working through an opening together: the whole path is now drawn, from picking a question to a
reply from the hub and a second round, and every steer has a place where its answer comes back. Whether that
loop works cannot be known from pictures; it is known when one page is built and used.

What the second version does that the first did not:

- One place says what waits for the owner, with one count.
- An idea can be read without the mathematics: one plain line on each, and what is gained if it holds.
- The drawing says something true that the first did not: run 1 went wide, with one chain of three ideas, and
  the idea ranked first sits at the end of that chain.
- The table of domain pairs shows the one pair of the owner's domains that has not met on this opening, which is
  a next step the owner can take or leave.
- A text before the yes, a reply from the hub, an open objection and a failing check have a shape.

Where it still falls short:

1. **The requests list is invented.** The suite keeps no record of what the owner asked from a page. How a
   press reaches Claude is one sentence on the page (Claude reads the requests at the start of its next turn)
   and is not designed. This is the part that decides whether the interface is a workbench or a reading room.
2. **The records still speak in their own words.** "Known already?", "How far to trust it", a decision's
   "what it binds" and a technique's "where we used it" are shown as recorded, and the records name files and
   checks. That is honest and not plain. Styling cannot mend it; the records would have to be written in plain
   words to begin with.
3. **The plain lines are mine and unchecked.** The owner would judge an idea by Claude's paraphrase of it. Each
   line says so, and that is as far as a sketch can go.
4. **Nothing is cut any more, and the price is length.** The text's page is about four screens, Decisions and
   Feedback more. The built pages need rows that open in place, which a still picture cannot show.
5. **The hub side is still thin**: a shortlist of six read from the asks alone, and lines of attack named by
   a long ask nobody can judge at a glance. Both need the hub back.
6. **The line of descent is nearly flat**, because run 1 was. It will earn its place when a later run builds
   on earlier ideas.
7. **Still missing**: an account of time and cost for one opening, and a line on real pages saying what
   Claude is doing now (it is drawn only on the two example pages).

Would I use it as it is drawn? For reading a text before a yes, for seeing where an opening stands and for
choosing the next step of the search: yes. For following the mathematics: only through the plain lines,
and those need the owner to try them.

## Claude's own look at the third version

Written on 2026-12-31 while the critics of round 1 were looking, before reading any of their reports.

**Is it useful, organised software for the owner and Claude to work through the openings?** For deciding
together it is now closer than anything before: everything that needs the owner's word is in one place, each
as a short question with choices, and one paste brings all the answers to Claude. For reading it is better
organised, and the walls are folded. Six things still fall short:

1. **An answer reaches Claude by copy and paste.** It works today, and it is a way round a backend that does
   not exist. After the paste nothing on the page shows that Claude recorded the answer: "sent, picked up,
   answered" is still a list of example rows.
2. **Choices and notes live in one browser.** Another browser, or a cleared one, has none of what was not yet
   copied.
3. **The questions are Claude's wording, and so is the sorting.** Claude chose which three things it decided
   itself and which two come up later. The owner may sort them differently; a note can say so.
4. **Folding hides a wall; it does not remove it.** The documents hold about 84,000 words. Only one has a
   summary of three lines. Each would need one, and the longest would need rewriting to be read at all.
5. **The pages of an opening still speak in the records' own words.** Statements, evidence, feedback and the
   text had their detail tables folded and nothing else changed.
6. **Nobody has pressed anything by hand.** The example pictures show that choosing, noting and listing run;
   copying, clearing, taking Claude's picks and searching were not run.

The seven shortfalls listed for the second version below still hold, except that a press now reaches Claude
in the one way described above.


## What the critics of round 1 found (2026-12-31)

Four critics looked at the third version: 7.2 of 10 on average against 6.1 for the first version, with the bar
at 8 not met. The scores, all 34 points and the answer to each are in
`docs/testing/critics/interface-sketches.md`. In short:

| | What they found | State |
|---|---|---|
| Best pages | For you and Documents: one question a card, Claude's pick showing, a note beside it; one line a document | kept; the critics ask for the same pattern elsewhere |
| Went backwards | Ideas, ranked (a wall since it gained its reasons) and the drawing of where ideas came from | open, points 9 and 20 |
| Still walls | Feedback; the hub's directions, where our side's lines also have no plain-words name | open, points 10 and 18 |
| Marks and words | dashed, violet and the small squares each mean several things; "checked" is a stage and a trust word; several things have several names | open, points 11 to 14 |
| Deciding where the work is | no choose-and-note card for the next step, for the yes on a text or after posting; no note on one sentence or one proof step | open, points 15 to 17; a proposal, the owner's to accept |
| Sending | a note left on a document did not show in the list to send | mended: it was a fault of the example picture, point 1 |

Changed after the round, each "changed (waiting for a decision)" like the rest of the third version: the eight
mended points (1 to 8 in the critics' log); a reading page for every listed document, folded like the one
sketched (18 more pages, `doc-*.html`, not pictured; the owner's own exploration manual is the exception: its
page names the file and does not copy its text); and a script that presses the choices, the notes, the
picks, the copy text, the clearing and the search in Edge (`builder/selftest.py`), which answers the last of
the six shortfalls above in part: a script has pressed them, a person has not.

## Certainty

| What | How sure | It rests on | What would raise it |
|---|---|---|---|
| The pages cover the owner's tasks | 85% | Each of the eight tasks the critics tried has its pages now, with the states that were missing; the links between them are checked by the builder | Critics trying the tasks on the second version |
| The organisation (an opening with seven tabs, three side groups) is right | 75% | Three critics asked for fewer tabs and one laid out this grouping; the owner has not used it | The owner clicking through the sketches |
| The owner wants to act from a page, not only look | 60% | The tasks they listed are things to do; the critics judged steering the largest gap; the owner has not said so | Their answer |
| The drawings carry what the work needs | 65% | The line of descent and the domain pairs are read from the log; the run went wide, so the descent is mostly one level deep | A second round of critics; a second run's data |
| The owner can follow what an idea says | 60% | One plain line on each idea, written by Claude and checked by nobody; not tried on the owner | The owner reading five of them |
| The second version would meet the critics' bar of 8 | 50% | Every point taken was drawn; no critic has seen it | A second round, which needs the owner's yes |
| It can be built as sketched from the records we have | 80% | The pages are filled from the records by the builder; four things on them are records the suite does not keep yet (the requests, the plain lines, each sentence's exact words in a trace, the cost unit) | A plan to build, with its own certainty table |

## Not in the sketches

A view across openings and a time line (the critics' point 27; three openings fit on Today); pages for the
other two openings, whose ideas are still in their logs; each sentence lighting up in the text beside its row
(the trace records sentences in short, not word for word); what each of the hub's lines of attack is about in
plain words (it needs the hub's threads); a question to another model as it is being asked; a model's own
words in the feedback tables (they are kept on this computer and are not in the repository); what a filter or
a search shows; narrow screens.
