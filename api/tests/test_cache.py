import asyncio
from datetime import UTC, datetime, timedelta

import pytest

from bcn_bicing import BicingUnavailableError
from bcn_bicing_api.cache import CachedFeed

START = datetime(2026, 12, 25, 12, tzinfo=UTC)


class Feed:
    """A feed that returns 1, 2, 3... and can be made to fail, with a clock to move."""

    def __init__(self) -> None:
        self.now = START
        self.calls = 0
        self.failing = False
        self.cache = CachedFeed(self.fetch, fresh_for=timedelta(seconds=30), now=lambda: self.now)

    async def fetch(self) -> int:
        self.calls += 1
        await asyncio.sleep(0)
        if self.failing:
            raise BicingUnavailableError("down")
        return self.calls

    def get_at(self, seconds: float) -> tuple[int, float]:
        """Return the value and its fetch time, in seconds since the start."""
        self.now = START + timedelta(seconds=seconds)
        fetched = asyncio.run(self.cache.get())
        return fetched.value, (fetched.at - START).total_seconds()


@pytest.fixture
def feed() -> Feed:
    return Feed()


def test_fetches_again_only_when_expired(feed: Feed) -> None:
    assert feed.get_at(0) == (1, 0)
    assert feed.get_at(29.9) == (1, 0)
    assert feed.get_at(30) == (2, 30)


def test_simultaneous_requests_share_one_fetch(feed: Feed) -> None:
    async def run() -> list[int]:
        return [f.value for f in await asyncio.gather(*(feed.cache.get() for _ in range(5)))]

    assert asyncio.run(run()) == [1, 1, 1, 1, 1]


def test_simultaneous_requests_share_one_failure(feed: Feed) -> None:
    async def run() -> list[object]:
        calls = (feed.cache.get() for _ in range(5))
        return list(await asyncio.gather(*calls, return_exceptions=True))

    feed.failing = True
    assert all(isinstance(r, BicingUnavailableError) for r in asyncio.run(run()))
    assert feed.calls == 1


def test_serves_old_data_for_an_hour_when_failing(feed: Feed) -> None:
    feed.get_at(0)
    feed.failing = True
    assert feed.get_at(31) == (1, 0)
    assert feed.get_at(3599) == (1, 0)
    with pytest.raises(BicingUnavailableError):
        feed.get_at(3600)


def test_raises_when_failing_with_nothing_cached(feed: Feed) -> None:
    feed.failing = True
    with pytest.raises(BicingUnavailableError):
        feed.get_at(0)


def test_waits_ten_seconds_after_a_failure(feed: Feed) -> None:
    feed.get_at(0)
    feed.failing = True
    feed.get_at(40)
    feed.failing = False
    assert feed.get_at(49.9) == (1, 0)
    assert feed.calls == 2
    assert feed.get_at(50) == (3, 50)


def test_recovers_after_having_nothing_to_serve(feed: Feed) -> None:
    feed.failing = True
    with pytest.raises(BicingUnavailableError):
        feed.get_at(0)
    feed.failing = False
    with pytest.raises(BicingUnavailableError):
        feed.get_at(5)
    assert feed.get_at(10) == (2, 10)
