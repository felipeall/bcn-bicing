"""The account clients, against made-up answers in the shapes seen on 29 December 2026.

Unlocks and refused reservations were never seen: their answers follow bicing-client's notes.
"""

import asyncio
import json
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Any
from urllib.parse import parse_qs

import httpx
import pytest
from pydantic import ValidationError

import bcn_bicing
from bcn_bicing import (
    AsyncBicingAccountClient,
    AsyncBicingClient,
    BicingAccountClient,
    BicingAuthError,
    BicingClient,
    BicingDataError,
    BicingUnavailableError,
    Session,
    VehicleCategory,
)

SMOU = "https://api.bsmsa.eu/ext/srvl/bsm/maas/app"
BICING = "https://barcelona.publicbikesystem.net/customer/v3"
KEY = "test-api-key"
SESSION = Session(
    user_id=7,
    access_token="access-secret",
    refresh_token="refresh-secret",
    expires_at=datetime(2027, 1, 1, tzinfo=UTC),
)

PLAN = {
    "planId": 1,
    "planName": "Tarifa Plana",
    "type": "TIME_BASED",
    "startTime": "2026-05-01 10:00:00",
    "endTime": "2027-05-01 10:00:00",
    "maxBikes": 1,
    "status": "Active",
    "autoRenew": True,
}
CARD_KEY = {"msnbc": "1", "msnemb": "2", "type": "KEY", "activationStatus": "ACTIVATED"}
TRIP = {
    "tripId": 100,
    "startTime": "2026-12-10T19:28:20Z",
    "startStationName": "C/ EXAMPLE, 1",
    "startStationId": 281,
    "endTime": "2026-12-10T19:49:11Z",
    "endStationName": "C/ EXAMPLE, 2",
    "endStationId": 1,
    "duration": 1251,
    "price": 0.4,
    "open": False,
    "co2Savings": 0.7,
    "discount": 0,
    "finalPrice": 0.4,
    "bike": {
        "id": 5,
        "obcn": "1721",
        "qrCode": "00aa11bb22",
        "model": "BOOST",
        "batteryRsoc": 59.0,
    },
}
OPEN_TRIP = {
    "tripId": 101,
    "startTime": "2026-12-10T19:28:20Z",
    "startStationId": 281,
    "endTime": None,
    "endStationId": None,
    "duration": 0,
    "open": True,
    "canEndRideNow": False,
}
RESERVED = {
    "reservationId": 9,
    "stationId": 281,
    "reservationTimeStamp": "2026-12-10T07:50:22.16Z",
    "reservationTtl": 319,
    "strikes": 0,
    "status": None,
    "tripId": None,
    "vehicleCategory": "ELECTRICAL_BIKE",
}
IDLE = {"active": False, "activeTicketId": None, "serviceId": 1}
NOTHING_OWED = {"ticketId": -1, "amount": -1, "reason": None, "ticketList": [-1]}
TOKEN = {
    "access_token": "new-access",
    "refresh_token": "new-refresh",
    "expires_in": 86399,
    "userId": 7,
}

# Method, arguments, address, whether it needs the API key, and Bicing's answer.
Route = tuple[str, tuple[Any, ...], str, bool, Any]
READS: list[Route] = [
    (
        "get_profile",
        (),
        f"{BICING}/profile",
        True,
        {"id": 3, "plan": {**PLAN, "subscriptionId": 8}, "keys": [CARD_KEY], "canReserve": True},
    ),
    (
        "get_trips",
        (),
        f"{BICING}/profile/trips?period=all&page=1",
        True,
        {"tripCount": 1, "trips": [TRIP]},
    ),
    (
        "get_open_trips",
        (),
        f"{BICING}/profile/trips?open=True&period=thismonth",
        True,
        {"tripCount": 1, "trips": [OPEN_TRIP]},
    ),
    ("get_trip", (100,), f"{BICING}/profile/trips/100", True, TRIP),
    ("get_reservations", (), f"{BICING}/profile/reservations", True, [RESERVED]),
    ("get_keys", (), f"{SMOU}/v5/pbscproxy/keys", False, [CARD_KEY]),
    ("get_subscriptions", (), f"{SMOU}/v5/pbscproxy/subscriptions", False, [{**PLAN, "id": 8}]),
    (
        "get_ride_stats",
        (),
        f"{SMOU}/v5/pbscproxy/stats",
        False,
        {"totalTrips": 2, "tripDuration": 60, "averageTripDuration": 30.0},
    ),
    ("get_user", (), f"{SMOU}/v5/users/7", False, {"userId": 7, "fullName": "Example"}),
    (
        "get_services_status",
        (),
        f"{SMOU}/v5/services/all/status",
        False,
        {"Bicing": {"active": True, "status": "Active", "planId": 1}, "apparkb": IDLE},
    ),
    (
        "get_payment_status",
        (),
        f"{SMOU}/v5/users/7/paymentStatus",
        False,
        {"unpaids": False, "agilPark": NOTHING_OWED, "apparkB": NOTHING_OWED},
    ),
    (
        "get_tickets",
        (),
        f"{SMOU}/v5/tickets",
        False,
        [
            {
                "ticketId": 1,
                "refCode": "100",
                "service": {"serviceId": 4, "name": "Bicing"},
                "ticketType": {"ticketTypeId": 5, "description": "Trajecte Bicing"},
                "ticketStatus": {"ticketStatusId": 2, "description": "Example"},
                "amount": 0.4,
            }
        ],
    ),
    (
        "get_vehicles",
        (),
        f"{SMOU}/v5/vehicles",
        False,
        [{"vehicleId": 1, "plateNumber": "0000AAA"}],
    ),
    (
        "get_payment_cards",
        (),
        f"{SMOU}/payments-api/creditcards",
        False,
        [{"creditCardId": 1, "creditNumber": "****0000", "default": True}],
    ),
    (
        "get_bookmarks",
        (),
        f"{SMOU}/bookmarks-api/bookmarks",
        False,
        [{"bookmarkID": 1, "bookmarkTypeID": 3, "PoiID": "281", "latitude": 41.4}],
    ),
]
ACTIONS: list[Route] = [
    (
        "reserve",
        ("281", VehicleCategory.ELECTRIC),
        f"{BICING}/profile/reservations",
        True,
        RESERVED,
    ),
]
ROUTES = READS + ACTIONS
NAMES = [route[0] for route in ROUTES]


class Upstream:
    def __init__(self) -> None:
        self.requests: list[httpx.Request] = []
        self.answer: Any = {}
        self.status = 200
        self.error: type[httpx.RequestError] | None = None

    def handle(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        if self.error:
            raise self.error("", request=request)
        return httpx.Response(self.status, json=self.answer)

    @property
    def only(self) -> httpx.Request:
        assert len(self.requests) == 1
        return self.requests[0]


@pytest.fixture(autouse=True)
def upstream(monkeypatch: pytest.MonkeyPatch) -> Upstream:
    """Replace httpx's network layer, so no test can reach the network."""
    fake = Upstream()

    async def handle_async(_: object, request: httpx.Request) -> httpx.Response:
        return fake.handle(request)

    monkeypatch.setattr(httpx.HTTPTransport, "handle_request", lambda _, r: fake.handle(r))
    monkeypatch.setattr(httpx.AsyncHTTPTransport, "handle_async_request", handle_async)
    return fake


Call = Callable[..., Any]


def call_sync(method: str, *args: Any, public: bool = False, **kwargs: Any) -> Any:
    options = {} if public else {"session": SESSION, "api_key": KEY} | kwargs.pop("client", {})
    with (BicingClient if public else BicingAccountClient)(**options) as client:
        return getattr(client, method)(*args, **kwargs)


def call_async(method: str, *args: Any, public: bool = False, **kwargs: Any) -> Any:
    options = {} if public else {"session": SESSION, "api_key": KEY} | kwargs.pop("client", {})

    async def run() -> Any:
        async with (AsyncBicingClient if public else AsyncBicingAccountClient)(**options) as client:
            return await getattr(client, method)(*args, **kwargs)

    return asyncio.run(run())


@pytest.fixture(params=[call_sync, call_async], ids=["sync", "async"])
def call(request: pytest.FixtureRequest) -> Call:
    result: Call = request.param
    return result


@pytest.mark.parametrize("route", ROUTES, ids=NAMES)
def test_sends_the_right_request(call: Call, upstream: Upstream, route: Route) -> None:
    method, args, url, needs_key, answer = route
    upstream.answer = answer
    call(method, *args)
    assert str(upstream.only.url) == url
    assert upstream.only.headers["authorization"] == "Bearer access-secret"
    # The key goes only to Bicing, never to SMOU.
    assert upstream.only.headers.get("x-api-key") == (KEY if needs_key else None)


@pytest.mark.parametrize("route", ROUTES, ids=NAMES)
def test_only_some_routes_need_the_api_key(call: Call, upstream: Upstream, route: Route) -> None:
    method, args, _, needs_key, answer = route
    upstream.answer = answer
    if needs_key:
        with pytest.raises(BicingAuthError, match="API key"):
            call(method, *args, client={"api_key": None})
        assert not upstream.requests
    else:
        call(method, *args, client={"api_key": None})


@pytest.mark.parametrize("route", ROUTES, ids=NAMES)
def test_every_account_route_needs_a_session(call: Call, upstream: Upstream, route: Route) -> None:
    with pytest.raises(BicingAuthError, match="sign_in"):
        call(route[0], *route[1], client={"session": None})
    assert not upstream.requests


@pytest.mark.parametrize("client", [BicingAccountClient, AsyncBicingAccountClient])
def test_docstrings_say_what_each_method_needs(client: type) -> None:
    for method, _, _, needs_key, _ in ROUTES:
        needs = "sign-in and the API key" if needs_key else "sign-in"
        assert f"**Needs:** {needs}.\n" in (getattr(client, method).__doc__ or "")


def test_both_clients_have_the_same_methods() -> None:
    def methods(client: type) -> set[str]:
        return {name for name in dir(client) if not name.startswith("_")} - {"close", "aclose"}

    assert methods(BicingAccountClient) == methods(AsyncBicingAccountClient)
    assert methods(BicingClient) == methods(AsyncBicingClient)


def test_everything_exported_exists() -> None:
    assert all(hasattr(bcn_bicing, name) for name in bcn_bicing.__all__)


# Reading answers


def test_profile(call: Call, upstream: Upstream) -> None:
    upstream.answer = READS[0][4] | {"token": "t", "totpSharedSecret": "s", "nationalId": "n"}
    profile = call("get_profile")
    assert profile.can_reserve is True
    assert profile.can_rent is None
    assert profile.plan.id == 8
    # Bicing leaves out the time zone here, and means UTC.
    assert profile.plan.start_time == datetime(2026, 5, 1, 10, tzinfo=UTC)
    # Secrets the SDK has no use for are dropped.
    assert not {"token", "totp_shared_secret", "national_id"} & set(profile.model_dump())


def test_trip(call: Call, upstream: Upstream) -> None:
    upstream.answer = TRIP
    trip = call("get_trip", 100)
    # Station IDs are text, as in Station.id, although this route sends numbers.
    assert (trip.id, trip.start_station_id, trip.end_station_id) == (100, "281", "1")
    assert trip.end_time - trip.start_time == timedelta(seconds=trip.duration)
    assert (trip.bike.city_bike_number, trip.bike.battery_percent) == ("1721", 59.0)
    assert trip.co2_savings == 0.7


def test_open_trip_has_no_end(call: Call, upstream: Upstream) -> None:
    upstream.answer = {"tripCount": 1, "trips": [OPEN_TRIP]}
    [trip] = call("get_open_trips")
    assert trip.open
    assert trip.end_time is None
    assert trip.end_station_id is None


def test_smou_answers(call: Call, upstream: Upstream) -> None:
    answers = {route[0]: route[4] for route in READS}

    def get(method: str) -> Any:
        upstream.answer = answers[method]
        return call(method)

    assert get("get_services_status").bicing.active
    payments = get("get_payment_status")
    # -1 means nothing owed. It is passed on as reported.
    assert payments.apparkb.amount == payments.agilpark.amount == -1
    [ticket] = get("get_tickets")
    assert (ticket.type.id, ticket.status.id, ticket.service.service_id) == (5, 2, 4)
    assert get("get_bookmarks")[0].place_id == "281"
    assert get("get_payment_cards")[0].number == "****0000"


def test_trip_period_and_page(call: Call, upstream: Upstream) -> None:
    upstream.answer = {"tripCount": 0, "trips": []}
    assert call("get_trips", period="lastyear", page=3) == []
    assert dict(upstream.only.url.params) == {"period": "lastyear", "page": "3"}


# Actions


def test_reserve(call: Call, upstream: Upstream) -> None:
    upstream.answer = RESERVED
    reservation = call("reserve", "281", VehicleCategory.ELECTRIC)
    assert upstream.only.method == "POST"
    assert json.loads(upstream.only.content) == {
        "stationId": 281,
        "vehicleCategory": "ELECTRICAL_BIKE",
    }
    assert reservation.accepted
    assert (reservation.station_id, reservation.seconds_left) == ("281", 319)


def test_refused_reservation(call: Call, upstream: Upstream) -> None:
    upstream.answer = RESERVED | {"reservationTtl": None, "strikes": 1, "status": "ABORTED"}
    reservation = call("reserve", "281", VehicleCategory.MECHANICAL)
    assert not reservation.accepted
    assert reservation.strikes == 1


def test_unlock(call: Call, upstream: Upstream) -> None:
    upstream.answer = {"code": "QR_CODE_UNLOCK_REQUEST_SENT", "message": "Request sent"}
    result = call("unlock", "00aa11bb22", lat=41.4, lon=2.18)
    assert upstream.only.method == "POST"
    assert str(upstream.only.url) == f"{BICING}/bikes/00aa11bb22/geofence-unlock"
    assert upstream.only.headers["x-api-key"] == KEY
    assert json.loads(upstream.only.content) == {
        "latitude": 41.4,
        "longitude": 2.18,
        "bluetoothMacList": [],
    }
    assert result.code == "QR_CODE_UNLOCK_REQUEST_SENT"


@pytest.mark.parametrize("error", [httpx.ReadTimeout, httpx.ConnectError])
def test_actions_are_never_repeated(
    call: Call, upstream: Upstream, error: type[httpx.RequestError]
) -> None:
    upstream.error = error
    with pytest.raises(BicingUnavailableError) as caught:
        call("reserve", "281", VehicleCategory.ELECTRIC)
    assert caught.value.status_code is None
    assert len(upstream.requests) == 1


@pytest.mark.parametrize(
    ("method", "args", "kwargs"),
    [
        ("reserve", ("abc", VehicleCategory.ELECTRIC), {}),
        ("reserve", ("281", "SCOOTER"), {}),
        ("unlock", ("../profile",), {"lat": 41.4, "lon": 2.18}),
        ("unlock", ("00aa11bb22",), {"lat": 141.4, "lon": 2.18}),
        ("get_trips", (), {"page": 0}),
        ("get_trips", (), {"period": "yesterday"}),
        ("get_trip", (0,), {}),
        ("sign_in", ("", "password"), {}),
        ("sign_in", ("a@example.com", ""), {}),
    ],
)
def test_bad_input_is_never_sent(
    call: Call, upstream: Upstream, method: str, args: tuple[Any, ...], kwargs: dict[str, Any]
) -> None:
    with pytest.raises(ValidationError):
        call(method, *args, **kwargs)
    assert not upstream.requests


# Signing in


def test_sign_in(call: Call, upstream: Upstream) -> None:
    upstream.answer = TOKEN
    before = datetime.now(UTC)
    session = call("sign_in", "a@example.com", "pässword&", client={"session": None})
    assert upstream.only.method == "POST"
    assert str(upstream.only.url) == f"{SMOU}/v5/oauth/token"
    assert parse_qs(upstream.only.content.decode()) == {
        "grant_type": ["password"],
        "client_id": ["web"],
        "username": ["a@example.com"],
        "password": ["pässword&"],
    }
    assert (session.user_id, session.access_token) == (7, "new-access")
    assert session.expires_at >= before + timedelta(seconds=86399)


def test_the_client_uses_its_new_session(upstream: Upstream) -> None:
    with BicingAccountClient() as client:
        upstream.answer = TOKEN
        client.sign_in("a@example.com", "password")
        upstream.answer = []
        client.get_keys()
        upstream.answer = TOKEN | {"access_token": "newer-access"}
        client.refresh_session()
        upstream.answer = []
        client.get_keys()
    assert parse_qs(upstream.requests[2].content.decode())["refresh_token"] == ["new-refresh"]
    used = [upstream.requests[i].headers["authorization"] for i in (1, 3)]
    assert used == ["Bearer new-access", "Bearer newer-access"]


def test_a_session_without_a_refresh_token(call: Call, upstream: Upstream) -> None:
    session = SESSION.model_copy(update={"refresh_token": None})
    with pytest.raises(BicingAuthError, match="sign_in again"):
        call("refresh_session", client={"session": session})
    assert not upstream.requests


def test_a_session_can_be_saved_but_is_not_printed() -> None:
    assert Session.model_validate_json(SESSION.model_dump_json()) == SESSION
    assert "secret" not in repr(SESSION)
    assert "secret" not in str(SESSION)


@pytest.mark.parametrize(
    ("method", "args", "status", "code"),
    [
        ("sign_in", ("a@example.com", "wrong"), 404, "error_201"),
        ("refresh_session", (), 500, "error_501"),
        ("get_keys", (), 401, "invalid"),
        ("get_profile", (), 403, "NO_PERMISSION_ACCESS"),
    ],
)
def test_refused_credentials(
    call: Call, upstream: Upstream, method: str, args: tuple[Any, ...], status: int, code: str
) -> None:
    upstream.status, upstream.answer = status, {"errorCode": code, "message": "No"}
    with pytest.raises(BicingAuthError, match=code):
        call(method, *args)


@pytest.mark.parametrize(
    ("method", "args", "status", "code"),
    [
        ("sign_in", ("a@example.com", "right"), 404, "NOT_FOUND"),
        ("sign_in", ("a@example.com", "right"), 500, "error_501"),
        ("sign_in", ("a@example.com", "right"), 429, "limit"),
        ("get_keys", (), 500, "error_501"),
    ],
)
def test_other_failures_do_not_blame_the_credentials(
    call: Call, upstream: Upstream, method: str, args: tuple[Any, ...], status: int, code: str
) -> None:
    upstream.status, upstream.answer = status, {"errorCode": code}
    with pytest.raises(BicingUnavailableError, match=code) as caught:
        call(method, *args)
    assert caught.value.status_code == status


def test_an_incomplete_answer_is_an_error(call: Call, upstream: Upstream) -> None:
    # SMOU does this often: 206 and an empty list, for an account that has tickets.
    upstream.status, upstream.answer = 206, []
    with pytest.raises(BicingUnavailableError, match="incomplete"):
        call("get_tickets")


def test_errors_do_not_reveal_personal_data(call: Call, upstream: Upstream) -> None:
    upstream.answer = {"id": "PRIVATE", "email": 5}
    with pytest.raises(BicingDataError, match="id: ") as caught:
        call("get_profile")
    assert "PRIVATE" not in str(caught.value)
    assert caught.value.__cause__ is None


# Predictions


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("get_bike_probabilities", "probability-predictions"),
        ("get_bike_forecasts", "occupation-predictions"),
    ],
)
def test_predictions(call: Call, upstream: Upstream, method: str, path: str) -> None:
    upstream.answer = {
        "data": [
            {
                "station_id": "281",
                "values": [{"value": 0.89, "timestamp": "2026-12-30T09:00:00+00:00"}],
            }
        ]
    }
    at = datetime.fromisoformat("2026-12-30T10:00:00.5+01:00")
    [prediction] = call(method, at, public=True)
    # SMOU answers 500 to an offset such as "+00:00".
    assert str(upstream.only.url.copy_with(query=None)) == f"{SMOU}/bicing-api/bicing-dispo/{path}"
    assert upstream.only.url.params["timestamp"] == "2026-12-30T09:00:00Z"
    assert not {"authorization", "x-api-key"} & set(upstream.only.headers)
    assert (prediction.station_id, prediction.value) == ("281", 0.89)
    assert prediction.at == datetime(2026, 12, 30, 9, tzinfo=UTC)


def test_predictions_need_a_time_zone(call: Call, upstream: Upstream) -> None:
    with pytest.raises(ValidationError):
        call("get_bike_forecasts", datetime(2026, 12, 30, 10), public=True)
    assert not upstream.requests
