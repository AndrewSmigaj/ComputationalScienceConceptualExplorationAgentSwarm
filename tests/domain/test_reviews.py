"""Guards: the shape of a review. It names the wording it is of; an objection says how it was settled."""

from __future__ import annotations

from typing import Any

import pytest
from pydantic import ValidationError

from suite.domain.asking import Role
from suite.domain.reviews import Objection, Review, ReviewsFile, State
from suite.domain.shapes import Broken, read_as, written
from tests.support import WORDING


def test_reviews_are_read_back_as_they_were_written() -> None:
    settled = Objection(
        text="Step 2 uses n > 1.", step=2, state=State.ANSWERED, answer="The check covers n = 1."
    )
    by_a_critic = {"claim": "C1", "by": Role.CRITIC, "wording": WORDING}
    reviews = ReviewsFile(
        version=2,
        reviews=(
            Review(run="20260102-120000-critic-small", objections=(settled,), **by_a_critic),
            Review(claim="C1", by=Role.COLLEAGUE, run="20260102-130000-colleague-large", wording=WORDING),
            Review(run="20260102-140000-critic-small", part="its two numbers", **by_a_critic),
        ),
    )
    assert read_as(ReviewsFile, written(reviews), "reviews.json") == reviews


def test_a_review_that_does_not_name_the_wording_it_is_of_is_refused() -> None:
    """A look is of one wording of the statement. A file written before reviews named theirs (version 1)
    is not read as if its looks were of the present wording."""
    without = '{"version": 2, "reviews": [{"claim": "C1", "by": "critic", "run": "r"}]}'
    with pytest.raises(Broken, match=r"reviews.0.wording: Field required"):
        read_as(ReviewsFile, without, "reviews.json")
    earlier_shape = '{"version": 1, "reviews": []}'
    with pytest.raises(Broken, match=r"reviews.json: version: Input should be 2"):
        read_as(ReviewsFile, earlier_shape, "reviews.json")


@pytest.mark.parametrize(
    ("objection", "why"),
    [
        ({"text": "A gap.", "state": "answered"}, "says how"),
        ({"text": "A gap.", "state": "upheld"}, "says how"),
        ({"text": "A gap.", "answer": "No gap."}, "an open one has no answer"),
        ({"text": "A gap.", "state": "dismissed", "answer": "x"}, "Input should be"),
        ({"state": "open"}, "Field required"),
    ],
)
def test_an_objection_that_does_not_say_where_it_stands_is_refused(
    objection: dict[str, Any], why: str
) -> None:
    with pytest.raises(ValidationError, match=why):
        Objection(**objection)


def test_a_review_is_by_a_critic_or_a_colleague() -> None:
    with pytest.raises(ValidationError, match="by a critic or by a colleague"):
        Review(claim="C1", by=Role.PROBE, run="20260102-120000-probe-small", wording=WORDING)
