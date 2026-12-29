"""The feeds, and facts about Bicing itself."""

from typing import Any

from ....._core.request import Request
from ...models import FeedLink, Version
from ..models import PricingPlan, SystemInformation
from ._base import URL


def feeds() -> Request[list[FeedLink]]:
    return Request(URL + "/gbfs.json", list[FeedLink], inside=("data", "feeds"))


def versions() -> Request[list[Version]]:
    return Request(URL + "/gbfs_versions", list[Version], inside=("data", "versions"))


def system_information() -> Request[SystemInformation]:
    return Request(URL + "/system_information", SystemInformation, inside=("data",))


def pricing_plans() -> Request[list[PricingPlan]]:
    return Request(URL + "/system_pricing_plans", list[PricingPlan], inside=("data", "plans"))


def regions() -> Request[list[dict[str, Any]]]:
    return Request(URL + "/system_regions", list[dict[str, Any]], inside=("data", "regions"))


def geofencing_zones() -> Request[dict[str, Any]]:
    return Request(URL + "/geofencing_zones", dict[str, Any], inside=("data",))
