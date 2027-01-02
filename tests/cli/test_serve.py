"""Guards: `suite serve`. No address is given for a port another program has; the start is refused."""

from __future__ import annotations

from collections.abc import Callable

from suite import cli
from tests.cli.conftest import Ran
from tests.ports import a_port_in_use


def test_a_port_another_program_has_is_refused_and_no_address_is_given(run: Callable[..., Ran]) -> None:
    with a_port_in_use() as port:
        ran = run("serve", "--port", str(port))

    assert ran.code == cli.REFUSED
    assert ran.err == (
        f"refused: port {port} is in use by another program on this computer; name a free one with --port\n"
    )
    assert "The pages are at" not in ran.out
