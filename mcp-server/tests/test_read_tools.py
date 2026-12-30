"""The tools that read, called through MCP. Account answers are invented."""

import asyncio
import json
import logging
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs

import httpx
import pytest
from mcp.client import Client
from mcp_types import TextContent

from bcn_bicing import Session
from bcn_bicing_mcp.account import Account
from bcn_bicing_mcp.server import create_server
from bcn_bicing_mcp.sessions import MemorySessionStore

# The SDK's saved responses.
FIXTURES = Path(__file__).parents[2] / "sdk" / "tests" / "fixtures"
FEEDS = {"station_information", "station_status", "vehicle_types"}
KEY = "test-api-key"
HERE = {"lat": 41.3979779, "lon": 2.1801069}

PROFILE: dict[str, Any] = {
    "id": 7,
    "username": "private-username",
    "email": "private@example.com",
    "phoneNumber": "private-phone",
    "virtualKey": "private-virtual-key",
    "keys": [{"msnbc": "private-code", "msnemb": "private-code"}],
    "plan": {"id": 8, "planId": 1, "planName": "Tarifa Plana", "status": "Active"},
    "suspended": False,
    "canReserve": True,
    "canRent": True,
    "canRentElectrical": True,
}
TRIP: dict[str, Any] = {
    "tripId": 100,
    "open": False,
    "startTime": "2026-12-05T10:00:00Z",
    "startStationId": 42,
    "endTime": "2026-12-05T10:15:00Z",
    "endStationId": 1,
    "duration": 900,
    "finalPrice": 1.5,
    "bike": {"id": 5, "obcn": "1234", "qrCode": "00aa11bb22", "batteryRsoc": 75.0},
}
RESERVATION = {"reservationId": 9, "stationId": 42, "reservationTtl": 300, "strikes": 0}
TOKEN = {"access_token": "new", "refresh_token": "new-refresh", "expires_in": 86399, "userId": 7}


def session(expires_in: timedelta = timedelta(hours=5)) -> Session:
    return Session(
        user_id=7,
        access_token="access-secret",
        refresh_token="refresh-secret",
        expires_at=datetime.now(UTC) + expires_in,
    )


class Upstream:
    """Stands in for Bicing and SMOU."""

    def __init__(self) -> None:
        self.requests: list[httpx.Request] = []
        self.answers: dict[str, tuple[int, Any]] = {
            "stats": (200, {"totalTrips": 12, "tripDuration": 3600}),
            "profile": (200, PROFILE),
            "trips": (200, {"tripCount": 1, "trips": [TRIP]}),
            "reservations": (200, [RESERVATION]),
            "token": (200, TOKEN),
        }

    async def handle(self, request: httpx.Request) -> httpx.Response:
        await asyncio.sleep(0)
        self.requests.append(request)
        name = request.url.path.rsplit("/", 1)[-1]
        if name in self.answers:
            status, answer = self.answers[name]
            return httpx.Response(status, json=answer)
        assert name in FEEDS
        return httpx.Response(200, content=(FIXTURES / f"{name}.json").read_bytes())

    def sent(self, name: str) -> list[httpx.Request]:
        return [r for r in self.requests if r.url.path.endswith(f"/{name}")]


@pytest.fixture
def upstream(monkeypatch: pytest.MonkeyPatch) -> Iterator[Upstream]:
    fake = Upstream()

    async def handle(_: object, request: httpx.Request) -> httpx.Response:
        return await fake.handle(request)

    monkeypatch.setattr(httpx.AsyncHTTPTransport, "handle_async_request", handle)
    yield fake


def call(
    tool: str,
    arguments: dict[str, Any] | None = None,
    *,
    store: MemorySessionStore | None = None,
    api_key: str | None = KEY,
) -> tuple[bool, str]:
    """Whether the tool failed, and everything the assistant would read."""

    async def run() -> tuple[bool, str]:
        account = Account(store or MemorySessionStore(session()), api_key=api_key)
        async with Client(create_server(account)) as client:
            result = await client.call_tool(tool, arguments or {})
        text = "\n".join(c.text for c in result.content if isinstance(c, TextContent))
        return bool(result.is_error), text

    return asyncio.run(run())


def test_offers_only_tools_that_read() -> None:
    async def list_tools() -> dict[str, bool | None]:
        async with Client(create_server(Account(MemorySessionStore()))) as client:
            tools = (await client.list_tools()).tools
        return {t.name: t.annotations.read_only_hint if t.annotations else None for t in tools}

    assert asyncio.run(list_tools()) == dict.fromkeys(
        ["nearest_stations", "ride_stats", "account_status", "trips", "open_trips", "reservations"],
        True,
    )


def test_nearest_stations(upstream: Upstream) -> None:
    failed, text = call("nearest_stations", HERE | {"k": 2}, store=MemorySessionStore())
    assert not failed
    answer = json.loads(text)
    first = answer["stations"][0]
    assert len(answer["stations"]) == 2
    assert (first["distance_m"], first["station"]["id"]) == (0, "1")
    assert first["station"]["bikes"]["ebike"] == 9
    assert datetime.fromisoformat(answer["fetched_at"]).tzinfo


def test_nearest_stations_in_service(upstream: Upstream) -> None:
    _, text = call("nearest_stations", HERE | {"k": 50, "status": "in_service"})
    found = {s["station"]["id"] for s in json.loads(text)["stations"]}
    assert len(found) == 6
    assert found.isdisjoint({"56", "246"})


def test_the_location_is_not_sent_to_bicing(upstream: Upstream) -> None:
    call("nearest_stations", HERE)
    assert {r.url.path.rsplit("/", 1)[-1] for r in upstream.requests} == FEEDS
    assert all(not r.url.query and not r.content for r in upstream.requests)


@pytest.mark.parametrize(
    "arguments", [{}, {"lat": 91, "lon": 2}, HERE | {"k": 0}, HERE | {"status": "working"}]
)
def test_rejects_invalid_arguments(upstream: Upstream, arguments: dict[str, Any]) -> None:
    failed, _ = call("nearest_stations", arguments)
    assert failed
    assert not upstream.requests


@pytest.mark.parametrize(
    ("tool", "expected"),
    [
        ("ride_stats", '"total_trips":12'),
        ("account_status", '"can_reserve":true'),
        ("trips", '"start_station_id":"42"'),
        ("open_trips", '"city_bike_number":"1234"'),
        ("reservations", '"accepted":true'),
    ],
)
def test_account_tools(upstream: Upstream, tool: str, expected: str) -> None:
    failed, text = call(tool)
    assert not failed, text
    assert expected in text
    [request] = upstream.requests
    assert request.method == "GET"
    assert request.headers["authorization"] == "Bearer access-secret"
    assert ("x-api-key" in request.headers) == (tool != "ride_stats")


@pytest.mark.parametrize("tool", ["account_status", "trips", "open_trips"])
def test_leaves_out_private_details(upstream: Upstream, tool: str) -> None:
    _, text = call(tool)
    assert "private" not in text
    assert "00aa11bb22" not in text


def test_trips_passes_on_the_period_and_page(upstream: Upstream) -> None:
    call("trips", {"period": "lastmonth", "page": 2})
    assert dict(upstream.requests[0].url.params) == {"period": "lastmonth", "page": "2"}


def test_without_a_session(upstream: Upstream) -> None:
    failed, text = call("trips", store=MemorySessionStore())
    assert failed
    assert "not connected" in text
    assert not upstream.requests


def test_without_the_api_key(upstream: Upstream) -> None:
    failed, text = call("trips", api_key=None)
    assert failed
    assert "API key" in text
    assert not upstream.requests
    assert not call("ride_stats", api_key=None)[0]


@pytest.mark.parametrize(
    ("status", "expected"),
    [(401, "connect it again"), (403, "must replace it"), (500, "not answering")],
)
def test_explains_a_failure(upstream: Upstream, status: int, expected: str) -> None:
    upstream.answers["profile"] = (status, {"message": "secret detail"})
    failed, text = call("account_status")
    assert failed
    assert expected in text
    assert "secret" not in text


def test_refreshes_an_expired_session_and_keeps_it(upstream: Upstream) -> None:
    store = MemorySessionStore(session(timedelta(seconds=-1)))
    assert not call("trips", store=store)[0]
    [refresh] = upstream.sent("token")
    assert parse_qs(refresh.content.decode())["refresh_token"] == ["refresh-secret"]
    assert upstream.sent("trips")[0].headers["authorization"] == "Bearer new"

    assert not call("trips", store=store)[0]
    assert len(upstream.sent("token")) == 1


def test_simultaneous_calls_refresh_once(upstream: Upstream) -> None:
    async def run() -> None:
        account = Account(MemorySessionStore(session(timedelta(seconds=-1))), api_key=KEY)
        async with Client(create_server(account)) as client:
            await asyncio.gather(*(client.call_tool("trips", {}) for _ in range(5)))

    asyncio.run(run())
    assert len(upstream.sent("token")) == 1
    assert len(upstream.sent("trips")) == 5


def test_a_session_that_cannot_be_refreshed(upstream: Upstream) -> None:
    upstream.answers["token"] = (500, {"errorCode": "error_501"})
    store = MemorySessionStore(session(timedelta(seconds=-1)))
    failed, text = call("trips", store=store)
    assert failed
    assert "connect it again" in text
    assert not upstream.sent("trips")


def test_does_not_log_addresses(upstream: Upstream, caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.INFO):
        call("trips", {"period": "lastmonth"})
    assert "lastmonth" not in caplog.text
    assert "publicbikesystem" not in caplog.text
