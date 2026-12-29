"""The account clients, against invented answers in the shapes seen on 29 December 2026.

Unlocks and refused reservations were never seen: their shapes follow bicing-client's notes.
"""

import asyncio
import inspect
import json
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from operator import attrgetter
from typing import Any
from urllib.parse import parse_qs

import httpx
import pytest
from pydantic import BaseModel, ValidationError

import bcn_bicing
from bcn_bicing import (
    AsyncBicingClient,
    BicingAuthError,
    BicingClient,
    BicingDataError,
    BicingStatus,
    BicingUnavailableError,
    BikeType,
    Bookmark,
    Key,
    PaymentCard,
    PaymentStatus,
    PrivateVehicle,
    Profile,
    Reservation,
    RideStats,
    ServicesStatus,
    ServiceStatus,
    Session,
    Subscription,
    Ticket,
    TicketKind,
    TicketService,
    Trip,
    TripBike,
    UnlockResult,
    Unpaid,
    User,
    bicing,
    smou,
)
from bcn_bicing._core.request import Request

SMOU = "https://api.bsmsa.eu/ext/srvl/bsm/maas/app"
BICING = "https://barcelona.publicbikesystem.net/customer/v3"
KEY = "test-api-key"
SESSION = Session(
    user_id=7,
    access_token="access-secret",
    refresh_token="refresh-secret",
    expires_at=datetime(2027, 1, 1, tzinfo=UTC),
)

PLAN: dict[str, Any] = {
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
TRIP: dict[str, Any] = {
    "tripId": 100,
    "startTime": "2026-12-05T10:00:00Z",
    "startStationName": "C/ EXAMPLE, 1",
    "startStationId": 42,
    "endTime": "2026-12-05T10:15:00Z",
    "endStationName": "C/ EXAMPLE, 2",
    "endStationId": 1,
    "duration": 900,
    "price": 1.5,
    "open": False,
    "co2Savings": 0.7,
    "discount": 0,
    "finalPrice": 1.5,
    "bike": {
        "id": 5,
        "obcn": "1234",
        "qrCode": "00aa11bb22",
        "model": "BOOST",
        "batteryRsoc": 75.0,
    },
}
OPEN_TRIP = {
    "tripId": 101,
    "startTime": "2026-12-05T10:00:00Z",
    "startStationId": 42,
    "endTime": None,
    "endStationId": None,
    "duration": 0,
    "open": True,
    "canEndRideNow": False,
}
RESERVED: dict[str, Any] = {
    "reservationId": 9,
    "stationId": 42,
    "reservationTimeStamp": "2026-12-05T09:00:00.25Z",
    "reservationTtl": 300,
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

CITY: dict[str, Any] = {"juridicId": 1, "name": "Example", "nif": "X", "isVisible": True}
SERVICE: dict[str, Any] = {
    "serviceId": 4,
    "name": "Bicing",
    "description": "x",
    "status": "enabled",
    "mandatory": ["x"],
    "order": 1,
    "family": "highlights",
    "extraInfo": "x",
    "activationDate": "x",
}
ELECTRIC_GROUP: dict[str, Any] = {
    "groupingId": 1,
    "groupingName": {"es": "a", "cat": "b", "en": "c"},
    "description": "x",
    "isApp": True,
    "defaultStateMap": True,
    "selectable": True,
    "chargeInMap": True,
}
LINK: dict[str, Any] = {
    "userId": 7,
    "cometId": 3,
    "username": "example",
    "cometEmail": "a@example.com",
    "vinculationStatus": 2,
    "status": "Active",
    "suspended": False,
    "suspensionReason": "x",
    "subscriptionId": 8,
    "planId": 1,
    "planName": "Tarifa Plana",
    "startTime": "2026-05-01T10:00:00.000+00:00",
    "endTime": "2027-05-01T10:00:00.000+00:00",
    "autoRenew": True,
    "virtualKey": "v",
}
PAID: dict[str, Any] = {
    "serviceId": 4,
    "startDate": "2026-05-01T10:00:00.000Z",
    "endDate": "2027-05-01T10:00:00.000Z",
    "amount": 50.0,
    "endolla": "x",
    "bicing": {"subscriptionId": 8, "subscriptionName": "x", "planId": 1},
}
CHARGING_PLAN: dict[str, Any] = {
    "idGroupCustomerPrice": "x",
    "itemNo": "1",
    "itemName": "x",
    "itemDescription": "x",
    "unitPrice": 1.0,
    "prices": [1],
    "discountDescription": "x",
    "discountPercentage": 5,
}
CONSENT: dict[str, Any] = {
    "consentId": 1,
    "internalName": "x",
    "visible": True,
    "accepted": False,
    "acceptedAt": "2026-05-01T10:00:00.000+00:00",
    "rejectedAt": "2026-05-01T10:00:00.000+00:00",
    "publishDate": "2026-05-01T10:00:00.000+00:00",
    "textCa": "a",
    "textEs": "b",
    "textEn": "c",
    "url": "https://example.com",
}
LEGAL: dict[str, Any] = {
    "privacyPolicies": [{"privacyPoliciesId": 1, "accepted": True}],
    "serviceConditions": [{"serviceConditionId": 1, "isActiveService": True, "accepted": True}],
    "consents": [CONSENT],
    "userMustReview": False,
}

# Method, arguments, address, whether it needs the API key, and Bicing's answer.
Route = tuple[str, tuple[Any, ...], str, bool, Any]
READS: list[Route] = [
    (
        "bicing.profile",
        (),
        f"{BICING}/profile",
        True,
        {"id": 3, "plan": {**PLAN, "subscriptionId": 8}, "keys": [CARD_KEY], "canReserve": True},
    ),
    (
        "bicing.trips",
        (),
        f"{BICING}/profile/trips?period=all&page=1",
        True,
        {"tripCount": 1, "trips": [TRIP]},
    ),
    (
        "bicing.open_trips",
        (),
        f"{BICING}/profile/trips?open=True&period=thismonth",
        True,
        {"tripCount": 1, "trips": [OPEN_TRIP]},
    ),
    ("bicing.trip", (100,), f"{BICING}/profile/trips/100", True, TRIP),
    ("bicing.reservations", (), f"{BICING}/profile/reservations", True, [RESERVED]),
    ("smou.keys", (), f"{SMOU}/v5/pbscproxy/keys", False, [CARD_KEY]),
    ("smou.subscriptions", (), f"{SMOU}/v5/pbscproxy/subscriptions", False, [{**PLAN, "id": 8}]),
    (
        "smou.ride_stats",
        (),
        f"{SMOU}/v5/pbscproxy/stats",
        False,
        {"totalTrips": 2, "tripDuration": 60, "averageTripDuration": 30.0},
    ),
    ("smou.user", (), f"{SMOU}/v5/users/7", False, {"userId": 7, "fullName": "Example"}),
    (
        "smou.services_status",
        (),
        f"{SMOU}/v5/services/all/status",
        False,
        {"Bicing": {"active": True, "status": "Active", "planId": 1}, "apparkb": IDLE},
    ),
    (
        "smou.payment_status",
        (),
        f"{SMOU}/v5/users/7/paymentStatus",
        False,
        {"unpaids": False, "agilPark": NOTHING_OWED, "apparkB": NOTHING_OWED},
    ),
    (
        "smou.tickets",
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
        "smou.vehicles",
        (),
        f"{SMOU}/v5/vehicles",
        False,
        [{"vehicleId": 1, "plateNumber": "0000AAA"}],
    ),
    (
        "smou.payment_cards",
        (),
        f"{SMOU}/payments-api/creditcards",
        False,
        [{"creditCardId": 1, "creditNumber": "****0000", "default": True}],
    ),
    (
        "smou.bookmarks",
        (),
        f"{SMOU}/bookmarks-api/bookmarks",
        False,
        [{"bookmarkID": 1, "bookmarkTypeID": 3, "PoiID": "42", "latitude": 41.4}],
    ),
    ("smou.all_cities", (), f"{SMOU}/v5/cities/all", False, [CITY]),
    ("smou.electric_groups", (), f"{SMOU}/v5/electricGroups", False, [ELECTRIC_GROUP]),
    ("smou.card_statuses", (), f"{SMOU}/v5/creditcardStatus", False, [{"statusId": 1}]),
    ("smou.ticket_types", (), f"{SMOU}/v5/ticketTypes", False, [{"ticketTypeId": 5}]),
    ("smou.bicing_link", (), f"{SMOU}/bicing-api/bicing/info/7", False, LINK),
    ("smou.active_services", (), f"{SMOU}/v5/users/7/services", False, [SERVICE]),
    ("smou.service_status", ("agilpark",), f"{SMOU}/v5/services/agilPark/status", False, IDLE),
    ("smou.paid_subscriptions", (), f"{SMOU}/v5/subscriptions?serviceId=4", False, [PAID]),
    (
        "smou.charging_plans",
        (),
        f"{SMOU}/v5/services/endolla/subscriptions",
        False,
        [CHARGING_PLAN],
    ),
    ("smou.legal", (), f"{SMOU}/v5/users/7/legal", False, LEGAL),
    ("smou.bsm_legal", (), f"{SMOU}/v5/users/7/legal/bsm", False, LEGAL),
    (
        "smou.accepted_condition",
        (),
        f"{SMOU}/v5/users/7/serviceConditions/service/4",
        False,
        {"serviceConditionId": 1, "serviceId": 4, "active": 1, "accepted": True},
    ),
    ("smou.movements", (), f"{SMOU}/v5/movements", False, [{"unknown": 1}]),
    ("smou.vehicle_cards", (), f"{SMOU}/v5/veCards", False, []),
    ("smou.incident_subjects", (), f"{SMOU}/v5/incidences/subjects", False, []),
    ("bicing.keys", (), f"{BICING}/profile/keys", True, [CARD_KEY]),
    ("bicing.subscriptions", (), f"{BICING}/profile/subscriptions", True, [{**PLAN, "id": 8}]),
]
ACTIONS: list[Route] = [
    ("bicing.reserve", ("42", BikeType.EBIKE), f"{BICING}/profile/reservations", True, RESERVED),
    (
        "bicing.unlock",
        ("00aa11bb22",),
        f"{BICING}/bikes/00aa11bb22/geofence-unlock",
        True,
        {"code": "QR_CODE_UNLOCK_REQUEST_SENT"},
    ),
]
# Arguments that must be given by name.
NAMED: dict[str, dict[str, Any]] = {"bicing.unlock": {"lat": 41.4, "lon": 2.18}}
ROUTES = READS + ACTIONS
OF_USER = [
    "user",
    "active_services",
    "payment_status",
    "legal",
    "bsm_legal",
    "bicing_link",
    "accepted_condition",
]
NAMES = [route[0] for route in ROUTES]


class Upstream:
    def __init__(self) -> None:
        self.requests: list[httpx.Request] = []
        self.answer: Any = {}
        self.status = 200
        self.headers: dict[str, str] = {}
        self.error: type[httpx.RequestError] | None = None

    def handle(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        if self.error:
            raise self.error("", request=request)
        return httpx.Response(self.status, json=self.answer, headers=self.headers)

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
    with BicingClient(**options) as client:
        return attrgetter(method)(client)(*args, **kwargs)


def call_async(method: str, *args: Any, public: bool = False, **kwargs: Any) -> Any:
    options = {} if public else {"session": SESSION, "api_key": KEY} | kwargs.pop("client", {})

    async def run() -> Any:
        async with AsyncBicingClient(**options) as client:
            return await attrgetter(method)(client)(*args, **kwargs)

    return asyncio.run(run())


@pytest.fixture(params=[call_sync, call_async], ids=["sync", "async"])
def call(request: pytest.FixtureRequest) -> Call:
    result: Call = request.param
    return result


@pytest.mark.parametrize("route", ROUTES, ids=NAMES)
def test_sends_the_right_request(call: Call, upstream: Upstream, route: Route) -> None:
    method, args, url, needs_key, answer = route
    upstream.answer = answer
    call(method, *args, **NAMED.get(method, {}))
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
            call(method, *args, client={"api_key": None}, **NAMED.get(method, {}))
        assert not upstream.requests
    else:
        call(method, *args, client={"api_key": None}, **NAMED.get(method, {}))


@pytest.mark.parametrize("route", ROUTES, ids=NAMES)
def test_every_account_route_needs_a_session(call: Call, upstream: Upstream, route: Route) -> None:
    with pytest.raises(BicingAuthError, match="sign_in"):
        call(route[0], *route[1], client={"session": None}, **NAMED.get(route[0], {}))
    assert not upstream.requests


def test_everything_exported_exists() -> None:
    assert all(hasattr(bcn_bicing, name) for name in bcn_bicing.__all__)


# Reading answers


def test_profile(call: Call, upstream: Upstream) -> None:
    upstream.answer = READS[0][4] | {"token": "t", "totpSharedSecret": "s", "nationalId": "n"}
    profile = call("bicing.profile")
    assert profile.can_reserve is True
    assert profile.can_rent is None
    assert profile.plan.id == 8
    # Bicing leaves out the time zone here, and means UTC.
    assert profile.plan.start_time == datetime(2026, 5, 1, 10, tzinfo=UTC)
    # Secrets the SDK has no use for are dropped.
    assert not {"token", "totp_shared_secret", "national_id"} & set(profile.model_dump())


def test_trip(call: Call, upstream: Upstream) -> None:
    upstream.answer = TRIP
    trip = call("bicing.trip", 100)
    # Station IDs are text, as in Station.id, although this route sends numbers.
    assert (trip.id, trip.start_station_id, trip.end_station_id) == (100, "42", "1")
    assert trip.end_time - trip.start_time == timedelta(seconds=trip.duration)
    assert (trip.bike.city_bike_number, trip.bike.battery_percent) == ("1234", 75.0)
    assert trip.co2_savings == 0.7


def test_open_trip_has_no_end(call: Call, upstream: Upstream) -> None:
    upstream.answer = {"tripCount": 1, "trips": [OPEN_TRIP]}
    [trip] = call("bicing.open_trips")
    assert trip.open
    assert trip.end_time is None
    assert trip.end_station_id is None


def test_smou_answers(call: Call, upstream: Upstream) -> None:
    answers = {route[0]: route[4] for route in READS}

    def get(method: str) -> Any:
        upstream.answer = answers[method]
        return call(method)

    assert get("smou.services_status").bicing.active
    payments = get("smou.payment_status")
    # -1 means nothing owed. It is passed on as reported.
    assert payments.apparkb.amount == payments.agilpark.amount == -1
    [ticket] = get("smou.tickets")
    assert (ticket.type.id, ticket.status.id, ticket.service.service_id) == (5, 2, 4)
    assert get("smou.bookmarks")[0].place_id == "42"
    assert get("smou.payment_cards")[0].number == "****0000"


def test_trip_period_and_page(call: Call, upstream: Upstream) -> None:
    upstream.answer = {"tripCount": 0, "trips": []}
    assert call("bicing.trips", period="lastyear", page=3) == []
    assert dict(upstream.only.url.params) == {"period": "lastyear", "page": "3"}


# Actions


def test_reserve(call: Call, upstream: Upstream) -> None:
    upstream.answer = RESERVED
    reservation = call("bicing.reserve", "42", BikeType.EBIKE)
    assert upstream.only.method == "POST"
    assert json.loads(upstream.only.content) == {
        "stationId": 42,
        "vehicleCategory": "ELECTRICAL_BIKE",
    }
    assert reservation.accepted
    assert (reservation.station_id, reservation.seconds_left) == ("42", 300)


def test_refused_reservation(call: Call, upstream: Upstream) -> None:
    upstream.answer = RESERVED | {"reservationTtl": None, "strikes": 1, "status": "ABORTED"}
    reservation = call("bicing.reserve", "42", BikeType.MECHANICAL)
    assert not reservation.accepted
    assert reservation.strikes == 1


def test_unlock(call: Call, upstream: Upstream) -> None:
    upstream.answer = {"code": "QR_CODE_UNLOCK_REQUEST_SENT", "message": "Request sent"}
    result = call("bicing.unlock", "00aa11bb22", lat=41.4, lon=2.18)
    assert upstream.only.method == "POST"
    assert str(upstream.only.url) == f"{BICING}/bikes/00aa11bb22/geofence-unlock"
    assert upstream.only.headers["x-api-key"] == KEY
    assert json.loads(upstream.only.content) == {
        "latitude": 41.4,
        "longitude": 2.18,
        "bluetoothMacList": [],
    }
    assert result.code == "QR_CODE_UNLOCK_REQUEST_SENT"


@pytest.mark.parametrize(
    ("method", "args", "kwargs"),
    [
        ("bicing.reserve", ("abc", BikeType.EBIKE), {}),
        ("bicing.reserve", ("42", "SCOOTER"), {}),
        ("bicing.unlock", ("../profile",), {"lat": 41.4, "lon": 2.18}),
        ("bicing.unlock", ("00aa11bb22",), {"lat": 141.4, "lon": 2.18}),
        ("bicing.trips", (), {"page": 0}),
        ("bicing.trips", (), {"period": "yesterday"}),
        ("bicing.trip", (0,), {}),
        ("smou.service_status", ("../user",), {}),
        ("smou.paid_subscriptions", (-1,), {}),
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
    # SMOU's website sends these, and SMOU refuses a sign-in without them.
    assert upstream.only.headers["authorization"] == "Basic d2ViOnNlY3JldA=="
    assert upstream.only.headers["x-app-version"] == "zu_smou-6.0.0"
    assert (session.user_id, session.access_token) == (7, "new-access")
    assert session.expires_at >= before + timedelta(seconds=86399)


@pytest.mark.parametrize("client_type", [BicingClient, AsyncBicingClient], ids=["sync", "async"])
def test_the_client_uses_its_new_session(client_type: Any, upstream: Upstream) -> None:
    async def run() -> None:
        client = client_type()

        async def do(method: str, answer: Any, *args: str) -> None:
            upstream.answer = answer
            result = attrgetter(method)(client)(*args)
            if inspect.isawaitable(result):
                await result

        await do("sign_in", TOKEN, "a@example.com", "password")
        await do("smou.keys", [])
        await do("refresh_session", TOKEN | {"access_token": "newer-access"})
        await do("smou.keys", [])
        assert client.session.access_token == "newer-access"

    asyncio.run(run())
    refresh = upstream.requests[2]
    assert parse_qs(refresh.content.decode())["refresh_token"] == ["new-refresh"]
    assert refresh.headers["authorization"] == "Basic d2ViOnNlY3JldA=="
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
        ("smou.keys", (), 401, "invalid"),
        ("bicing.profile", (), 403, "NO_PERMISSION_ACCESS"),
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
        ("smou.keys", (), 500, "error_501"),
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
        call("smou.tickets")


def test_errors_do_not_reveal_personal_data(call: Call, upstream: Upstream) -> None:
    upstream.answer = {"id": "PRIVATE", "email": 5}
    with pytest.raises(BicingDataError, match="id: ") as caught:
        call("bicing.profile")
    assert "PRIVATE" not in str(caught.value)
    assert caught.value.__cause__ is None


# Predictions


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("smou.bike_probabilities", "probability-predictions"),
        ("smou.predicted_bikes", "occupation-predictions"),
    ],
)
def test_predictions(call: Call, upstream: Upstream, method: str, path: str) -> None:
    upstream.answer = {
        "data": [
            {
                "station_id": "42",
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
    assert (prediction.station_id, prediction.value) == ("42", 0.89)
    assert prediction.at == datetime(2026, 12, 30, 9, tzinfo=UTC)


def test_predictions_need_a_time_zone(call: Call, upstream: Upstream) -> None:
    with pytest.raises(ValidationError):
        call("smou.predicted_bikes", datetime(2026, 12, 30, 10), public=True)
    assert not upstream.requests


# What must hold for passwords, tokens and actions, and how odd answers are read

ONCE: list[tuple[str, tuple[Any, ...], dict[str, Any]]] = [
    ("bicing.reserve", ("42", BikeType.EBIKE), {}),
    ("bicing.unlock", ("00aa11bb22",), {"lat": 41.4, "lon": 2.18}),
]


# Actions


@pytest.mark.parametrize(
    ("method", "args", "kwargs"), ONCE, ids=["bicing.reserve", "bicing.unlock"]
)
@pytest.mark.parametrize("problem", [httpx.ReadTimeout, httpx.ConnectError, 206, 401, 500, 503])
def test_an_action_is_sent_once(
    call: Call,
    upstream: Upstream,
    method: str,
    args: tuple[Any, ...],
    kwargs: dict[str, Any],
    problem: Any,
) -> None:
    if isinstance(problem, int):
        upstream.status = problem
    else:
        upstream.error = problem
    with pytest.raises((BicingUnavailableError, BicingAuthError)):
        call(method, *args, **kwargs)
    assert len(upstream.requests) == 1


@pytest.mark.parametrize(
    ("change", "accepted"),
    [
        ({}, True),
        ({"status": "ABORTED", "reservationTtl": None}, False),
        ({"status": "ABORTED"}, False),
        # Never seen, so not reported as refused: a bike may be held.
        ({"reservationTtl": None}, None),
        ({"status": "ACTIVE"}, None),
        ({"status": ""}, None),
    ],
)
def test_accepted(change: dict[str, Any], accepted: bool | None) -> None:
    assert Reservation.model_validate(RESERVED | change).accepted is accepted


def test_a_refusal_without_an_id_is_still_a_refusal(call: Call, upstream: Upstream) -> None:
    upstream.answer = {"status": "ABORTED"}
    assert call("bicing.reserve", "42", BikeType.EBIKE).accepted is False


def test_a_reservation_without_a_station_is_still_reported(call: Call, upstream: Upstream) -> None:
    upstream.answer = {k: v for k, v in RESERVED.items() if k != "stationId"}
    assert call("bicing.reserve", "42", BikeType.EBIKE).accepted


@pytest.mark.parametrize("station_id", ["4_2", " 42", "-1", "", True])
def test_reserve_takes_only_plain_station_ids(
    call: Call, upstream: Upstream, station_id: Any
) -> None:
    with pytest.raises(ValidationError):
        call("bicing.reserve", station_id, BikeType.EBIKE)
    assert not upstream.requests


# Odd answers


def test_null_lists_are_empty() -> None:
    assert Profile.model_validate({"id": 3, "keys": None}).keys == []
    status = ServicesStatus.model_validate({"taxi": {"active": False, "activeTicketsIds": None}})
    assert status.taxi is not None
    assert status.taxi.active_tickets_ids == []
    assert RideStats.model_validate({"totalTrips": 0, "tripDuration": None}).trip_duration is None


# Secrets


@pytest.mark.parametrize("client", [BicingClient, AsyncBicingClient])
@pytest.mark.parametrize("key", ["SECRET KEY", "SECRETñ", "SECRET\nKEY"])
def test_a_malformed_api_key_is_refused_without_showing_it(client: Any, key: str) -> None:
    with pytest.raises(ValidationError) as caught:
        client(api_key=key)
    assert "SECRET" not in str(caught.value)


def test_space_around_the_api_key_is_ignored(call: Call, upstream: Upstream) -> None:
    upstream.answer = []
    call("bicing.reservations", client={"api_key": f" {KEY}\n"})
    assert upstream.only.headers["x-api-key"] == KEY


def test_a_malformed_token_is_refused_without_showing_it(call: Call, upstream: Upstream) -> None:
    with pytest.raises(ValidationError) as caught:
        Session(user_id=1, access_token="SECRET\n", expires_at=SESSION.expires_at)
    assert "SECRET" not in str(caught.value)
    upstream.answer = TOKEN | {"access_token": "SECRET\n"}
    with pytest.raises(BicingDataError) as answered:
        call("sign_in", "a@example.com", "password")
    assert "SECRET" not in str(answered.value)


def test_a_request_does_not_print_its_secrets() -> None:
    secret = {"value": "SECRET"}
    request = Request("https://x.test", bytes, headers=secret, form=secret, json=secret)
    assert "SECRET" not in repr(request)


@pytest.mark.parametrize(
    ("method", "args", "private"),
    [
        *((f"smou.{name}", (), "/7") for name in OF_USER),
        ("bicing.trip", (987654,), "987654"),
        ("bicing.unlock", ("0123456789",), "0123456789"),
    ],
)
@pytest.mark.parametrize("problem", [500, httpx.ReadTimeout])
def test_errors_hide_ids_and_messages(
    call: Call, upstream: Upstream, method: str, args: tuple[Any, ...], private: str, problem: Any
) -> None:
    if isinstance(problem, int):
        upstream.status = problem
        upstream.answer = {"errorCode": "error_501", "message": "jane@example.com not found"}
    else:
        upstream.error = problem
    with pytest.raises(BicingUnavailableError) as caught:
        call(method, *args, **NAMED.get(method, {}))
    assert private not in str(caught.value)
    assert "jane" not in str(caught.value)


def test_errors_do_not_hold_the_request(call: Call, upstream: Upstream) -> None:
    """httpx's own error has the headers and form in it, which error reporters may record."""
    upstream.error = httpx.ReadTimeout
    for method, args in [
        ("sign_in", ("a@example.com", "password")),
        ("refresh_session", ()),
        ("smou.keys", ()),
        ("bicing.profile", ()),
    ]:
        with pytest.raises(BicingUnavailableError, match="ReadTimeout") as caught:
            call(method, *args)
        assert caught.value.__cause__ is None
        assert caught.value.__context__ is None


@pytest.mark.parametrize("route", ROUTES, ids=NAMES)
def test_unreadable_personal_answers_are_not_kept(
    call: Call, upstream: Upstream, route: Route
) -> None:
    upstream.answer = "PRIVATE"
    with pytest.raises(BicingDataError) as caught:
        call(route[0], *route[1], **NAMED.get(route[0], {}))
    assert "PRIVATE" not in str(caught.value)
    assert caught.value.__cause__ is None
    assert caught.value.__context__ is None


@pytest.mark.parametrize(
    "date", ["17/05/1990T00", "9999-12-31T23:59:59Z", "0001-01-01T00:00:00+01:00"]
)
def test_an_unreadable_birth_date_is_not_shown(call: Call, upstream: Upstream, date: str) -> None:
    upstream.answer = {"userId": 7, "birthDate": date}
    with pytest.raises(BicingDataError, match="birthDate") as caught:
        call("smou.user")
    assert date not in str(caught.value)


def test_an_absurd_session_length_is_our_error(call: Call, upstream: Upstream) -> None:
    upstream.answer = TOKEN | {"expires_in": 10**15}
    with pytest.raises(BicingDataError, match="expires_in"):
        call("sign_in", "a@example.com", "password")


# What must not reach another host or route


@pytest.mark.parametrize("method", ["smou.keys", "bicing.profile"])
def test_redirects_are_not_followed(call: Call, upstream: Upstream, method: str) -> None:
    # httpx would send the API key on to the new host.
    upstream.status, upstream.headers = 307, {"Location": "https://elsewhere.test/"}
    with pytest.raises(BicingUnavailableError):
        call(method)
    assert len(upstream.requests) == 1


@pytest.mark.parametrize("client_type", [BicingClient, AsyncBicingClient], ids=["sync", "async"])
def test_cookies_are_not_kept(client_type: Any, upstream: Upstream) -> None:
    async def run() -> None:
        client = client_type(session=SESSION, api_key=KEY)
        upstream.headers = {"Set-Cookie": "who=PERSONAL; Path=/"}
        for method, answer in [
            ("smou.keys", []),
            ("smou.cities", []),
            ("bicing.keys", []),
            ("gbfs.v3.regions", {"data": {"regions": []}}),
        ]:
            upstream.answer = answer
            result = attrgetter(method)(client)()
            if inspect.isawaitable(result):
                await result

    asyncio.run(run())
    assert len(upstream.requests) == 4
    assert not any("cookie" in request.headers for request in upstream.requests)


def test_closing_closes_the_connections() -> None:
    with BicingClient() as client:
        pass
    assert client._http._http.is_closed

    async def run() -> None:
        async with AsyncBicingClient() as client:
            pass
        assert client._http._http.is_closed

    asyncio.run(run())


# Sessions


def test_refreshing_keeps_the_refresh_token_when_none_comes_back(
    call: Call, upstream: Upstream
) -> None:
    upstream.answer = {k: v for k, v in TOKEN.items() if k != "refresh_token"}
    assert call("refresh_session").refresh_token == SESSION.refresh_token


@pytest.mark.parametrize("status", [401, 403])
def test_auth_errors_have_a_status(call: Call, upstream: Upstream, status: int) -> None:
    upstream.status = status
    with pytest.raises(BicingAuthError) as caught:
        call("bicing.profile")
    assert caught.value.status_code == status
    with pytest.raises(BicingAuthError) as unsent:
        call("bicing.profile", client={"api_key": None})
    assert unsent.value.status_code is None


def test_a_refused_website_secret_does_not_blame_the_password(
    call: Call, upstream: Upstream
) -> None:
    upstream.status, upstream.answer = 401, {"error": "invalid_client"}
    with pytest.raises(BicingUnavailableError):
        call("sign_in", "a@example.com", "right")


# One complete answer for each model, in Bicing's and SMOU's own names. A wrong alias would
# otherwise go unnoticed, because a missing optional field is None.
COMPLETE: list[tuple[type[BaseModel], dict[str, Any]]] = [
    (smou.Service, SERVICE),
    (smou.ElectricGroup, ELECTRIC_GROUP),
    (smou.Translations, {"es": "a", "cat": "b", "en": "c"}),
    (smou.BicingLink, LINK),
    (smou.PaidSubscription, PAID),
    (smou.SubscribedPlan, PAID["bicing"]),
    (smou.ChargingPlan, CHARGING_PLAN),
    (smou.Legal, LEGAL),
    (smou.Consent, CONSENT),
    (smou.CardStatus, {"statusId": 1, "description": "x"}),
    (smou.TicketType, {"ticketTypeId": 5, "description": "x"}),
    (Subscription, {**PLAN, "id": 8}),
    (Key, CARD_KEY),
    (
        Profile,
        {
            "id": 3,
            "username": "example",
            "email": "a@example.com",
            "phoneNumber": "600000000",
            "plan": {**PLAN, "subscriptionId": 8},
            "keys": [CARD_KEY],
            "virtualKey": "v",
            "suspended": False,
            "canReserve": True,
            "canRent": True,
            "canRentElectrical": True,
            "mustUpdateCreditCard": False,
            "hasPendingCheckout": False,
        },
    ),
    (Trip, {**TRIP, "productName": "Tarifa Plana", "canEndRideNow": False}),
    (TripBike, {**TRIP["bike"], "propulsionType": "HUMAN"}),
    (
        RideStats,
        {
            "totalTrips": 6,
            "tripDuration": 600,
            "averageTripDuration": 100.0,
            "totalTripsThisYear": 3,
            "tripDurationThisYear": 270,
            "averageTripDurationThisYear": 90.0,
        },
    ),
    (Reservation, {**RESERVED, "status": "ABORTED", "tripId": 100}),
    (UnlockResult, {"code": "SENT", "message": "Sent"}),
    (
        User,
        {
            "userId": 7,
            "fullName": "Example Person",
            "firstName": "Example",
            "lastName": "Person",
            "email": "a@example.com",
            "locale": "en",
            "mobilePrefix": "34",
            "mobilePhone": "600000000",
            "birthDate": "1990-01-01T23:00:00.000+00:00",
            "registrationDate": "2025-01-01T00:00:00.000Z",
        },
    ),
    (ServiceStatus, {"active": True, "activeTicketId": 1, "activeTicketsIds": [1]}),
    (
        BicingStatus,
        {
            "active": True,
            "status": "Active",
            "suspended": True,
            "suspensionReason": "x",
            "planId": 1,
            "virtualKey": "v",
        },
    ),
    (
        ServicesStatus,
        {
            "Bicing": {"active": True},
            "apparkb": IDLE,
            "agilpark": IDLE,
            "endolla": IDLE,
            "residents": IDLE,
            "taxi": IDLE,
        },
    ),
    (Unpaid, {**NOTHING_OWED, "reason": "x"}),
    (
        PaymentStatus,
        {
            "unpaids": False,
            "apparkB": NOTHING_OWED,
            "agilPark": NOTHING_OWED,
            "endolla": NOTHING_OWED,
            "residents": NOTHING_OWED,
            "taxi": NOTHING_OWED,
        },
    ),
    (TicketService, {"serviceId": 4, "name": "Bicing"}),
    (TicketKind, {"ticketTypeId": 5, "description": "x"}),
    (
        Ticket,
        {
            "ticketId": 1,
            "refCode": "100",
            "service": {"serviceId": 4},
            "ticketType": {"ticketTypeId": 5},
            "ticketStatus": {"ticketStatusId": 2},
            "amount": 1.5,
            "startDate": "2026-12-05T10:00:00.000Z",
            "stopDate": "2026-12-05T10:15:00.000Z",
            "location": "C/ EXAMPLE, 1",
            "plateNumber": "0000AAA",
        },
    ),
    (
        PrivateVehicle,
        {
            "vehicleId": 1,
            "plateNumber": "0000AAA",
            "alias": "x",
            "ecologicalTag": "EC",
            "international": False,
            "registrationDate": "2025-01-01T00:00:00.000Z",
        },
    ),
    (
        PaymentCard,
        {
            "creditCardId": 1,
            "creditNumber": "****0000",
            "expirationDate": "2030-01-01T00:00:00.000Z",
            "provider": "MASTERCARD",
            "default": True,
        },
    ),
    (
        Bookmark,
        {
            "bookmarkID": 1,
            "bookmarkTypeID": 3,
            "bookmarkSectionID": 2,
            "PoiID": "42",
            "description": "x",
            "address": "C/ EXAMPLE, 1",
            "latitude": 41.4,
            "longitude": 2.18,
        },
    ),
]


@pytest.mark.parametrize(("model", "answer"), COMPLETE, ids=lambda v: getattr(v, "__name__", ""))
def test_every_field_is_read(model: type[BaseModel], answer: dict[str, Any]) -> None:
    read = model.model_validate(answer)
    assert [name for name, value in read if value is None or value == []] == []


def test_a_complete_answer_exists_for_every_account_model() -> None:
    models = {
        value
        for package in (bicing, smou)
        for value in vars(package).values()
        if isinstance(value, type)
        and issubclass(value, BaseModel)
        # The answers of public routes are checked against real samples, in test_providers.py.
        and not value.__module__.endswith((".lists", ".legal"))
    }
    assert len(models) > 20
    # We build predictions ourselves, so SMOU has no such answer.
    assert models - {smou.Prediction} <= {model for model, _ in COMPLETE}


@pytest.mark.parametrize(
    "midnight", ["1990-01-01T23:00:00Z", "1990-01-02T00:00:00+01:00", "1990-01-02T00:00:00Z"]
)
def test_a_birth_date_does_not_move_to_the_day_before(midnight: str) -> None:
    user = User.model_validate({"userId": 7, "birthDate": midnight})
    assert user.birth_date == date(1990, 1, 2)
