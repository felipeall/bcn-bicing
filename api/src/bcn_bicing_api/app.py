import asyncio
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from typing import Any

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import JSONResponse
from pydantic import AwareDatetime, BaseModel

from bcn_bicing import AsyncBicingClient, BicingError, Station, build_stations

from .cache import SERVE_OLD_FOR, CachedFeed

STATUS_FRESH_FOR = timedelta(seconds=30)
INFORMATION_FRESH_FOR = timedelta(minutes=10)

NOT_CACHED = {"Cache-Control": "no-store"}
ANY_ORIGIN = {"Access-Control-Allow-Origin": "*"}
PREFLIGHT = {"Access-Control-Allow-Methods": "GET", "Access-Control-Allow-Headers": "*"}


class StationsResponse(BaseModel):
    fetched_at: AwareDatetime
    stations: list[Station]


class StationResponse(BaseModel):
    fetched_at: AwareDatetime
    station: Station


class HealthResponse(BaseModel):
    status: str


class ErrorResponse(BaseModel):
    detail: str


# What the generated API docs say about errors.
Responses = dict[int | str, dict[str, Any]]
NOT_FOUND: Responses = {404: {"model": ErrorResponse, "description": "Station not found"}}
UNAVAILABLE: Responses = {
    503: {"model": ErrorResponse, "description": "Bicing data is unavailable"}
}


def _utc_now() -> datetime:
    return datetime.now(UTC)


def create_app(now: Callable[[], datetime] = _utc_now) -> FastAPI:
    client = AsyncBicingClient()
    information = CachedFeed(
        client.get_station_information, fresh_for=INFORMATION_FRESH_FOR, now=now
    )
    status = CachedFeed(client.get_station_status, fresh_for=STATUS_FRESH_FOR, now=now)
    vehicle_types = CachedFeed(client.get_vehicle_types, fresh_for=INFORMATION_FRESH_FOR, now=now)

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        yield
        await client.aclose()

    async def fetch_stations() -> StationsResponse:
        info, stat, types = await asyncio.gather(
            information.get(), status.get(), vehicle_types.get()
        )
        return StationsResponse(
            fetched_at=stat.at, stations=build_stations(info.value, stat.value, types.value)
        )

    app = FastAPI(
        title="bcn-bicing-api",
        description="Unofficial live station data for Barcelona Bicing.",
        lifespan=lifespan,
    )

    @app.middleware("http")
    async def allow_any_origin(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        # Starlette's CORSMiddleware adds "Vary: Origin", which would make the CDN keep a
        # separate copy for every website. Our responses are the same for all of them.
        is_preflight = "access-control-request-method" in request.headers
        if request.method == "OPTIONS" and is_preflight:
            return Response(status_code=204, headers=ANY_ORIGIN | PREFLIGHT)
        response = await call_next(request)
        response.headers.update(ANY_ORIGIN)
        return response

    @app.exception_handler(BicingError)
    async def bicing_failed(_: Request, __: BicingError) -> JSONResponse:
        return JSONResponse({"detail": "Bicing data is unavailable"}, 503, headers=NOT_CACHED)

    @app.get("/stations", responses=UNAVAILABLE)
    async def get_stations(response: Response) -> StationsResponse:
        """All listed stations, including those that are not installed or not in service."""
        result = await fetch_stations()
        response.headers.update(_cacheable(now() - result.fetched_at))
        return result

    @app.get("/stations/{station_id}", responses=NOT_FOUND | UNAVAILABLE)
    async def get_station(station_id: str, response: Response) -> StationResponse:
        """One station by its station ID, which can differ from its city station number."""
        result = await fetch_stations()
        for station in result.stations:
            if station.id == station_id:
                response.headers.update(_cacheable(now() - result.fetched_at))
                return StationResponse(fetched_at=result.fetched_at, station=station)
        raise HTTPException(404, "Station not found", headers=NOT_CACHED)

    @app.get("/health")
    async def get_health(response: Response) -> HealthResponse:
        """Whether this API is running. Says nothing about Bicing."""
        response.headers.update(NOT_CACHED)
        return HealthResponse(status="ok")

    return app


def _cacheable(age: timedelta) -> dict[str, str]:
    """Let the CDN keep a response only for as long as our own cache would keep its data."""
    fresh = max(0, int((STATUS_FRESH_FOR - age).total_seconds()))
    # stale-if-error starts counting when s-maxage ends.
    old = max(0, int((SERVE_OLD_FOR - age).total_seconds()) - fresh)
    return {"Cache-Control": f"public, max-age=0, s-maxage={fresh}, stale-if-error={old}"}


app = create_app()
