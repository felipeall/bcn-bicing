from typing import Any

from ...._core.section import AsyncSection
from .._inputs import Language
from ..models import FeedLink
from ..v2.models import SystemInformation
from ._routes import stations, system
from .models import PricingPlan, StationInformation, StationStatus


class AsyncGbfsV1(AsyncSection):
    """GBFS 1.1, the oldest version."""

    async def feeds(self, *, language: Language = "en") -> list[FeedLink]:
        """Return the feeds this version offers.

        **Needs:** nothing.
        """
        return await self._http.send(system.feeds(language))

    async def station_information(self, *, language: Language = "en") -> list[StationInformation]:
        """Return where every station is.

        **Needs:** nothing.
        """
        return await self._http.send(stations.station_information(language))

    async def station_status(self, *, language: Language = "en") -> list[StationStatus]:
        """Return what is at every station now.

        **Needs:** nothing.
        """
        return await self._http.send(stations.station_status(language))

    async def system_information(self, *, language: Language = "en") -> SystemInformation:
        """Return facts about Bicing itself.

        **Needs:** nothing.
        """
        return await self._http.send(system.system_information(language))

    async def pricing_plans(self, *, language: Language = "en") -> list[PricingPlan]:
        """Return what each plan costs.

        **Needs:** nothing.
        """
        return await self._http.send(system.pricing_plans(language))

    async def regions(self, *, language: Language = "en") -> list[dict[str, Any]]:
        """Return the regions. Always empty when we looked.

        **Needs:** nothing.
        """
        return await self._http.send(system.regions(language))
