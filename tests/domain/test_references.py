"""Guards: an opened source and the passages kept from it. Quoted words are found in the kept copy or said
not to be; evidence names only an opened source, and a claim set only references and passages it holds."""

from __future__ import annotations

from typing import Any

import pytest
from pydantic import ValidationError

from suite.domain.claims import Covers, Evidence, Kind
from suite.domain.claimsets import NotThere, problems
from suite.domain.references import FAILS, Held, Kept, Passage, folded, held, holdings
from tests.support import A_COPY, A_PASSAGE, a_claim, a_claim_set, a_reference


def cited(**changes: Any) -> Evidence:
    fields: dict[str, Any] = {
        "kind": Kind.LITERATURE,
        "covers": Covers.WHOLE,
        "source": "B. Author (1990)",
        "opened": True,
        "reference": "author-1990",
        "passages": (1,),
    }
    return Evidence(**(fields | changes))


def test_words_are_found_across_line_ends_and_letters_a_pdf_joins() -> None:
    across = Passage(n=1, where="the abstract", words="tight for the efficient widgets defined in Section 2")
    assert held(across, a_reference().kept, A_COPY) is Held.FOUND
    assert held(A_PASSAGE, a_reference().kept, A_COPY) is Held.FOUND
    # White space is not compared at all: the text of an old PDF breaks its words where the page did.
    assert folded("ef\ufb01cient\n  widgets ") == "efficientwidgets" == folded("effi cient wid gets")
    # Nor is a control sign: the text of an old PDF has one where the page has a digit.
    assert folded("Boppana [\x02] lies") == "Boppana[]lies"
    assert folded("Boppana [2] lies") != folded("Boppana [] lies")


def test_words_the_copy_does_not_have_are_not_found() -> None:
    kept = a_reference().kept
    wrong = Passage(n=1, where="the abstract", words="every widget of size n has at most n - 1 gears")
    assert held(wrong, kept, A_COPY) is Held.NOT_FOUND
    # Nothing but white space and joined letters is forgiven: not a capital, not a word left out.
    for words in ("Every Widget of size n", "every widget has at most n gears"):
        assert held(Passage(n=1, where="the abstract", words=words), kept, A_COPY) is Held.NOT_FOUND


def test_a_copy_that_changed_or_is_not_here_is_said_and_only_a_wrong_passage_fails() -> None:
    reference = a_reference()
    assert [one.held for one in holdings(reference, A_COPY + b"more")] == [Held.CHANGED]
    assert [one.held for one in holdings(reference, None)] == [Held.NO_COPY]
    assert [one.held for one in holdings(a_reference(kept=None), None)] == [Held.NEVER_KEPT]
    assert {Held.NOT_FOUND, Held.CHANGED} == FAILS
    (one,) = holdings(reference, A_COPY)
    assert one.model_dump(mode="json") == {
        "reference": "author-1990",
        "passage": 1,
        "where": "the abstract",
        "held": "found",
    }


def test_a_reference_holds_numbered_passages_and_names_a_copy_inside_the_folder() -> None:
    for changes, said in (
        ({"id": "Author 1990"}, "small letters and digits"),
        ({"passages": ()}, "at least one passage"),
        ({"passages": (Passage(n=2, where="the abstract", words="gears"),)}, "numbered 1, 2, 3"),
        ({"passages": (Passage(n=1, where=" ", words="gears"),)}, "says where in the work"),
    ):
        with pytest.raises(ValidationError, match=said):
            a_reference(**changes)
    for file in ("../elsewhere.txt", "/etc/passwd", "a\\b.txt", "author-1990//paper.txt"):
        with pytest.raises(ValidationError, match="inside the folder of kept sources"):
            Kept(file=file, fingerprint="0")
    assert a_reference().passage(1) == A_PASSAGE and a_reference().passage(2) is None


def test_only_evidence_from_an_opened_source_names_a_reference_and_says_which_passages() -> None:
    assert (cited().reference, cited().passages) == ("author-1990", (1,))
    with pytest.raises(ValidationError, match="only evidence from a source that was opened"):
        cited(opened=False)
    with pytest.raises(ValidationError, match="only evidence from a source that was opened"):
        Evidence(kind=Kind.BY_HAND, covers=Covers.WHOLE, reference="author-1990", passages=(1,))
    for changes in ({"passages": ()}, {"reference": ""}):
        with pytest.raises(ValidationError, match="which of its passages it rests on"):
            cited(**changes)


def test_a_claim_set_names_only_references_and_passages_it_holds() -> None:
    whole = a_claim_set(
        claims=(a_claim(evidence=(cited(),)),),
        checks=(),
        references=(a_reference(),),
        files=frozenset({"log.md", "claims.json", "references.json"}),
    )
    assert problems(whole) == ()
    assert whole.passages("author-1990", (1,)) == (A_PASSAGE,)
    assert problems(whole.model_copy(update={"references": ()})) == (
        "claim C1: it names the reference 'author-1990', which references.json does not hold",
    )
    beyond = a_claim(evidence=(cited(passages=(1, 2)),))
    assert problems(whole.model_copy(update={"claims": (beyond,)})) == (
        "claim C1: the reference 'author-1990' holds no passage 2",
    )
    twice = whole.model_copy(update={"references": (a_reference(), a_reference())})
    assert problems(twice) == ("the reference 'author-1990' is there more than once",)
    with pytest.raises(NotThere, match="holds no reference 'nobody-1900'"):
        whole.passages("nobody-1900", (1,))
    with pytest.raises(NotThere, match="does not hold every passage named"):
        whole.passages("author-1990", (1, 2))
