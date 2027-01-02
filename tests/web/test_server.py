"""Guards: starting the pages. The port is held before its address is given; a taken one is refused."""

from __future__ import annotations

import pytest

from suite.web import server
from tests.ports import a_port_in_use


def test_a_port_another_program_listens_on_is_refused() -> None:
    with a_port_in_use() as port, pytest.raises(server.PortTaken) as refused:
        server.listen(port)

    assert str(refused.value) == (
        f"port {port} is in use by another program on this computer; name a free one with --port"
    )


def test_a_free_port_is_held_from_the_moment_it_is_asked_for() -> None:
    with server.listen(0) as held:
        host, port = held.getsockname()
        assert host == server.HOST
        with pytest.raises(server.PortTaken):
            server.listen(port)
