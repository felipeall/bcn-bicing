"""Stations, as the website's map shows them."""

from ...._core.request import Request
from ..models import Station
from ._base import URL


def stations() -> Request[list[Station]]:
    return Request(URL + "/get-stations", list[Station], inside=("stations",))
