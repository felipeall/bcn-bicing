"""Stations of AMBici, the metropolitan bikes."""

from ....core.request import Request
from ..models import AmbiciStation
from .base import layer


def ambici_stations() -> Request[list[AmbiciStation]]:
    return layer("POI_AMBICI_V1", list[AmbiciStation])
