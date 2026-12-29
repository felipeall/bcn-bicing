import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

from bcn_bicing import Area, BicingDataError, Bikes, Docks, Station
from bcn_bicing._stations import (
    build_stations,
    parse_station_information,
    parse_station_status,
    parse_vehicle_types,
)

FIXTURES = Path(__file__).parent / "fixtures"

Feeds = dict[str, Any]


@pytest.fixture
def feeds() -> Feeds:
    """Real responses saved on 25 December 2026, cut down to eight stations."""
    return {
        name: json.loads((FIXTURES / f"{name}.json").read_text(encoding="utf-8"))
        for name in ("station_information", "station_status", "vehicle_types")
    }


def build(feeds: Feeds) -> dict[str, Station]:
    stations = build_stations(
        parse_station_information(json.dumps(feeds["station_information"]).encode()),
        parse_station_status(json.dumps(feeds["station_status"]).encode()),
        parse_vehicle_types(json.dumps(feeds["vehicle_types"]).encode()),
    )
    return {station.id: station for station in stations}


def upstream(feeds: Feeds, feed: str, station_id: str) -> dict[str, Any]:
    stations: list[dict[str, Any]] = feeds[feed]["data"]["stations"]
    return next(s for s in stations if s["station_id"] == station_id)


def test_builds_a_complete_station(feeds: Feeds) -> None:
    assert build(feeds)["1"] == Station(
        id="1",
        city_station_number="1",
        name="GRAN VIA CORTS CATALANES, 760",
        address="GRAN VIA CORTS CATALANES, 760",
        post_code="08013",
        district=Area(code="02", name="Eixample"),
        neighbourhood=Area(code="05", name="el Fort Pienc"),
        lat=41.3979779,
        lon=2.1801069,
        capacity=46,
        is_installed=True,
        is_renting=True,
        is_returning=True,
        bikes=Bikes(available=27, mechanical=18, ebike=9, disabled=2),
        docks=Docks(available=17, disabled=0),
        last_reported=datetime(2026, 12, 25, 22, 28, 55, 262000, tzinfo=UTC),
    )


def test_keeps_every_listed_station_in_feed_order(feeds: Feeds) -> None:
    listed = [s["station_id"] for s in feeds["station_information"]["data"]["stations"]]
    assert list(build(feeds)) == listed


def test_includes_uninstalled_stations(feeds: Feeds) -> None:
    station = build(feeds)["56"]
    assert not station.is_installed
    assert not station.is_renting
    assert not station.is_returning


def test_reports_docks_even_when_returns_are_refused(feeds: Feeds) -> None:
    station = build(feeds)["246"]
    assert station.is_installed
    assert not station.is_returning
    assert station.docks.available == 14


def test_keeps_an_old_last_reported_time(feeds: Feeds) -> None:
    station = build(feeds)["572"]
    assert station.is_renting
    assert station.last_reported.date().isoformat() == "2026-12-24"


def test_does_not_correct_counts_that_disagree(feeds: Feeds) -> None:
    assert build(feeds)["107"].bikes == Bikes(available=3, mechanical=0, ebike=4, disabled=2)


def test_city_station_number_can_differ_from_id(feeds: Feeds) -> None:
    station = build(feeds)["537"]
    assert (station.id, station.city_station_number) == ("537", "523")


def test_missing_post_code_is_none(feeds: Feeds) -> None:
    assert build(feeds)["548"].post_code is None


def test_missing_optional_fields_are_none(feeds: Feeds) -> None:
    info = upstream(feeds, "station_information", "1")
    for field in ("address", "post_code", "cross_street", "capacity", "short_name"):
        del info[field]
    status = upstream(feeds, "station_status", "1")
    for field in ("num_vehicles_disabled", "num_docks_disabled"):
        del status[field]

    station = build(feeds)["1"]

    assert station.address is None
    assert station.post_code is None
    assert station.district is None
    assert station.neighbourhood is None
    assert station.capacity is None
    assert station.city_station_number is None
    assert station.bikes.disabled is None
    assert station.docks.disabled is None


@pytest.mark.parametrize("value", ["", "Eixample", "02-Eixample", "02-Eixample/el Fort Pienc"])
def test_unparseable_cross_street_gives_no_areas(feeds: Feeds, value: str) -> None:
    upstream(feeds, "station_information", "1")["cross_street"] = value
    station = build(feeds)["1"]
    assert station.district is None
    assert station.neighbourhood is None


@pytest.mark.parametrize(
    ("station_id", "name"), [("55", "Ciutat Vella"), ("107", "Sarrià-Sant Gervasi")]
)
def test_uses_official_district_names(feeds: Feeds, station_id: str, name: str) -> None:
    district = build(feeds)[station_id].district
    assert district is not None
    assert district.name == name


def test_keeps_the_reported_name_of_an_unknown_district(feeds: Feeds) -> None:
    upstream(feeds, "station_information", "1")["cross_street"] = "11-NewDistrict/99-Somewhere"
    assert build(feeds)["1"].district == Area(code="11", name="NewDistrict")


@pytest.mark.parametrize("type_id", ["NEVER_SEEN", "CHLOE", "TRAILER"])
def test_other_vehicle_types_count_only_towards_available(feeds: Feeds, type_id: str) -> None:
    status = upstream(feeds, "station_status", "1")
    status["num_vehicles_available"] = 28
    status["vehicle_types_available"].append({"vehicle_type_id": type_id, "count": 1})
    assert build(feeds)["1"].bikes == Bikes(available=28, mechanical=18, ebike=9, disabled=2)


@pytest.mark.parametrize("feed", ["station_information", "station_status"])
def test_leaves_out_a_station_missing_from_one_feed(feeds: Feeds, feed: str) -> None:
    feeds[feed]["data"]["stations"].remove(upstream(feeds, feed, "1"))
    stations = build(feeds)
    assert "1" not in stations
    assert len(stations) == 7


@pytest.mark.parametrize(
    ("parse", "feed"),
    [
        (parse_station_information, "station_information"),
        (parse_station_status, "station_status"),
        (parse_vehicle_types, "vehicle_types"),
    ],
)
@pytest.mark.parametrize("body", [b"<html>", b"{}", b'{"data": {}}'])
def test_unexpected_data_raises_a_bicing_error(parse: Any, feed: str, body: bytes) -> None:
    with pytest.raises(BicingDataError, match=feed):
        parse(body)
