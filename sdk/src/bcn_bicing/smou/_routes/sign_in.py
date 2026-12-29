"""Signing in to SMOU, which gives the session that Bicing accepts too."""

from base64 import b64encode
from datetime import UTC, datetime, timedelta
from typing import Literal

import httpx
from pydantic import BaseModel, ConfigDict, Field, SecretStr

from ..._http import Request, error_body, parser
from ..._model import Secret
from ...session import Session
from ._common import V5_URL

# We sign in as SMOU's website. Its secret is public: it is written in the site's JavaScript.
_CLIENT_ID = "web"
_SIGN_IN_HEADERS = {
    "Authorization": f"Basic {b64encode(b'web:secret').decode()}",
    "x-app-version": "zu_smou-6.0.0",
}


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
    expires_in: int = Field(ge=0, le=10 * 365 * 24 * 3600)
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
        f"{V5_URL}/oauth/token",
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
        f"{V5_URL}/oauth/token",
        read,
        method="POST",
        headers=_SIGN_IN_HEADERS,
        form=grant.model_dump() | {"refresh_token": grant.refresh_token.get_secret_value()},
        is_refusal=_is_refresh_refusal,
    )
