from typing import Any

from ....core.client import ProviderClient
from ..inputs import Language
from ..models import FeedLink
from ..v2.models import SystemInformation
from .models import PricingPlan, StationInformation, StationStatus
from .routes import stations, system


class GbfsV1Client(ProviderClient):
    """GBFS 1.1, the oldest version."""

    def feeds(self, *, language: Language = "en") -> list[FeedLink]:
        """Return the feeds this version offers.

        **Needs:** nothing.
        """
        return self._http.send(system.feeds(language))

    def station_information(self, *, language: Language = "en") -> list[StationInformation]:
        """Return where every station is.

        **Needs:** nothing.
        """
        return self._http.send(stations.station_information(language))

    def station_status(self, *, language: Language = "en") -> list[StationStatus]:
        """Return what is at every station now.

        **Needs:** nothing.
        """
        return self._http.send(stations.station_status(language))

    def system_information(self, *, language: Language = "en") -> SystemInformation:
        """Return facts about Bicing itself.

        **Needs:** nothing.
        """
        return self._http.send(system.system_information(language))

    def pricing_plans(self, *, language: Language = "en") -> list[PricingPlan]:
        """Return what each plan costs.

        **Needs:** nothing.
        """
        return self._http.send(system.pricing_plans(language))

    def regions(self, *, language: Language = "en") -> list[dict[str, Any]]:
        """Return the regions. Always empty when we looked.

        **Needs:** nothing.
        """
        return self._http.send(system.regions(language))
