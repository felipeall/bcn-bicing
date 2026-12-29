from typing import Any

from ..._http import Request
from .._feeds import reader
from ..models import FeedLink, Version
from .models import PricingPlan, StationInformation, StationStatus, SystemInformation, VehicleType

_BASE_URL = "https://barcelona.publicbikesystem.net/customer/gbfs/v3.0"

FEEDS = Request(f"{_BASE_URL}/gbfs.json", reader(list[FeedLink], "the GBFS 3.0 index", "feeds"))
VERSIONS = Request(
    f"{_BASE_URL}/gbfs_versions",
    reader(list[Version], "the GBFS 3.0 versions feed", "versions"),
)
STATION_INFORMATION = Request(
    f"{_BASE_URL}/station_information",
    reader(list[StationInformation], "the GBFS 3.0 station information", "stations"),
)
STATION_STATUS = Request(
    f"{_BASE_URL}/station_status",
    reader(list[StationStatus], "the GBFS 3.0 station status", "stations"),
)
VEHICLE_TYPES = Request(
    f"{_BASE_URL}/vehicle_types",
    reader(list[VehicleType], "the GBFS 3.0 vehicle types", "vehicle_types"),
)
SYSTEM_INFORMATION = Request(
    f"{_BASE_URL}/system_information",
    reader(SystemInformation, "the GBFS 3.0 system information"),
)
PRICING_PLANS = Request(
    f"{_BASE_URL}/system_pricing_plans",
    reader(list[PricingPlan], "the GBFS 3.0 pricing plans", "plans"),
)
REGIONS = Request(
    f"{_BASE_URL}/system_regions",
    reader(list[dict[str, Any]], "the GBFS 3.0 regions", "regions"),
)
GEOFENCING_ZONES = Request(
    f"{_BASE_URL}/geofencing_zones", reader(dict[str, Any], "the GBFS 3.0 geofencing zones")
)
