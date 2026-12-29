"""Sends requests and checks the answers. Knows nothing about any particular route.

Each route is described once, as a :class:`Request`, and both the sync and async clients send it.
"""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from types import TracebackType
from typing import Any, Self

import httpx
from pydantic import TypeAdapter, ValidationError

from .errors import BicingAuthError, BicingDataError, BicingUnavailableError

DEFAULT_TIMEOUT = 10.0


@dataclass(frozen=True)
class Request[T]:
    """One call to an upstream route, and how to read its answer."""

    url: str
    parse: Callable[[bytes], T]
    method: str = "GET"
    params: Mapping[str, Any] | None = None
    # These three can hold passwords and tokens, so they stay out of the repr.
    headers: Mapping[str, str] | None = field(default=None, repr=False)
    form: Mapping[str, Any] | None = field(default=None, repr=False)
    json: Mapping[str, Any] | None = field(default=None, repr=False)
    # Whether an error answer means that the caller's credentials were refused.
    is_refusal: Callable[[httpx.Response], bool] = lambda response: (
        response.status_code in {401, 403}
    )
    # Stands for the address in errors, when the address itself holds something personal.
    label: str = ""

    @property
    def name(self) -> str:
        return self.label or self.url

    def options(self) -> dict[str, Any]:
        return {
            "method": self.method,
            "url": self.url,
            "params": self.params,
            "headers": self.headers,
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
        # Without credentials there is nothing to refuse: a 403 then means that we are blocked.
        if self.headers and self.is_refusal(response):
            raise BicingAuthError(problem, status_code=response.status_code)
        raise BicingUnavailableError(problem, status_code=response.status_code)


class SyncHttp:
    """What the sync clients share."""

    def __init__(self, *, timeout: float = DEFAULT_TIMEOUT) -> None:
        self._http = httpx.Client(timeout=timeout)

    def close(self) -> None:
        self._http.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.close()

    def _send[T](self, request: Request[T]) -> T:
        try:
            response = self._http.request(**request.options())
        except httpx.HTTPError as error:
            raise _unreachable(request.name, error) from error
        return request.read(response)


class AsyncHttp:
    """What the async clients share."""

    def __init__(self, *, timeout: float = DEFAULT_TIMEOUT) -> None:
        self._http = httpx.AsyncClient(timeout=timeout)

    async def aclose(self) -> None:
        await self._http.aclose()

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        await self.aclose()

    async def _send[T](self, request: Request[T]) -> T:
        try:
            response = await self._http.request(**request.options())
        except httpx.HTTPError as error:
            raise _unreachable(request.name, error) from error
        return request.read(response)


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
            problems = "; ".join(
                f"{'.'.join(map(str, e['loc'])) or 'body'}: {e['msg']}" for e in found[:5]
            )
            more = f"; and {len(found) - 5} more" if len(found) > 5 else ""
            raise BicingDataError(f"Unexpected data in {source}: {problems}{more}") from None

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


def _unreachable(name: str, error: httpx.HTTPError) -> BicingUnavailableError:
    # Timeouts often have an empty message, so name the error type too.
    return BicingUnavailableError(f"Could not fetch {name}: {type(error).__name__}: {error}")
