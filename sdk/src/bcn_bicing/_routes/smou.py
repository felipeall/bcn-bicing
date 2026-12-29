"""Every route of SMOU, the city's app that Bicing accounts belong to."""

from base64 import b64encode
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Any, Literal

import httpx
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, NonNegativeInt, SecretStr

from .._http import Needs, Request, error_body, parser
from ..account import (
    Bookmark,
    Key,
    PaymentCard,
    PaymentStatus,
    PrivateVehicle,
    RideStats,
    Secret,
    ServicesStatus,
    ServiceStatus,
    Session,
    Subscription,
    Ticket,
    User,
)
from ..models import Prediction
from ..smou import (
    AppSettings,
    BicingLink,
    CardStatus,
    ChargingPlan,
    City,
    Country,
    ElectricGroup,
    Legal,
    PaidSubscription,
    PrivacyPolicy,
    Service,
    ServiceCondition,
    Setting,
    TicketType,
    ZoneType,
)

_BASE_URL = "https://api.bsmsa.eu/ext/srvl/bsm/maas/app"
_PREDICTIONS_URL = f"{_BASE_URL}/bicing-api/bicing-dispo"
_V5_URL = f"{_BASE_URL}/v5"

# We sign in as SMOU's website. Its secret is public: it is written in the site's JavaScript.
_CLIENT_ID = "web"
_SIGN_IN_HEADERS = {
    "Authorization": f"Basic {b64encode(b'web:secret').decode()}",
    "x-app-version": "zu_smou-6.0.0",
}


# Predictions


class _PredictionQuery(BaseModel):
    timestamp: AwareDatetime


class _PredictedValue(BaseModel):
    value: float
    timestamp: AwareDatetime


class _StationPredictions(BaseModel):
    station_id: str
    values: list[_PredictedValue]


class _Predictions(BaseModel):
    data: list[_StationPredictions]


_parse_predictions = parser(_Predictions, "SMOU's predictions", personal=False)


def _read_predictions(body: bytes) -> list[Prediction]:
    return [
        Prediction(station_id=station.station_id, at=predicted.timestamp, value=predicted.value)
        for station in _parse_predictions(body).data
        for predicted in station.values
    ]


def _predictions(kind: str, at: datetime) -> Request[list[Prediction]]:
    query = _PredictionQuery(timestamp=at)
    # SMOU answers 500 to any offset, even "+00:00". Only "Z" works.
    timestamp = query.timestamp.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    return Request(
        f"{_PREDICTIONS_URL}/{kind}",
        _read_predictions,
        params={"timestamp": timestamp},
    )


def bike_probabilities(at: datetime) -> Request[list[Prediction]]:
    return _predictions("probability-predictions", at)


def predicted_bikes(at: datetime) -> Request[list[Prediction]]:
    return _predictions("occupation-predictions", at)


# Signing in


class _PasswordGrant(BaseModel):
    model_config = ConfigDict(hide_input_in_errors=True)

    grant_type: Literal["password"] = "password"
    client_id: str = _CLIENT_ID
    username: str = Field(min_length=1)
    password: SecretStr = Field(min_length=1)


class _RefreshGrant(BaseModel):
    model_config = ConfigDict(hide_input_in_errors=True)

    grant_type: Literal["refresh_token"] = "refresh_token"
    client_id: str = _CLIENT_ID
    refresh_token: SecretStr = Field(min_length=1)


class _Token(BaseModel):
    access_token: Secret
    refresh_token: Secret | None = None
    expires_in: int
    user_id: int = Field(validation_alias="userId")


_parse_token = parser(_Token, "SMOU's sign-in")


def _read_session(body: bytes) -> Session:
    token = _parse_token(body)
    return Session(
        user_id=token.user_id,
        access_token=token.access_token,
        refresh_token=token.refresh_token,
        expires_at=datetime.now(UTC) + timedelta(seconds=token.expires_in),
    )


def _is_sign_in_refusal(response: httpx.Response) -> bool:
    # A wrong password is a 404 with this code. Other 404s could be a route that moved, and a
    # 401 is about the website's secret, not the person's password.
    code = error_body(response).get("errorCode")
    return response.status_code in (400, 403) or code == "error_201"


def _is_refresh_refusal(response: httpx.Response) -> bool:
    # A bad refresh token is a 500 with this code.
    code = error_body(response).get("errorCode")
    return response.status_code in (400, 403) or code == "error_501"


def sign_in(email: str, password: str) -> Request[Session]:
    grant = _PasswordGrant(username=email, password=SecretStr(password))
    return Request(
        f"{_V5_URL}/oauth/token",
        _read_session,
        method="POST",
        headers=_SIGN_IN_HEADERS,
        form=grant.model_dump() | {"password": grant.password.get_secret_value()},
        is_refusal=_is_sign_in_refusal,
    )


def refresh(refresh_token: str) -> Request[Session]:
    grant = _RefreshGrant(refresh_token=SecretStr(refresh_token))

    def read(body: bytes) -> Session:
        session = _read_session(body)
        # An answer without a refresh token means that the old one still works.
        return session.model_copy(update={"refresh_token": session.refresh_token or refresh_token})

    return Request(
        f"{_V5_URL}/oauth/token",
        read,
        method="POST",
        headers=_SIGN_IN_HEADERS,
        form=grant.model_dump() | {"refresh_token": grant.refresh_token.get_secret_value()},
        is_refusal=_is_refresh_refusal,
    )


def _get[T](path: str, type_: type[T], source: str, needs: Needs) -> Callable[[], Request[T]]:
    """Describe a route whose address never changes."""
    read = parser(type_, source, personal=needs is not Needs.NOTHING)
    request = Request(f"{_BASE_URL}{path}", read, needs=needs)
    return lambda: request


# Settings and lists, without an account

app_settings = _get("/v5/appInit", AppSettings, "SMOU's app settings", Needs.NOTHING)
web_settings = _get("/v5/webInit", list[Setting], "SMOU's web settings", Needs.NOTHING)
cities = _get("/v5/cities", list[City], "SMOU's cities", Needs.NOTHING)
countries = _get("/v5/countries", list[Country], "SMOU's countries", Needs.NOTHING)
services = _get("/v5/services", list[Service], "SMOU's services", Needs.NOTHING)
zone_types = _get("/v5/zoneTypes", list[ZoneType], "SMOU's zone types", Needs.NOTHING)
privacy_policies = _get(
    "/v5/privacyPolicies", list[PrivacyPolicy], "SMOU's privacy policies", Needs.NOTHING
)
service_conditions = _get(
    "/v5/serviceConditions", list[ServiceCondition], "SMOU's service conditions", Needs.NOTHING
)

# Lists that need an account all the same

all_cities = _get("/v5/cities/all", list[City], "SMOU's full city list", Needs.SIGN_IN)
electric_groups = _get(
    "/v5/electricGroups", list[ElectricGroup], "SMOU's electric groups", Needs.SIGN_IN
)
card_statuses = _get("/v5/creditcardStatus", list[CardStatus], "SMOU's card states", Needs.SIGN_IN)
ticket_types = _get("/v5/ticketTypes", list[TicketType], "SMOU's ticket types", Needs.SIGN_IN)

# The account

services_status = _get(
    "/v5/services/all/status", ServicesStatus, "SMOU's service status", Needs.SIGN_IN
)
tickets = _get("/v5/tickets", list[Ticket], "SMOU's tickets", Needs.SIGN_IN)
vehicles = _get("/v5/vehicles", list[PrivateVehicle], "SMOU's vehicles", Needs.SIGN_IN)
payment_cards = _get(
    "/payments-api/creditcards", list[PaymentCard], "SMOU's payment cards", Needs.SIGN_IN
)
bookmarks = _get("/bookmarks-api/bookmarks", list[Bookmark], "SMOU's bookmarks", Needs.SIGN_IN)
charging_plans = _get(
    "/v5/services/endolla/subscriptions", list[ChargingPlan], "SMOU's charging plans", Needs.SIGN_IN
)

# Always empty when we looked, so we do not know their fields

Unknown = dict[str, Any]
movements = _get("/v5/movements", list[Unknown], "SMOU's movements", Needs.SIGN_IN)
vehicle_cards = _get("/v5/veCards", list[Unknown], "SMOU's vehicle cards", Needs.SIGN_IN)
incident_subjects = _get(
    "/v5/incidences/subjects", list[Unknown], "SMOU's incident subjects", Needs.SIGN_IN
)

# Bicing's answers, passed on by SMOU. Unlike Bicing, it needs no API key for them.

keys = _get("/v5/pbscproxy/keys", list[Key], "the Bicing keys", Needs.SIGN_IN)
subscriptions = _get(
    "/v5/pbscproxy/subscriptions", list[Subscription], "the Bicing subscriptions", Needs.SIGN_IN
)
ride_stats = _get("/v5/pbscproxy/stats", RideStats, "the Bicing ride statistics", Needs.SIGN_IN)


# Routes with something in their address

type ServiceName = Literal["agilpark", "apparkb", "endolla"]


class _ServicePath(BaseModel):
    name: Literal["agilpark", "apparkb", "endolla"]


class _ServiceQuery(BaseModel):
    service_id: NonNegativeInt


def _of_user[T](
    path: str, type_: type[T], source: str, base: str = f"{_V5_URL}/users"
) -> Callable[[Session], Request[T]]:
    """Describe a route whose address holds the user ID, which stays out of errors."""
    read = parser(type_, source)
    return lambda session: Request(
        f"{base}/{session.user_id}{path}",
        read,
        needs=Needs.SIGN_IN,
        label=f"{base}/{{id}}{path}",
    )


user = _of_user("", User, "SMOU's user")
payment_status = _of_user("/paymentStatus", PaymentStatus, "SMOU's payment status")
active_services = _of_user("/services", list[Service], "SMOU's active services")
legal = _of_user("/legal", Legal, "SMOU's accepted terms")
bsm_legal = _of_user("/legal/bsm", Legal, "SMOU's accepted terms")
bicing_link = _of_user("", BicingLink, "SMOU's Bicing link", f"{_BASE_URL}/bicing-api/bicing/info")

_parse_service_status = parser(ServiceStatus, "SMOU's service status")
_parse_condition = parser(ServiceCondition, "SMOU's service condition")
_parse_paid = parser(list[PaidSubscription], "SMOU's paid subscriptions")


def service_status(service: ServiceName) -> Request[ServiceStatus]:
    name = _ServicePath(name=service).name
    path = "agilPark" if name == "agilpark" else name
    url = f"{_V5_URL}/services/{path}/status"
    return Request(url, _parse_service_status, needs=Needs.SIGN_IN)


def accepted_condition(session: Session, service_id: int) -> Request[ServiceCondition]:
    path = f"serviceConditions/service/{_ServiceQuery(service_id=service_id).service_id}"
    return Request(
        f"{_V5_URL}/users/{session.user_id}/{path}",
        _parse_condition,
        needs=Needs.SIGN_IN,
        label=f"{_V5_URL}/users/{{id}}/{path}",
    )


def paid_subscriptions(service_id: int) -> Request[list[PaidSubscription]]:
    query = _ServiceQuery(service_id=service_id)
    return Request(
        f"{_V5_URL}/subscriptions",
        _parse_paid,
        needs=Needs.SIGN_IN,
        params={"serviceId": query.service_id},
    )
