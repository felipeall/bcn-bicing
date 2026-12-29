from ..._core.section import Section
from ._routes import ambici, bicing
from .models import AmbiciStation, BicingStation, StationAvailability


class Maps(Section):
    """The maps in the SMOU app."""

    def station_availability(self) -> list[StationAvailability]:
        """Return what is at every station now, as the app shows it.

        **Needs:** nothing.
        """
        return self._http.send(bicing.station_availability())

    def bicing_stations(self) -> list[BicingStation]:
        """Return every Bicing station, with its altitude and status.

        **Needs:** nothing.
        """
        return self._http.send(bicing.bicing_stations())

    def ambici_stations(self) -> list[AmbiciStation]:
        """Return every station of AMBici, the metropolitan bikes.

        **Needs:** nothing.
        """
        return self._http.send(ambici.ambici_stations())
