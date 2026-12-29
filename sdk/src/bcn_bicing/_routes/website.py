from pydantic import BaseModel

from .._http import Request, parser
from ..website import Station


class _Answer(BaseModel):
    stations: list[Station]


_parse = parser(_Answer, "the website's stations", personal=False)

STATIONS = Request("https://www.bicing.barcelona/get-stations", lambda body: _parse(body).stations)
