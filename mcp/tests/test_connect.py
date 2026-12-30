"""The commands, against the hosted server and with a made-up browser."""

import asyncio
import webbrowser
from typing import Any
from urllib.parse import urljoin

import httpx2
import pytest
from hosted_helpers import PUBLIC, Hosted, page_config
from mcp_helpers import TOKEN, Upstream, make_session

from bcn_bicing_mcp import connect as commands
from bcn_bicing_mcp import local_page
from bcn_bicing_mcp.__main__ import main
from bcn_bicing_mcp.connect import ConnectError, checked_address


@pytest.fixture(autouse=True)
def keyboard(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("builtins.input", lambda _: " me@example.com ")
    monkeypatch.setattr(commands, "getpass", lambda _: "my-password")


def test_connects_in_the_browser_and_disconnects(
    hosted: Hosted, upstream: Upstream, capsys: pytest.CaptureFixture[str]
) -> None:
    hosted.run(lambda: commands.connect(PUBLIC))
    assert hosted.login.told and hosted.login.told.status_code == 204
    # The server refreshed the session, and nothing else reached SMOU from here.
    assert len(upstream.requests) == len(upstream.sent("token")) == 1
    assert hosted.run(hosted.redis().keys) == [b"session:alice"]
    # The token was asked for this server only.
    assert hosted.login.resources == [f"{PUBLIC}/mcp"]

    hosted.run(lambda: commands.disconnect(PUBLIC))
    assert hosted.run(hosted.redis().keys) == []
    out = capsys.readouterr()
    assert "Connected" in out.err and "Disconnected" in out.err
    assert "refresh" not in out.err + out.out


def test_the_commands_page(hosted: Hosted) -> None:
    hosted.run(lambda: commands.connect(PUBLIC))
    page = hosted.login.page
    assert page
    config = page_config(page)
    # It names who gets the session, and needs no second sign-in to the server.
    assert config["server"] == "mcp.example.com"
    assert config["login"] is None
    # Nobody can guess where to send a session.
    secret = page.url.path.strip("/")
    assert len(secret) >= 43
    assert config["session"] == f"/{secret}/session"
    # It is closed by now.
    with pytest.raises(httpx2.ConnectError):
        httpx2.get(page.url)


def test_the_commands_page_says_why_and_stays_open(
    hosted: Hosted, upstream: Upstream, monkeypatch: pytest.MonkeyPatch
) -> None:
    told: list[httpx2.Response] = []

    def try_twice(address: str) -> bool:
        if "/authorize" not in httpx2.get(address).headers.get("location", ""):
            address_of = urljoin(address, page_config(httpx2.get(address))["session"])
            told.append(httpx2.get(urljoin(address, "/")))
            told.append(httpx2.put(address_of, content="{}"))
            upstream.answers["token"] = (500, {"errorCode": "error_501"})
            told.append(httpx2.put(address_of, content=make_session().model_dump_json()))
            upstream.answers["token"] = (200, TOKEN)
        return hosted.login.open_browser(address)

    monkeypatch.setattr(webbrowser, "open", try_twice)
    hosted.run(lambda: commands.connect(PUBLIC))
    assert [answer.status_code for answer in told] == [404, 422, 400]
    assert "SMOU did not accept the session" in told[2].json()["error"]
    assert hosted.run(hosted.redis().keys) == [b"session:alice"]


def test_nobody_uses_the_page(hosted: Hosted, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(local_page, "OPEN_FOR", 0.2)
    monkeypatch.setattr(hosted.login, "_use_page", lambda *_: True)
    with pytest.raises(ConnectError, match="Nobody signed in to SMOU"):
        hosted.run(lambda: commands.connect(PUBLIC))
    assert hosted.run(hosted.redis().keys) == []


def test_connects_in_the_terminal(
    hosted: Hosted, upstream: Upstream, capsys: pytest.CaptureFixture[str]
) -> None:
    hosted.run(lambda: commands.connect(PUBLIC, terminal=True))
    signed_in, refreshed = upstream.sent("token")
    assert b"my-password" in signed_in.content
    assert b"my-password" not in refreshed.content
    assert hosted.run(hosted.redis().keys) == [b"session:alice"]
    out = capsys.readouterr()
    assert "my-password" not in out.err + out.out


def test_a_wrong_smou_password(hosted: Hosted, upstream: Upstream) -> None:
    upstream.answers["token"] = (404, {"errorCode": "error_201"})
    with pytest.raises(ConnectError, match="did not accept this email"):
        hosted.run(lambda: commands.connect(PUBLIC, terminal=True))
    assert hosted.run(hosted.redis().keys) == []


@pytest.mark.parametrize("terminal", [False, True])
def test_someone_who_is_not_allowed_never_types_a_password(
    hosted: Hosted, upstream: Upstream, terminal: bool
) -> None:
    hosted.login.person = "stranger"
    with pytest.raises(ConnectError, match="with this ID: stranger"):
        hosted.run(lambda: commands.connect(PUBLIC, terminal=terminal))
    assert hosted.login.page is None
    assert not upstream.requests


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
    async def fail(_: str, *, terminal: bool) -> Any:
        assert terminal
        await asyncio.sleep(0)
        raise ConnectError("what went wrong")

    monkeypatch.setattr("bcn_bicing_mcp.__main__.connect", fail)
    with pytest.raises(SystemExit, match="what went wrong"):
        main(["connect", PUBLIC, "--terminal"])
    with pytest.raises(SystemExit, match="Give the server's address"):
        main(["connect", "x.example"])
