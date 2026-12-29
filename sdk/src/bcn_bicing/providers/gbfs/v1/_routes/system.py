"""The feeds, and facts about Bicing itself."""

from typing import Any

from ....._core.request import Request
from ..._inputs import Language, LanguagePath
from ...models import FeedLink
from ...v2.models import SystemInformation
from ..models import PricingPlan
from ._base import URL, feed


def feeds(language: Language) -> Request[list[FeedLink]]:
    chosen = LanguagePath(language=language).language
    # One answer holds every language. It also lists nearby_stations, which answers 400 or 404
    # whatever it is sent, so we leave that out.
    return Request(URL + "/", list[FeedLink], inside=("data", chosen, "feeds"))


def system_information(language: Language) -> Request[SystemInformation]:
    return feed("system_information", language, SystemInformation, ("data",))


def pricing_plans(language: Language) -> Request[list[PricingPlan]]:
    return feed("system_pricing_plans", language, list[PricingPlan], ("data", "plans"))


def regions(language: Language) -> Request[list[dict[str, Any]]]:
    return feed("system_regions", language, list[dict[str, Any]], ("data", "regions"))
