import binascii
from base64 import b64decode
from typing import Annotated

from fastapi import Depends, Request
from fastapi.requests import HTTPConnection
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.security.utils import get_authorization_scheme_param

from app.account import AccessTokens, Account
from app.core.config import Settings
from app.stations import StationService
from app.upstream import Upstream


class UTF8Basic(HTTPBasic):
    """FastAPI's version refuses passwords with characters outside ASCII, such as "ñ"."""

    async def __call__(self, request: HTTPConnection) -> HTTPBasicCredentials:  # type: ignore[override]
        scheme, param = get_authorization_scheme_param(request.headers.get("Authorization"))
        try:
            email, separator, password = b64decode(param).decode().partition(":")
        except (binascii.Error, ValueError):
            raise self.make_not_authenticated_error() from None
        if scheme.lower() != "basic" or not separator:
            raise self.make_not_authenticated_error()
        return HTTPBasicCredentials(username=email.strip(), password=password)


basic = UTF8Basic(scheme_name="SMOU", description="Your SMOU email and password.")


def get_station_service(request: Request) -> StationService:
    service: StationService = request.app.state.station_service
    return service


def get_settings(request: Request) -> Settings:
    settings: Settings = request.app.state.settings
    return settings


StationServiceDep = Annotated[StationService, Depends(get_station_service)]
SettingsDep = Annotated[Settings, Depends(get_settings)]


def get_upstream(request: Request, settings: SettingsDep) -> Upstream:
    return Upstream(request.app.state.http, settings)


UpstreamDep = Annotated[Upstream, Depends(get_upstream)]


def get_account(
    request: Request,
    credentials: Annotated[HTTPBasicCredentials, Depends(basic)],
    upstream: UpstreamDep,
) -> Account:
    tokens: AccessTokens = request.app.state.access_tokens
    return Account(upstream, tokens, credentials.username, credentials.password)


AccountDep = Annotated[Account, Depends(get_account)]
