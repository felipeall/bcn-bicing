"""The bcn-bicing-mcp command."""

import argparse
import asyncio
import sys

from .accounts import Accounts
from .config import Settings
from .connect import ConnectError, checked_address, connect, disconnect
from .server import create_server
from .sessions import MemorySessionStore


def main(arguments: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        "bcn-bicing-mcp",
        description="Without a command, runs the server on this computer for an assistant.",
    )
    commands = parser.add_subparsers(dest="command")
    for name, description in (
        ("connect", "Let a hosted server use your SMOU account"),
        ("disconnect", "Delete your SMOU session from a hosted server"),
    ):
        command = commands.add_parser(name, help=description, description=description)
        command.add_argument("server", help="its address, such as https://example.com/mcp")
        if name == "connect":
            command.add_argument(
                "--terminal",
                action="store_true",
                help="ask for the SMOU password here, not in the browser",
            )
    options = parser.parse_args(arguments)
    if options.command is None:
        return _run_here()
    try:
        server = checked_address(options.server)
        if options.command == "connect":
            asyncio.run(connect(server, terminal=options.terminal))
        else:
            asyncio.run(disconnect(server))
    except ConnectError as error:
        sys.exit(str(error))
    except KeyboardInterrupt:
        sys.exit("Stopped.")


def _run_here() -> None:
    accounts = Accounts(MemorySessionStore(), api_key=Settings().api_key())
    # Only this computer can reach the server, so there is one person and no login.
    create_server(accounts, person=lambda: "local").run(show_banner=False)


if __name__ == "__main__":
    main()
