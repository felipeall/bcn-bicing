from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

from app.api.deps import get_station_service
from app.main import app
from app.stations import StationService
from bcn_bicing import AsyncBicingClient

# The SDK's saved responses.
FIXTURES = Path(__file__).parents[2] / "sdk" / "tests" / "fixtures"
START = datetime(2026, 12, 25, 22, 30, 4, tzinfo=UTC)


class Bicing:
    """Stands in for Bicing's feeds, and holds the clock."""

    def __init__(self) -> None:
        self.now = START
        self.requested: list[str] = []
        self.failing: set[str] = set()

    async def handle(self, request: httpx.Request) -> httpx.Response:
        feed = request.url.path.rsplit("/", 1)[-1]
        self.requested.append(feed)
        if feed in self.failing:
            return httpx.Response(500)
        return httpx.Response(200, content=(FIXTURES / f"{feed}.json").read_bytes())

    def fail(self) -> None:
        self.failing = {"station_information", "station_status", "vehicle_types"}

    def wait(self, seconds: float) -> None:
        self.now += timedelta(seconds=seconds)


@pytest.fixture
def bicing(monkeypatch: pytest.MonkeyPatch) -> Bicing:
    upstream = Bicing()

    async def handle(_: object, request: httpx.Request) -> httpx.Response:
        return await upstream.handle(request)

    monkeypatch.setattr(httpx.AsyncHTTPTransport, "handle_async_request", handle)
    return upstream


@pytest.fixture
def client(bicing: Bicing) -> Iterator[TestClient]:
    """The API with an empty cache, using the clock in ``bicing``."""
    service = StationService(AsyncBicingClient(), now=lambda: bicing.now)
    app.dependency_overrides[get_station_service] = lambda: service
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
