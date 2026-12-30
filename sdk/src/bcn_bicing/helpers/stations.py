"""Joins three GBFS 3.0 feeds into one list of stations."""

import re
from collections.abc import Iterable

from ..providers.gbfs.v3 import StationInformation, StationStatus, VehicleType
from .models import Area, Bikes, Docks, Station

# The feed squashes some of these, as in "CiutatVella" and "Sarrià-StGervasi".
_DISTRICT_NAMES = {
    "01": "Ciutat Vella",
    "02": "Eixample",
    "03": "Sants-Montjuïc",
    "04": "Les Corts",
    "05": "Sarrià-Sant Gervasi",
    "06": "Gràcia",
    "07": "Horta-Guinardó",
    "08": "Nou Barris",
    "09": "Sant Andreu",
    "10": "Sant Martí",
}
_CROSS_STREET = re.compile(r"(\d+)-([^/]+)/(\d+)-(.+)")


def build_stations(
    information: Iterable[StationInformation],
    statuses: Iterable[StationStatus],
    vehicle_types: Iterable[VehicleType],
) -> list[Station]:
    """Join three answers from ``client.gbfs.v3`` into stations, in station information order.

    Bicing splits each station over three feeds: where it is, what is at it now, and which of its
    bikes are electric.

    The feeds are fetched separately, so a station that was just added or removed can be in
    only one of them. It is left out until both agree.
    """
    status_by_id = {status.station_id: status for status in statuses}
    bikes = [t for t in vehicle_types if t.form_factor == "bicycle"]
    mechanical = {t.vehicle_type_id for t in bikes if t.propulsion_type == "human"}
    ebike = {t.vehicle_type_id for t in bikes if t.propulsion_type == "electric_assist"}
    return [
        _build_station(info, status_by_id[info.station_id], mechanical, ebike)
        for info in information
        if info.station_id in status_by_id
    ]


def _build_station(
    info: StationInformation, status: StationStatus, mechanical: set[str], ebike: set[str]
) -> Station:
    district, neighbourhood = _parse_cross_street(info.cross_street)
    return Station(
        id=info.station_id,
        city_station_number=info.short_name[0].text if info.short_name else None,
        name=info.name[0].text,
        address=info.address,
        post_code=info.post_code,
        district=district,
        neighbourhood=neighbourhood,
        lat=info.lat,
        lon=info.lon,
        capacity=info.capacity,
        is_installed=status.is_installed,
        is_renting=status.is_renting,
        is_returning=status.is_returning,
        bikes=Bikes(
            available=status.num_vehicles_available,
            mechanical=_count(status, mechanical),
            ebike=_count(status, ebike),
            disabled=status.num_vehicles_disabled,
        ),
        docks=Docks(available=status.num_docks_available, disabled=status.num_docks_disabled),
        last_reported=status.last_reported,
    )


def _count(status: StationStatus, type_ids: set[str]) -> int:
    return sum(v.count for v in status.vehicle_types_available if v.vehicle_type_id in type_ids)


def _parse_cross_street(value: str | None) -> tuple[Area | None, Area | None]:
    match = _CROSS_STREET.fullmatch(value or "")
    if match is None:
        return None, None
    district_code, district, neighbourhood_code, neighbourhood = match.groups()
    return (
        Area(code=district_code, name=_DISTRICT_NAMES.get(district_code, district)),
        Area(code=neighbourhood_code, name=neighbourhood),
    )
