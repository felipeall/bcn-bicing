from typing import Any

from ..._core.request import Request
from .._inputs import Language, LanguagePath
from ..models import FeedLink, Version
from .models import PricingPlan, StationInformation, StationStatus, SystemInformation, VehicleType

_URL = "https://barcelona.publicbikesystem.net/customer/gbfs/v2"


def feeds(language: Language) -> Request[list[FeedLink]]:
    chosen = LanguagePath(language=language).language
    # One answer holds every language.
    return Request(_URL + "/gbfs.json", list[FeedLink], inside=("data", chosen, "feeds"))


def versions() -> Request[list[Version]]:
    return Request(_URL + "/gbfs_versions", list[Version], inside=("data", "versions"))


def station_information(language: Language) -> Request[list[StationInformation]]:
    return _feed("station_information", language, list[StationInformation], ("data", "stations"))


def station_status(language: Language) -> Request[list[StationStatus]]:
    return _feed("station_status", language, list[StationStatus], ("data", "stations"))


def vehicle_types(language: Language) -> Request[list[VehicleType]]:
    return _feed("vehicle_types", language, list[VehicleType], ("data", "vehicle_types"))


def system_information(language: Language) -> Request[SystemInformation]:
    return _feed("system_information", language, SystemInformation, ("data",))


def pricing_plans(language: Language) -> Request[list[PricingPlan]]:
    return _feed("system_pricing_plans", language, list[PricingPlan], ("data", "plans"))


def regions(language: Language) -> Request[list[dict[str, Any]]]:
    return _feed("system_regions", language, list[dict[str, Any]], ("data", "regions"))


def geofencing_zones(language: Language) -> Request[dict[str, Any]]:
    return _feed("geofencing_zones", language, dict[str, Any], ("data",))


def _feed[T](name: str, language: Language, answer: type[T], inside: tuple[str, ...]) -> Request[T]:
    path = LanguagePath(language=language).model_dump()
    return Request(_URL + "/{language}/" + name, answer, path=path, inside=inside)
