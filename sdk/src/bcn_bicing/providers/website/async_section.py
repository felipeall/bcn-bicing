from ...core.section import AsyncSection
from .models import Station
from .routes import stations


class AsyncWebsite(AsyncSection):
    """Bicing's website."""

    async def stations(self) -> list[Station]:
        """Return every station, as the website's map shows it.

        **Needs:** nothing.
        """
        return await self._http.send(stations.stations())
