from typing import Annotated

from fastapi import Depends, Request

from app.stations import StationService


def get_station_service(request: Request) -> StationService:
    service: StationService = request.app.state.station_service
    return service


StationServiceDep = Annotated[StationService, Depends(get_station_service)]
