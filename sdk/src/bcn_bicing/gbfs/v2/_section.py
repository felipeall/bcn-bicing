from typing import Any

from ..._core.section import Section
from .._inputs import Language
from ..models import FeedLink, Version
from . import _routes
from .models import PricingPlan, StationInformation, StationStatus, SystemInformation, VehicleType


class GbfsV2(Section):
    """GBFS 2.3. It adds altitude and a status for each station."""

    def feeds(self, *, language: Language = "en") -> list[FeedLink]:
        """Return the feeds this version offers.

        **Needs:** nothing.
        """
        return self._http.send(_routes.feeds(language))

    def versions(self) -> list[Version]:
        """Return the GBFS versions that Bicing offers.

        **Needs:** nothing.
        """
        return self._http.send(_routes.versions())

    def station_information(self, *, language: Language = "en") -> list[StationInformation]:
        """Return where every station is.

        **Needs:** nothing.
        """
        return self._http.send(_routes.station_information(language))

    def station_status(self, *, language: Language = "en") -> list[StationStatus]:
        """Return what is at every station now.

        **Needs:** nothing.
        """
        return self._http.send(_routes.station_status(language))

    def vehicle_types(self, *, language: Language = "en") -> list[VehicleType]:
        """Return the types of bike.

        **Needs:** nothing.
        """
        return self._http.send(_routes.vehicle_types(language))

    def system_information(self, *, language: Language = "en") -> SystemInformation:
        """Return facts about Bicing itself.

        **Needs:** nothing.
        """
        return self._http.send(_routes.system_information(language))

    def pricing_plans(self, *, language: Language = "en") -> list[PricingPlan]:
        """Return what each plan costs.

        **Needs:** nothing.
        """
        return self._http.send(_routes.pricing_plans(language))

    def regions(self, *, language: Language = "en") -> list[dict[str, Any]]:
        """Return the regions. Always empty when we looked.

        **Needs:** nothing.
        """
        return self._http.send(_routes.regions(language))

    def geofencing_zones(self, *, language: Language = "en") -> dict[str, Any]:
        """Return the zones with special rules. Always empty when we looked.

        **Needs:** nothing.
        """
        return self._http.send(_routes.geofencing_zones(language))
