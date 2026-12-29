"""Sends requests and checks the answers. Knows nothing about any particular route.

Each route is described once, as a :class:`Request`, and both the sync and async clients send it.
"""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from enum import Enum
from http.cookiejar import CookieJar, DefaultCookiePolicy
from typing import Any

import httpx
from pydantic import ConfigDict, TypeAdapter, ValidationError

from ._model import Secret
from .errors import BicingAuthError, BicingDataError, BicingUnavailableError
from .session import Session

DEFAULT_TIMEOUT = 10.0

_api_key = TypeAdapter(Secret, config=ConfigDict(hide_input_in_errors=True))


class Needs(Enum):
    """What a route needs from the caller. Nothing else decides which credentials are sent."""

    NOTHING = "nothing"
    SIGN_IN = "sign-in"
    API_KEY = "sign-in and the API key"


class Credentials:
    """What a client was given, and the only place that adds it to a request."""

    def __init__(self, api_key: str | None, session: Session | None) -> None:
        # A key read from a file often ends with a line break.
        self._api_key = _api_key.validate_python(api_key.strip()) if api_key else None
        self.session = session

    def signed_in(self) -> Session:
        if self.session is None:
            raise BicingAuthError("Not signed in: call sign_in first")
        return self.session

    def refresh_token(self) -> str:
        token = self.signed_in().refresh_token
        if not token:
            raise BicingAuthError("This session cannot be refreshed: call sign_in again")
        return token

    def headers(self, needs: Needs) -> dict[str, str]:
        if needs is Needs.NOTHING:
            return {}
        headers = {"Authorization": f"Bearer {self.signed_in().access_token}"}
        if needs is Needs.API_KEY:
            if not self._api_key:
                raise BicingAuthError("This needs Bicing's API key: pass api_key to the client")
            headers["x-api-key"] = self._api_key
        return headers


@dataclass(frozen=True)
class Request[T]:
    """One call to an upstream route, and how to read its answer."""

    url: str
    parse: Callable[[bytes], T]
    needs: Needs = Needs.NOTHING
    method: str = "GET"
    params: Mapping[str, Any] | None = None
    # These three can hold passwords and tokens, so they stay out of the repr.
    headers: Mapping[str, str] | None = field(default=None, repr=False)
    form: Mapping[str, Any] | None = field(default=None, repr=False)
    json: Mapping[str, Any] | None = field(default=None, repr=False)
    # Whether an error answer means that the caller's credentials were refused. By default, a 401
    # or 403 from a route that needs credentials. Anywhere else, a 403 means that we are blocked.
    is_refusal: Callable[[httpx.Response], bool] | None = None
    # Stands for the address in errors, when the address itself holds something personal.
    label: str = ""

    @property
    def name(self) -> str:
        return self.label or self.url

    def options(self, credentials: Mapping[str, str]) -> dict[str, Any]:
        return {
            "method": self.method,
            "url": self.url,
            "params": self.params,
            "headers": {**(self.headers or {}), **credentials},
            "data": self.form,
            "json": self.json,
        }

    def read(self, response: httpx.Response) -> T:
        problem = f"{self.name} answered {response.status_code}{_reason(response)}"
        # SMOU answers 206 with an empty list when one of its own systems fails, so taking it
        # as a success would report "nothing" where there is something.
        if response.status_code == 206:
            raise BicingUnavailableError(f"{problem}: the data is incomplete", status_code=206)
        if response.is_success:
            return self.parse(response.content)
        if self._refused(response):
            raise BicingAuthError(problem, status_code=response.status_code)
        raise BicingUnavailableError(problem, status_code=response.status_code)

    def unreachable(self, error: httpx.HTTPError) -> BicingUnavailableError:
        # Timeouts often have an empty message, so name the error type too.
        problem = BicingUnavailableError(
            f"Could not fetch {self.name}: {type(error).__name__}: {error}"
        )
        # httpx's error holds the request, with any password, token or key in it.
        if self.needs is Needs.NOTHING and self.form is None:
            problem.__cause__ = error
        return problem

    def _refused(self, response: httpx.Response) -> bool:
        if self.is_refusal:
            return self.is_refusal(response)
        return self.needs is not Needs.NOTHING and response.status_code in {401, 403}


def _no_cookies() -> CookieJar:
    """Account routes share a host with public ones, which would get their cookies too."""
    return CookieJar(DefaultCookiePolicy(allowed_domains=[]))


class SyncHttp:
    """Sends requests for the sync client and its sections."""

    def __init__(self, credentials: Credentials, *, timeout: float) -> None:
        self.credentials = credentials
        self._http = httpx.Client(timeout=timeout, cookies=_no_cookies())

    def close(self) -> None:
        self._http.close()

    def send[T](self, request: Request[T]) -> T:
        options = request.options(self.credentials.headers(request.needs))
        try:
            response = self._http.request(**options)
        except httpx.HTTPError as error:
            problem = request.unreachable(error)
        else:
            return request.read(response)
        raise problem


class AsyncHttp:
    """Sends requests for the async client and its sections."""

    def __init__(self, credentials: Credentials, *, timeout: float) -> None:
        self.credentials = credentials
        self._http = httpx.AsyncClient(timeout=timeout, cookies=_no_cookies())

    async def aclose(self) -> None:
        await self._http.aclose()

    async def send[T](self, request: Request[T]) -> T:
        options = request.options(self.credentials.headers(request.needs))
        try:
            response = await self._http.request(**options)
        except httpx.HTTPError as error:
            problem = request.unreachable(error)
        else:
            return request.read(response)
        raise problem


def parser[T](type_: type[T], source: str, *, personal: bool = True) -> Callable[[bytes], T]:
    """Return a function that reads JSON as the given type, or raises BicingDataError.

    The error for personal data says where the problem is, but not the value.
    """
    adapter = TypeAdapter(type_)

    def parse(body: bytes) -> T:
        try:
            return adapter.validate_json(body)
        except ValidationError as error:
            if not personal:
                raise BicingDataError(f"Unexpected data in {source}: {error}") from error
            found = error.errors(include_url=False, include_input=False)
        # Raised out here so that it does not keep Pydantic's error, which holds the values.
        problems = "; ".join(
            f"{'.'.join(map(str, e['loc'])) or 'body'}: {e['msg']}" for e in found[:5]
        )
        more = f"; and {len(found) - 5} more" if len(found) > 5 else ""
        raise BicingDataError(f"Unexpected data in {source}: {problems}{more}")

    return parse


def error_body(response: httpx.Response) -> dict[str, Any]:
    try:
        body = response.json()
    except ValueError:
        return {}
    return body if isinstance(body, dict) else {}


def _reason(response: httpx.Response) -> str:
    """Only the error code, because the rest could hold personal data."""
    if response.is_success:
        return ""
    body = error_body(response)
    parts = [str(body[key])[:200] for key in ("errorCode", "code") if body.get(key)]
    return f" ({': '.join(parts)})" if parts else ""
