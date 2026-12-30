from ...core.client import ProviderClient
from .models import Station
from .routes import stations


class WebsiteClient(ProviderClient):
    """Bicing's website."""

    def stations(self) -> list[Station]:
        """Return every station, as the website's map shows it.

        **Needs:** nothing.
        """
        return self._http.send(stations.stations())
