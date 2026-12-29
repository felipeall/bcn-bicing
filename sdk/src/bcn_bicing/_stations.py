"""How ``get_stations`` reads three GBFS 3.0 feeds and joins them.

Its models hold only what the join needs, so a change elsewhere in a feed cannot break it.
"""

import re
from collections.abc import Iterable

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

from ._http import Request, parser
from .models import Area, Bikes, Docks, Station

_BASE_URL = "https://barcelona.publicbikesystem.net/customer/gbfs/v3.0"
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


class _Upstream(BaseModel):
    model_config = ConfigDict(frozen=True)


class _Text(_Upstream):
    text: str
    language: str


class StationInformation(_Upstream):
    station_id: str
    name: list[_Text] = Field(min_length=1)
    short_name: list[_Text] = []
    lat: float
    lon: float
    address: str | None = None
    post_code: str | None = None
    cross_street: str | None = None
    capacity: int | None = None


class _VehicleCount(_Upstream):
    vehicle_type_id: str
    count: int


class StationStatus(_Upstream):
    station_id: str
    num_vehicles_available: int
    num_vehicles_disabled: int | None = None
    vehicle_types_available: list[_VehicleCount]
    num_docks_available: int
    num_docks_disabled: int | None = None
    is_installed: bool
    is_renting: bool
    is_returning: bool
    last_reported: AwareDatetime


class VehicleType(_Upstream):
    vehicle_type_id: str
    form_factor: str
    propulsion_type: str


class _InformationData(_Upstream):
    stations: list[StationInformation]


class _InformationFeed(_Upstream):
    data: _InformationData


class _StatusData(_Upstream):
    stations: list[StationStatus]


class _StatusFeed(_Upstream):
    data: _StatusData


class _VehicleTypesData(_Upstream):
    vehicle_types: list[VehicleType]


class _VehicleTypesFeed(_Upstream):
    data: _VehicleTypesData


_parse_information = parser(_InformationFeed, "the station_information feed", personal=False)
_parse_status = parser(_StatusFeed, "the station_status feed", personal=False)
_parse_vehicle_types = parser(_VehicleTypesFeed, "the vehicle_types feed", personal=False)


def parse_station_information(body: bytes) -> list[StationInformation]:
    return _parse_information(body).data.stations


def parse_station_status(body: bytes) -> list[StationStatus]:
    return _parse_status(body).data.stations


def parse_vehicle_types(body: bytes) -> list[VehicleType]:
    return _parse_vehicle_types(body).data.vehicle_types


STATION_INFORMATION = Request(f"{_BASE_URL}/station_information", parse_station_information)
STATION_STATUS = Request(f"{_BASE_URL}/station_status", parse_station_status)
VEHICLE_TYPES = Request(f"{_BASE_URL}/vehicle_types", parse_vehicle_types)


def build_stations(
    information: Iterable[StationInformation],
    statuses: Iterable[StationStatus],
    vehicle_types: Iterable[VehicleType],
) -> list[Station]:
    """Join the three feeds, in station information order.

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
