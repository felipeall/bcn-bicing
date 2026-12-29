from typing import Any

from .._feeds import feed, feed_index
from ..v2.models import SystemInformation
from .models import PricingPlan, StationInformation, StationStatus

_BASE_URL = "https://barcelona.publicbikesystem.net/ube/gbfs/v1"

# The index also lists nearby_stations, which answers 400 or 404 whatever it is sent.
feeds = feed_index(f"{_BASE_URL}/", "1.1")
station_information = feed(
    _BASE_URL, "station_information", "1.1", list[StationInformation], "stations"
)
station_status = feed(_BASE_URL, "station_status", "1.1", list[StationStatus], "stations")
system_information = feed(_BASE_URL, "system_information", "1.1", SystemInformation)
pricing_plans = feed(_BASE_URL, "system_pricing_plans", "1.1", list[PricingPlan], "plans")
regions = feed(_BASE_URL, "system_regions", "1.1", list[dict[str, Any]], "regions")
