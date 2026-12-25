import json
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

from bcn_bicing_api.app import create_app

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
def api(bicing: Bicing) -> Iterator[TestClient]:
    with TestClient(create_app(now=lambda: bicing.now)) as client:
        yield client


def test_lists_every_station_with_the_feed_counts(api: TestClient) -> None:
    body = api.get("/stations").json()
    feed = json.loads((FIXTURES / "station_status.json").read_text(encoding="utf-8"))

    assert body["fetched_at"] == "2026-12-25T22:30:04Z"
    assert {s["id"]: s["bikes"]["available"] for s in body["stations"]} == {
        s["station_id"]: s["num_vehicles_available"] for s in feed["data"]["stations"]
    }


def test_returns_one_station_as_documented(api: TestClient) -> None:
    response = api.get("/stations/1")
    assert response.status_code == 200
    assert response.json() == {
        "fetched_at": "2026-12-25T22:30:04Z",
        "station": {
            "id": "1",
            "city_station_number": "1",
            "name": "GRAN VIA CORTS CATALANES, 760",
            "address": "GRAN VIA CORTS CATALANES, 760",
            "post_code": "08013",
            "district": {"code": "02", "name": "Eixample"},
            "neighbourhood": {"code": "05", "name": "el Fort Pienc"},
            "lat": 41.3979779,
            "lon": 2.1801069,
            "capacity": 46,
            "is_installed": True,
            "is_renting": True,
            "is_returning": True,
            "bikes": {"available": 27, "mechanical": 18, "ebike": 9, "disabled": 2},
            "docks": {"available": 17, "disabled": 0},
            "last_reported": "2026-12-25T22:28:55.262000Z",
        },
    }


def test_city_station_number_is_not_an_id(api: TestClient) -> None:
    assert api.get("/stations/537").json()["station"]["city_station_number"] == "523"
    assert api.get("/stations/523").status_code == 404


def test_unknown_station(api: TestClient) -> None:
    response = api.get("/stations/nope")
    assert response.status_code == 404
    assert response.json() == {"detail": "Station not found"}
    assert response.headers["cache-control"] == "no-store"


def test_calls_bicing_only_when_data_expires(api: TestClient, bicing: Bicing) -> None:
    api.get("/stations")
    bicing.wait(29)
    api.get("/stations/1")
    assert len(bicing.requested) == 3

    bicing.wait(1)
    api.get("/stations")
    assert bicing.requested[3:] == ["station_status"]

    bicing.wait(600)
    api.get("/stations")
    assert len(bicing.requested) == 7


def test_cdn_lifetime_shrinks_as_data_ages(api: TestClient, bicing: Bicing) -> None:
    def cache_control() -> str:
        return str(api.get("/stations").headers["cache-control"])

    assert cache_control() == "public, max-age=0, s-maxage=30, stale-if-error=3570"
    bicing.wait(20)
    assert cache_control() == "public, max-age=0, s-maxage=10, stale-if-error=3570"
    bicing.fail()
    bicing.wait(80)
    assert cache_control() == "public, max-age=0, s-maxage=0, stale-if-error=3500"


def test_serves_old_data_then_503_when_bicing_fails(api: TestClient, bicing: Bicing) -> None:
    api.get("/stations")
    bicing.fail()
    bicing.wait(3599)
    old = api.get("/stations")
    assert old.status_code == 200
    assert old.json()["fetched_at"] == "2026-12-25T22:30:04Z"

    bicing.wait(1)
    assert api.get("/stations").status_code == 503


@pytest.mark.parametrize("path", ["/stations", "/stations/1", "/stations/nope"])
def test_503_when_bicing_fails_with_nothing_cached(
    api: TestClient, bicing: Bicing, path: str
) -> None:
    bicing.fail()
    response = api.get(path)
    assert response.status_code == 503
    assert response.json() == {"detail": "Bicing data is unavailable"}
    assert response.headers["cache-control"] == "no-store"


def test_one_failing_feed_does_not_age_the_others(api: TestClient, bicing: Bicing) -> None:
    api.get("/stations")
    bicing.failing = {"station_information"}
    bicing.wait(700)
    response = api.get("/stations")
    assert response.status_code == 200
    assert response.json()["fetched_at"] == "2026-12-25T22:41:44Z"


def test_health_never_calls_bicing(api: TestClient, bicing: Bicing) -> None:
    bicing.fail()
    response = api.get("/health")
    assert response.json() == {"status": "ok"}
    assert response.headers["cache-control"] == "no-store"
    assert bicing.requested == []


@pytest.mark.parametrize("headers", [{}, {"Origin": "https://example.com"}])
@pytest.mark.parametrize("path", ["/stations", "/stations/nope", "/health"])
def test_any_website_gets_the_same_response(
    api: TestClient, path: str, headers: dict[str, str]
) -> None:
    response = api.get(path, headers=headers)
    assert response.headers["access-control-allow-origin"] == "*"
    assert "vary" not in response.headers


def test_errors_reach_websites_too(api: TestClient, bicing: Bicing) -> None:
    bicing.fail()
    response = api.get("/stations", headers={"Origin": "https://example.com"})
    assert response.status_code == 503
    assert response.headers["access-control-allow-origin"] == "*"


def test_preflight_allows_any_header(api: TestClient) -> None:
    response = api.options(
        "/stations",
        headers={
            "Origin": "https://example.com",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert response.status_code == 204
    assert response.headers["access-control-allow-origin"] == "*"
    assert response.headers["access-control-allow-headers"] == "*"
