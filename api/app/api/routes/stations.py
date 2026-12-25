from fastapi import APIRouter, HTTPException, Response

from app.api.deps import StationServiceDep
from app.core.http import NOT_CACHED, cacheable
from app.models import Message, StationPublic, StationsPublic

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
