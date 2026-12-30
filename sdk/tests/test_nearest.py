from pathlib import Path

import pytest

from bcn_bicing import Station, build_stations, find_nearest
from bcn_bicing.providers.gbfs.v3.routes import stations as routes

FIXTURES = Path(__file__).parent / "fixtures"
# Station 56 is not installed. Station 246 is installed, but does not rent or accept returns.
OUT_OF_SERVICE = {"56", "246"}


@pytest.fixture
def stations() -> dict[str, Station]:
    built = build_stations(
        routes.station_information().parse((FIXTURES / "station_information.json").read_bytes()),
        routes.station_status().parse((FIXTURES / "station_status.json").read_bytes()),
        routes.vehicle_types().parse((FIXTURES / "vehicle_types.json").read_bytes()),
    )
    return {station.id: station for station in built}


def test_returns_the_closest_first(stations: dict[str, Station]) -> None:
    here = stations["1"]
    everything = find_nearest(stations.values(), lat=here.lat, lon=here.lon, k=50)
    assert everything[0].station == here
    assert everything[0].distance_m == 0
    assert [r.distance_m for r in everything] == sorted(r.distance_m for r in everything)
    assert {r.station.id for r in everything} == set(stations)
    assert find_nearest(stations.values(), lat=here.lat, lon=here.lon) == everything[:5]


def test_distance_is_in_metres(stations: dict[str, Station]) -> None:
    # A hundredth of a degree of latitude is about 1,112 metres everywhere.
    here = stations["1"]
    [result] = find_nearest([here], lat=here.lat + 0.01, lon=here.lon)
    assert result.distance_m == 1112


def test_filters_before_choosing_the_closest(stations: dict[str, Station]) -> None:
    there = stations["56"]
    [closest] = find_nearest(stations.values(), lat=there.lat, lon=there.lon, k=1)
    assert closest.station == there
    [in_service] = find_nearest(
        stations.values(), lat=there.lat, lon=there.lon, k=1, in_service=True
    )
    assert in_service.station.id not in OUT_OF_SERVICE


def test_can_return_only_stations_in_service(stations: dict[str, Station]) -> None:
    results = find_nearest(stations.values(), lat=41.4, lon=2.18, k=50, in_service=True)
    assert {r.station.id for r in results} == set(stations) - OUT_OF_SERVICE
