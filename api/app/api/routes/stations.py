from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, Response

from app.api.deps import StationServiceDep
from app.core.http import NOT_CACHED, cacheable
from app.models import (
    Message,
    NearestStationsPublic,
    StationPublic,
    StationsPublic,
    StatusFilter,
)
from bcn_bicing import find_nearest

router = APIRouter(
    prefix="/stations",
    tags=["stations"],
    responses={503: {"model": Message, "description": "Bicing data is unavailable"}},
)


@router.get("")
async def read_stations(service: StationServiceDep, response: Response) -> StationsPublic:
    """All listed stations, including those that are not installed or not in service."""
    snapshot = await service.get_snapshot()
    response.headers.update(cacheable(snapshot.age))
    return StationsPublic(fetched_at=snapshot.fetched_at, stations=snapshot.stations)


# Declared before "/{station_id}", which would otherwise match "nearest" as an ID.
@router.get("/nearest")
async def read_nearest_stations(
    service: StationServiceDep,
    response: Response,
    lat: Annotated[float, Query(ge=-90, le=90, description="Latitude, in degrees")],
    lon: Annotated[float, Query(ge=-180, le=180, description="Longitude, in degrees")],
    k: Annotated[int, Query(ge=1, le=50, description="How many stations to return")] = 5,
    status: Annotated[
        StatusFilter,
        Query(
            description="`in_service` returns only stations that are installed, renting and "
            "accepting returns. They can still have no bikes or docks."
        ),
    ] = StatusFilter.ALL,
) -> NearestStationsPublic:
    """The stations closest to a location in a straight line, closest first."""
    snapshot = await service.get_snapshot()
    response.headers.update(cacheable(snapshot.age))
    return NearestStationsPublic(
        fetched_at=snapshot.fetched_at,
        stations=find_nearest(
            snapshot.stations,
            lat=lat,
            lon=lon,
            k=k,
            in_service=status is StatusFilter.IN_SERVICE,
        ),
    )


@router.get(
    "/{station_id}", responses={404: {"model": Message, "description": "Station not found"}}
)
async def read_station(
    station_id: str, service: StationServiceDep, response: Response
) -> StationPublic:
    """One station by its station ID, which can differ from its city station number."""
    snapshot = await service.get_snapshot()
    for station in snapshot.stations:
        if station.id == station_id:
            response.headers.update(cacheable(snapshot.age))
            return StationPublic(fetched_at=snapshot.fetched_at, station=station)
    raise HTTPException(status_code=404, detail="Station not found", headers=NOT_CACHED)
