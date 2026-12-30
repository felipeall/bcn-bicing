"""What a route needs from the caller, and the only code that hands it over."""

from enum import Enum

from pydantic import ConfigDict, TypeAdapter

from ..errors import BicingAuthError
from ..session import Session
from .types import Secret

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
