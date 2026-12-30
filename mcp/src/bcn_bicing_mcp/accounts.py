"""Uses people's accounts, and keeps their sessions fresh."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta

from fastmcp.exceptions import ToolError

from bcn_bicing import AsyncBicingClient, BicingAuthError, Session

from .sessions import SessionStore

# Refresh a little early, so a session does not expire between our check and Bicing's.
_MARGIN = timedelta(minutes=1)

NOT_CONNECTED = "SMOU is not connected."
CONNECT_AGAIN = "SMOU no longer accepts the session, so its user must connect it again."
NO_API_KEY = "This needs Bicing's API key, which is not set on the server."
API_KEY_REFUSED = (
    "Bicing refused the API key set on the server. The server's owner must replace it."
)


class Accounts:
    def __init__(
        self, store: SessionStore, *, api_key: str | None = None, how_to_connect: str = ""
    ) -> None:
        self._store = store
        # Follows every message that asks the person to connect.
        self._how = how_to_connect
        self._api_key = api_key

    @asynccontextmanager
    async def client(
        self, person: str, *, needs_api_key: bool = True
    ) -> AsyncIterator[AsyncBicingClient]:
        """A client signed in as this person. Refused credentials become a message."""
        if needs_api_key and not self._api_key:
            raise ToolError(NO_API_KEY)
        async with AsyncBicingClient(
            api_key=self._api_key, session=await self._fresh_session(person)
        ) as client:
            try:
                yield client
            except BicingAuthError as error:
                message = API_KEY_REFUSED if error.status_code == 403 else self._ask(CONNECT_AGAIN)
                raise ToolError(message) from error

    async def connect(self, person: str, session: Session) -> None:
        """Keeps a session, once SMOU has accepted it."""
        async with self._store.lock(person):
            async with AsyncBicingClient(session=session) as client:
                session = await client.refresh_session()
            await self._store.save(person, session)

    async def is_connected(self, person: str) -> bool:
        return await self._store.load(person) is not None

    async def disconnect(self, person: str) -> None:
        async with self._store.lock(person):
            await self._store.delete(person)

    async def _fresh_session(self, person: str) -> Session:
        session = await self._load(person)
        if _is_fresh(session):
            return session
        async with self._store.lock(person):
            # Another request may have refreshed it while this one waited.
            session = await self._load(person)
            if _is_fresh(session):
                return session
            async with AsyncBicingClient(session=session) as client:
                try:
                    session = await client.refresh_session()
                except BicingAuthError as error:
                    raise ToolError(self._ask(CONNECT_AGAIN)) from error
            await self._store.save(person, session)
            return session

    async def _load(self, person: str) -> Session:
        session = await self._store.load(person)
        if session is None:
            raise ToolError(self._ask(NOT_CONNECTED))
        return session

    def _ask(self, message: str) -> str:
        return f"{message} {self._how}".strip()


def _is_fresh(session: Session) -> bool:
    return datetime.now(UTC) + _MARGIN < session.expires_at
