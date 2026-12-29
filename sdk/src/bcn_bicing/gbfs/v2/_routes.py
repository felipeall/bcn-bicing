from typing import Any

from ..._http import Request
from .._feeds import feed, feed_index, reader
from ..models import Version
from .models import PricingPlan, StationInformation, StationStatus, SystemInformation, VehicleType

_BASE_URL = "https://barcelona.publicbikesystem.net/customer/gbfs/v2"

VERSIONS = Request(
    f"{_BASE_URL}/gbfs_versions",
    reader(list[Version], "the GBFS 2.3 versions feed", "versions"),
)
feeds = feed_index(f"{_BASE_URL}/gbfs.json", "2.3")
station_information = feed(
    _BASE_URL, "station_information", "2.3", list[StationInformation], "stations"
)
station_status = feed(_BASE_URL, "station_status", "2.3", list[StationStatus], "stations")
vehicle_types = feed(_BASE_URL, "vehicle_types", "2.3", list[VehicleType], "vehicle_types")
system_information = feed(_BASE_URL, "system_information", "2.3", SystemInformation)
pricing_plans = feed(_BASE_URL, "system_pricing_plans", "2.3", list[PricingPlan], "plans")
regions = feed(_BASE_URL, "system_regions", "2.3", list[dict[str, Any]], "regions")
geofencing_zones = feed(_BASE_URL, "geofencing_zones", "2.3", dict[str, Any])
