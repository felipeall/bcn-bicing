from typing import Any

from ..._core.section import AsyncSection
from .._inputs import Language
from ..models import FeedLink
from ..v2.models import SystemInformation
from . import _routes
from .models import PricingPlan, StationInformation, StationStatus


class AsyncGbfsV1(AsyncSection):
    """GBFS 1.1, the oldest version."""

    async def feeds(self, *, language: Language = "en") -> list[FeedLink]:
        """Return the feeds this version offers.

        **Needs:** nothing.
        """
        return await self._http.send(_routes.feeds(language))

    async def station_information(self, *, language: Language = "en") -> list[StationInformation]:
        """Return where every station is.

        **Needs:** nothing.
        """
        return await self._http.send(_routes.station_information(language))

    async def station_status(self, *, language: Language = "en") -> list[StationStatus]:
        """Return what is at every station now.

        **Needs:** nothing.
        """
        return await self._http.send(_routes.station_status(language))

    async def system_information(self, *, language: Language = "en") -> SystemInformation:
        """Return facts about Bicing itself.

        **Needs:** nothing.
        """
        return await self._http.send(_routes.system_information(language))

    async def pricing_plans(self, *, language: Language = "en") -> list[PricingPlan]:
        """Return what each plan costs.

        **Needs:** nothing.
        """
        return await self._http.send(_routes.pricing_plans(language))

    async def regions(self, *, language: Language = "en") -> list[dict[str, Any]]:
        """Return the regions. Always empty when we looked.

        **Needs:** nothing.
        """
        return await self._http.send(_routes.regions(language))
