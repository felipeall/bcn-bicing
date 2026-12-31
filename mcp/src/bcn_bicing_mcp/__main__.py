"""Runs the server on this computer, for an assistant that starts it."""

from .accounts import Accounts
from .config import Settings
from .server import create_server
from .sessions import MemorySessionStore


def main() -> None:
    accounts = Accounts(MemorySessionStore(), api_key=Settings().api_key())
    # Only this computer can reach the server, so there is one person and no login.
    create_server(accounts, person=lambda: "local").run(show_banner=False)


if __name__ == "__main__":
    main()
