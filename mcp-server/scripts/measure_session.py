# /// script
# requires-python = ">=3.12"
# dependencies = ["bcn-bicing>=1,<2", "keyring>=25"]
# ///
"""Measures how long SMOU lets a session be refreshed. Temporary: see docs/MCP.md.

    uv run --script mcp-server/scripts/measure_session.py start   sign in, and keep the session
    uv run --script mcp-server/scripts/measure_session.py renew   refresh it, and show the history
    uv run --script mcp-server/scripts/measure_session.py show    show the saved dates, offline
    uv run --script mcp-server/scripts/measure_session.py stop    delete it from this computer

It only signs in and refreshes. The session is kept in the system's password store, and the
password nowhere. It prints times and the names of a token's fields, never tokens.
"""

import base64
import json
import sys
from datetime import UTC, datetime
from getpass import getpass
from typing import Any

import keyring  # type: ignore[import-not-found]

from bcn_bicing import BicingAuthError, BicingClient, BicingError, Session

STORE = ("bcn-bicing-session-test", "smou")


def now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def read(token: str | None) -> dict[str, Any]:
    """The fields of a token, or nothing if it is not in a form we know."""
    try:
        body = (token or "").split(".")[1]
        fields = json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))
    except (IndexError, ValueError):
        return {}
    return fields if isinstance(fields, dict) else {}


def time_in(token: str | None, field: str) -> str:
    try:
        return datetime.fromtimestamp(read(token)[field], UTC).isoformat(timespec="seconds")
    except (KeyError, TypeError, ValueError, OverflowError):
        return "it does not say"


def save(session: Session, history: list[str]) -> None:
    record = {"session": session.model_dump(mode="json"), "history": history}
    keyring.set_password(*STORE, json.dumps(record))


def load() -> dict[str, Any]:
    saved = keyring.get_password(*STORE)
    if saved is None:
        sys.exit("There is no session yet: run this with start.")
    record: dict[str, Any] = json.loads(saved)
    return record


def show(session: Session, history: list[str]) -> None:
    print("Session ends:      ", session.expires_at.isoformat(timespec="seconds"))
    print("Refresh token ends:", time_in(session.refresh_token, "exp"))
    print("History:")
    for line in history:
        print("  " + line)


def start() -> None:
    if keyring.get_password(*STORE) is not None:
        sys.exit("A test is already running. Use renew, or stop to end it.")
    email = input("SMOU email: ").strip()
    with BicingClient() as client:
        try:
            session = client.sign_in(email, getpass("SMOU password (hidden): "))
        except BicingError as error:
            sys.exit(f"Could not sign in: {type(error).__name__}")
    history = [f"{now()} signed in"]
    save(session, history)
    show(session, history)


def renew() -> None:
    record = load()
    old = Session.model_validate(record["session"])
    history: list[str] = record["history"]
    with BicingClient(session=old) as client:
        try:
            session = client.refresh_session()
        except BicingAuthError:
            history.append(f"{now()} REFUSED: sign in again")
            save(old, history)
            show(old, history)
            return
        except BicingError as error:
            sys.exit(f"SMOU did not answer properly ({type(error).__name__}). Try again later.")
    changed = "a new" if session.refresh_token != old.refresh_token else "the same"
    history.append(f"{now()} refreshed, with {changed} refresh token")
    save(session, history)
    show(session, history)


def details() -> None:
    record = load()
    session = Session.model_validate(record["session"])
    show(session, record["history"])
    for name, token in (
        ("Session", session.access_token),
        ("Refresh token", session.refresh_token),
    ):
        print(f"{name} fields: {', '.join(sorted(read(token))) or 'unknown'}")
        for field in ("iat", "nbf", "auth_time"):
            print(f"  {field}: {time_in(token, field)}")


def stop() -> None:
    if keyring.get_password(*STORE) is not None:
        keyring.delete_password(*STORE)
    print("The session is deleted from this computer.")


if __name__ == "__main__":
    commands = {"start": start, "renew": renew, "show": details, "stop": stop}
    if len(sys.argv) != 2 or sys.argv[1] not in commands:
        sys.exit(__doc__)
    commands[sys.argv[1]]()
