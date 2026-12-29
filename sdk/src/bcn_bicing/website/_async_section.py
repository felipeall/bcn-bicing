from .._core.section import AsyncSection
from . import _routes
from .models import Station


class AsyncWebsite(AsyncSection):
    """Bicing's website."""

    async def stations(self) -> list[Station]:
        """Return every station, as the website's map shows it.

        **Needs:** nothing.
        """
        return await self._http.send(_routes.stations())
