"""Finds the stations closest to a location."""

from collections.abc import Iterable
from heapq import nsmallest
from math import asin, cos, radians, sin, sqrt

from .models import NearestStation, Station

EARTH_RADIUS_M = 6_371_009


def find_nearest(
    stations: Iterable[Station], *, lat: float, lon: float, k: int = 5, in_service: bool = False
) -> list[NearestStation]:
    """Return the ``k`` stations closest to a location in a straight line, closest first.

    ``in_service`` keeps only stations that are installed, renting and accepting returns. They can
    still have no bikes or docks.
    """
    if in_service:
        stations = (s for s in stations if s.is_installed and s.is_renting and s.is_returning)
    distances = ((_distance_m(lat, lon, s.lat, s.lon), s) for s in stations)
    return [
        NearestStation(distance_m=round(distance), station=station)
        for distance, station in nsmallest(k, distances, key=lambda pair: pair[0])
    ]


def _distance_m(lat_1: float, lon_1: float, lat_2: float, lon_2: float) -> float:
    """Straight-line distance over the Earth's surface, using the haversine formula."""
    phi_1, phi_2 = radians(lat_1), radians(lat_2)
    a = (
        sin((phi_2 - phi_1) / 2) ** 2
        + cos(phi_1) * cos(phi_2) * sin(radians(lon_2 - lon_1) / 2) ** 2
    )
    return 2 * EARTH_RADIUS_M * asin(min(1.0, sqrt(a)))
