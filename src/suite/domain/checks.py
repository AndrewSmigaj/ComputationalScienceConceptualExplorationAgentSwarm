"""Checks as they are declared: what can be run again to support a claim. Running them is not here."""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import Field

from suite.domain.shapes import Record


class LeanCheck(Record):
    """A Lean file that must compile, with the theorems that must rest on the standard axioms only."""

    kind: Literal["lean compile"]
    id: str
    what: str
    file: str
    theorems: tuple[str, ...]  # full names, namespace included


class ScriptCheck(Record):
    """A script of the claim set that must run to its end without an error."""

    kind: Literal["script"]
    id: str
    what: str
    script: str
    args: tuple[str, ...] = ()


# A new kind of check is a new shape here and its runner in suite.checks.
Check = Annotated[LeanCheck | ScriptCheck, Field(discriminator="kind")]


def files_of(check: LeanCheck | ScriptCheck) -> tuple[str, ...]:
    """The files of the claim set a check names."""
    return (check.file,) if isinstance(check, LeanCheck) else (check.script,)


class ChecksFile(Record):
    """checks.json."""

    version: Literal[1]
    checks: tuple[Check, ...]
