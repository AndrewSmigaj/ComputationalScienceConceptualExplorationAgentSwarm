"""Guards: the settings files. The project's own load; a broken one is refused; no private list is empty."""

from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError

from suite.domain.asking import Role
from suite.store import settings

CONFIG = Path(__file__).resolve().parents[2] / "config"

A_YES = """
[[yes]]
id = "{id}"
given = "2026-01-02 11:00"
record = "a made-up decision log"
covers = "One question."
roles = ["critic"]
models = ["small"]
questions_per_model = 1
tokens = 1000
"""


def test_the_projects_own_settings_load() -> None:
    models = settings.models(CONFIG / "models.toml")
    assert set(models) == {"fable", "opus", "sonnet", "opus-5-5"}
    assert all(model.key == key for key, model in models.items())
    assert len({model.name for model in models.values()}) == len(models)
    for yes in settings.yeses(CONFIG / "yes.toml").values():
        assert yes.models <= models.keys()
        assert yes.tokens == "no ceiling" or yes.tokens > 0
        assert yes.questions_per_model == "no ceiling" or yes.questions_per_model > 0
    assert "claude" in settings.programs(CONFIG / "programs.toml")


def test_a_yes_is_read_with_its_limits(tmp_path: Path) -> None:
    path = tmp_path / "yes.toml"
    path.write_text(A_YES.format(id="one"), encoding="utf-8")
    yes = settings.yeses(path)["one"]
    assert (yes.roles, yes.models) == (frozenset({Role.CRITIC}), frozenset({"small"}))
    assert (yes.questions_per_model, yes.tokens) == (1, 1000)


def test_a_yes_may_say_in_so_many_words_that_it_names_no_token_ceiling(tmp_path: Path) -> None:
    path = tmp_path / "yes.toml"
    path.write_text(
        A_YES.format(id="one").replace("tokens = 1000", 'tokens = "no ceiling"'), encoding="utf-8"
    )
    assert settings.yeses(path)["one"].tokens == "no ceiling"


def test_a_file_with_no_yes_in_it_gives_none(tmp_path: Path) -> None:
    path = tmp_path / "yes.toml"
    path.write_text("# nothing yet\n", encoding="utf-8")
    assert settings.yeses(path) == {}


def test_two_entries_with_one_id_are_refused(tmp_path: Path) -> None:
    path = tmp_path / "yes.toml"
    path.write_text(A_YES.format(id="one") + A_YES.format(id="one"), encoding="utf-8")
    with pytest.raises(ValueError, match="two entries share an id"):
        settings.yeses(path)


@pytest.mark.parametrize(
    ("written", "instead"),
    [
        ("tokens = 1000\n", ""),
        ("tokens = 1000", 'tokens = "plenty"'),
        ("tokens = 1000", "tokens = 1000\nmood = 1"),
    ],
)
def test_a_yes_with_a_missing_wrong_or_unknown_field_is_refused(
    tmp_path: Path, written: str, instead: str
) -> None:
    path = tmp_path / "yes.toml"
    path.write_text(A_YES.format(id="one").replace(written, instead), encoding="utf-8")
    with pytest.raises(ValidationError):
        settings.yeses(path)


def test_private_strings_are_one_a_line_without_comments_or_blanks(tmp_path: Path) -> None:
    path = tmp_path / "private-strings.txt"
    path.write_text(
        "# who\nJordan Example\n\n  jexample@example.org  \n# where\n/home/jexample\n", encoding="utf-8"
    )
    assert settings.private_strings(path) == ("Jordan Example", "jexample@example.org", "/home/jexample")


def test_a_missing_private_list_gives_none(tmp_path: Path) -> None:
    assert settings.private_strings(tmp_path / "nowhere.txt") == ()
