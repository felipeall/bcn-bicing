"""The only module that talks to SMOU and Bicing. It never retries."""

from datetime import timedelta
from typing import Any

import httpx

from app.core.config import Settings
from app.models import Me

# We sign in as SMOU's website. Its secret is public: it is written in the site's JavaScript.
SMOU_CLIENT_ID = "web"
SMOU_CLIENT_SECRET = "secret"


class UpstreamError(Exception):
    """SMOU or Bicing refused the request or answered with something unexpected."""

    def __init__(self, message: str, status: int | None = None) -> None:
        super().__init__(message)
        self.status = status


class SignInRefused(UpstreamError):
    """SMOU did not accept the email and password."""


class UpstreamTimeout(UpstreamError):
    """No answer in time. The request may still have been carried out."""


class Upstream:
    def __init__(self, http: httpx.AsyncClient, settings: Settings) -> None:
        self._http = http
        self._settings = settings

    async def sign_in(self, email: str, password: str) -> tuple[str, timedelta]:
        """Returns SMOU's access token, which Bicing accepts too, and how long it lasts."""
        try:
            response = await self._send(
                "SMOU",
                "POST",
                f"{self._settings.SMOU_URL}/oauth/token",
                auth=(SMOU_CLIENT_ID, SMOU_CLIENT_SECRET),
                headers={"x-app-version": "zu_smou-6.0.0"},
                data={
                    "grant_type": "password",
                    "client_id": SMOU_CLIENT_ID,
                    "username": email,
                    "password": password,
                },
            )
        except UpstreamError as error:
            # 408 (timeout) and 429 (rate limit) say nothing about the email and password.
            if error.status and 400 <= error.status < 500 and error.status not in (408, 429):
                raise SignInRefused(str(error), error.status) from None
            raise
        body = _json_object("SMOU", response)
        access_token = body.get("access_token")
        if not isinstance(access_token, str) or not access_token:
            raise UpstreamError("SMOU's answer had no access token.")
        lifetime = body.get("expires_in")
        # An unknown lifetime counts as none, so the token is used once and not kept.
        return access_token, timedelta(seconds=lifetime if isinstance(lifetime, int) else 0)

    async def get_me(self, access_token: str) -> Me:
        response = await self._send(
            "Bicing",
            "GET",
            f"{self._settings.BICING_URL}/profile",
            headers={
                "Authorization": f"Bearer {access_token}",
                "x-api-key": self._settings.BICING_API_KEY.get_secret_value(),
                "x-deviceId": self._settings.DEVICE,
            },
        )
        body = _json_object("Bicing", response)
        return Me(
            can_reserve=_flag(body, "canReserve"),
            can_rent=_flag(body, "canRent"),
            can_rent_electrical=_flag(body, "canRentElectrical"),
        )

    async def _send(self, service: str, method: str, url: str, **options: Any) -> httpx.Response:
        try:
            response = await self._http.request(method, url, **options)
        except httpx.TimeoutException:
            raise UpstreamTimeout(f"{service} did not answer in time.") from None
        except httpx.HTTPError:
            raise UpstreamError(f"Could not reach {service}.") from None
        if not response.is_success:
            raise UpstreamError(
                f"{service} answered {response.status_code}{_reason(response)}.",
                response.status_code,
            )
        return response


def _json_object(service: str, response: httpx.Response) -> dict[str, Any]:
    try:
        body = response.json()
    except ValueError:
        body = None
    if not isinstance(body, dict):
        raise UpstreamError(f"{service} answered with something unexpected.")
    return body


def _reason(response: httpx.Response) -> str:
    """Only the error code and message, because the rest could hold personal data."""
    try:
        body = response.json()
    except ValueError:
        return ""
    if not isinstance(body, dict):
        return ""
    values = [body.get(key) for key in ("errorCode", "code", "message")]
    parts = [str(value)[:200] for value in values if value and isinstance(value, str | int)]
    return f" ({': '.join(parts)})" if parts else ""


def _flag(body: dict[str, Any], key: str) -> bool | None:
    value = body.get(key)
    return value if isinstance(value, bool) else None
