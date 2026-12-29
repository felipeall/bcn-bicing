from .._core.request import Request
from .models import Station


def stations() -> Request[list[Station]]:
    return Request("https://www.bicing.barcelona/get-stations", list[Station], inside=("stations",))
