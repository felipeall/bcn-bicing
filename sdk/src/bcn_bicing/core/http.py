"""Sends requests. Knows nothing about any particular route."""

from collections.abc import Callable
from http.cookiejar import CookieJar, DefaultCookiePolicy
from urllib.request import getproxies

import httpx

from .credentials import Credentials
from .request import Request

DEFAULT_TIMEOUT = 10.0


def _no_cookies() -> CookieJar:
    """Account routes share a host with public ones, which would get their cookies too."""
    return CookieJar(DefaultCookiePolicy(allowed_domains=[]))


def _open[C, T](client: Callable[..., C], transport: Callable[..., T], timeout: float) -> C:
    options = {"timeout": timeout, "cookies": _no_cookies()}
    try:
        return client(**options)
    except httpx.InvalidURL:
        # httpx fails on some IPv6 entries in NO_PROXY, such as [::1] and fd00::/8. So we read the
        # proxy settings here, without the entries that are IPv6. Bicing's addresses are names.
        return client(**options, trust_env=False, mounts=_proxies(transport))


def _proxies[T](transport: Callable[..., T]) -> dict[str, T | None]:
    found = getproxies()
    direct = [entry.strip() for entry in found.get("no", "").split(",")]
    if "*" in direct:
        return {}
    # What httpx still reads from the environment here is where to find certificates.
    verify = httpx.create_ssl_context()
    mounts: dict[str, T | None] = {f"all://*{e}": None for e in direct if e and ":" not in e}
    for scheme in ("http", "https", "all"):
        if address := found.get(scheme):
            proxy = address if "://" in address else f"http://{address}"
            mounts[f"{scheme}://"] = transport(proxy=proxy, verify=verify)
    return mounts


class SyncHttp:
    """Sends requests for the sync clients."""

    def __init__(self, credentials: Credentials, *, timeout: float) -> None:
        self.credentials = credentials
        self._http = _open(httpx.Client, httpx.HTTPTransport, timeout)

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
    """Sends requests for the async clients."""

    def __init__(self, credentials: Credentials, *, timeout: float) -> None:
        self.credentials = credentials
        self._http = _open(httpx.AsyncClient, httpx.AsyncHTTPTransport, timeout)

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
