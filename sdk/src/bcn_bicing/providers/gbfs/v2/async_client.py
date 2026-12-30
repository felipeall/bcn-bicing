from typing import Any

from ....core.client import AsyncProviderClient
from ..inputs import Language
from ..models import FeedLink, Version
from .models import PricingPlan, StationInformation, StationStatus, SystemInformation, VehicleType
from .routes import stations, system


class AsyncGbfsV2Client(AsyncProviderClient):
    """GBFS 2.3. It adds altitude and a status for each station."""

    async def feeds(self, *, language: Language = "en") -> list[FeedLink]:
        """Return the feeds this version offers.

        **Needs:** nothing.
        """
        return await self._http.send(system.feeds(language))

    async def versions(self) -> list[Version]:
        """Return the GBFS versions that Bicing offers.

        **Needs:** nothing.
        """
        return await self._http.send(system.versions())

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

    async def vehicle_types(self, *, language: Language = "en") -> list[VehicleType]:
        """Return the types of bike.

        **Needs:** nothing.
        """
        return await self._http.send(stations.vehicle_types(language))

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

    async def geofencing_zones(self, *, language: Language = "en") -> dict[str, Any]:
        """Return the zones with special rules. Always empty when we looked.

        **Needs:** nothing.
        """
        return await self._http.send(system.geofencing_zones(language))
