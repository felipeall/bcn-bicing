"""Unofficial typed SDK for Barcelona Bicing stations and accounts.

Each provider's types are in a module named like its section of the client: ``smou.Ticket`` or
``gbfs.v2.StationStatus``. The account types can be imported from here too.

Only the names in ``__all__``, here and in each provider, are public.
"""

from .client import AsyncBicingClient, BicingClient
from .errors import BicingAuthError, BicingDataError, BicingError, BicingUnavailableError
from .models import Area, Bikes, Docks, Station
from .providers import bicing, gbfs, maps, smou, website
from .providers.bicing import (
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
from .providers.smou import (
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
from .session import Session
from .stations.join import build_stations
from .stations.models import StationInformation, StationStatus, VehicleType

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
