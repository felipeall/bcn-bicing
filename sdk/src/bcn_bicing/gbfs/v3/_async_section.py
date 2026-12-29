from typing import Any

from ..._section import AsyncSection
from ..models import FeedLink, Version
from . import _routes
from .models import PricingPlan, StationInformation, StationStatus, SystemInformation, VehicleType


class AsyncGbfsV3(AsyncSection):
    """GBFS 3.0, the newest version. Text comes in every language at once."""

    async def feeds(self) -> list[FeedLink]:
        """Return the feeds this version offers.

        **Needs:** nothing.
        """
        return await self._http.send(_routes.FEEDS)

    async def versions(self) -> list[Version]:
        """Return the GBFS versions that Bicing offers.

        **Needs:** nothing.
        """
        return await self._http.send(_routes.VERSIONS)

    async def station_information(self) -> list[StationInformation]:
        """Return where every station is.

        **Needs:** nothing.
        """
        return await self._http.send(_routes.STATION_INFORMATION)

    async def station_status(self) -> list[StationStatus]:
        """Return what is at every station now.

        **Needs:** nothing.
        """
        return await self._http.send(_routes.STATION_STATUS)

    async def vehicle_types(self) -> list[VehicleType]:
        """Return the types of bike.

        **Needs:** nothing.
        """
        return await self._http.send(_routes.VEHICLE_TYPES)

    async def system_information(self) -> SystemInformation:
        """Return facts about Bicing itself.

        **Needs:** nothing.
        """
        return await self._http.send(_routes.SYSTEM_INFORMATION)

    async def pricing_plans(self) -> list[PricingPlan]:
        """Return what each plan costs.

        **Needs:** nothing.
        """
        return await self._http.send(_routes.PRICING_PLANS)

    async def regions(self) -> list[dict[str, Any]]:
        """Return the regions. Always empty when we looked.

        **Needs:** nothing.
        """
        return await self._http.send(_routes.REGIONS)

    async def geofencing_zones(self) -> dict[str, Any]:
        """Return the zones with special rules. Always empty when we looked.

        **Needs:** nothing.
        """
        return await self._http.send(_routes.GEOFENCING_ZONES)
