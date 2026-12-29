import asyncio
from collections.abc import Callable
from pathlib import Path
from typing import Any

import httpx
import pytest

from bcn_bicing import (
    AsyncBicingClient,
    BicingClient,
    BicingDataError,
    BicingUnavailableError,
    build_stations,
)

FIXTURES = Path(__file__).parent / "fixtures"
FEEDS = ["station_information", "station_status", "vehicle_types"]

Handler = Callable[[httpx.Request], httpx.Response]
Call = Callable[..., Any]


class Upstream:
    """Stands in for Bicing and records what was requested."""

    def __init__(self) -> None:
        self.requests: list[httpx.Request] = []
        self.failures: dict[str, Handler] = {}

    def handle(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        feed = request.url.path.rsplit("/", 1)[-1]
        if feed in self.failures:
            return self.failures[feed](request)
        return httpx.Response(200, content=(FIXTURES / f"{feed}.json").read_bytes())

    @property
    def urls(self) -> list[str]:
        return sorted(str(request.url) for request in self.requests)


@pytest.fixture(autouse=True)
def bicing(monkeypatch: pytest.MonkeyPatch) -> Upstream:
    """Replace httpx's network layer, so no test can reach the network."""
    upstream = Upstream()

    def handle(_: object, request: httpx.Request) -> httpx.Response:
        return upstream.handle(request)

    async def handle_async(_: object, request: httpx.Request) -> httpx.Response:
        return upstream.handle(request)

    monkeypatch.setattr(httpx.HTTPTransport, "handle_request", handle)
    monkeypatch.setattr(httpx.AsyncHTTPTransport, "handle_async_request", handle_async)
    return upstream


def call_sync(method: str, **options: Any) -> Any:
    with BicingClient(**options) as client:
        return getattr(client, method)()


def call_async(method: str, **options: Any) -> Any:
    async def run() -> Any:
        async with AsyncBicingClient(**options) as client:
            return await getattr(client, method)()

    return asyncio.run(run())


@pytest.fixture(params=[call_sync, call_async], ids=["sync", "async"])
def call(request: pytest.FixtureRequest) -> Call:
    """Run every test that uses this against both clients."""
    result: Call = request.param
    return result


def test_get_stations_joins_the_three_feeds(call: Call, bicing: Upstream) -> None:
    stations = {station.id: station for station in call("get_stations")}

    assert len(stations) == 8
    assert stations["1"].bikes.available == 27
    base = "https://barcelona.publicbikesystem.net/customer/gbfs/v3.0"
    assert bicing.urls == [f"{base}/{feed}" for feed in FEEDS]


def test_feeds_can_be_fetched_separately_and_joined(call: Call, bicing: Upstream) -> None:
    feeds = [call(f"get_{feed}") for feed in FEEDS]

    assert len(bicing.requests) == 3
    assert build_stations(*feeds) == call("get_stations")


def test_nothing_is_cached(call: Call, bicing: Upstream) -> None:
    call("get_station_status")
    call("get_station_status")
    assert len(bicing.requests) == 2


@pytest.mark.parametrize("status", [302, 401, 403, 404, 500, 503])
def test_http_error_status(call: Call, bicing: Upstream, status: int) -> None:
    bicing.failures["station_status"] = lambda _: httpx.Response(status)
    with pytest.raises(BicingUnavailableError, match="station_status") as caught:
        call("get_stations")
    assert caught.value.status_code == status


@pytest.mark.parametrize("error", [httpx.ConnectError, httpx.ReadTimeout])
def test_network_failure(call: Call, bicing: Upstream, error: type[httpx.RequestError]) -> None:
    def fail(request: httpx.Request) -> httpx.Response:
        raise error("", request=request)

    bicing.failures["station_status"] = fail
    with pytest.raises(BicingUnavailableError, match=error.__name__) as caught:
        call("get_stations")
    assert isinstance(caught.value.__cause__, error)


def test_unexpected_data(call: Call, bicing: Upstream) -> None:
    bicing.failures["vehicle_types"] = lambda _: httpx.Response(200, text="<html>")
    with pytest.raises(BicingDataError, match="vehicle_types"):
        call("get_stations")


def test_failures_are_not_retried(call: Call, bicing: Upstream) -> None:
    bicing.failures["station_status"] = lambda _: httpx.Response(503)
    with pytest.raises(BicingUnavailableError):
        call("get_station_status")
    assert len(bicing.requests) == 1


@pytest.mark.parametrize(("options", "expected"), [({}, 10.0), ({"timeout": 2.5}, 2.5)])
def test_timeout(call: Call, bicing: Upstream, options: dict[str, Any], expected: float) -> None:
    call("get_station_status", **options)
    assert set(bicing.requests[0].extensions["timeout"].values()) == {expected}
