"""Failures of Bicing and SMOU, in words for the assistant."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from mcp.server.mcpserver.exceptions import ToolError

from bcn_bicing import BicingError

UNAVAILABLE = "Bicing is not answering properly, so there is no data. Try again later."


@asynccontextmanager
async def explained() -> AsyncIterator[None]:
    try:
        yield
    except BicingError as error:
        raise ToolError(UNAVAILABLE) from error
