"""Stations, and the bikes at them."""

from ....._core.request import Request
from ..models import StationInformation, StationStatus, VehicleType
from ._base import URL


def station_information() -> Request[list[StationInformation]]:
    return Request(
        URL + "/station_information", list[StationInformation], inside=("data", "stations")
    )


def station_status() -> Request[list[StationStatus]]:
    return Request(URL + "/station_status", list[StationStatus], inside=("data", "stations"))


def vehicle_types() -> Request[list[VehicleType]]:
    return Request(URL + "/vehicle_types", list[VehicleType], inside=("data", "vehicle_types"))
