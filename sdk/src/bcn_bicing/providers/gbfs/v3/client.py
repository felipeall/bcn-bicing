from typing import Any

from ....core.client import ProviderClient
from ..models import FeedLink, Version
from .models import PricingPlan, StationInformation, StationStatus, SystemInformation, VehicleType
from .routes import stations, system


class GbfsV3Client(ProviderClient):
    """GBFS 3.0, the newest version. Text comes in every language at once."""

    def feeds(self) -> list[FeedLink]:
        """Return the feeds this version offers.

        **Needs:** nothing.
        """
        return self._http.send(system.feeds())

    def versions(self) -> list[Version]:
        """Return the GBFS versions that Bicing offers.

        **Needs:** nothing.
        """
        return self._http.send(system.versions())

    def station_information(self) -> list[StationInformation]:
        """Return where every station is.

        **Needs:** nothing.
        """
        return self._http.send(stations.station_information())

    def station_status(self) -> list[StationStatus]:
        """Return what is at every station now.

        **Needs:** nothing.
        """
        return self._http.send(stations.station_status())

    def vehicle_types(self) -> list[VehicleType]:
        """Return the types of bike.

        **Needs:** nothing.
        """
        return self._http.send(stations.vehicle_types())

    def system_information(self) -> SystemInformation:
        """Return facts about Bicing itself.

        **Needs:** nothing.
        """
        return self._http.send(system.system_information())

    def pricing_plans(self) -> list[PricingPlan]:
        """Return what each plan costs.

        **Needs:** nothing.
        """
        return self._http.send(system.pricing_plans())

    def regions(self) -> list[dict[str, Any]]:
        """Return the regions. Always empty when we looked.

        **Needs:** nothing.
        """
        return self._http.send(system.regions())

    def geofencing_zones(self) -> dict[str, Any]:
        """Return the zones with special rules. Always empty when we looked.

        **Needs:** nothing.
        """
        return self._http.send(system.geofencing_zones())
