from collections.abc import Callable, Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

from app.api.deps import get_station_service, get_upstream
from app.core.config import Settings
from app.main import app, create_app
from app.stations import StationService
from app.upstream import Upstream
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


class FakeUpstream:
    """Stands in for SMOU and Bicing's account API."""

    def __init__(self) -> None:
        self.requests: list[httpx.Request] = []
        self.answers: dict[str, Callable[[httpx.Request], httpx.Response]] = {}

    def answer(self, path: str, status: int = 200, json: object = None) -> None:
        self.answers[path] = lambda request: httpx.Response(status, json=json)

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        path = request.url.path
        return next(a for end, a in self.answers.items() if path.endswith(end))(request)


@pytest.fixture
def account_settings() -> Settings:
    return Settings(
        _env_file=None,
        BICING_API_KEY="api-key",
    )


@pytest.fixture
def fake() -> FakeUpstream:
    fake = FakeUpstream()
    fake.answer("/oauth/token", json={"access_token": "access-1", "expires_in": 86399})
    fake.answer("/profile", json={"canReserve": True, "canRent": True, "name": "Private"})
    return fake


@pytest.fixture
def account(account_settings: Settings, fake: FakeUpstream) -> TestClient:
    """The API with the account routes on, signing in at ``fake``."""
    http = httpx.AsyncClient(transport=httpx.MockTransport(fake))
    account_app = create_app(account_settings)
    account_app.dependency_overrides[get_upstream] = lambda: Upstream(http, account_settings)
    return TestClient(account_app)  # Not entered, so no real HTTP client is created.
