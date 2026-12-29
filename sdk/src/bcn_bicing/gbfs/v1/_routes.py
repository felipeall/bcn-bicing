from typing import Any

from ..._core.request import Request
from .._inputs import Language, LanguagePath
from ..models import FeedLink
from ..v2.models import SystemInformation
from .models import PricingPlan, StationInformation, StationStatus

_URL = "https://barcelona.publicbikesystem.net/ube/gbfs/v1"

# The index also lists nearby_stations, which answers 400 or 404 whatever it is sent.


def feeds(language: Language) -> Request[list[FeedLink]]:
    chosen = LanguagePath(language=language).language
    # One answer holds every language.
    return Request(_URL + "/", list[FeedLink], inside=("data", chosen, "feeds"))


def station_information(language: Language) -> Request[list[StationInformation]]:
    return _feed("station_information", language, list[StationInformation], ("data", "stations"))


def station_status(language: Language) -> Request[list[StationStatus]]:
    return _feed("station_status", language, list[StationStatus], ("data", "stations"))


def system_information(language: Language) -> Request[SystemInformation]:
    return _feed("system_information", language, SystemInformation, ("data",))


def pricing_plans(language: Language) -> Request[list[PricingPlan]]:
    return _feed("system_pricing_plans", language, list[PricingPlan], ("data", "plans"))


def regions(language: Language) -> Request[list[dict[str, Any]]]:
    return _feed("system_regions", language, list[dict[str, Any]], ("data", "regions"))


def _feed[T](name: str, language: Language, answer: type[T], inside: tuple[str, ...]) -> Request[T]:
    path = LanguagePath(language=language).model_dump()
    return Request(_URL + "/{language}/" + name, answer, path=path, inside=inside)
