"""Every route of SMOU, the city's app that Bicing accounts belong to."""

from base64 import b64encode
from datetime import UTC, datetime, timedelta
from typing import Literal

import httpx
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, SecretStr

from ._http import Request, error_body, parser
from .account import (
    Bookmark,
    Key,
    PaymentCard,
    PaymentStatus,
    PrivateVehicle,
    RideStats,
    Secret,
    ServicesStatus,
    Session,
    Subscription,
    Ticket,
    User,
)
from .models import Prediction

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


# Account reads

_parse_user = parser(User, "SMOU's user")
_parse_services_status = parser(ServicesStatus, "SMOU's service status")
_parse_payment_status = parser(PaymentStatus, "SMOU's payment status")
_parse_tickets = parser(list[Ticket], "SMOU's tickets")
_parse_vehicles = parser(list[PrivateVehicle], "SMOU's vehicles")
_parse_payment_cards = parser(list[PaymentCard], "SMOU's payment cards")
_parse_bookmarks = parser(list[Bookmark], "SMOU's bookmarks")
_parse_keys = parser(list[Key], "the Bicing keys")
_parse_subscriptions = parser(list[Subscription], "the Bicing subscriptions")
_parse_stats = parser(RideStats, "the Bicing ride statistics")


def _headers(session: Session) -> dict[str, str]:
    return {"Authorization": f"Bearer {session.access_token}"}


def user(session: Session) -> Request[User]:
    url = f"{_V5_URL}/users/{session.user_id}"
    label = f"{_V5_URL}/users/{{id}}"
    return Request(url, _parse_user, headers=_headers(session), label=label)


def services_status(session: Session) -> Request[ServicesStatus]:
    url = f"{_V5_URL}/services/all/status"
    return Request(url, _parse_services_status, headers=_headers(session))


def payment_status(session: Session) -> Request[PaymentStatus]:
    url = f"{_V5_URL}/users/{session.user_id}/paymentStatus"
    label = f"{_V5_URL}/users/{{id}}/paymentStatus"
    return Request(url, _parse_payment_status, headers=_headers(session), label=label)


def tickets(session: Session) -> Request[list[Ticket]]:
    return Request(f"{_V5_URL}/tickets", _parse_tickets, headers=_headers(session))


def vehicles(session: Session) -> Request[list[PrivateVehicle]]:
    return Request(f"{_V5_URL}/vehicles", _parse_vehicles, headers=_headers(session))


def payment_cards(session: Session) -> Request[list[PaymentCard]]:
    url = f"{_BASE_URL}/payments-api/creditcards"
    return Request(url, _parse_payment_cards, headers=_headers(session))


def bookmarks(session: Session) -> Request[list[Bookmark]]:
    url = f"{_BASE_URL}/bookmarks-api/bookmarks"
    return Request(url, _parse_bookmarks, headers=_headers(session))


# These three pass Bicing's answers on unchanged. Unlike Bicing, SMOU needs no API key for them.


def keys(session: Session) -> Request[list[Key]]:
    return Request(f"{_V5_URL}/pbscproxy/keys", _parse_keys, headers=_headers(session))


def subscriptions(session: Session) -> Request[list[Subscription]]:
    url = f"{_V5_URL}/pbscproxy/subscriptions"
    return Request(url, _parse_subscriptions, headers=_headers(session))


def ride_stats(session: Session) -> Request[RideStats]:
    return Request(f"{_V5_URL}/pbscproxy/stats", _parse_stats, headers=_headers(session))
