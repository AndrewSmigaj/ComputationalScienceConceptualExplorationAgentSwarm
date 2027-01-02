"""An opening: a question of the hub that is worked on as our own. This is what it is called."""

from __future__ import annotations

from typing import Literal

from pydantic import Field

from suite.domain.shapes import Record


class Opening(Record):
    """What an opening's folder says of the opening itself (opening.json).

    The title is Claude's working title, taken from the words of the hub's question; the owner can give it
    another. A folder without the file is shown by its own name."""

    version: Literal[1]
    title: str = Field(min_length=1)
    short: str = ""  # the same in a few words, for a list of openings; the title where there is none
    # The two stages of the work that leave no record of their own, each in a few words, written down by
    # Claude when it is done: how the question was picked, and what of it was read before work began.
    chosen: str = ""
    read: str = ""
    # Set only on an opening made up to show a state that has not happened: what of it is made up, in a
    # sentence or two. Every page of such an opening says so at its top, tagged Example.
    example: str = ""

    @property
    def brief(self) -> str:
        return self.short or self.title
