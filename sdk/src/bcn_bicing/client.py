from types import TracebackType
from typing import Self

from .core.credentials import Credentials
from .core.http import DEFAULT_TIMEOUT, AsyncHttp, SyncHttp
from .providers.bicing import AsyncBicingAccountClient, BicingAccountClient
from .providers.gbfs import AsyncGbfsClient, GbfsClient
from .providers.maps import AsyncMapsClient, MapsClient
from .providers.smou import AsyncSmouClient, SmouClient
from .providers.smou.routes import sign_in as _sign_in
from .providers.website import AsyncWebsiteClient, WebsiteClient
from .session import Session


class BicingClient:
    """Reads Bicing and SMOU, with one client inside for each provider.

    They are ``gbfs``, ``website``, ``maps``, ``smou`` and ``bicing``. Each returns its provider's
    own shape. Every method says what it needs, and raises BicingAuthError without it.

    Every call goes to the provider: nothing is cached, retried or refreshed on its own.
    """

    def __init__(
        self,
        *,
        api_key: str | None = None,
        session: Session | None = None,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        self._http = SyncHttp(Credentials(api_key, session), timeout=timeout)
        self.gbfs = GbfsClient(self._http)
        self.website = WebsiteClient(self._http)
        self.maps = MapsClient(self._http)
        self.smou = SmouClient(self._http)
        self.bicing = BicingAccountClient(self._http)

    @property
    def session(self) -> Session | None:
        """The session in use, which can be saved and passed to another client."""
        return self._http.credentials.session

    def sign_in(self, email: str, password: str) -> Session:
        """Sign in to SMOU, and use the new session from now on, for ``smou`` and ``bicing``.

        The email and password are not kept.

        **Needs:** nothing but the email and password.
        """
        session = self._http.send(_sign_in.sign_in(email, password))
        self._http.credentials.session = session
        return session

    def refresh_session(self) -> Session:
        """Replace the session with a new one, without the password.

        **Needs:** a session from an earlier sign-in.
        """
        token = self._http.credentials.refresh_token()
        session = self._http.send(_sign_in.refresh(token))
        self._http.credentials.session = session
        return session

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


class AsyncBicingClient:
    """The asyncio version of :class:`BicingClient`, with the same providers and methods."""

    def __init__(
        self,
        *,
        api_key: str | None = None,
        session: Session | None = None,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        self._http = AsyncHttp(Credentials(api_key, session), timeout=timeout)
        self.gbfs = AsyncGbfsClient(self._http)
        self.website = AsyncWebsiteClient(self._http)
        self.maps = AsyncMapsClient(self._http)
        self.smou = AsyncSmouClient(self._http)
        self.bicing = AsyncBicingAccountClient(self._http)

    @property
    def session(self) -> Session | None:
        """The session in use, which can be saved and passed to another client."""
        return self._http.credentials.session

    async def sign_in(self, email: str, password: str) -> Session:
        """Sign in to SMOU, and use the new session from now on, for ``smou`` and ``bicing``.

        The email and password are not kept.

        **Needs:** nothing but the email and password.
        """
        session = await self._http.send(_sign_in.sign_in(email, password))
        self._http.credentials.session = session
        return session

    async def refresh_session(self) -> Session:
        """Replace the session with a new one, without the password.

        **Needs:** a session from an earlier sign-in.
        """
        token = self._http.credentials.refresh_token()
        session = await self._http.send(_sign_in.refresh(token))
        self._http.credentials.session = session
        return session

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
