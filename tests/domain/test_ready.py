"""Guards: whether a text may go. Each of the ten conditions is worked out; a changed text ends the yes."""

from __future__ import annotations

import re
from collections.abc import Callable
from datetime import timedelta
from pathlib import Path
from typing import Any

import pytest

from suite.domain.checks import Standing
from suite.domain.claims import Claim, Covers, Evidence, Kind, Place
from suite.domain.desk import Entry, Guarded, Named
from suite.domain.desk import Kind as PressKind
from suite.domain.numbers import Trace
from suite.domain.ready import CONDITIONS, RECORDED, Facts, How, Stands, bears, ready, text_now
from suite.domain.reviews import Objection
from suite.domain.texts import (
    ASKER,
    HOLD,
    READER,
    TAKE_BACK,
    Asked,
    Known,
    Look,
    Point,
    Posted,
    Reread,
    Sentence,
    Since,
    Word,
    Yes,
)
from tests.project import BOUNDED, COUNT, COUNTED
from tests.support import NOON, PRIVATE, a_reference, a_result
from tests.texts import (
    HUB_OFF,
    LOOKED,
    MARK,
    NOW,
    PASSES,
    QUESTION,
    REREAD,
    REVIEWS,
    SENTENCES,
    WORDS,
    a_text,
    an_opening_with,
    looked_at,
    some_facts,
)

ROOT = Path(__file__).resolve().parents[2]
Change = Callable[[], Facts]

# A statement read in a source, and a sentence that gives it as cited.
READ = Evidence(
    kind=Kind.LITERATURE,
    covers=Covers.WHOLE,
    source="The gear lemma",
    opened=True,
    reference="gear-lemma",
    passages=(1,),
)
KNOWN = Claim(
    id="C3",
    title="Source: the gear lemma",
    statement="A widget of size n has at most n gears (the gear lemma).",
    place=Place(file="log.md", heading="The gear bound"),
    label="From a source",
    evidence=(READ,),
)
CITED = Sentence(
    n=4, short="Known", known=(Known(word=Word.CITED),), claims=("C3",), rests="C3", holds="The lemma."
)


def a_stop(what: str = TAKE_BACK, lifted: bool = False) -> Entry:
    return Entry(
        id="d-1",
        kind=PressKind.STOP,
        about=Named(id="text:tasks/widgets/answer", words="The answer on gears"),
        what=Named(id=what, words="a stop"),
        guards=Guarded.POST,
        kept=NOON,
        sent=NOON,
        taken_back=NOON + timedelta(minutes=1) if lifted else None,
    )


def with_sentences(
    *sentences: Sentence, claims: tuple[Claim, ...] = (COUNTED, BOUNDED), **more: Any
) -> Facts:
    text = a_text(lines=(), sentences=sentences)
    reviews = (*REVIEWS, *(looked_at(claim) for claim in claims[2:]))
    return some_facts(text, claim_set=an_opening_with(text, claims=claims, reviews=reviews), **more)


def worded(words: str, **more: Any) -> Facts:
    """The text with other words, looked at and approved as those words have it."""
    return some_facts(a_text(words), words=words, **more)


def with_reviews(*reviews: Any) -> Facts:
    return some_facts(claim_set=an_opening_with(a_text(), reviews=reviews))


def test_the_ten_conditions_are_the_process_pages_ten() -> None:
    page = (ROOT / "docs/process/handing-in.md").read_text(encoding="utf-8")
    listed = page.split("## Ready when", 1)[1].split("\n## ", 1)[0]
    assert tuple(re.findall(r"^\d+\. (.+)$", listed, flags=re.MULTILINE)) == RECORDED
    assert len(RECORDED) == CONDITIONS == 10


def test_a_text_with_every_condition_met_may_go() -> None:
    found = ready(some_facts())
    assert [(one.n, one.stands, one.says) for one in found.conditions] == [
        (n, Stands.MET, ()) for n in range(1, 11)
    ]
    assert (found.met, found.how, found.may_go, found.mark) == (10, How.MAY_GO, True, MARK)


@pytest.mark.parametrize(
    ("n", "facts", "says"),
    [
        (1, lambda: with_sentences(SENTENCES[1].model_copy(update={"claims": ()})), "names no statement"),
        (1, lambda: with_sentences(SENTENCES[1].model_copy(update={"claims": ("C9",)})), "does not hold"),
        (1, lambda: some_facts(standings={}), "says 'computed', and no statement it names is known so now"),
        (1, lambda: with_sentences(), "the record names no sentence of the text"),
        (2, lambda: worded(WORDS.replace("3 gears", "3.5 gears")), "1 decimals and no sources"),
        (
            2,
            lambda: some_facts(trace=Trace(sources="s", text="t", problems=("3.5: no source",))),
            "no source",
        ),
        (3, lambda: with_reviews(REVIEWS[0], looked_at(BOUNDED, "", Objection(text="No."))), "C2: an open"),
        (4, lambda: with_reviews(REVIEWS[1]), "C1: untested"),
        (4, lambda: with_reviews(REVIEWS[0], looked_at(BOUNDED, "its scope")), "C2: given as argued"),
        (
            5,
            lambda: with_sentences(
                *SENTENCES,
                CITED,
                claims=(
                    COUNTED,
                    BOUNDED,
                    KNOWN.model_copy(update={"evidence": (READ.model_copy(update={"opened": False}),)}),
                ),
            ),
            "the source 'The gear lemma' was not opened",
        ),
        (6, lambda: some_facts(a_text(looks=a_text().looks[1:])), "no look 'reader' at this text"),
        (7, lambda: some_facts(a_text(looks=a_text().looks[:1])), "no look 'asker' at this text"),
        (
            6,
            lambda: some_facts(a_text(points=(Point(n=1, point="Unclear.", looks=(READER,)),))),
            "point 1 is not tested yet",
        ),
        (8, lambda: worded(WORDS + f" Write to {PRIVATE[1]}."), "1 of the private strings"),
        (8, lambda: some_facts(private=()), "the list of private strings is not there"),
        (9, lambda: some_facts(a_text(reread=None)), "the hub is back; the question is read again"),
        (
            9,
            lambda: some_facts(
                a_text(reread=Reread(at=LOOKED - timedelta(minutes=1), found=Asked.AS_IT_WAS))
            ),
            "the hub is back",
        ),
        (
            9,
            lambda: some_facts(a_text(reread=Reread(at=REREAD, found=Asked.CHANGED))),
            "the question was found changed",
        ),
        (9, lambda: some_facts(now=REREAD + timedelta(hours=1, minutes=1)), "too long ago"),
    ],
)
def test_each_condition_that_fails_is_the_one_not_met(n: int, facts: Change, says: str) -> None:
    found = ready(facts())
    assert [one.n for one in found.conditions if not one.met] == [n]
    assert found.conditions[n - 1].stands is Stands.NOT_MET
    assert says in " | ".join(found.conditions[n - 1].says)
    assert (found.met, found.how, found.may_go) == (9, How.NOT_READY, False)


def test_a_sentence_given_as_cited_rests_on_an_opened_source_whose_passages_are_kept() -> None:
    claims = (COUNTED, BOUNDED, KNOWN)
    not_kept = ready(with_sentences(*SENTENCES, CITED, claims=claims))
    assert [one.n for one in not_kept.conditions if not one.met] == [5]
    text = a_text(lines=(), sentences=(*SENTENCES, CITED))
    kept = an_opening_with(
        text, claims=claims, reviews=(*REVIEWS, looked_at(KNOWN)), references=(a_reference(id="gear-lemma"),)
    )
    assert ready(some_facts(text, claim_set=kept)).may_go
    no_source = CITED.model_copy(update={"claims": ("C2",)})
    found = ready(with_sentences(*SENTENCES, no_source, claims=claims))
    assert "sentence 4 says 'cited', and no statement it names is known so now" in found.conditions[0].says
    assert "no statement it names rests on a source" in found.conditions[4].says[0]


@pytest.mark.parametrize(
    ("word", "claim", "standings", "borne"),
    [
        (Word.COMPUTED, COUNTED, PASSES, True),
        (
            Word.COMPUTED,
            COUNTED,
            {COUNT.id: Standing(check=COUNT.id, last=a_result(), changed=("count.py",))},
            False,
        ),
        (Word.COMPUTED, BOUNDED, PASSES, False),  # an argument by hand is no script's output
        (Word.PROVED, COUNTED, PASSES, False),  # a script is no Lean file
        (Word.ARGUED, BOUNDED, {}, True),
        (Word.ARGUED, COUNTED, PASSES, False),
        (Word.OBSERVED, COUNTED, PASSES, True),
        (Word.OBSERVED, BOUNDED, {}, True),
        (Word.CITED, KNOWN, {}, True),
        (Word.CITED, BOUNDED, {}, False),
        (Word.NOT_CHECKED, COUNTED, {}, True),
    ],
)
def test_a_statement_carries_only_a_word_it_is_known_by_now(
    word: Word, claim: Claim, standings: dict[str, Standing], borne: bool
) -> None:
    assert bears(claim, word, standings) is borne


def test_while_the_hub_is_off_the_text_waits_for_it_and_for_nothing_else() -> None:
    for hub in (HUB_OFF, None):
        found = ready(some_facts(a_text(reread=None), hub=hub))
        assert found.conditions[8].stands is Stands.WAITS_FOR_HUB
        assert (found.met, found.how, found.may_go) == (9, How.WAITS_FOR_HUB, False)
    both = ready(some_facts(hub=HUB_OFF, private=()))
    assert (both.met, both.how) == (8, How.NOT_READY)


def test_a_changed_text_ends_the_yes_and_the_looks() -> None:
    changed = WORDS.replace("at most n gears", "at most n + 1 gears")
    found = ready(some_facts(words=changed))
    assert found.mark != MARK
    assert [one.n for one in found.conditions if not one.met] == [6, 7, 10]
    assert found.conditions[9].stands is Stands.WAITS_FOR_OWNER
    assert "changed after its last look 'reader'" in found.conditions[5].says[0]
    assert (found.how, found.may_go) == (How.YES_ENDED, False)
    assert ready(some_facts(a_text(yes=None))).how is How.NO_YES
    assert ready(some_facts(a_text(yes=Yes(at=NOON, of="another", where="here")))).how is How.YES_ENDED


def test_a_change_after_a_look_counts_only_when_the_record_says_what_it_was() -> None:
    reader, asker = a_text().looks
    earlier = reader.model_copy(update={"saw": "an earlier wording"})
    said = earlier.model_copy(update={"since": Since(to=MARK, what="one comma was moved")})
    found = ready(some_facts(a_text(looks=(said, asker))))
    assert found.conditions[5].stands is Stands.MET
    assert found.conditions[5].says == ("after that look: one comma was moved",)
    assert found.may_go
    for_another = earlier.model_copy(update={"since": Since(to="a third wording", what="one comma")})
    for looks in ((earlier, asker), (for_another, asker)):
        assert not ready(some_facts(a_text(looks=looks))).conditions[5].met
    later = Look(recipe=ASKER, run="20260102-130000-critic-small", saw="an earlier wording")
    assert not ready(some_facts(a_text(looks=(reader, asker, later)))).conditions[6].met


@pytest.mark.parametrize(
    ("stop", "how"),
    [
        (a_stop(TAKE_BACK), How.TAKEN_BACK),
        (a_stop(HOLD), How.ON_HOLD),
        # Lifted on the page: it is a yes to a post, so it holds until the owner has written to Claude.
        (a_stop(TAKE_BACK, lifted=True), How.STANDS_AGAIN),
        (a_stop(HOLD, lifted=True), How.STANDS_AGAIN),
    ],
)
def test_a_stop_of_the_owners_means_the_text_may_not_go(stop: Entry, how: How) -> None:
    found = ready(some_facts(held=stop))
    assert [one.n for one in found.conditions if not one.met] == [10]
    assert found.conditions[9].stands is Stands.WAITS_FOR_OWNER
    assert (found.met, found.how, found.may_go, found.held) == (9, how, False, stop)


def test_a_text_that_is_posted_or_set_aside_says_so_and_does_not_go() -> None:
    posted = ready(some_facts(a_text(posted=Posted(at=NOW, id="f-1"))))
    aside = ready(some_facts(a_text(set_aside="replaced by another")))
    assert (posted.how, posted.may_go, aside.how, aside.may_go) == (How.POSTED, False, How.SET_ASIDE, False)


def test_a_text_whose_file_is_gone_meets_nothing() -> None:
    found = ready(some_facts(words=None))
    assert (found.met, found.mark, found.how, found.may_go) == (0, "", How.NOT_READY, False)
    assert found.conditions[0].says == ("hand-in/answer/text.txt is not there, or is not text",)
    assert ready(some_facts(a_text(set_aside="dropped"), words=None)).how is How.SET_ASIDE


def test_a_text_is_shown_with_its_exact_words_its_lines_and_its_question() -> None:
    now = text_now(some_facts(words=f"{WORDS}\n"), f"{QUESTION}\n")
    assert (now.claim_set, now.words, now.question, now.miscut) == ("tasks/widgets", WORDS, QUESTION, "")
    assert [line.n for line in now.lines] == [1, 2, 3, 4] and now.ready.may_go
    moved = text_now(some_facts(words=WORDS.replace("Not covered:", "Left out:")), None)
    assert (moved.lines, moved.question) == ((), "")
    assert moved.miscut == "line 4: its first words are not in the text after line 3"
    gone = text_now(some_facts(words=None), None)
    assert (gone.words, gone.lines, gone.miscut) == ("", (), "")
