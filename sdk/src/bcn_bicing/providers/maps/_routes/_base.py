"""Where the routes are."""

from ...._core.request import Request

URL = "https://api.bsmsa.eu/ext/srvl/bsm/smou/maps"


def layer[T](name: str, answer: type[T]) -> Request[T]:
    params = {
        "service": "WFS",
        "version": "1.0.0",
        "request": "GetFeature",
        "typeName": f"maas:{name}",
        "outputFormat": "application/json",
    }
    return Request(URL + "/geoserver/maas/ows", answer, params=params, inside=("features",))
