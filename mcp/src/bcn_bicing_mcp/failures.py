"""Failures of Bicing and SMOU, in words for the assistant."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastmcp.exceptions import ToolError
from redis.exceptions import RedisError

from bcn_bicing import BicingError

UNAVAILABLE = "Bicing is not answering properly, so there is no data. Try again later."
NO_DATABASE = "The server's own database is not answering. Try again later."


@asynccontextmanager
async def explained() -> AsyncIterator[None]:
    try:
        yield
    except BicingError as error:
        raise ToolError(UNAVAILABLE) from error
    except RedisError as error:
        raise ToolError(NO_DATABASE) from error
