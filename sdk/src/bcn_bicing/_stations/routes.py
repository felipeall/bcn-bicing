"""Where the three feeds are."""

from .._core.request import Request
from .models import StationInformation, StationStatus, VehicleType

_URL = "https://barcelona.publicbikesystem.net/customer/gbfs/v3.0"


def station_information() -> Request[list[StationInformation]]:
    return Request(
        _URL + "/station_information", list[StationInformation], inside=("data", "stations")
    )


def station_status() -> Request[list[StationStatus]]:
    return Request(_URL + "/station_status", list[StationStatus], inside=("data", "stations"))


def vehicle_types() -> Request[list[VehicleType]]:
    return Request(_URL + "/vehicle_types", list[VehicleType], inside=("data", "vehicle_types"))
