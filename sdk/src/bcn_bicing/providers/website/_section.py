from ..._core.section import Section
from ._routes import stations
from .models import Station


class Website(Section):
    """Bicing's website."""

    def stations(self) -> list[Station]:
        """Return every station, as the website's map shows it.

        **Needs:** nothing.
        """
        return self._http.send(stations.stations())
