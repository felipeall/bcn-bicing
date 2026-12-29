"""The feeds, and facts about Bicing itself."""

from typing import Any

from ....._core.request import Request
from ..._inputs import Language, LanguagePath
from ...models import FeedLink, Version
from ..models import PricingPlan, SystemInformation
from ._base import URL, feed


def feeds(language: Language) -> Request[list[FeedLink]]:
    chosen = LanguagePath(language=language).language
    # One answer holds every language.
    return Request(URL + "/gbfs.json", list[FeedLink], inside=("data", chosen, "feeds"))


def versions() -> Request[list[Version]]:
    return Request(URL + "/gbfs_versions", list[Version], inside=("data", "versions"))


def system_information(language: Language) -> Request[SystemInformation]:
    return feed("system_information", language, SystemInformation, ("data",))


def pricing_plans(language: Language) -> Request[list[PricingPlan]]:
    return feed("system_pricing_plans", language, list[PricingPlan], ("data", "plans"))


def regions(language: Language) -> Request[list[dict[str, Any]]]:
    return feed("system_regions", language, list[dict[str, Any]], ("data", "regions"))


def geofencing_zones(language: Language) -> Request[dict[str, Any]]:
    return feed("geofencing_zones", language, dict[str, Any], ("data",))
