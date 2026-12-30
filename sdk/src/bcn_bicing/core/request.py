"""One call to a provider, as data: the address, what it needs, and what comes back.

Both clients send the same requests, so a route is described only once.
"""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field, replace
from typing import Any, cast
from urllib.parse import quote

import httpx

from ..errors import BicingAuthError, BicingUnavailableError
from .answer import read_json
from .credentials import Credentials, Needs


@dataclass(frozen=True)
class Request[T]:
    # Can have gaps, such as "/trips/{trip_id}". ``path`` fills them, except for "{user_id}",
    # which comes from the session.
    url: str
    answer: type[T]
    needs: Needs = Needs.NOTHING
    method: str = "GET"
    path: Mapping[str, Any] = field(default_factory=dict, repr=False)
    params: Mapping[str, Any] | None = None
    # These three can hold passwords and tokens, so they stay out of the repr.
    headers: Mapping[str, str] = field(default_factory=dict, repr=False)
    form: Mapping[str, Any] | None = field(default=None, repr=False)
    json: Mapping[str, Any] | None = field(default=None, repr=False)
    # Where the answer is inside the JSON, such as ("data", "stations").
    inside: tuple[str, ...] = ()
    # The statuses and error codes that mean the caller's credentials were refused. Routes that
    # need nothing have none: there, a 403 means that we are blocked.
    refusals: frozenset[int | str] | None = None
    convert: Callable[[Any], Any] | None = field(default=None, repr=False)

    def then[U](self, convert: Callable[[T], U]) -> "Request[U]":
        """Return the same request, with its answer turned into something else."""
        return cast("Request[U]", replace(self, convert=convert))

    @property
    def personal(self) -> bool:
        """Whether the request or its answer is about a person, so errors must not show it."""
        return self.needs is not Needs.NOTHING or self.form is not None

    @property
    def name(self) -> str:
        """The address for errors. A personal one keeps its gaps, which hide what fills them."""
        return self.url if self.personal else _fill(self.url, self.path)

    def options(self, credentials: Credentials) -> dict[str, Any]:
        """Return what httpx needs. Raises BicingAuthError if the caller has not given enough."""
        headers = {**self.headers, **credentials.headers(self.needs)}
        path = dict(self.path)
        if "{user_id}" in self.url:
            path["user_id"] = credentials.signed_in().user_id
        return {
            "method": self.method,
            "url": _fill(self.url, path),
            "params": self.params,
            "headers": headers,
            "data": self.form,
            "json": self.json,
        }

    def parse(self, body: bytes) -> T:
        found = read_json(body, self.answer, self.inside, address=self.name, personal=self.personal)
        return cast(T, self.convert(found) if self.convert else found)

    def read(self, response: httpx.Response) -> T:
        code = "" if response.is_success else _error_code(response)
        problem = f"{self.name} answered {response.status_code}{f' ({code})' if code else ''}"
        # SMOU answers 206 with an empty list when one of its own systems fails, so taking it
        # as a success would report "nothing" where there is something.
        if response.status_code == 206:
            raise BicingUnavailableError(f"{problem}: the data is incomplete", status_code=206)
        if response.is_success:
            return self.parse(response.content)
        refusals = self.refusals
        if refusals is None:
            refusals = frozenset() if self.needs is Needs.NOTHING else frozenset({401, 403})
        if response.status_code in refusals or code in refusals:
            raise BicingAuthError(problem, status_code=response.status_code)
        raise BicingUnavailableError(problem, status_code=response.status_code)

    def unreachable(self, error: httpx.HTTPError) -> BicingUnavailableError:
        # Timeouts often have an empty message, so name the error type too.
        problem = BicingUnavailableError(
            f"Could not fetch {self.name}: {type(error).__name__}: {error}"
        )
        # httpx's error holds the request, with any password, token or key in it.
        if not self.personal:
            problem.__cause__ = error
        return problem


def _fill(url: str, path: Mapping[str, Any]) -> str:
    return url.format(**{key: quote(str(value), safe="") for key, value in path.items()})


def _error_code(response: httpx.Response) -> str:
    """Return only the error's code, because the rest could hold personal data."""
    try:
        body = response.json()
    except ValueError:
        return ""
    if not isinstance(body, dict):
        return ""
    return ": ".join(str(body[key])[:200] for key in ("errorCode", "code") if body.get(key))
