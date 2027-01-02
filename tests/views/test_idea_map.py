"""Guards: the map of ideas. Every idea, statement and the text drawn once, joined as the records say."""

from __future__ import annotations

from suite.views import idea_map as view
from suite.views.idea_map import CLAIM_X, IDEA_X, ROW, TEXT_X, TOP
from tests.opening import some_work
from tests.texts import a_text
from tests.views.test_ideas import wider


def test_every_idea_statement_and_the_text_is_drawn_once_and_joined_as_the_records_say() -> None:
    drawn = view.ideas_map(some_work(ideas=wider()))
    assert drawn is not None
    assert [head.words for head in drawn.headings] == ["BORROWED FROM", "IDEAS · 6", "STATEMENTS · 3", "TEXT"]
    # Ideas that borrowed from one place stand beside it; one that borrowed from two stands between them.
    assert [box.number for box in drawn.ideas] == ["I-1", "I-2", "I-3", "I-6", "I-5", "I-4"]
    # A place nothing borrowed from alone still has its block, and every block has room for its words.
    assert [box.y for box in drawn.ideas] == [TOP + row * ROW + ROW / 2 for row in (0, 1, 2, 3, 4, 7)]
    assert [(block.tag.name, block.under, block.height) for block in drawn.blocks] == [
        ("Clockwork", "4 alone", 4 * ROW - 6),
        ("Weather", "none alone", 2 * ROW - 6),
        ("Our earlier work", "not a domain", 2 * ROW - 6),
    ]
    assert [box.href for box in drawn.ideas][:1] == ["/openings/widgets/ideas/I-1"]
    assert {box.number: box.word for box in drawn.ideas}["I-1"] == "in a text"
    assert not any(box.dead for box in drawn.ideas)
    # The statements: those of an idea beside it, the one from no idea apart; a ring where the text rests.
    assert [(box.number, box.ringed, box.colour) for box in drawn.claims] == [
        ("C1", True, "checked"), ("C2", True, "hand"), ("C3", False, "cited"),
    ]  # fmt: skip
    # The label of the statements from no idea stands on the row of the first of them, to the left of the
    # column: every line from such a statement leaves to the right, so none runs through the label (a
    # critic met one that did, 2027-01-01).
    assert drawn.loose_y == drawn.claims[2].y > drawn.claims[1].y
    assert drawn.loose_x < drawn.claim_x
    assert drawn.claims[0].says == "C1: Three gears at size 3. checked."
    text = drawn.text
    assert text is not None and text.href == "/openings/widgets/text"
    assert [(line.words, line.title) for line in text.lines] == [
        ("The answer on gears", True),
        ("rests on 2 statements", False),
        ("text approved · not ready", False),
    ]
    # The words are set around the middle of the box, a line apart, and stay inside it.
    ys = [line.y for line in text.lines]
    assert ys == sorted(ys) and text.y + 12 < ys[0] and ys[-1] < text.y + text.height - 4
    # A line for each borrowing, each statement of an idea, and each statement the text rests on.
    kinds = [curve.kind for curve in drawn.curves]
    assert (kinds.count("faint"), kinds.count("plain"), kinds.count("dark")) == (5, 4, 2)
    into_ideas = [curve for curve in drawn.curves if f", {IDEA_X} " in curve.d]
    into_claims = [curve for curve in drawn.curves if f", {CLAIM_X} " in curve.d]
    into_text = [curve for curve in drawn.curves if f", {TEXT_X} " in curve.d]
    assert (len(into_ideas), len(into_claims), len(into_text)) == (7, 2, 2)
    assert drawn.counts == "6 ideas, 2 with a statement, 2 in the text."
    assert drawn.says == "From 2 domains to 6 ideas, to 3 statements, to the text"
    assert drawn.height >= TOP + 9 * ROW and [link.label for link in drawn.views if link.on] == ["Map"]


def test_a_dead_end_is_marked_and_without_a_text_none_is_drawn() -> None:
    held = wider()
    dead = held.model_copy(
        update={
            "ideas": tuple(
                one.model_copy(update={"status": "dead end"}) if one.id == "I-6" else one
                for one in held.ideas
            )
        }
    )
    drawn = view.ideas_map(some_work(ideas=dead, texts=()))
    assert drawn is not None and drawn.text is None
    assert [(box.number, box.word) for box in drawn.ideas if box.dead] == [("I-6", "dead end")]
    assert not any(box.ringed for box in drawn.claims)
    assert not [curve for curve in drawn.curves if curve.kind == "dark"]
    assert drawn.counts == "6 ideas, 2 with a statement, 0 in the text."


def test_an_opening_with_no_record_of_ideas_has_no_map() -> None:
    assert view.ideas_map(some_work(ideas=None)) is None


def test_a_long_title_of_the_text_is_set_on_two_lines_and_cut_where_the_box_ends() -> None:
    long = "The answer to the question of how many gears a widget of any size may hold at the most"
    work = some_work(ideas=wider(), texts=(a_text(title=long),))
    drawn = view.ideas_map(work)
    assert drawn is not None and drawn.text is not None
    titles = [line.words for line in drawn.text.lines if line.title]
    assert titles == ["The answer to the question of", "how many gears a widget of a…"]
    assert all(len(one) <= 29 for one in titles) and len(drawn.text.lines) == 4
    ys = [line.y for line in drawn.text.lines]
    assert drawn.text.y + 12 < ys[0] and ys[-1] < drawn.text.y + drawn.text.height - 4
    # One word too long for a line is cut, not drawn past the box.
    word = view.ideas_map(some_work(ideas=wider(), texts=(a_text(title="x" * 80),)))
    assert word is not None and word.text is not None
    assert [line.words for line in word.text.lines if line.title] == ["x" * 28 + "…"]
