from ...core.client import AsyncProviderClient
from .models import Station
from .routes import stations


class AsyncWebsiteClient(AsyncProviderClient):
    """Bicing's website."""

    async def stations(self) -> list[Station]:
        """Return every station, as the website's map shows it.

        **Needs:** nothing.
        """
        return await self._http.send(stations.stations())
