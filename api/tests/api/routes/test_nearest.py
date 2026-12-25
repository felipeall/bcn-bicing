from typing import Any

import pytest
from fastapi.testclient import TestClient

from tests.conftest import Bicing

URL = "/api/v1/stations/nearest"
# Where station 1 is.
HERE = {"lat": 41.3979779, "lon": 2.1801069}
# Station 56 is not installed. Station 246 is installed, but does not rent or accept returns.
OUT_OF_SERVICE = {"56", "246"}


def nearest(client: TestClient, **params: Any) -> list[dict[str, Any]]:
    response = client.get(URL, params=HERE | params)
    assert response.status_code == 200
    stations: list[dict[str, Any]] = response.json()["stations"]
    return stations


def ids(results: list[dict[str, Any]]) -> set[str]:
    return {result["station"]["id"] for result in results}


def test_returns_five_stations_closest_first(client: TestClient) -> None:
    results = nearest(client)
    distances = [result["distance_m"] for result in results]
    assert len(results) == 5
    assert results[0]["station"]["id"] == "1"
    assert distances[0] == 0
    assert distances == sorted(distances)


def test_leaves_out_only_stations_that_are_further_away(client: TestClient) -> None:
    everything = nearest(client, k=50)
    assert len(everything) == 8
    assert nearest(client, k=3) == everything[:3]


def test_distance_is_in_metres(client: TestClient) -> None:
    # A hundredth of a degree of latitude is about 1,112 metres everywhere.
    results = nearest(client, lat=HERE["lat"] + 0.01, k=50)
    distance = next(r["distance_m"] for r in results if r["station"]["id"] == "1")
    assert distance == 1112


def test_stations_look_the_same_as_in_the_list(client: TestClient) -> None:
    listed = {s["id"]: s for s in client.get("/api/v1/stations").json()["stations"]}
    assert all(r["station"] == listed[r["station"]["id"]] for r in nearest(client, k=50))


def test_includes_stations_out_of_service_by_default(client: TestClient) -> None:
    assert ids(nearest(client, k=50)) >= OUT_OF_SERVICE
    assert nearest(client, k=50, status="all") == nearest(client, k=50)


def test_can_return_only_stations_in_service(client: TestClient) -> None:
    everything = ids(nearest(client, k=50))
    assert ids(nearest(client, k=50, status="in_service")) == everything - OUT_OF_SERVICE


def test_filters_before_choosing_the_closest(client: TestClient) -> None:
    station = client.get("/api/v1/stations/56").json()["station"]
    there = {"lat": station["lat"], "lon": station["lon"], "k": 1}
    assert ids(nearest(client, **there)) == {"56"}
    in_service = nearest(client, **there, status="in_service")
    assert len(in_service) == 1
    assert ids(in_service).isdisjoint(OUT_OF_SERVICE)


@pytest.mark.parametrize(
    "params",
    [
        {},
        {"lat": 41.4},
        {"lat": 91, "lon": 2.18},
        {"lat": 41.4, "lon": 181},
        {"lat": "nan", "lon": 2.18},
        HERE | {"k": 0},
        HERE | {"k": 51},
        HERE | {"status": "working"},
    ],
)
def test_rejects_invalid_parameters(client: TestClient, params: dict[str, Any]) -> None:
    assert client.get(URL, params=params).status_code == 422


def test_uses_cached_data(client: TestClient, bicing: Bicing) -> None:
    nearest(client)
    nearest(client, lat=41.38)
    assert len(bicing.requested) == 3


def test_reports_an_outage(client: TestClient, bicing: Bicing) -> None:
    bicing.fail()
    assert client.get(URL, params=HERE).status_code == 503
