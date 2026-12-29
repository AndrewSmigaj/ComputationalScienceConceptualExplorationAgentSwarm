"""The settings the suite reads: the models, each yes of the owner's, outside programs, private strings."""

from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Any

from suite.domain.asking import Model, Yes


def _table(path: Path) -> dict[str, Any]:
    return tomllib.loads(path.read_text(encoding="utf-8"))


def models(path: Path) -> dict[str, Model]:
    return {key: Model(key=key, **fields) for key, fields in _table(path)["models"].items()}


def yeses(path: Path) -> dict[str, Yes]:
    listed = [Yes(**fields) for fields in _table(path).get("yes", [])]
    by_id = {yes.id: yes for yes in listed}
    if len(by_id) != len(listed):
        raise ValueError(f"{path}: two entries share an id")
    return by_id


def programs(path: Path) -> dict[str, str]:
    return {name: str(command) for name, command in _table(path)["programs"].items()}


def private_strings(path: Path) -> tuple[str, ...]:
    """One string a line; a line starting with # is a comment. A missing file gives none, and the door then
    refuses every question, so forgetting the list can never let one through."""
    if not path.exists():
        return ()
    lines = (line.strip() for line in path.read_text(encoding="utf-8").splitlines())
    return tuple(line for line in lines if line and not line.startswith("#"))
