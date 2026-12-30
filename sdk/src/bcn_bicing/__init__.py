"""Unofficial typed SDK for Barcelona Bicing stations and accounts.

Each provider's types are in a module named like its client: ``smou.Ticket`` or
``gbfs.v2.StationStatus``.

Only the names in ``__all__``, here and in each provider, are public.
"""

from .client import AsyncBicingClient, BicingClient
from .errors import BicingAuthError, BicingDataError, BicingError, BicingUnavailableError
from .helpers import (
    Area,
    Bikes,
    Docks,
    NearestStation,
    Station,
    build_stations,
    find_nearest,
)
from .providers import bicing, gbfs, maps, smou, website
from .session import Session

__all__ = [
    "bicing",
    "gbfs",
    "maps",
    "smou",
    "website",
    "Area",
    "AsyncBicingClient",
    "BicingAuthError",
    "BicingClient",
    "BicingDataError",
    "BicingError",
    "BicingUnavailableError",
    "Bikes",
    "Docks",
    "NearestStation",
    "Session",
    "Station",
    "build_stations",
    "find_nearest",
]
