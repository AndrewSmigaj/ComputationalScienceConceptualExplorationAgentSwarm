Claude Opus 5.5 (claude-opus-5-5)

```json
{"model": "Claude Opus 5.5 (claude-opus-5-5)", "pages": 2, "parts": 49,
 "understand": {"at once": 35, "with effort": 13, "not understood": 1},
 "use": {"as expected": 4, "works but surprised me": 3, "cannot tell what it would do": 0, "cannot be used": 0, "nothing to use": 42},
 "worth": {"needed": 5, "useful": 39, "in the way": 1, "something is missing here": 4},
 "examples": {"first day": "with effort", "run going": "with effort", "posted": "with effort", "point open": "with effort", "check out of date": "with effort", "check fails": "not plain", "hundreds": "plain"},
 "presses": 21, "not_done": 0, "refused_on_your_side": 0,
 "top": [
  "After a post, the posted text cannot be read in the suite. The Text page opens with 'No text of this opening is on its way out', its list entries do not open, and the Summary's link to the posted text lands on that same page. The hub's question also drops off the Summary, and no page says where the hub's answer will show.",
  "Trouble does not reach the Summary, and the pages contradict themselves. With a point open, the Summary still says 'every point was tested' and shows the stage as dashed (waiting), not red. With a failing check, the Evidence tile reads 'all up to date' beside a button saying '1 check is not up to date'. The failing output cannot be opened, and the five statements it holds up keep 'partly checked'.",
  "The run controls do not follow what was pressed. After Pause or Stop, the page still says 'Run 1 · going' and 'While run 1 is going', and it still offers Pause and Stop again. The one sign of the change is a small violet line.",
  "Ideas by attempt never says what it is for beside Ranked, which already has a 'How far it got' column. It has one filter where Ranked has five, gives no sign it is filtered, and loses the view and the filter on the way back from an idea. It drops the dead-end mark, and at 312 ideas one column runs eight screens.",
  "Marks and words is a four-screen reference with no list of sections and no way in from a mark. Some words the pages use are missing (stage, set aside, the line, hold, steer), and one sample is no sample ('what it settles'). It contradicts the pages in places: 'our earlier work is no domain' while it sits in the Domain filter, and 'Claude runs an out-of-date check by itself' while Evidence waits for the owner's press."
 ]}
```

## 3. The two real pages, part by part

### Ideas, by attempt (REAL `/openings/475edf736ec8/ideas?view=attempts`)

**How I got there:** For you → the opening in the side bar → the "Ideas" tab → "Attempts" in the Ranked | Map | Attempts switch. This is the only way in. The Summary's tiles and the Ideas tiles lead to Ranked or to Statements, never to this view.

| Part | Understand | Use | Worth | What to change |
|---|---|---|---|---|
| The Ranked / Map / Attempts switch | with effort: "Attempts" does not say what it shows, and the owner could take it for the search's steps | as expected: it switches the view, and the address gains `?view=attempts` | useful | Name it by what it shows, e.g. "By stage" |
| Lead line ("how far the work on each idea got … a card cannot be dragged") | with effort: the placing rule has to be read twice; the sentence about dragging answers a question nobody asked | nothing to use | useful | Open with what the view is for ("where the work on every idea stands, and where it stalls"); drop the dragging sentence |
| Domain filter and "Show" | at once | works but surprised me: Biology left 4 cards and the counts changed. But this is the only filter (Ranked has five), nothing says "4 of 14 shown", and "Ranked" drops the filter | useful | Same filters as Ranked, a "4 of 14 shown · show all" line, and keep the filter across views |
| Legend of dots (checked, partly checked, by hand, cited) | at once | nothing to use | useful | |
| Column "No statement yet · 5" | with effort: it also holds ideas marked "not worked on", which the Key says is a different state | nothing to use | useful | A name that covers both, e.g. "Nothing to check yet", or two columns |
| Column "Written as a statement · 0" | with effort: 0 here, while the same page's tiles (in Ranked) say "7 worked into a statement". Only the placing rule explains it | nothing to use | useful | Label every column count "stopped here" |
| Column "A check passes · 2" | at once | nothing to use | useful | |
| Column "Looked at · 4" | at once | nothing to use | useful | |
| Column "In a text · 1" | at once | nothing to use | useful | |
| Column "On the hub · 0" | at once | nothing to use | useful | |
| A card (number, short name) | at once | as expected: the card opened R-4's page | needed | |
| Statement chips on a card (S7 with its dot) | at once, with the legend | works but surprised me: the chip is not a link of its own, so pressing S7 opens the idea, not the statement (on Ranked, S7 is its own link) | useful | Link each chip to its statement |
| "ranked 1 of 11 · 4 looks" | with effort: "looks" is a word of the suite's own | nothing to use | useful | "4 looks by other models" |
| Domain tags (ML, Bio, Aero, Earlier; two tags on one card) | with effort: "Earlier" is a guess, and nothing says two tags mean two domains collided | nothing to use | useful | |
| Set aside · 2 ("each with the reason it is kept") | with effort: Ranked calls it "why it was set aside". R-8's ✕ dead end is not shown, and neither card says how far it got | as expected: the cards link to the ideas | something is missing here: the dead-end or known-technique mark, and "Bring back", which Ranked has | Show the ✕ and the reason's kind, and offer "Bring back" |
| "Reading the columns" box | at once | nothing to use | useful | |
| The way back from an idea (breadcrumb "Ideas", "All the ideas of this opening") | at once | works but surprised me: both land on Ranked with no filter, not on this view | something is missing here: a return to the view one came from | Carry the view and filter into the idea's links |

**Beside the other two views.** Ranked already has a "How far it got" column with the same stages. The board adds one thing: seeing at a glance where the work piles up. That is real at 14 ideas, where four cards wait at "Looked at" and none has gone on. The page never says so, though, so the owner is left to guess why there are three views. The board offers nothing to do. At 312 ideas (EXAMPLES) the "No statement yet" column holds 60 cards in one column, eight screens deep, beside an empty page. Ranked folds that list at 25; the board does not.

### Marks and words (REAL `/key`, reached by "Key" in the top bar)

| Part | Understand | Use | Worth | What to change |
|---|---|---|---|---|
| Title and lead line | at once | nothing to use | useful | |
| Mark: dashed outline, "waits" | at once | nothing to use | useful | Drop "for you": the conditions list uses violet for "waits for you". The posted Summary also uses dashed for "written for an earlier wording", which is not waiting |
| Mark: violet chip, "yours to choose" / "asked for now" | at once | nothing to use | useful | |
| Mark: trust dots (five words) | at once | nothing to use | useful | |
| Mark: five boxes and a word (an idea's stage) | at once | nothing to use | useful | Say they are the same stages as the columns of Ideas by attempt |
| Mark: empty boxes, "not worked on" / "no statement yet" | at once | nothing to use | useful | |
| Mark: ✕ dead end | at once | nothing to use | useful | (The board leaves it out; see above) |
| Mark: row of stages | at once | nothing to use | useful | |
| Mark: "in hand" violet dot | at once | nothing to use | useful | |
| Mark: list of conditions (tick, dashed dots, violet dots) | with effort: three near-identical circles | nothing to use | useful | |
| Mark: ring round S1 | with effort: "the text that waits". Which text, once none waits or two do? | nothing to use | useful | "a text on its way out rests on it" |
| Mark: black domain tag; hollow "Earlier … which is no domain" | with effort: the Domain filter on Ideas lists "Our earlier work" as a domain | nothing to use | useful | Make the key and the filter agree |
| Mark: Y / C / M | at once | nothing to use | useful | |
| Mark: HUB words | at once | nothing to use | needed | |
| Mark: CLAUDE'S READING | at once | nothing to use | needed | |
| Mark: EXAMPLE | at once | nothing to use | useful | |
| Mark: grey page | at once | nothing to use | useful | |
| Mark: red | at once | nothing to use | useful | |
| Name: R-4 | at once | nothing to use | useful | |
| Name: S7 | at once | nothing to use | useful | |
| Name: D28 | at once | nothing to use | useful | |
| Name: "what it settles" | not understood: the sample is plain words, so I could not tell which mark it describes; only afterwards did I work out it means a check's name | nothing to use | in the way | Use a real check name as the sample, e.g. "The family against brute force" |
| Name: S3 (a) | at once | nothing to use | useful | |
| Name: Level 1 to Level 7 | with effort: the pages show "L1"–"L7", not "Level 1" | nothing to use | useful | Show "L3" as the sample |
| Name: 475edf736ec8 | at once | nothing to use | useful | |
| Table: how far a statement is trusted | at once | nothing to use | something is missing here: what a failing or out-of-date check does to the word. In the failing-check example the word stays "partly checked" | Add one line for each |
| Table: the 38 words | with effort: many of the words explained are the suite's own (a picture, a look, the five kinds of look, in force, kept and sent, moved by you, an earlier wording). It is one long list in no order. "The lead's measure" admits "the records call it the lead's yardstick", and Ideas and Evidence use both names | nothing to use | something is missing here: words the pages use are not in it (stage, set aside, filtering and the line, hold, steer, condition), and there is no grouping and no way to jump | Group it (the search; trust and looks; the hub; your requests), add the missing words, use one name for the lead's measure |
| Table: words of the mathematics | at once: plain, and marked as Claude's reading | nothing to use | needed | Say that the other two openings have none yet, or give theirs |
| Link "The opening: How slowly …" | at once | as expected: opened the opening's Summary | useful | |
| Table: when something is wrong | at once | nothing to use | needed | (The pages do not keep its promise that trouble shows on the Summary; see the states) |
| "The rule" (red only for wrong) | at once | nothing to use | useful | |
| What Claude does by itself | with effort: "a failed question", "a refusal" | nothing to use | useful | Align "runs a check again when it is out of date" with Evidence, where the rerun waits for the owner's press and send |

The frame did not stand in my way. One note on it: the top bar says "Key", while the side bar and the page's heading say "Marks and words", so one page has two names.

## 4. The seven states (EXAMPLES)

**An opening on its first day** (`first-day/summary`): *with effort.*
- What happened: plain. It was handed over, and everything else is empty or "not yet".
- Not plain: the question itself is not shown. "The question our text answers" says no question is kept because no text is on its way out, so on day one the owner cannot read what the opening asks.
- "Next" says "nothing waits here", which does not tell the owner what comes first (the first step of the search?) or who acts.
- "Read: not recorded" could mean not done or done but not written down.
- No presses asked for.

**A run of the search is going** (`run-going/exploration`): *with effort.*
- What happened: plain. "Run 1 · going", "Step 15 is in hand: from R-4 …", and step 15 sits "in hand" in the tree.
- Not plain:
  - No time shows when step 15 began, so the owner cannot tell a slow step from a stuck one.
  - "14 steps written" sits beside "14 ideas in 15 steps" in the question below.
  - R-4's row in the table of starting points reads "aerodynamics ()", with empty brackets.
- Presses:
  - **Pause after this step**: a violet line "Paused by you · In force since 2 Jan, 06:52" and a "Go on" button appeared. But the chip still said "Run 1 · going", the heading "While run 1 is going", the top line "A run is going: you can pause it or stop it", and "Pause after this step" was still offered.
  - **Go on**: back as before, with no trace.
  - **Stop the run** with "A critic's try: stopping to see what the stop does": "Stopped by you · In force since … Your reason: …" and "Undo the stop" appeared. Again the heading, the chip, "Pause" and "Stop the run" all stayed as if the run were going. "The log is closed at the step in hand" does not say whether step 15's idea is kept.
  - **Undo the stop**: back as before; the reason is gone from the page.
- "It ends your hold at once, and the run may go on" uses a third word, "hold", with "may" where the owner wants "will".

**A text has been posted** (`posted/summary`, `posted/text`): *with effort.*
- What happened: plain on the Summary. The last stage reads "On the hub: posted 2 Jan", and Lately has "… was posted on the hub" at 09:14.
- Not plain:
  - Claude's reading above still says "a text that waits to be posted". The only flag is a faint dashed "written for an earlier wording", a phrase the Key uses for looks, not readings.
  - "How far to trust it" now counts all 17 statements instead of the posted text's 7.
  - The hub's question has vanished ("No text of this opening is on its way out, so no question … is kept").
  - The opening's header has lost its status chip and gained no "posted" one.
  - The side bar says "17 statements · no text on its way out", and the frame still says "The hub is switched off".
  - The Text page leads with the heading "No text of this opening is on its way out". The posted text is listed ("The answer, second trial · posted 2 Jan") but cannot be opened: the entry has no number to press.
  - Nothing says where the hub's answer will show, or whether anyone looks for it. The Attempts column "On the hub" promises "with what the hub answered".
- Press: Lately's link "The answer to the hub's question, second trial" led to that same Text page, a dead end.

**Another model's point is open** (`point-open/statements`, `summary`, `text`): *with effort.*
- Plain on Text: "Ready when 8 of 10", with a red ✕ on "No statement the text uses has an open point · S3: an open objection". The yes stands and its three choices are clear.
- Plain on Statements: S3's row carries a red "a point is open".
- Not plain:
  - The Statements line "1 statement has a point open" is plain text with no link or filter, so the owner must scan 17 rows.
  - "S3: an open objection" on Text cannot be pressed, and "objection" is a fourth word for a point.
  - The Summary breaks the Key's own rule that trouble shows there. Its top still says "every point was tested". The last stage is dashed ("waits: 8 of 10 conditions met"), not red. "Next" says "Get the text ready to go … 8 of 10 conditions are met" without naming the open point. Only a tile far down reads "1 points still open", not red and ungrammatical.
  - No page says what Claude is doing about the point, or whether the owner is needed.
- No presses asked for.

**A check is out of date** (`check-out-of-date/evidence`): *with effort.*
- Plain: the tile "15 of 16 up to date", the dashed "out of date" on the row of "The family against brute force", and "Run what is out of date: … about 4 s … Claude starts it at its next turn".
- Not plain:
  - Which file changed, and when.
  - That the text is held because of it. Only the side bar's "not ready" says so; the page does not.
  - The banner calls the check "mk", a name shown nowhere else.
  - The Key says Claude reruns an out-of-date check by itself, but here a 4-second rerun waits for the owner's press, a send, and Claude's next turn.

**A check fails** (`check-fails/evidence`, `check-fails/statements`): *not plain.*
- Plain: the row of "The family against brute force" shows a red "fails 2 Jan, 10:00", and on Statements five rows carry a red "a check fails".
- Not plain:
  - The top tiles say "15 of 16 checks pass", not red, and "all up to date". Right below, the only action reads "Run what is out of date: 1 check is not up to date".
  - Which value did not come out cannot be seen: "its file and its last output" looks like a button but cannot be pressed.
  - Nothing says what Claude is doing (the Key says "looked into and reported").
  - On Statements the five statements keep "partly checked". The trust counts at the top are unchanged, so the owner cannot tell whether to trust S1 and S3, both in the text.
  - The red chips do not link to the failing check.

**A search of hundreds of ideas** (`hundreds/exploration`, `hundreds/ideas`): *plain.*
- Plain:
  - "Where to start next", below the building form, lists the candidates no step has started from, best first, each with its gain and "Start a step here".
  - Folded branches say "22 ideas under it · 3 candidates".
  - On Ideas, "The line" has its reason and Move up / Move down. The 61 below the line show 25 at a time, and the 245 set aside are folded by reason.
- Press: opened the folded branch "step 3 … 8 ideas under it · 1 candidate". It opened in place and showed step 4 (R-4) and step 30. The tree does not mark which of them is the candidate; I knew R-4 only from "Where to start next".
- Not plain:
  - The tile says "6 candidates", while the list heading says "Candidates · 5" (the sixth is in a text).
  - The "Start from" list of the step form holds 312 entries.
  - The board view (Attempts) does not fold: one column of 60 cards runs eight screens.

## 5. What is good and should be kept

- On the board, trust (dots on statements) is kept apart from stage (the column), with "A column is a stage, not a verdict". "ranked 1 of 11" ties the board to the ranked list.
- The Key's marks for safety and authorship: HUB words "never acted on", CLAUDE'S READING "nobody has checked it", and red only for something wrong. The "When something is wrong" table says where each kind of trouble shows.
- The plain-words mathematics table, marked as Claude's reading.
- Pause and Stop are in force at once, with the time, the reason kept and shown, and an undo.
- Text's "Ready when" list: a red ✕ naming the statement, and "after that look: … was moved" under a passed condition.
- At scale: "Where to start next" with reasons, branch counts of candidates, a movable line with its reason, set-asides grouped by reason and folded, and "How the filter works" marked as proposed.
- Every example says at its top exactly what is made up.

## 6. What is missing altogether

- A way from any mark or word on a page to its entry in the Key. The Key itself has no list of sections and no search.
- For a posted text: the text as it went, and where the hub's answer will appear.
- In every trouble state, one line on the Summary: what is wrong, what it holds, what Claude is doing about it, and whether the owner is needed.
- For a run: when the step in hand began.
- A "has trouble" filter on Statements.
- A note on any view saying what it is for compared with the others (Ranked, Map, Attempts).

## 7. Changes that would help the owner most, in order

1. **Posted:** on Text, open the posted text ("Posted 2 Jan", the text as it went, and where the hub's answer will show). Keep the hub's question on the Summary, and correct Claude's reading.
2. **Trouble on the Summary:** make it red and named at the top, as the Key promises ("S3 has an open point; the text is held; Claude is testing it"). Drop "every point was tested" while a point is open. Link "S3: an open objection" and the red chips to the point or the check.
3. **Check fails:** make the failing output openable (which value, and what came out). Fix "all up to date" beside "1 check is not up to date", and label the button "Run the failing check again". Say what the failure does to each statement's trust word.
4. **Run controls:** after Pause or Stop, change the chip and heading ("pausing after step 15", "stopped"), and hide the button just pressed. Show when the step in hand began. Fix "aerodynamics ()".
5. **First day:** show the hub's question, and make "Next" say what comes first and who acts.
6. **Ideas by attempt, purpose and route:** say what it is for, rename the tab, use Ranked's filters with an "n of 14 shown" line, and keep the view and filter on the way back from an idea.
7. **Ideas by attempt, at scale and on the cards:** fold long columns as Ranked does, link statement chips to their statements, show ✕ dead end and the set-aside kind, say cards are in ranked order, and count "stopped here".
8. **Key, finding one's way:** add a list of sections at the top and group the 38 words. Add the missing words (stage, set aside, the line, hold, steer, condition), and fix the "what it settles" sample.
9. **Key, agreeing with the pages:** "our earlier work" and the Domain filter; Claude's rerun of out-of-date checks and the Evidence button; dashed "waits for you" against violet; one name for the lead's measure; "Level 3" against "L3"; one word for a point (not also "objection").
10. **Hundreds:** mark the candidate inside an opened branch of the tree, and replace the 312-entry "Start from" list with a search or "start from here" in the tree.

## 8. What I could not judge, and where the command differs from a person's browser

- I could not hover. Evidence says "Point at a statement's number to see its name", and the dotted-underlined entries in the posted Text list may be hover notes rather than links.
- I could not judge a narrow window: whether six board columns or the Key's wide tables fit.
- I could not judge keyboard use.
- I could not tell whether a pause or stop actually reaches Claude mid-run.
- A person has a Back button, which would probably return to the board with its filter. The command does not, so the way-back finding matters less for someone who uses Back.
- On two long pages (hundreds, Exploration and Ideas) the command cut its printed words and kept the whole in a file it wrote from my own visit; I read the rest there.
- The command lists what can be pressed. That is how I knew "its file and its last output" and the posted text's entries cannot be pressed. A person would only learn it by trying, after being invited by the button-like or underlined look.
- No press was refused on my side, and no step printed NOT DONE.
