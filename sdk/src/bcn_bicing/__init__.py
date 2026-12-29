"""Unofficial typed SDK for Barcelona Bicing stations and accounts.

Each source has its own package, with everything it returns: ``bicing``, ``gbfs.v1``, ``gbfs.v2``,
``gbfs.v3``, ``maps``, ``smou`` and ``website``. Account types can be imported from here too.
"""

from . import bicing, gbfs, maps, smou, website
from ._stations.join import build_stations
from ._stations.models import StationInformation, StationStatus, VehicleType
from .bicing import (
    BikeType,
    Key,
    Profile,
    Reservation,
    Subscription,
    Trip,
    TripBike,
    TripPeriod,
    UnlockResult,
)
from .client import AsyncBicingClient, BicingClient
from .errors import BicingAuthError, BicingDataError, BicingError, BicingUnavailableError
from .models import Area, Bikes, Docks, Station
from .session import Session
from .smou import (
    BicingStatus,
    Bookmark,
    PaymentCard,
    PaymentStatus,
    Prediction,
    PrivateVehicle,
    RideStats,
    ServicesStatus,
    ServiceStatus,
    Ticket,
    TicketKind,
    TicketService,
    Unpaid,
    User,
)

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
    "BicingStatus",
    "BicingUnavailableError",
    "Bikes",
    "Bookmark",
    "Docks",
    "Key",
    "PaymentCard",
    "PaymentStatus",
    "Prediction",
    "Profile",
    "Reservation",
    "RideStats",
    "ServiceStatus",
    "ServicesStatus",
    "Session",
    "Station",
    "StationInformation",
    "StationStatus",
    "Subscription",
    "Ticket",
    "TicketKind",
    "TicketService",
    "Trip",
    "TripBike",
    "TripPeriod",
    "UnlockResult",
    "Unpaid",
    "User",
    "PrivateVehicle",
    "BikeType",
    "VehicleType",
    "build_stations",
]
