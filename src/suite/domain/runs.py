"""A question that was put to another model, as a page names it: when, to which model, in which role.

The log of questions (runs/) keeps everything that was sent and everything that came back. A page that says
who looked at a statement needs three things of it, and is handed no more.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime

from suite.domain.asking import Role


@dataclass(frozen=True)
class Run:
    id: str
    at: datetime
    model: str  # the model's full name, as its maker writes it
    role: Role


def who(run: Run | None, titles: Mapping[str, str], role: Role) -> str:
    """Who looked, as a page says it: the model by the title the suite's settings give it, and the role it
    was asked in. A run the log does not hold, or a model the settings do not name, is said as that."""
    if run is None:
        return f"another model, as a {role.value}"
    return f"{titles.get(run.model, run.model)}, as a {role.value}"
