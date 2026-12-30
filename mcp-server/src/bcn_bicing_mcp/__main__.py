"""Runs the server on this computer, for an assistant that starts it as a program."""

from .account import Account
from .config import Settings
from .server import create_server
from .sessions import MemorySessionStore


def main() -> None:
    settings = Settings()
    create_server(Account(MemorySessionStore(), api_key=settings.api_key())).run()


if __name__ == "__main__":
    main()
