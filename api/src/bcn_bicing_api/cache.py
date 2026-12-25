import asyncio
import logging
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import datetime, timedelta

from bcn_bicing import BicingError

logger = logging.getLogger(__name__)

SERVE_OLD_FOR = timedelta(hours=1)
RETRY_AFTER = timedelta(seconds=10)


@dataclass(frozen=True)
class Fetched[T]:
    value: T
    at: datetime


class CachedFeed[T]:
    """Keeps the last good copy of one feed, and fetches it again when it expires."""

    def __init__(
        self,
        fetch: Callable[[], Awaitable[T]],
        *,
        fresh_for: timedelta,
        now: Callable[[], datetime],
    ) -> None:
        self._fetch = fetch
        self._fresh_for = fresh_for
        self._now = now
        self._last: Fetched[T] | None = None
        self._failure: tuple[BicingError, datetime] | None = None
        self._lock = asyncio.Lock()

    async def get(self) -> Fetched[T]:
        """Return fresh data, or old data if Bicing is failing.

        Raises the Bicing error when there is no data recent enough to serve.
        """
        # Simultaneous callers wait here, then find the result of the first one's fetch.
        async with self._lock:
            now = self._now()
            if self._last and now - self._last.at < self._fresh_for:
                return self._last
            if self._failure and now - self._failure[1] < RETRY_AFTER:
                return self._last_or_raise(self._failure[0])
            try:
                # Dated from before the request, so its age is never understated.
                self._last = Fetched(await self._fetch(), now)
            except BicingError as error:
                logger.warning("Bicing request failed: %s", error)
                self._failure = (error, self._now())
                return self._last_or_raise(error)
            self._failure = None
            return self._last

    def _last_or_raise(self, error: BicingError) -> Fetched[T]:
        if self._last and self._now() - self._last.at < SERVE_OLD_FOR:
            return self._last
        raise error
