"""Signing in to SMOU, which gives the session that Bicing accepts too."""

from base64 import b64encode
from typing import Any

from pydantic import SecretStr

from ...._core.request import Request
from ....session import Session
from .._answers import Token
from .._inputs import PasswordGrant, RefreshGrant
from ._base import V5

# We sign in as SMOU's website. Its secret is public: it is written in the site's JavaScript.
_CLIENT_ID = "web"
_HEADERS = {
    "Authorization": f"Basic {b64encode(b'web:secret').decode()}",
    "x-app-version": "zu_smou-6.0.0",
}


def sign_in(email: str, password: str) -> Request[Session]:
    grant = PasswordGrant(username=email, password=SecretStr(password))
    # A wrong password is a 404 with this code. Other 404s could be a route that moved, and a
    # 401 is about the website's secret, not the person's password.
    return _token("password", grant.form(), refusal="error_201").then(Token.session)


def refresh(refresh_token: str) -> Request[Session]:
    grant = RefreshGrant(refresh_token=SecretStr(refresh_token))
    # A bad refresh token is a 500 with this code.
    return _token("refresh_token", grant.form(), refusal="error_501").then(
        lambda token: token.session(refresh_token)
    )


def _token(grant_type: str, form: dict[str, Any], *, refusal: str) -> Request[Token]:
    return Request(
        V5 + "/oauth/token",
        Token,
        method="POST",
        headers=_HEADERS,
        form={"grant_type": grant_type, "client_id": _CLIENT_ID, **form},
        refusals=frozenset({400, 403, refusal}),
    )
