import json

import pytest
from fastapi.testclient import TestClient

from app.main import app
from tests.conftest import FIXTURES, Bicing


def test_lists_every_station_with_the_feed_counts(client: TestClient) -> None:
    body = client.get("/stations").json()
    feed = json.loads((FIXTURES / "station_status.json").read_text(encoding="utf-8"))

    assert body["fetched_at"] == "2026-12-25T22:30:04Z"
    assert {s["id"]: s["bikes"]["available"] for s in body["stations"]} == {
        s["station_id"]: s["num_vehicles_available"] for s in feed["data"]["stations"]
    }


def test_returns_one_station_as_documented(client: TestClient) -> None:
    response = client.get("/stations/1")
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


def test_city_station_number_is_not_an_id(client: TestClient) -> None:
    assert client.get("/stations/537").json()["station"]["city_station_number"] == "523"
    assert client.get("/stations/523").status_code == 404


def test_unknown_station(client: TestClient) -> None:
    response = client.get("/stations/nope")
    assert response.status_code == 404
    assert response.json() == {"detail": "Station not found"}
    assert response.headers["cache-control"] == "no-store"


def test_calls_bicing_only_when_data_expires(client: TestClient, bicing: Bicing) -> None:
    client.get("/stations")
    bicing.wait(29)
    client.get("/stations/1")
    assert len(bicing.requested) == 3

    bicing.wait(1)
    client.get("/stations")
    assert bicing.requested[3:] == ["station_status"]

    bicing.wait(600)
    client.get("/stations")
    assert len(bicing.requested) == 7


def test_cdn_lifetime_shrinks_as_data_ages(client: TestClient, bicing: Bicing) -> None:
    def cache_control() -> str:
        return str(client.get("/stations").headers["cache-control"])

    assert cache_control() == "public, max-age=0, s-maxage=30, stale-if-error=3570"
    bicing.wait(20)
    assert cache_control() == "public, max-age=0, s-maxage=10, stale-if-error=3570"
    bicing.fail()
    bicing.wait(80)
    assert cache_control() == "public, max-age=0, s-maxage=0, stale-if-error=3500"


def test_serves_old_data_then_503_when_bicing_fails(client: TestClient, bicing: Bicing) -> None:
    client.get("/stations")
    bicing.fail()
    bicing.wait(3599)
    old = client.get("/stations")
    assert old.status_code == 200
    assert old.json()["fetched_at"] == "2026-12-25T22:30:04Z"

    bicing.wait(1)
    assert client.get("/stations").status_code == 503


@pytest.mark.parametrize("path", ["/stations", "/stations/1", "/stations/nope"])
def test_503_when_bicing_fails_with_nothing_cached(
    client: TestClient, bicing: Bicing, path: str
) -> None:
    bicing.fail()
    response = client.get(path)
    assert response.status_code == 503
    assert response.json() == {"detail": "Bicing data is unavailable"}
    assert response.headers["cache-control"] == "no-store"


def test_one_failing_feed_does_not_age_the_others(client: TestClient, bicing: Bicing) -> None:
    client.get("/stations")
    bicing.failing = {"station_information"}
    bicing.wait(700)
    response = client.get("/stations")
    assert response.status_code == 200
    assert response.json()["fetched_at"] == "2026-12-25T22:41:44Z"


def test_works_without_test_overrides(bicing: Bicing) -> None:
    with TestClient(app) as client:
        assert len(client.get("/stations").json()["stations"]) == 8
    assert len(bicing.requested) == 3
