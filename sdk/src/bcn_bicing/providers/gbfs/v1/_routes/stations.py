"""Stations, and the bikes at them."""

from ....._core.request import Request
from ..._inputs import Language
from ..models import StationInformation, StationStatus
from ._base import feed


def station_information(language: Language) -> Request[list[StationInformation]]:
    return feed("station_information", language, list[StationInformation], ("data", "stations"))


def station_status(language: Language) -> Request[list[StationStatus]]:
    return feed("station_status", language, list[StationStatus], ("data", "stations"))
