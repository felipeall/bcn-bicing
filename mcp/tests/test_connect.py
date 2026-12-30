"""The commands, against the hosted server and with a made-up browser."""

import asyncio
from typing import Any

import pytest
from hosted_helpers import PUBLIC, Hosted
from mcp_helpers import Upstream

from bcn_bicing_mcp import connect as commands
from bcn_bicing_mcp.__main__ import main
from bcn_bicing_mcp.connect import ConnectError, checked_address


@pytest.fixture(autouse=True)
def keyboard(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("builtins.input", lambda _: " me@example.com ")
    monkeypatch.setattr(commands, "getpass", lambda _: "my-password")


def test_connects_and_disconnects(
    hosted: Hosted, upstream: Upstream, capsys: pytest.CaptureFixture[str]
) -> None:
    hosted.run(lambda: commands.connect(PUBLIC))
    signed_in, refreshed = upstream.sent("token")
    assert b"my-password" in signed_in.content
    assert b"my-password" not in refreshed.content
    assert hosted.run(hosted.redis().keys) == [b"session:alice"]
    # The token was asked for this server only.
    assert hosted.login.resources == [f"{PUBLIC}/mcp"]

    hosted.run(lambda: commands.disconnect(PUBLIC))
    assert hosted.run(hosted.redis().keys) == []
    out = capsys.readouterr()
    assert "Connected" in out.err and "Disconnected" in out.err
    assert "my-password" not in out.err + out.out
    assert "new-refresh" not in out.err + out.out


def test_a_wrong_smou_password(hosted: Hosted, upstream: Upstream) -> None:
    upstream.answers["token"] = (404, {"errorCode": "error_201"})
    with pytest.raises(ConnectError, match="did not accept this email"):
        hosted.run(lambda: commands.connect(PUBLIC))
    assert hosted.run(hosted.redis().keys) == []


def test_someone_who_is_not_allowed(hosted: Hosted) -> None:
    hosted.login.person = "stranger"
    with pytest.raises(ConnectError, match="with this ID: stranger"):
        hosted.run(lambda: commands.connect(PUBLIC))


@pytest.mark.parametrize(
    ("address", "expected"),
    [
        ("https://x.example/mcp", "https://x.example"),
        ("https://x.example/", "https://x.example"),
        ("http://localhost:8000/mcp/", "http://localhost:8000"),
        ("http://x.example/mcp", None),
        ("x.example", None),
        ("http://localhost.evil.example/mcp", None),
    ],
)
def test_never_sends_a_session_unencrypted(address: str, expected: str | None) -> None:
    if expected:
        assert checked_address(address) == expected
    else:
        with pytest.raises(ConnectError):
            checked_address(address)


def test_the_command_explains_a_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    async def fail(_: str) -> Any:
        await asyncio.sleep(0)
        raise ConnectError("what went wrong")

    monkeypatch.setattr("bcn_bicing_mcp.__main__.connect", fail)
    with pytest.raises(SystemExit, match="what went wrong"):
        main(["connect", PUBLIC])
    with pytest.raises(SystemExit, match="Give the server's address"):
        main(["connect", "x.example"])
