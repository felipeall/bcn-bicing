"""Stations of AMBici, the metropolitan bikes."""

from ...._core.request import Request
from ..models import AmbiciStation
from ._base import layer


def ambici_stations() -> Request[list[AmbiciStation]]:
    return layer("POI_AMBICI_V1", list[AmbiciStation])
