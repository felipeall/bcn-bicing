"""The commands that connect a person's SMOU account to a hosted server, and disconnect it."""

import sys
from getpass import getpass
from urllib.parse import urlsplit

import httpx2
from mcp.client.oauth import BrowserAuth, OAuthError

from bcn_bicing import AsyncBicingClient, BicingAuthError, BicingError, Session


class ConnectError(Exception):
    """Says what went wrong, in words for the person at the keyboard."""


async def connect(server: str) -> None:
    token = await _sign_in(server)
    _say("Now sign in to SMOU. Your password goes only to SMOU, and is not saved.")
    session = await _smou_session(
        input("SMOU email: ").strip(), getpass("SMOU password (hidden): ")
    )
    await _send("PUT", server, token, session.model_dump_json())
    _say("Connected. To undo it, run the same command with disconnect.")


async def disconnect(server: str) -> None:
    await _send("DELETE", server, await _sign_in(server))
    _say("Disconnected. The server no longer has your SMOU session.")


def checked_address(address: str) -> str:
    """The server's address without /mcp. A session must never travel unencrypted."""
    url = urlsplit(address)
    local = url.hostname in ("localhost", "127.0.0.1")
    if not url.hostname or not (url.scheme == "https" or (url.scheme == "http" and local)):
        raise ConnectError("Give the server's address, such as https://example.com/mcp")
    return f"{url.scheme}://{url.netloc}{url.path.rstrip('/').removesuffix('/mcp')}"


async def _sign_in(server: str) -> str:
    """Signs in as an assistant's app does, so the token is meant for this server only."""
    _say(f"Opening your browser to sign in to {server}")
    auth = BrowserAuth("Bicing connect").for_server(f"{server}/mcp")
    try:
        await auth.authorize()
        return await auth.get_access_token()
    except OAuthError as error:
        raise ConnectError(f"Could not sign in to the server: {error}") from error


async def _smou_session(email: str, password: str) -> Session:
    async with AsyncBicingClient() as client:
        try:
            return await client.sign_in(email, password)
        except BicingAuthError as error:
            raise ConnectError("SMOU did not accept this email and password.") from error
        except BicingError as error:
            raise ConnectError("SMOU is not answering properly. Try again later.") from error


async def _send(method: str, server: str, token: str, body: str | None = None) -> None:
    headers = {"Authorization": f"Bearer {token}"}
    try:
        async with httpx2.AsyncClient(timeout=60) as client:
            answer = await client.request(
                method, f"{server}/session", content=body, headers=headers
            )
    except httpx2.HTTPError as error:
        raise ConnectError("The server is not answering. Try again later.") from error
    if answer.status_code != 204:
        try:
            reason = str(answer.json()["error"])
        except (ValueError, KeyError, TypeError):
            reason = f"it answered with status {answer.status_code}"
        raise ConnectError(f"The server refused: {reason}")


def _say(message: str) -> None:
    print(message, file=sys.stderr)
