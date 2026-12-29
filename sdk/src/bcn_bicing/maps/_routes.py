from pydantic import BaseModel

from .._http import Request, parser
from .models import AmbiciStation, BicingStation, StationAvailability

_BASE_URL = "https://api.bsmsa.eu/ext/srvl/bsm/smou/maps"
_LAYERS_URL = f"{_BASE_URL}/geoserver/maas/ows"


class _BicingLayer(BaseModel):
    features: list[BicingStation]


class _AmbiciLayer(BaseModel):
    features: list[AmbiciStation]


_parse_bicing = parser(_BicingLayer, "the Bicing map layer", personal=False)
_parse_ambici = parser(_AmbiciLayer, "the AMBici map layer", personal=False)


def _layer(name: str) -> dict[str, str]:
    return {
        "service": "WFS",
        "version": "1.0.0",
        "request": "GetFeature",
        "typeName": f"maas:{name}",
        "outputFormat": "application/json",
    }


STATION_AVAILABILITY = Request(
    f"{_BASE_URL}/api-pois/bicing/stations/availability",
    parser(list[StationAvailability], "the app's stations", personal=False),
)
BICING_STATIONS = Request(
    _LAYERS_URL, lambda body: _parse_bicing(body).features, params=_layer("POI_BICING_V1")
)
AMBICI_STATIONS = Request(
    _LAYERS_URL, lambda body: _parse_ambici(body).features, params=_layer("POI_AMBICI_V1")
)
