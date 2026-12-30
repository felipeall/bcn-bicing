"""The routes that need nothing, against small samples saved on 29 December 2026, and the
structure that every provider shares."""

import ast
import asyncio
import inspect
import json
import re
from collections.abc import Callable, Iterator
from datetime import UTC, datetime
from operator import attrgetter
from pathlib import Path
from typing import Any

import httpx
import pytest
from pydantic import BaseModel, ValidationError

import bcn_bicing
from bcn_bicing import AsyncBicingClient, BicingClient, BicingDataError, Session, bicing
from bcn_bicing.core.http import SyncHttp
from bcn_bicing.core.request import Request

FIXTURES = Path(__file__).parent / "fixtures"
SAMPLES = FIXTURES / "providers"
PBSC = "https://barcelona.publicbikesystem.net"
V3 = f"{PBSC}/customer/gbfs/v3.0"
V2 = f"{PBSC}/customer/gbfs/v2"
V1 = f"{PBSC}/ube/gbfs/v1"
SMOU = "https://api.bsmsa.eu/ext/srvl/bsm/maas/app"
MAPS = "https://api.bsmsa.eu/ext/srvl/bsm/smou/maps"
LAYER = "service=WFS&version=1.0.0&request=GetFeature&typeName=maas%3A"

LINKS = [{"name": "station_status", "url": "https://example.com"}]
VERSIONS = {"data": {"versions": [{"version": "3.0", "url": "https://example.com"}]}}
REGIONS: dict[str, Any] = {"data": {"regions": []}}
ZONES = {"data": {"geofencing_zones": {"type": "FeatureCollection", "features": []}}}
INDEX = {"data": {"en": {"feeds": []}, "ca": {"feeds": LINKS}}}
PREDICTED = {
    "data": [
        {"station_id": "1", "values": [{"value": 1, "timestamp": "2026-12-30T09:00:00+00:00"}]}
    ]
}


def sample(name: str) -> Any:
    folder = FIXTURES if name.startswith(("station_", "vehicle_")) else SAMPLES
    return json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))


CA = {"language": "ca"}
AT = {"at": datetime(2026, 12, 30, 9, tzinfo=UTC)}
AT_QUERY = "timestamp=2026-12-30T09%3A00%3A00Z"
# Method, arguments, address, and the answer, or the name of a saved one.
Route = tuple[str, dict[str, Any], str, Any]
PUBLIC: list[Route] = [
    ("gbfs.v3.feeds", {}, f"{V3}/gbfs.json", {"data": {"feeds": LINKS}}),
    ("gbfs.v3.versions", {}, f"{V3}/gbfs_versions", VERSIONS),
    ("gbfs.v3.station_information", {}, f"{V3}/station_information", "station_information"),
    ("gbfs.v3.station_status", {}, f"{V3}/station_status", "station_status"),
    ("gbfs.v3.vehicle_types", {}, f"{V3}/vehicle_types", "vehicle_types"),
    ("gbfs.v3.system_information", {}, f"{V3}/system_information", "v3_system_information"),
    ("gbfs.v3.pricing_plans", {}, f"{V3}/system_pricing_plans", "v3_system_pricing_plans"),
    ("gbfs.v3.regions", {}, f"{V3}/system_regions", REGIONS),
    ("gbfs.v3.geofencing_zones", {}, f"{V3}/geofencing_zones", ZONES),
    ("gbfs.v2.feeds", CA, f"{V2}/gbfs.json", INDEX),
    ("gbfs.v2.versions", {}, f"{V2}/gbfs_versions", VERSIONS),
    ("gbfs.v2.station_information", CA, f"{V2}/ca/station_information", "v2_station_information"),
    ("gbfs.v2.station_status", CA, f"{V2}/ca/station_status", "v2_station_status"),
    ("gbfs.v2.vehicle_types", CA, f"{V2}/ca/vehicle_types", "v2_vehicle_types"),
    ("gbfs.v2.system_information", CA, f"{V2}/ca/system_information", "v2_system_information"),
    ("gbfs.v2.pricing_plans", CA, f"{V2}/ca/system_pricing_plans", "v2_system_pricing_plans"),
    ("gbfs.v2.regions", CA, f"{V2}/ca/system_regions", REGIONS),
    ("gbfs.v2.geofencing_zones", CA, f"{V2}/ca/geofencing_zones", ZONES),
    ("gbfs.v1.feeds", CA, f"{V1}/", INDEX),
    ("gbfs.v1.station_information", CA, f"{V1}/ca/station_information", "v1_station_information"),
    ("gbfs.v1.station_status", CA, f"{V1}/ca/station_status", "v1_station_status"),
    ("gbfs.v1.system_information", CA, f"{V1}/ca/system_information", "v1_system_information"),
    ("gbfs.v1.pricing_plans", CA, f"{V1}/ca/system_pricing_plans", "v1_system_pricing_plans"),
    ("gbfs.v1.regions", CA, f"{V1}/ca/system_regions", REGIONS),
    ("website.stations", {}, "https://www.bicing.barcelona/get-stations", "website"),
    (
        "maps.station_availability",
        {},
        f"{MAPS}/api-pois/bicing/stations/availability",
        [
            {
                "stationId": "1",
                "obcn": "1",
                "bikesAvailable": 5,
                "mechanicalBikesAvailable": 1,
                "electricBikesAvailable": 4,
                "bikesDisabled": 5,
                "docksAvailable": 36,
                "docksDisabled": 0,
                "status": "IN_SERVICE",
                "lastUpdate": "2026-12-29T20:29:30Z",
            }
        ],
    ),
    (
        "maps.bicing_stations",
        {},
        f"{MAPS}/geoserver/maas/ows?{LAYER}POI_BICING_V1&outputFormat=application%2Fjson",
        "maps_bicing",
    ),
    (
        "maps.ambici_stations",
        {},
        f"{MAPS}/geoserver/maas/ows?{LAYER}POI_AMBICI_V1&outputFormat=application%2Fjson",
        "maps_ambici",
    ),
    (
        "smou.bike_probabilities",
        AT,
        f"{SMOU}/bicing-api/bicing-dispo/probability-predictions?{AT_QUERY}",
        PREDICTED,
    ),
    (
        "smou.predicted_bikes",
        AT,
        f"{SMOU}/bicing-api/bicing-dispo/occupation-predictions?{AT_QUERY}",
        PREDICTED,
    ),
    ("smou.app_settings", {}, f"{SMOU}/v5/appInit", "smou_appInit"),
    ("smou.web_settings", {}, f"{SMOU}/v5/webInit", "smou_webInit"),
    ("smou.cities", {}, f"{SMOU}/v5/cities", "smou_cities"),
    ("smou.countries", {}, f"{SMOU}/v5/countries", "smou_countries"),
    ("smou.services", {}, f"{SMOU}/v5/services", "smou_services"),
    ("smou.zone_types", {}, f"{SMOU}/v5/zoneTypes", "smou_zoneTypes"),
    ("smou.privacy_policies", {}, f"{SMOU}/v5/privacyPolicies", "smou_privacyPolicies"),
    ("smou.service_conditions", {}, f"{SMOU}/v5/serviceConditions", "smou_serviceConditions"),
]
# Null or missing in every saved answer, or only set for an account.
UNSEEN = {
    "vehicle_types_capacity",
    "traffic",
    "pr_dock_start",
    "pr_dock_end",
    "pr_undo_start",
    "pr_undo_end",
    "unit",
    "extra_info",
    "activation_date",
    "accepted",
    "url",
    "ads",
    "rental_uris",
}

Call = Callable[..., Any]


class Upstream:
    def __init__(self) -> None:
        self.requests: list[httpx.Request] = []
        self.answer: Any = {}

    def handle(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        return httpx.Response(200, json=self.answer)


@pytest.fixture(autouse=True)
def upstream(monkeypatch: pytest.MonkeyPatch) -> Upstream:
    """Replace httpx's network layer, so no test can reach the network."""
    fake = Upstream()

    async def handle_async(_: object, request: httpx.Request) -> httpx.Response:
        return fake.handle(request)

    monkeypatch.setattr(httpx.HTTPTransport, "handle_request", lambda _, r: fake.handle(r))
    monkeypatch.setattr(httpx.AsyncHTTPTransport, "handle_async_request", handle_async)
    return fake


# The client holds credentials in every test, so that sending them by mistake would show.
HELD: dict[str, Any] = {
    "api_key": "KEY",
    "session": Session(
        user_id=7,
        access_token="TOKEN",
        refresh_token="REFRESH",
        expires_at=datetime(2027, 1, 1, tzinfo=UTC),
    ),
}


def call_sync(method: str, **kwargs: Any) -> Any:
    with BicingClient(**HELD) as client:
        return attrgetter(method)(client)(**kwargs)


def call_async(method: str, **kwargs: Any) -> Any:
    async def run() -> Any:
        async with AsyncBicingClient(**HELD) as client:
            return await attrgetter(method)(client)(**kwargs)

    return asyncio.run(run())


@pytest.fixture(params=[call_sync, call_async], ids=["sync", "async"])
def call(request: pytest.FixtureRequest) -> Call:
    result: Call = request.param
    return result


@pytest.mark.parametrize("route", PUBLIC, ids=lambda route: route[0])
def test_public_routes_send_no_credentials(call: Call, upstream: Upstream, route: Route) -> None:
    method, kwargs, url, answer = route
    upstream.answer = sample(answer) if isinstance(answer, str) else answer
    call(method, **kwargs)
    [request] = upstream.requests
    assert str(request.url) == url
    assert request.method == "GET"
    assert not {"authorization", "x-api-key"} & set(request.headers)
    assert not any(secret in str(request.headers) for secret in ("KEY", "TOKEN", "REFRESH"))


def models(value: Any) -> Iterator[BaseModel]:
    if isinstance(value, BaseModel):
        yield value
        for _, item in value:
            yield from models(item)
    elif isinstance(value, list):
        for item in value:
            yield from models(item)


@pytest.mark.parametrize(
    "route", [route for route in PUBLIC if isinstance(route[3], str)], ids=lambda route: route[0]
)
def test_every_field_is_read(upstream: Upstream, route: Route) -> None:
    """A wrong alias would otherwise go unnoticed, because a missing optional field is None."""
    upstream.answer = sample(route[3])
    result = call_sync(route[0], **route[1])
    seen: dict[str, set[str]] = {}
    for model in models(result):
        filled = seen.setdefault(type(model).__name__, set())
        filled |= {name for name, value in model if value not in (None, [], {})}
    assert seen
    for model in models(result):
        assert set(type(model).model_fields) - seen[type(model).__name__] <= UNSEEN


def test_each_version_keeps_its_own_shape(upstream: Upstream) -> None:
    upstream.answer = sample("station_status")
    assert call_sync("gbfs.v3.station_status")[0].num_vehicles_available == 27
    upstream.answer = sample("v2_station_status")
    [newer, _] = call_sync("gbfs.v2.station_status")
    assert newer.status == "IN_SERVICE"
    assert newer.last_reported.tzinfo is not None
    upstream.answer = sample("v1_station_status")
    [older, _] = call_sync("gbfs.v1.station_status")
    # Version 1.1 sends 0 and 1 for these.
    assert older.is_renting is True
    counts = older.num_bikes_available_types
    assert counts.mechanical + counts.ebike == older.num_bikes_available


def test_map_layers_are_flattened(upstream: Upstream) -> None:
    upstream.answer = sample("maps_bicing")
    [station, _] = call_sync("maps.bicing_stations")
    # GeoJSON puts longitude first.
    assert (station.station_id, station.lat, station.lon) == ("1", 41.3979779, 2.1801069)
    assert station.altitude == 16


@pytest.mark.parametrize("language", ["CA", "../v1", ""])
def test_unknown_languages_are_not_sent(call: Call, upstream: Upstream, language: str) -> None:
    for method in ("gbfs.v2.station_status", "gbfs.v2.feeds", "gbfs.v1.regions"):
        with pytest.raises(ValidationError):
            call(method, language=language)
    assert not upstream.requests


def test_the_index_is_read_in_one_language(upstream: Upstream) -> None:
    upstream.answer = INDEX
    assert call_sync("gbfs.v2.feeds") == []
    assert [link.name for link in call_sync("gbfs.v2.feeds", language="ca")] == ["station_status"]
    upstream.answer = {"data": {"ca": {"feeds": []}}}
    with pytest.raises(BicingDataError, match="en"):
        call_sync("gbfs.v2.feeds")


def test_null_is_missing_but_required_fields_stay_required(upstream: Upstream) -> None:
    answer = sample("v2_station_information")
    answer["data"]["stations"][0] |= {"rental_methods": None, "altitude": None}
    upstream.answer = answer
    station = call_sync("gbfs.v2.station_information")[0]
    assert (station.rental_methods, station.altitude) == ([], None)
    answer["data"]["stations"][0]["station_id"] = None
    with pytest.raises(BicingDataError, match="station_id"):
        call_sync("gbfs.v2.station_information")


# The structure

PROVIDERS = ["gbfs.v3", "gbfs.v2", "gbfs.v1", "website", "maps", "smou", "bicing"]


def methods(client: object) -> dict[str, Any]:
    return {
        f"{provider}.{name}": method
        for provider in PROVIDERS
        for name, method in inspect.getmembers(attrgetter(provider)(client), inspect.ismethod)
        if not name.startswith("_")
    }


def account_routes() -> dict[str, bool]:
    """The methods in test_account.py's table, and whether each needs the API key."""
    tree = ast.parse((Path(__file__).parent / "test_account.py").read_text(encoding="utf-8"))
    found = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Tuple) and len(node.elts) == 5:
            name, _, _, needs_key, _ = node.elts
            if isinstance(name, ast.Constant) and isinstance(needs_key, ast.Constant):
                found[str(name.value)] = bool(needs_key.value)
    return found


@pytest.mark.parametrize("client", [BicingClient(), AsyncBicingClient()], ids=["sync", "async"])
def test_every_method_is_tested_and_says_what_it_needs(client: object) -> None:
    needs = {route[0]: "nothing" for route in PUBLIC}
    for name, needs_key in account_routes().items():
        needs[name] = "sign-in and the API key" if needs_key else "sign-in"
    found = methods(client)
    assert found.keys() == needs.keys()
    for name, method in found.items():
        assert (method.__doc__ or "").rstrip().endswith(f"**Needs:** {needs[name]}."), name


PACKAGE = Path(bcn_bicing.__file__).parent
ALWAYS = {"__init__.py", "models", "routes", "client.py", "async_client.py"}
# Only where a provider needs them.
SOMETIMES = {"inputs.py", "answers.py"}


@pytest.mark.parametrize("provider", PROVIDERS)
def test_every_provider_has_the_same_layout(provider: str) -> None:
    folder = PACKAGE / "providers" / provider.replace(".", "/")

    def names(path: Path) -> set[str]:
        # A renamed folder can stay behind with only a cache in it.
        return {item.relative_to(path).parts[0] for item in path.rglob("*.py")}

    def topics(path: Path) -> set[str]:
        return names(path) - {"__init__.py", "base.py"}

    assert names(folder) >= ALWAYS
    assert names(folder) <= ALWAYS | SOMETIMES
    assert "base.py" in names(folder / "routes")
    # Signing in returns our own Session, so it has no model there.
    assert topics(folder / "routes") - {"sign_in.py"} == topics(folder / "models")


def test_both_clients_are_the_same() -> None:
    def describe(client: object) -> dict[str, tuple[str, str | None]]:
        own = dict(inspect.getmembers(client, inspect.ismethod))
        named = {
            name: method
            for name, method in own.items()
            if not name.startswith("_") and "close" not in name
        }
        every = methods(client) | named
        return {name: (str(inspect.signature(m)), m.__doc__) for name, m in every.items()}

    sync, other = describe(BicingClient()), describe(AsyncBicingClient())
    assert sync == other


GUIDE = Path(__file__).parents[1] / "docs" / "SDK.md"
SOME_ARGUMENTS = {
    "at": AT["at"],
    "service": "endolla",
    "trip_id": 1,
    "station_id": "1",
    "bike_type": bicing.BikeType.EBIKE,
    "qr_code": "0123456789",
    "lat": 41.4,
    "lon": 2.18,
    "email": "someone@example.com",
    "password": "x",
}


def documented_routes() -> dict[str, str]:
    """The guide's route for each method. Its headings do not name every client, so use ours."""
    clients = iter(["", *PROVIDERS])
    found: dict[str, str] = {}
    client = base = ""
    for line in GUIDE.read_text(encoding="utf-8").splitlines():
        if start := re.fullmatch(r"Routes start with `(.+)`\.", line):
            client, base = next(clients), start[1]
        elif row := re.match(r"\| \S+ [^|]*\| `(\w+)\([^`]*\)` \| `(POST )?([^`]+)` \|", line):
            found[f"{client}.{row[1]}".lstrip(".")] = f"{row[2] or 'GET '}{base}{row[3]}"
    return found


def test_the_guide_has_the_route_of_every_method(monkeypatch: pytest.MonkeyPatch) -> None:
    sent: list[Request[Any]] = []

    def send(_: object, request: Request[Any]) -> Any:
        sent.append(request)
        # Signing in and refreshing expect a session back.
        return client.session

    monkeypatch.setattr(SyncHttp, "send", send)
    session = Session(user_id=1, access_token="a", refresh_token="b", expires_at=AT["at"])
    client = BicingClient(api_key="k", session=session)
    signing_in = {"sign_in": client.sign_in, "refresh_session": client.refresh_session}
    guide = documented_routes()
    every: dict[str, Any] = {**signing_in, **methods(client)}
    assert guide.keys() == every.keys()
    for name, method in every.items():
        needed = [
            k for k, p in inspect.signature(method).parameters.items() if p.default is p.empty
        ]
        method(**{key: SOME_ARGUMENTS[key] for key in needed})
        request = sent.pop()
        address, _, query = guide[name].partition("?")
        assert address == f"{request.method} {request.url}", name
        shown = dict(part.split("=") for part in query.split("&") if part)
        for key, value in shown.items():
            assert key in (request.params or {}), name
            assert value in ("", str((request.params or {})[key])), name
        # The guide leaves out only the maps' fixed parameters, which it lists below the table.
        if not name.startswith("maps."):
            assert shown.keys() == (request.params or {}).keys(), name
