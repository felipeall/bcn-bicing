"""Uses the owner's account, and keeps its session fresh."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta

from mcp.server.mcpserver.exceptions import ToolError

from bcn_bicing import AsyncBicingClient, BicingAuthError, Session

from .sessions import SessionStore

# Refresh a little early, so a session does not expire between our check and Bicing's.
_MARGIN = timedelta(minutes=1)

NOT_CONNECTED = "SMOU is not connected. The owner must connect it from their own computer."
CONNECT_AGAIN = "SMOU no longer accepts the session. The owner must connect it again."
NO_API_KEY = "This needs Bicing's API key, which is not set on the server."
API_KEY_REFUSED = "Bicing refused the API key set on the server. The owner must replace it."


class Account:
    def __init__(self, store: SessionStore, *, api_key: str | None = None) -> None:
        self._store = store
        self._api_key = api_key

    @asynccontextmanager
    async def client(self, *, needs_api_key: bool = True) -> AsyncIterator[AsyncBicingClient]:
        """A client signed in as the owner. Refused credentials become a message for the person."""
        if needs_api_key and not self._api_key:
            raise ToolError(NO_API_KEY)
        async with AsyncBicingClient(
            api_key=self._api_key, session=await self._fresh_session()
        ) as client:
            try:
                yield client
            except BicingAuthError as error:
                message = API_KEY_REFUSED if error.status_code == 403 else CONNECT_AGAIN
                raise ToolError(message) from error

    async def _fresh_session(self) -> Session:
        session = await self._load()
        if _is_fresh(session):
            return session
        async with self._store.lock():
            # Another request may have refreshed it while this one waited.
            session = await self._load()
            if _is_fresh(session):
                return session
            async with AsyncBicingClient(session=session) as client:
                try:
                    session = await client.refresh_session()
                except BicingAuthError as error:
                    raise ToolError(CONNECT_AGAIN) from error
            await self._store.save(session)
            return session

    async def _load(self) -> Session:
        session = await self._store.load()
        if session is None:
            raise ToolError(NOT_CONNECTED)
        return session


def _is_fresh(session: Session) -> bool:
    return datetime.now(UTC) + _MARGIN < session.expires_at
