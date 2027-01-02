"""The page of the text that goes to the hub: what it says, how each line of it is known, the ten conditions
it is ready by, and the owner's word on it.

Everything the page says is worked out here from the text as the rules show it (suite.domain.ready.TextNow).
The page can record two things, and both stop a post: the owner takes their yes back, or puts it on hold.
"My yes stands" lifts either. Lifting is a yes to a post, so it counts for Claude only once the owner has
written to it in the conversation; the page says so."""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from suite.domain import desk
from suite.domain.desk import Shown
from suite.domain.ready import CONDITIONS, RECORDED, Condition, How, Stands, TextNow
from suite.domain.texts import HOLD, TAKE_BACK, Point, Reading, Sentence, Word, on_the_desk
from suite.domain.trust import Attack
from suite.views import notes, site
from suite.views.for_you import ApprovedRow
from suite.views.notes import NOTE_MOST, Place
from suite.views.opening import looked_words
from suite.views.site import NOT_BUILT
from suite.views.wording import count, day, first_and_rest, plain, when

NO_TEXT = "No text of this opening is on its way out"
NO_TEXT_LEAD = "A text shows here once one is written to go to the hub."
LEAD = "The text that goes to the hub: what it says, how each line of it is known, and your word on it."
# The ten conditions in plain words, in the order the process page lists them. The page shows the process
# page's own wording to a pointer.
# The number of the condition that no statement the text uses has an open point.
NOTHING_OPEN = 3
IN_PLAIN_WORDS = (
    "Every sentence that claims something rests on a statement and says how it is known: proved, computed, "
    "argued, observed or cited.",
    "Every number comes from a check that passes and is up to date.",
    "No statement the text uses has an open point.",
    "Each statement the text uses has been looked at by another model, in its present wording.",
    "Every sentence about the literature has its source opened.",
    "Another model read this exact text as a reader would, and found nothing a reader would wrongly "
    "conclude.",
    "The text answers what the hub’s question asks, or says which part it leaves out.",
    "The privacy check passes on this exact text.",
    "The hub is read again just before posting.",
    "You have said yes to this exact text.",
)
MEANS = (
    (Word.PROVED, "proved: a Lean file compiles"),
    (Word.COMPUTED, "computed: a script’s output"),
    (Word.ARGUED, "argued: a proof by hand in numbered steps, no machine"),
    (Word.OBSERVED, "observed: a pattern from cases"),
    (Word.CITED, "cited: an opened source, the passage kept"),
    (Word.NOT_CHECKED, "not checked"),
)
NO_CLAIM = "no claim: a definition, a pointer or a limit"
LOOKS = {
    "attack": "one statement with its proof: argue against it, step by step",
    "scope": "a statement beside what its evidence covers: does it say more?",
    "reader": "the text alone: what would a reader take it to claim?",
    "asker": "the text beside the hub’s question, word for word: what is missing?",
}
READING_THE_LINES = (
    "The numbers at the left are not part of the text: they number its lines in the order they are read. "
    "A line is one sentence, or two short ones, and where a line begins is Claude’s reading. A note on a "
    "line goes to Claude with your answers; by itself a note does not hold the post."
)
ORDINALS = ("first", "second", "third", "fourth")
EARLIER_WORDING = "written for an earlier wording"

# The three presses of the owner's word on a text, by the value each sends.
STAND = "stand"
STANDS_LABEL, TAKE_BACK_LABEL, HOLD_LABEL = (
    "My yes stands",
    "Take my yes back",
    "Hold it: I have a question first",
)
STOPS = {TAKE_BACK: TAKE_BACK_LABEL, HOLD: HOLD_LABEL}
MORE = ("D21", "D19")  # the decisions behind the owner's word on a text


@dataclass(frozen=True)
class Listed:
    """One text in the list of an opening's texts."""

    title: str
    stands: str
    current: bool = False  # the one this page shows
    waits: bool = False  # it waits: for the owner or for the hub


@dataclass(frozen=True)
class Step:
    """One of the ten conditions."""

    state: str  # how it is drawn: done, hold (waits for something outside), now (waits for you), wrong
    words: str
    recorded: str  # the process page's own wording
    small: tuple[str, ...] = ()


@dataclass(frozen=True)
class Choice:
    value: str
    label: str
    effect: str
    on: bool = False  # how things stand now


@dataclass(frozen=True)
class YesCard:
    """The owner's word on the text: how their yes stands, and the three presses."""

    head: str
    state: str  # a few words at the card's corner
    about: str
    choices: tuple[Choice, ...]
    stopped: bool  # a stop is in force
    note: str  # the owner's own note on the stop, as they wrote it
    foot: str


@dataclass(frozen=True)
class Piece:
    """A run of words, or the number of a statement standing among them."""

    words: str
    statement: str = ""  # what the statement goes by, when the words are a statement's number
    href: str = ""  # and the statement's own page


@dataclass(frozen=True)
class HowKnown:
    """How one sentence is known."""

    lead: str  # which sentence of its line it is, where the line holds more than one
    word: str  # the words it carries; empty when it asserts nothing
    rests: tuple[Piece, ...]
    holds: str


@dataclass(frozen=True)
class LineRow:
    n: int
    words: str
    ends_part: bool
    hows: tuple[HowKnown, ...]
    goes_on: int = 0  # the line its sentence began on, when nothing new begins here
    place: Place | None = None  # where a note on the line is left; None when the pages have no desk


@dataclass(frozen=True)
class Brief:
    """A record's entry as its first sentence, with what follows one press away."""

    first: str
    rest: str = ""


@dataclass(frozen=True)
class PointRow:
    point: Brief
    verdict: str  # what the test came to, where the point did not simply stand
    looks: tuple[tuple[str, str], ...]  # each kind of look that raised it, and what that look is
    tested: Brief
    changed: Brief


@dataclass(frozen=True)
class Said:
    """Claude's plain words about something, and whether they were written for the words as they stand."""

    lead: str
    parts: tuple[str, ...] = ()
    stale: bool = False


@dataclass(frozen=True)
class Waiting:
    """One text, as its page shows it."""

    name: str
    mark: str  # what stands for the exact text the page shows; a press names it
    title: str
    met: str  # "9 of 10"
    steps: tuple[Step, ...]
    asks: Said | None  # what the hub's question asks
    question: str  # the hub's question, word for word: another account's words
    yes: YesCard | None  # None while no yes was given for this exact text
    no_yes: str  # what the page says in the card's place then
    says: Said | None
    hand: str  # how many asserting sentences are argued by hand only
    hand_more: str
    by_word: tuple[tuple[str, tuple[int, ...]], ...]  # each way of knowing, and the lines that carry it
    lines: tuple[LineRow, ...]
    lines_aside: str
    whole: str  # the exact text
    whole_aside: str
    points: tuple[PointRow, ...]
    points_aside: str
    trouble: tuple[str, ...]  # what is wrong with the record itself


@dataclass(frozen=True)
class StoppedIdea:
    """An idea the text rests on that the owner has stopped. The stop is on the idea: the text is not held
    by it, so its page says so where the owner gives their word on the text."""

    number: str
    name: str
    href: str
    statements: str  # the statements of the idea that the text rests on, by their numbers


@dataclass(frozen=True)
class TextPage:
    title: str
    lead: str
    listing: tuple[Listed, ...]
    text: Waiting | None
    stopped: tuple[StoppedIdea, ...] = ()
    # What every Text page says, whatever its text.
    reading_lines: str = READING_THE_LINES
    earlier_wording: str = EARLIER_WORDING
    more: tuple[str, ...] = MORE
    not_built: str = NOT_BUILT
    note_most: int = NOTE_MOST


def in_short(one: TextNow) -> str:
    """How a text stands, in the few words every page uses for it."""
    how = one.ready.how
    if how is How.POSTED and one.text.posted is not None:
        return f"posted {day(one.text.posted.at)}"
    return {
        How.SET_ASIDE: one.text.set_aside,
        How.NO_YES: "waits for your yes",
        How.YES_ENDED: "changed since your yes · waits for a new yes",
        How.TAKEN_BACK: "your yes does not stand · not posted",
        How.ON_HOLD: "your yes is on hold · not posted",
        How.STANDS_AGAIN: "your yes stands again · counts from your next message to Claude",
        How.NOT_READY: "text approved · not ready",
        How.WAITS_FOR_HUB: "text approved · waits for the hub",
        How.MAY_GO: "text approved · ready to go",
    }[how]


def waits(one: TextNow) -> bool:
    """Whether the text is approved and on its way: it goes when what it waits for is there."""
    return one.ready.how in (How.NOT_READY, How.WAITS_FOR_HUB, How.MAY_GO)


def in_the_pages_words(condition: Condition) -> tuple[str, ...]:
    """What a condition says, as the page shows it. The condition on open points names each statement with
    the record's word for how it stands ("an open objection"); every page calls that a point, and so does
    this one."""
    if condition.n != NOTHING_OPEN:
        return condition.says
    return tuple(_as_a_point(line) for line in condition.says)


def _as_a_point(line: str) -> str:
    claim, _, stands = line.partition(": ")
    try:
        return f"{claim}: {looked_words(Attack(stands))}"
    except ValueError:
        return line


def _step(condition: Condition, how: How) -> Step:
    state = {
        Stands.MET: "done",
        Stands.NOT_MET: "wrong",
        Stands.WAITS_FOR_HUB: "hold",
        Stands.WAITS_FOR_OWNER: "now",
    }[condition.stands]
    small = in_the_pages_words(condition)
    if condition.stands is Stands.WAITS_FOR_HUB:
        small = ("when the hub is back",)
    elif condition.stands is Stands.WAITS_FOR_OWNER:
        last = "counts from your next message to Claude" if how is How.STANDS_AGAIN else "waits for you"
        small = (last,)
    words = IN_PLAIN_WORDS[condition.n - 1]
    return Step(state=state, words=words, recorded=RECORDED[condition.n - 1], small=tuple(small))


def _goes(how: How) -> str:
    return "when the hub is back" if how is How.WAITS_FOR_HUB else "once every condition on this page is met"


def _choices(how: How) -> tuple[Choice, ...]:
    stands = how not in (How.TAKEN_BACK, How.ON_HOLD)
    undoes = (
        "This is how things are now, and pressing it undoes either choice below."
        if stands
        else "Pressing it undoes the choice in force below."
    )
    return (
        Choice(STAND, STANDS_LABEL, f"The text goes {_goes(how)}. {undoes}", on=stands),
        Choice(
            TAKE_BACK,
            TAKE_BACK_LABEL,
            "The post is not made. The text goes back to waiting for your yes, and that shows in your "
            "list. Nothing else changes.",
            on=how is How.TAKEN_BACK,
        ),
        Choice(
            HOLD,
            HOLD_LABEL,
            "Write the question in the note. Nothing is posted; Claude answers, and the text waits for a "
            "new yes from you.",
            on=how is How.ON_HOLD,
        ),
    )


def _yes_card(one: TextNow) -> YesCard | None:
    yes, how, stop = one.text.yes, one.ready.how, one.ready.held
    if yes is None or how in (How.NO_YES, How.YES_ENDED, How.POSTED, How.SET_ASIDE):
        return None
    about = (
        f"You said yes to this exact text on {when(yes.at)}, and the text has not changed since. It goes "
        f"{_goes(how)}, after one fresh look at the question; if the question has changed by then, nothing "
        f"is posted and Claude reports. {yes.note + ' ' if yes.note else ''}The two choices that stop the "
        "post are in force the moment you press them; they do not wait to be sent."
    )
    head, state, foot = "Your yes stands", "your yes stands", ""
    if stop is not None and stop.taken_back is None:
        head = (
            "Your yes is on hold: nothing is posted until you say yes again"
            if how is How.ON_HOLD
            else "Your yes is taken back: nothing will be posted"
        )
        state = f"in force since {when(stop.kept)}"
        foot = (
            f"In force from the press: it does not wait to be sent, and “{STANDS_LABEL}” undoes it. "
            "Claude is told as its next turn begins."
        )
    elif stop is not None and stop.taken_back is not None:
        head = "Your yes stands again: it counts from your next message to Claude"
        state = f"said on this page, {when(stop.taken_back)}"
        foot = (
            "A yes to a post counts only once you have written to Claude in the conversation, so it can "
            "never arrive while Claude works alone. Until then nothing is posted."
        )
    return YesCard(
        head=head,
        state=state,
        about=about,
        choices=_choices(how),
        stopped=stop is not None and stop.taken_back is None,
        note="" if stop is None or stop.taken_back is not None else stop.note,
        foot=foot,
    )


def _no_yes(one: TextNow) -> str:
    return {
        How.NO_YES: "You have not said yes to this text. It goes nowhere until you do.",
        How.YES_ENDED: "The text was changed after your yes, so that yes has ended. It goes nowhere until "
        "you have read it as it stands and said yes again.",
        How.POSTED: "This text was posted.",
        How.SET_ASIDE: f"This text is set aside: {one.text.set_aside}.",
    }.get(one.ready.how, "")


def lines_of(one: TextNow) -> dict[int, list[int]]:
    """For each sentence, by the number its record gives it, the lines of the page it stands on."""
    found: dict[int, list[int]] = {}
    for line in one.lines:
        for number in line.sentences:
            found.setdefault(number, []).append(line.n)
    return found


def in_lines(entry: str, where: Mapping[int, Sequence[int]]) -> str:
    """A record's entry that names a sentence by the record's own number, said by the line the sentence has
    on the page: a reader sees lines and never the record's numbers."""

    def said(found: re.Match[str]) -> str:
        word = "Line" if found.group(1) == "S" else "line"
        first = where.get(int(found.group(2)), [0])[0]
        if not found.group(4):
            return f"{word} {first}"
        return f"{word}s {first} {found.group(3)} {where.get(int(found.group(4)), [0])[0]}"

    return re.sub(r"\b([Ss])entences? (\d+)(?: (and|to) (\d+))?", said, entry)


def pieces(words: str, titles: Mapping[str, str], opening: str = "") -> tuple[Piece, ...]:
    """Running words in which the number of every statement of the opening stands apart, with what the
    statement goes by and, when the opening is named, the way to its page. `titles` are what the
    statements go by, by their numbers."""
    if not titles:
        return (Piece(words=words),) if words else ()

    def statement(number: str) -> Piece:
        href = site.statement_path(opening, number) if opening else ""
        return Piece(words=number, statement=titles[number], href=href)

    numbers = "|".join(re.escape(number) for number in sorted(titles, key=len, reverse=True))
    parts = re.split(rf"(?<![\w-])({numbers})(?![\w-])", words)
    # Split on one group, the parts are words and numbers by turns, beginning with words.
    return tuple(
        statement(part) if index % 2 else Piece(words=part) for index, part in enumerate(parts) if part
    )


def _how(
    sentence: Sentence,
    which: str,
    where: Mapping[int, Sequence[int]],
    titles: Mapping[str, str],
    opening: str,
) -> HowKnown:
    word = "; ".join(
        f"{one.word.value}, {one.reach}" if one.reach else one.word.value for one in sentence.known
    )
    return HowKnown(
        lead=f"its {which} sentence:" if which else "",
        word=word,
        rests=pieces(in_lines(plain(sentence.rests), where), titles, opening),
        holds=in_lines(plain(sentence.holds), where),
    )


def _lines(one: TextNow, titles: Mapping[str, str], sheet: Sequence[Shown] | None) -> tuple[LineRow, ...]:
    sentences = {sentence.n: sentence for sentence in one.text.sentences}
    opening = site.name_of(one.claim_set)
    where = lines_of(one)
    seen: set[int] = set()
    rows = []
    for line in one.lines:
        fresh = [n for n in line.sentences if n not in seen]
        several = len(line.sentences) > 1
        hows = tuple(
            _how(
                sentences[n],
                ORDINALS[place] if several and place < len(ORDINALS) else "",
                where,
                titles,
                opening,
            )
            for place, n in enumerate(line.sentences)
            if n in fresh
        )
        rows.append(
            LineRow(
                n=line.n,
                words=line.words.strip(),
                ends_part=line.ends_part,
                hows=hows,
                goes_on=0 if fresh else where[line.sentences[0]][0],
                place=None
                if sheet is None
                else notes.place(
                    notes.of_line(opening, one.text.name, one.text.title, line.n), notes.ON_THIS_LINE, sheet
                ),
            )
        )
        seen.update(line.sentences)
    return tuple(rows)


def _by_word(one: TextNow) -> tuple[tuple[str, tuple[int, ...]], ...]:
    where = lines_of(one)

    def on(sentences: Sequence[Sentence]) -> tuple[int, ...]:
        return tuple(sorted({line for sentence in sentences for line in where.get(sentence.n, ())}))

    rows = [
        (meaning, on([s for s in one.text.sentences if any(known.word is word for known in s.known)]))
        for word, meaning in MEANS
    ]
    rows.append((NO_CLAIM, on([s for s in one.text.sentences if not s.asserts])))
    return tuple((meaning, lines) for meaning, lines in rows if lines)


def _hand(one: TextNow) -> tuple[str, str]:
    asserting = [sentence for sentence in one.text.sentences if sentence.asserts]
    by_hand = [
        sentence
        for sentence in asserting
        if {known.word for known in sentence.known} & {Word.ARGUED}
        and not {known.word for known in sentence.known} & {Word.PROVED, Word.COMPUTED}
    ]
    looked = one.ready.conditions[3].met
    more = "Another model read each argument and its points were tested; " if looked and by_hand else ""
    return (
        f"{len(by_hand)} of the {len(asserting)} sentences that assert something are argued by hand only.",
        f"{more}no machine has checked them." if by_hand else "",
    )


def _brief(entry: str, where: Mapping[int, Sequence[int]]) -> Brief:
    first, rest = first_and_rest(in_lines(entry, where))
    return Brief(first=first, rest=rest)


def point_row(point: Point, where: Mapping[int, Sequence[int]]) -> PointRow:
    return PointRow(
        point=_brief(point.point, where),
        verdict=in_lines(plain(point.verdict), where),
        looks=tuple((look, LOOKS.get(look, "")) for look in point.looks),
        tested=_brief(point.tested, where) if point.tested else Brief("Not tested yet."),
        changed=_brief(point.changed, where) if point.changed else Brief(""),
    )


def points_aside(one: TextNow) -> str:
    points = one.text.points
    if not points:
        return f"{len(one.text.looks)} looks by another model; no point is recorded"
    still = sum(point.open for point in points)
    right = sum(point.stood for point in points if not point.open)
    tested = len(points) - still
    said = f"{len(one.text.looks)} looks by another model raised {len(points)} points; "
    said += f"{right} of the {tested} tested were right"
    if tested - right == 1:
        said += "; the other says “When tested” under it"
    elif right < tested:
        said += "; the others say “When tested” under them"
    return said + (f"; {still} not tested yet" if still else "")


def said(reading: Reading | None, mark: str) -> Said | None:
    if reading is None:
        return None
    return Said(lead=reading.lead, parts=reading.parts, stale=reading.of != mark)


def waiting(
    one: TextNow, titles: Mapping[str, str], question_mark: str, sheet: Sequence[Shown] | None = None
) -> Waiting:
    """One text as its page shows it. `titles` are what the opening's statements go by, by their numbers,
    `question_mark` stands for the hub's question as it is kept now, and `sheet` is the owner's desk as it
    stands, for the notes left on the text's lines; without it no line takes a note."""
    where = lines_of(one)
    limit = f" of {count(one.text.limit)}" if one.text.limit else ""
    hand, hand_more = _hand(one)
    trouble = [one.miscut] if one.miscut else []
    if not one.words:
        trouble.append(f"{one.text.file} is not there, or is not text")
    return Waiting(
        name=one.text.name,
        mark=one.ready.mark,
        title=one.text.title,
        met=f"{one.ready.met} of {len(one.ready.conditions)}",
        steps=tuple(_step(condition, one.ready.how) for condition in one.ready.conditions),
        asks=None if one.text.answers is None else said(one.text.answers.asks, question_mark),
        question=one.question,
        yes=_yes_card(one),
        no_yes=_no_yes(one),
        says=said(one.text.says, one.ready.mark),
        hand=hand,
        hand_more=hand_more,
        by_word=_by_word(one),
        lines=_lines(one, titles, sheet),
        lines_aside=f"{len(one.lines)} lines, in the order they are read",
        whole=one.words,
        whole_aside=f"{count(len(one.words))}{limit} characters, as the hub would show it",
        points=tuple(point_row(point, where) for point in one.text.points),
        points_aside=points_aside(one),
        trouble=tuple(trouble),
    )


WHAT_HOLDS = {
    How.TAKEN_BACK: "You took your yes back, so nothing is posted. The text waits for your yes.",
    How.ON_HOLD: "Your hold keeps it back until you say yes again.",
    How.STANDS_AGAIN: "Your yes stands again, and counts from your next message to Claude.",
    How.WAITS_FOR_HUB: "The hub is switched off, on its side. Claude looks once at the start of each "
    "working session.",
    How.MAY_GO: "Every condition is met. Claude posts it in the conversation, never from a page.",
}


def approved(one: TextNow) -> ApprovedRow | None:
    """A text the owner said yes to, for their list: how it stands, and what holds it. None when there is
    no yes of theirs on the text as it stands, or it is posted or set aside."""
    yes = one.text.yes
    if yes is None or _yes_card(one) is None:
        return None
    holds = WHAT_HOLDS.get(one.ready.how, f"{one.ready.met} of {CONDITIONS} conditions are met.")
    return ApprovedRow(
        what=f"Posting “{one.text.title}” on the hub",
        href=site.opening_path(site.name_of(one.claim_set), site.TEXT.key),
        chip=in_short(one),
        sub=f"You said yes on {when(yes.at)}. {holds}",
    )


def listing(texts: Sequence[TextNow], current: str) -> tuple[Listed, ...]:
    """The texts of an opening, the one on its way first and the others from the last name back, each with
    how it stands."""
    first = sorted(reversed(texts), key=lambda one: one.text.name != current)
    return tuple(
        Listed(
            title=one.text.brief,
            stands=in_short(one),
            current=one.text.name == current,
            waits=one.text.in_hand,
        )
        for one in first
    )


def stop_press(one: TextNow, choice: str, note: str) -> desk.Press:
    """What the owner's desk is handed when they take their yes back or put it on hold. It holds back a
    post, so lifting it later is a yes to a post."""
    return desk.Press(
        kind=desk.Kind.STOP,
        about=on_the_desk(one.claim_set, one.text),
        what=desk.Named(id=choice, words=STOPS[choice]),
        note=note.strip(),
        guards=desk.Guarded.POST,
    )
