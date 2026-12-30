"""Guards: the shape of a review. An objection says how it was settled; a probe cannot review."""

from __future__ import annotations

from typing import Any

import pytest
from pydantic import ValidationError

from suite.domain.asking import Role
from suite.domain.reviews import Objection, Review, ReviewsFile, State
from suite.domain.shapes import read_as, written


def test_reviews_are_read_back_as_they_were_written() -> None:
    settled = Objection(
        text="Step 2 uses n > 1.", step=2, state=State.ANSWERED, answer="The check covers n = 1."
    )
    reviews = ReviewsFile(
        version=1,
        reviews=(
            Review(claim="C1", by=Role.CRITIC, run="20260102-120000-critic-small", objections=(settled,)),
            Review(claim="C1", by=Role.COLLEAGUE, run="20260102-130000-colleague-large"),
            Review(claim="C1", by=Role.CRITIC, run="20260102-140000-critic-small", part="its two numbers"),
        ),
    )
    assert read_as(ReviewsFile, written(reviews), "reviews.json") == reviews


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
        Review(claim="C1", by=Role.PROBE, run="20260102-120000-probe-small")
