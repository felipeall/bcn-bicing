from typing import Any

from ..._core.request import Request
from ..models import FeedLink, Version
from .models import PricingPlan, StationInformation, StationStatus, SystemInformation, VehicleType

_URL = "https://barcelona.publicbikesystem.net/customer/gbfs/v3.0"


def feeds() -> Request[list[FeedLink]]:
    return Request(_URL + "/gbfs.json", list[FeedLink], inside=("data", "feeds"))


def versions() -> Request[list[Version]]:
    return Request(_URL + "/gbfs_versions", list[Version], inside=("data", "versions"))


def station_information() -> Request[list[StationInformation]]:
    return Request(
        _URL + "/station_information", list[StationInformation], inside=("data", "stations")
    )


def station_status() -> Request[list[StationStatus]]:
    return Request(_URL + "/station_status", list[StationStatus], inside=("data", "stations"))


def vehicle_types() -> Request[list[VehicleType]]:
    return Request(_URL + "/vehicle_types", list[VehicleType], inside=("data", "vehicle_types"))


def system_information() -> Request[SystemInformation]:
    return Request(_URL + "/system_information", SystemInformation, inside=("data",))


def pricing_plans() -> Request[list[PricingPlan]]:
    return Request(_URL + "/system_pricing_plans", list[PricingPlan], inside=("data", "plans"))


def regions() -> Request[list[dict[str, Any]]]:
    return Request(_URL + "/system_regions", list[dict[str, Any]], inside=("data", "regions"))


def geofencing_zones() -> Request[dict[str, Any]]:
    return Request(_URL + "/geofencing_zones", dict[str, Any], inside=("data",))
