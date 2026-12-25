"""Unofficial typed SDK for Barcelona Bicing station data."""

from ._gbfs import StationInformation, StationStatus, VehicleType, build_stations
from .client import AsyncBicingClient, BicingClient
from .errors import BicingDataError, BicingError, BicingUnavailableError
from .models import Area, Bikes, Docks, Station

__all__ = [
    "Area",
    "AsyncBicingClient",
    "BicingClient",
    "BicingDataError",
    "BicingError",
    "BicingUnavailableError",
    "Bikes",
    "Docks",
    "Station",
    "StationInformation",
    "StationStatus",
    "VehicleType",
    "build_stations",
]
