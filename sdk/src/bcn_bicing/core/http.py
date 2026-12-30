"""Sends requests. Knows nothing about any particular route."""

from http.cookiejar import CookieJar, DefaultCookiePolicy

import httpx

from .credentials import Credentials
from .request import Request

DEFAULT_TIMEOUT = 10.0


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
        options = request.options(self.credentials)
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
        options = request.options(self.credentials)
        try:
            response = await self._http.request(**options)
        except httpx.HTTPError as error:
            problem = request.unreachable(error)
        else:
            return request.read(response)
        raise problem
