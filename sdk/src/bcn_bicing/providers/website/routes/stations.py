"""Stations, as the website's map shows them."""

from ....core.request import Request
from ..models import Station
from .base import URL


def stations() -> Request[list[Station]]:
    return Request(URL + "/get-stations", list[Station], inside=("stations",))
