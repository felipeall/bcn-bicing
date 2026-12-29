from .._core.request import Request
from .models import AmbiciStation, BicingStation, StationAvailability

_URL = "https://api.bsmsa.eu/ext/srvl/bsm/smou/maps"


def station_availability() -> Request[list[StationAvailability]]:
    return Request(_URL + "/api-pois/bicing/stations/availability", list[StationAvailability])


def bicing_stations() -> Request[list[BicingStation]]:
    return _layer("POI_BICING_V1", list[BicingStation])


def ambici_stations() -> Request[list[AmbiciStation]]:
    return _layer("POI_AMBICI_V1", list[AmbiciStation])


def _layer[T](name: str, answer: type[T]) -> Request[T]:
    params = {
        "service": "WFS",
        "version": "1.0.0",
        "request": "GetFeature",
        "typeName": f"maas:{name}",
        "outputFormat": "application/json",
    }
    return Request(_URL + "/geoserver/maas/ows", answer, params=params, inside=("features",))
