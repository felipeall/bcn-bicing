"""Bicing stations."""

from ...._core.request import Request
from ..models import BicingStation, StationAvailability
from ._base import URL, layer


def station_availability() -> Request[list[StationAvailability]]:
    return Request(URL + "/api-pois/bicing/stations/availability", list[StationAvailability])


def bicing_stations() -> Request[list[BicingStation]]:
    return layer("POI_BICING_V1", list[BicingStation])
