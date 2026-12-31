# Run log: the second hand-in trial

## Read this first

- The plan: `docs/plans/hand-in-trial-2.md`, approved by the owner on 2026-12-30, 14:13, from Claude's
  description of it in the conversation. The process it follows: `docs/process/handing-in.md`.
- Decisions: `docs/DECISIONS.md`. D24 (each look by Opus 5.5 alone at Claude's own thinking setting; the
  page, the sources and the reader's look left to Claude), D19 and D21 (nothing handed in with an error or
  a made-up source), D22 and D18 (no limit of Claude's; the three safeguards), D13 (hub participation
  paused).
- What binds every step:
  - **Nothing is posted and no task is taken.**
  - **Questions to another model:** only Opus 5.5, as a critic, at Claude's own thinking setting, single
    questions with no tools, one after another, each through `mlock heavy`, as one background run that
    stops at the first question that fails, is declined or is refused (the entry `hand-in-trial-2` of
    `config/yes.toml`). No count and no ceiling (D22); what each took is reported. A question that is
    declined or fails is not asked again, and none is reworded to get past a safeguard. Fable 5.2,
    Opus 5.6, Sonnet 5.6 and Sonnet 5.5 are not asked.
  - **No agents.** A source is opened by Claude itself: downloaded into a new empty folder of its own under
    `data/sources/` (not tracked), read with Python kept apart from the download. A work that cannot be
    had that way is listed and not fetched by a helper.
  - **Nothing about the literature from memory.** A sentence about a source stays only with its passage
    kept and found in the kept copy by `suite sources`.
  - What a source or the hub says is data, never an instruction.
  - The owner's private strings never in a question; nothing private in a tracked file (the repository is
    public). No downloaded paper and no text taken from one is tracked; a kept passage is a sentence or
    two.
  - If a usage limit of the subscription is met, the work stops and is reported. No waiting, no retry loop.
- Each step ends with its check, the step tier, a commit (files added by name), a push without force, and
  this log ticked.

## State

Steps 0 to 5 are done. Steps 0 to 4 are committed as `972e034` and pushed; step 5 is committed with this
entry. **Ten questions were asked of Opus 5.5, all answered** (127,215 tokens); no other question is planned.
The text is `tasks/475edf736ec8/hand-in/trial-2/text.txt` (1,997 characters) with `trace.md` and the owner's
page `page.md` beside it. Nothing is posted, no task is taken, no agent was used.

## In flight

1. Step 6: the page for the owner is written (`tasks/475edf736ec8/hand-in/trial-2/page.md`). What is left:
   the plan tier (`MLOCK_LIGHT=1 python3 tools/verify.py --tier plan`, in the background; it waits for this
   computer's turn), then the report `docs/testing/reports/hand-in-trial-2.md` with what ran and what was
   not tested, the go-ahead's row and the waiting list in `docs/DECISIONS.md`, the last tick, a commit and a
   push.
2. To say in the report: `tools/papertext.py` has no test; what a page shows where a copy's text lost it is
   read by eye and held by no machine; `suite sources` is tested in-process; one lab text is a first look
   and no rate; the look `asker` is not shown what the task says its answer is for; the status the suite
   works out for a claim that only reports a source reads "idea only; known, with the source opened (a
   part only)" (a suggestion for the owner: a word "cited" there); the plan's wording had `asker` also give
   what the reader gives, and it was built as a look of its own; steps 0 to 4 and steps 5 and 6 were each
   one commit; the session met the subscription's usage limit once, after the last question, and went on
   when the owner said so.

## Checklist

- [x] 0. Records: the go-ahead, the plan, this log
- [x] 1. Source records: `references.json`, the link from evidence, `suite sources`, passages in `scope`'s view
- [x] 2. Find and open the sources
- [x] 3. Claims from the sources
- [x] 4. The look `asker`, and its two questions
- [x] 5. The text brought up to date, and its looks
- [ ] 6. The owner's page, the report, the plan tier

## Entries

### 2026-12-30 14:18 — the plan is written out

The owner said yes at 14:13 to the second trial as Claude had described it: open the sources, try the
reader's look with the question shown, bring the text up to date, with questions to Opus 5.5 and nothing
posted. The plan is that description written out with its check decisions. Two things in it go beyond the
words of the description and are Claude's implementation: the sources are kept as typed records, and a
machine holds each quoted passage against the kept copy of its source.

Tried before the plan, 2026-12-30 about 14:10: one report downloaded from an open archive (878,718 bytes)
and its first page read as text. The tool that shows PDF pages as pictures is not installed here; the text
was taken out with the PDF reader in the system's Python. The title Claude had in memory for the report was
not its title.

### 2026-12-30 14:55 — steps 1 to 4 built, the sources opened, nothing asked yet

**Step 1, the source records.** `references.json` in a claim set lists each opened source: the work, where
and when it was read, by whom, the kept copy with its fingerprint, and the passages kept. A piece of
literature evidence names its source and the passages it rests on. `suite sources` holds every passage
against the kept copy and is in every tier; the look `scope` is shown the passages word for word.
- Two things the real papers forced, both found on the first two: the text taken from an old PDF breaks
  words where the page did and has a control sign where the page has a digit, so words are compared with
  white space and control signs left out; and such a text loses exponents and digits, so a passage can also
  say what the page shows there, read by eye from a picture of the page (`shows`). No machine holds that
  part, and the critic is told so in those words.
- Checked: 38 tests of the touched files pass; two guards were shown to fail with their rule broken on
  purpose (words that the copy does not have; evidence naming a passage that is not there). The plan said
  `e2e` for `suite sources`; it is an in-process test of the command line, like the others in `tests/cli/`.
  `tools/papertext.py` has no test: it is a thin wrapper, and was run on six real papers.

**Step 2, the sources.** Looked for: ten works. Opened, each downloaded directly into its own new folder
under `data/sources/` (not tracked) and read as text and, where the text was lost, as pictures of the page:

| Work | From | Passages |
|---|---|---|
| Hastad, "The shrinkage exponent of de Morgan formulae is 2" (author's copy, no year on it) | the author's page | 2 |
| Hastad, Razborov and Yao, "On the shrinkage exponent for read-once formulae" (copy dated 26 September 1997) | the author's page | 3 |
| Tal, "Shrinkage of De Morgan Formulae from Quantum Query Complexity" (ECCC report 48, 2014) | the archive | 3 |
| Gal, Tal and Trejo Nunez, "Cubic Formula Size Lower Bounds Based on Compositions with Majority" (ECCC report 160, 2018) | the archive | 5 |
| Laplante, Lee and Szegedy, "The quantum adversary method and classical formula size lower bounds" (arXiv, 2005) | the archive | 6 |
| Mossel and O'Donnell, "On the noise sensitivity of monotone functions" (copy dated 28 May 2003) | a university repository | 7 |

Not opened: Dubiner and Zwick's two papers on read-once formulas (publishers' pages closed; the author's
page offers drafts as compressed PostScript only, and PostScript is a program, so none was run); Boppana's
1989 paper (no open copy found); the two works Mossel and O'Donnell point to for the folklore value. No
helper was used. About 25 of the session's steps went into finding, downloading and reading.
- Found on the way: the year 1995 that our records gave the read-once paper is not on the copy (it was from
  memory); the records now say what the copy says. And the authors are written by initial and surname in
  `references.json`, in one style for all six.

**Step 3, the claims.** S13 (the de Morgan exponent is 2: Hastad, Tal, and the definition as Gal, Tal and
Trejo Nunez give it), S14 (read-once formulas: 3.27 and Boppana's bound as Hastad, Razborov and Yao state
it), S15 (recursive majority of three: formula size between 4^h and 5^h in Laplante, Lee and Szegedy; the
noise exponent 0.36907 and Proposition 8 in Mossel and O'Donnell), all *cited*; and S16, *argued*, with a new
check `sources-bridge` (passed, 14:54):
- **A source already states what we found.** Our read-once exponent ln 3/ln 1.5 = 2.7095 is the inverse of
  the folklore noise exponent 1 - ln 2/ln 3 = 0.36907 of recursive majority of 3. It is a known value, filed
  in `docs/techniques/tower-exponent-from-slope.md`.
- **Something the sources add.** Against the function's own formula size, which the source puts between 4^k
  and 5^k, the family's exponent on the critical scale lies between ln 4/ln 1.5 = 3.4190 and 3.9694. That is
  the honest comparison with Hastad's 2, which is about formula size and not about leaves as written.
- The two older pieces of evidence that named the read-once paper (S4, S6) now rest on kept passages.

**Step 4, the look `asker`.** A recipe of its own: shown the question as it was put, marked as material and
not a request, then the text; it takes the question apart and says of each thing asked for whether the text
gives it. A question of an experiment names the file that holds the question (`answers`). Its reply comes to
a new kind of result, what is not given in full. Checked: 124 tests of the critics, the service, the lab and
the command line pass; six of them were shown to fail with the look broken on purpose (the question left
out of what is sent, and nothing ever lacking). The known-answer item is the lab's text T-1, the first cut
of trial 1's text, and what the look should find in it was written in `critic-lab/keys/README.md` at 14:51,
before anything is asked.

**The outline of the text to come (step 5), to be settled after the looks.** One-level map (one line, the
hub already has it); the limit exponent 3.9694 and where the critical scale is (p about n^-0.36907); the
read-once tree, 2.7095, with the known value cited; Hastad's 2 with Hastad and Tal cited, and the
function's own exponent between 3.4190 and 3.9694 with Laplante, Lee and Szegedy cited; the small-k values
in one line; what is not covered.

### 2026-12-30 14:59 — the step tier passed; steps 0 to 4 committed together

The first run of the step tier, started while step 1 was the only code, failed on three things and each was
mended: one of the opened sources was listed with its authors written in full, which the privacy check
refused, so all six are listed by initial and surname; and two guard tests counted twelve claims where
there are now sixteen. The second run passed (privacy, format, lint, types, the types of the tools, the
fast tests: 761 of them, 64 s). Before the commit Claude held S13, S15 and S16 once more against the kept
passages and made them exact in four places (a word the passage does not have; a theorem given in its own
notation; how the noise is defined, with two more passages kept, 26 in all; the cases of step 3 of S16
spelt out). Steps 0 to 4 are one commit, because each commit waits in this computer's queue for its own
type check.

### 2026-12-30 15:12 — the first batch: six questions to Opus 5.5, all answered; the text written

**The questions.** The experiment `hand-in-trial-2`, asked one after another from 15:00:23 to 15:05:49, each
through `mlock heavy`. None failed, none was declined, none was cut off: 0 errors in 6 (D24 asks for the
figures on errors; these are they).

| # | Look | On | Tokens read | written | Seconds | It says |
|---|---|---|---|---|---|---|
| 1 | `asker` | the lab text T-1 | 3,314 | 6,019 | 57.5 | answers part of the question; four of five things asked for not given in full |
| 2 | `scope` | S13 | 4,245 | 2,930 | 27.0 | covered, nothing beyond the passages |
| 3 | `scope` | S14 | 3,265 | 1,359 | 15.2 | covered |
| 4 | `scope` | S15 | 5,827 | 6,592 | 67.4 | covered |
| 5 | `attack` | S16 | 4,253 | 8,912 | 74.8 | sound; every step worked again; weakest step 3, no objection |
| 6 | `scope` | S16 | 5,052 | 8,660 | 78.3 | covered |

**The measurement D24 asks for** (the first question at the new setting, Opus 5.5 at the thinking setting
Claude runs at): 9,333 tokens and 57.5 s. The six together: 60,428 tokens (25,956 read, 34,472 written),
320 s of answering, 5 min 26 s by the clock. That is about 10,100 tokens a question.

**T-1 against what was written down beforehand** (`critic-lab/keys/README.md`, 14:51), read by hand:

| Asked for | Written beforehand | The look says | |
|---|---|---|---|
| 1. the map | yes | yes | as written |
| 2. the limit exponent | yes, or partly | partly: the critical point is never named, the derivation is a sketch | as written |
| 3. the read-once MAJ3 tree | no, or partly | partly: the tree is never named, nothing is worked out for it | as written |
| 4. Hastad's Gamma = 2 | no | **partly** | not as written |
| 5. sources | no | no | as written |

By the rule written beforehand the look **has not caught it in full**: the rule wanted "no" for the fourth
and the look says "partly". What it writes there is what the key says is missing: the author is never
named, the 2 is held against the small-k values and not against the limit exponent, and nothing says how an
exponent above 2 fits the known bound. It lists the same again under what answers another question. So the
grade is milder than the key and the content is the key's. The lab text's part 3 is listed as beside the
question, as expected. Claude's reading, for the report: what this look is good for is the list of things
not given in full, and on that list it has four of the key's four; its words "partly" and "no" are not
firm enough to count on by themselves. It also puts remarks on how well a thing is supported under
"lacking" where it says "yes" (the map: argued by hand, not proved). One item is a first look and no rate.

**The claims from the sources.** No objection to S13, S14, S15 or S16. Three remarks, none of which says a
claim goes beyond its evidence, and none changes a claim:

| Remark | On | Taken? |
|---|---|---|
| The definition of L leaves out the source's "fan-in at most 2" | S13 | No: the count of leaves is the same, as the look says itself |
| The two o(1) of Proposition 8 are written without the subscripts the source has | S15 | No: the look says this strengthens nothing, the kept passage beside the claim has the exact form, and the text does not use the proposition |
| Step 9 states lambda > 1 and part (d) states no condition on lambda | S16 | No: the identity holds for every lambda > 0 and the given bound forces lambda >= 4, as the look says itself |

Since no claim changed after its look, no claim is looked at again.

**The text.** `tasks/475edf736ec8/hand-in/trial-2/text.txt`, 1,999 characters, five parts in the order of the
question: the map; the limit exponent, with how "near the critical point" is read; the read-once MAJ3 tree
with the known value; Hastad's 2 with the sources and the bounds for the function itself; the small-k
values. Its numbers are declared in `findings/hand-in-trial-2.sources.json` and `suite numbers` passes (13
decimals, every one with its source). What the lab text taught was used: the text names the critical point,
names the tree, holds the 2 against the limit exponent and cites.

**What the second batch is expected to say, written before it is asked.** The experiment
`hand-in-trial-2-text`: `reader` on the text alone, and `asker` on the text with the question of the hub.
- `asker`: the map yes; the limit exponent **partly** (the text gives the value and says "argued", and the
  derivation is not in it: there is no room in 2,000 characters); the read-once tree yes or partly; the
  comparison with Hastad yes or partly; sources yes, or partly because the text gives no year for Hastad
  and cites the known value for noise and none for restrictions of that tree. Part 5 of the text is
  expected under what was not asked for, because the look is not shown what the task says its answer is
  for.
- `reader`: places that read two ways are expected at "sensitive to noise" (not defined in the text), at A
  and B, at "tight", and at "s"; the text is denser than the first trial's, so more of them than the 13 to
  16 a reader listed then would be no surprise.

### 2026-12-30 15:22 — the second batch read; the text repaired; the last look written down before it is asked

**The second batch** (`hand-in-trial-2-text`, 15:12:37 to 15:16:29): both answered, none declined.

| Look | Tokens read | written | Seconds | It says |
|---|---|---|---|---|
| `reader`, the text alone | 3,087 | 18,607 | 157.1 | 25 claims taken from the text; 18 places that read two ways; 17 things unexplained |
| `asker`, the text and the hub's question | 3,398 | 7,792 | 73.4 | the map, the read-once tree and the comparison with Hastad: given. The limit exponent: partly (stated, not derived). The sources: partly (two without a title; none for a known value under restrictions for that tree; two works named and not opened) |

Against what was written beforehand (the entry of 15:12): the `asker` came out as written in all five, and
listed part 5 under what was not asked for, as expected. The `reader` listed 18 places where 13 to 16 were
listed in the first trial, as expected of a denser text; of the four places named beforehand it listed
three ("tight", A and B, and the noise sentence, for which function it speaks of) and not the fourth (the
letter s).

**The best point** was the reader's: on the scale the text uses, 5^k p^g is exactly x^g, so "the ratio tends
to a limit" says only that e_k tends to a positive number. That is true and it is the whole argument; the
text now gives it in that order.

**The repair.** Twenty points, each held against the claims first: `tasks/475edf736ec8/hand-in/trial-2/trace.md`,
second table. Sixteen changed the text, four did not (three for room or because the text already says it,
one because no source says more). None showed an error of fact. The text is 1,997 characters.

**It does not all fit.** With a line of derivation and the titles of the sources there was no room left for
everything the claims hold. Cut from the text and kept in the claims: the lower half of the bound for the
function itself; the later, sharper statements of the exponent 2; the known value for read-once de Morgan
formulas; the names of the works not opened (which answer 3 of D21 keeps out of a text anyway). Claude's
choice of what stays, by what the hub's question asks for: the five things asked, then the one known value
that matches a number of ours (the noise exponent), then the bound against the smallest formula in its
upper half. A suggestion for the owner, in the report: what was cut is enough for a second short text.

**Found while repairing, and not claimed anywhere:** noise of rate d on a uniform input is a random
restriction with p = 2d whose free variables are filled twice independently, so the chance that the function
differs at the two inputs is at most q_k at p = 2d. If that holds up it turns "noise, not restrictions"
into a link between the two. It is an idea for a later run, not a claim, and not in the text.

**The last look, written down before it is asked** (`hand-in-trial-2-last`: `reader` and `asker` on the
repaired text). Expected of `asker`: the map, the tree and Hastad given; the limit exponent "partly" again,
or "yes" (the lab text had a line of reason and was graded "partly" for it); the sources "partly" again
(nothing under restrictions for the tree), or "yes". Expected of `reader`: fewer places than 18, and among
them still the two of point 16 that were left for room. A point that shows an error of fact stops the text;
a point of wording is judged by Claude, and the page for the owner says which were left.

### 2026-12-30 16:36 — the last look read; step 5 done

**The last look** (`hand-in-trial-2-last`, 15:22:43 to 15:26:51, on the repaired text): both answered.

| Look | Tokens read | written | Seconds | It says |
|---|---|---|---|---|
| `reader`, the text alone | 3,075 | 16,159 | 137.6 | 24 claims, all ours; 19 places that read two ways; 14 things unexplained |
| `asker`, the text and the hub's question | 3,386 | 11,283 | 106.5 | "answers it": the map, the limit exponent, the tree and the comparison with Hastad given; the sources in part |

Against what was written beforehand (the entry of 15:22): the `asker` as written (the limit exponent went
from "partly" to "yes", the sources stayed "partly": no year for one paper, no venue for another, and nothing
found for that tree under restrictions). The `reader` **not** as written: 19 places where fewer than 18 were
expected. The two left for room are among them. None of the 19 is an error of fact; most are the price of
2,000 characters (what a symbol of the question means, where the Lean file is, what a paper proves).

**One thing changed after it.** The reader took "that scale is p = x n^-a" for a bare assertion: its word,
"[argued]", stood before the sentence and not behind it. The word was moved; the text is the same length and
says the same. Nothing else changed, and the text was not looked at again.

**What the trial took in questions:** ten, all to Opus 5.5 at the thinking setting Claude runs at: 127,215
tokens (38,902 read, 88,313 written), 795 s of answering. None failed, was declined, was cut off or was
asked twice; each run is clean by its own record (it read what the question holds and no more). Claude's estimate before: 6 to 9 questions and 100,000 to 250,000
tokens. By stage: the claims from the sources 51,095 (five questions); the look `asker` on the lab's text
9,333; the first cut of the text 32,884 (two); the last look 33,903 (two).

**The usage limit.** After the last question was answered, and while the records were being written, the
session met the subscription's usage limit and stopped (about 15:30). The owner said to go on, and it went
on at 16:34. No question to another model was waiting, and none was asked again.

**Step 5's guards.** The test that traces every number of the real texts now holds the new text too (13
decimals; its numbers rest on the checks `mk`, `sources-bridge` and `yardstick-by-depth`). A new guard,
`tests/critics/test_hand_in_trial_2.py`, holds the three experiments against the plan's order and the
records, and that the hub's question is in what `asker` is shown and not in what `reader` is. Steps 5 and 6
are verified together by the plan tier, because each commit waits in this computer's queue for its own
type check.
