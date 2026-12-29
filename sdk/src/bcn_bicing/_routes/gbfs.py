"""The routes of all three GBFS versions. Their feeds differ, so each has its own models."""

from collections.abc import Callable
from typing import Any, Literal, cast

from pydantic import TypeAdapter, create_model

from .. import gbfs_v1, gbfs_v2, gbfs_v3
from .._http import Request, parser

type Language = Literal["ca", "en", "es", "fr", "nl"]

_CUSTOMER_URL = "https://barcelona.publicbikesystem.net/customer/gbfs"
_V1_URL = "https://barcelona.publicbikesystem.net/ube/gbfs/v1"
_V2_URL = f"{_CUSTOMER_URL}/v2"
_V3_URL = f"{_CUSTOMER_URL}/v3.0"

_language = TypeAdapter[str](Literal["ca", "en", "es", "fr", "nl"])


def _reader[T](type_: type[T], source: str, key: str = "") -> Callable[[bytes], T]:
    """Read what a feed holds under "data", or under a key inside it, such as "stations"."""
    # Mypy cannot follow models that are made while running, so this part is untyped.
    make: Any = create_model
    inside = make("Data", **{key: (type_, ...)}) if key else type_
    parse: Any = parser(make("Feed", data=(inside, ...)), source, personal=False)

    def read(body: bytes) -> T:
        data = parse(body).data
        return cast(T, getattr(data, key) if key else data)

    return read


def _feed[T](
    base: str, feed: str, version: str, type_: type[T], key: str = ""
) -> Callable[[str], Request[T]]:
    """Describe a feed that exists once per language."""
    read = _reader(type_, f"the GBFS {version} {feed} feed", key)
    return lambda language: Request(f"{base}/{_language.validate_python(language)}/{feed}", read)


def _index(url: str, version: str) -> Callable[[str], Request[list[gbfs_v3.FeedLink]]]:
    """Describe the list of feeds, which holds every language but is read for one."""

    def feeds(language: str) -> Request[list[gbfs_v3.FeedLink]]:
        links: Any = create_model("Links", feeds=(list[gbfs_v3.FeedLink], ...))
        read = _reader(links, f"the GBFS {version} index", _language.validate_python(language))
        return Request(url, lambda body: cast(Any, read(body)).feeds)

    return feeds


# 3.0

V3_FEEDS = Request(
    f"{_V3_URL}/gbfs.json", _reader(list[gbfs_v3.FeedLink], "the GBFS 3.0 index", "feeds")
)
V3_VERSIONS = Request(
    f"{_V3_URL}/gbfs_versions",
    _reader(list[gbfs_v3.Version], "the GBFS 3.0 versions feed", "versions"),
)
V3_STATION_INFORMATION = Request(
    f"{_V3_URL}/station_information",
    _reader(list[gbfs_v3.StationInformation], "the GBFS 3.0 station information", "stations"),
)
V3_STATION_STATUS = Request(
    f"{_V3_URL}/station_status",
    _reader(list[gbfs_v3.StationStatus], "the GBFS 3.0 station status", "stations"),
)
V3_VEHICLE_TYPES = Request(
    f"{_V3_URL}/vehicle_types",
    _reader(list[gbfs_v3.VehicleType], "the GBFS 3.0 vehicle types", "vehicle_types"),
)
V3_SYSTEM_INFORMATION = Request(
    f"{_V3_URL}/system_information",
    _reader(gbfs_v3.SystemInformation, "the GBFS 3.0 system information"),
)
V3_PRICING_PLANS = Request(
    f"{_V3_URL}/system_pricing_plans",
    _reader(list[gbfs_v3.PricingPlan], "the GBFS 3.0 pricing plans", "plans"),
)
V3_REGIONS = Request(
    f"{_V3_URL}/system_regions",
    _reader(list[dict[str, Any]], "the GBFS 3.0 regions", "regions"),
)
V3_GEOFENCING_ZONES = Request(
    f"{_V3_URL}/geofencing_zones", _reader(dict[str, Any], "the GBFS 3.0 geofencing zones")
)

# 2.3

V2_VERSIONS = Request(
    f"{_V2_URL}/gbfs_versions",
    _reader(list[gbfs_v2.Version], "the GBFS 2.3 versions feed", "versions"),
)
v2_feeds = _index(f"{_V2_URL}/gbfs.json", "2.3")
v2_station_information = _feed(
    _V2_URL, "station_information", "2.3", list[gbfs_v2.StationInformation], "stations"
)
v2_station_status = _feed(_V2_URL, "station_status", "2.3", list[gbfs_v2.StationStatus], "stations")
v2_vehicle_types = _feed(
    _V2_URL, "vehicle_types", "2.3", list[gbfs_v2.VehicleType], "vehicle_types"
)
v2_system_information = _feed(_V2_URL, "system_information", "2.3", gbfs_v2.SystemInformation)
v2_pricing_plans = _feed(_V2_URL, "system_pricing_plans", "2.3", list[gbfs_v2.PricingPlan], "plans")
v2_regions = _feed(_V2_URL, "system_regions", "2.3", list[dict[str, Any]], "regions")
v2_geofencing_zones = _feed(_V2_URL, "geofencing_zones", "2.3", dict[str, Any])

# 1.1. Its index also lists nearby_stations, which answers 400 or 404 whatever it is sent.

v1_feeds = _index(f"{_V1_URL}/", "1.1")
v1_station_information = _feed(
    _V1_URL, "station_information", "1.1", list[gbfs_v1.StationInformation], "stations"
)
v1_station_status = _feed(_V1_URL, "station_status", "1.1", list[gbfs_v1.StationStatus], "stations")
v1_system_information = _feed(_V1_URL, "system_information", "1.1", gbfs_v1.SystemInformation)
v1_pricing_plans = _feed(_V1_URL, "system_pricing_plans", "1.1", list[gbfs_v1.PricingPlan], "plans")
v1_regions = _feed(_V1_URL, "system_regions", "1.1", list[dict[str, Any]], "regions")
