from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, RedirectResponse

from app.api.main import api_router
from app.core.config import settings
from app.core.http import NOT_CACHED, allow_any_origin
from app.stations import StationService
from bcn_bicing import AsyncBicingClient, BicingError


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    async with AsyncBicingClient() as client:
        app.state.station_service = StationService(client)
        yield


async def bicing_failed(_: Request, __: Exception) -> JSONResponse:
    return JSONResponse({"detail": "Bicing data is unavailable"}, 503, headers=NOT_CACHED)


app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Unofficial live station data for Barcelona Bicing.",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan,
)

app.middleware("http")(allow_any_origin)
app.add_exception_handler(BicingError, bicing_failed)
app.include_router(api_router, prefix=settings.API_V1_STR)


@app.get("/", include_in_schema=False)
async def redirect_to_docs() -> RedirectResponse:
    return RedirectResponse("/docs")
