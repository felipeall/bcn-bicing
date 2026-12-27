from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, RedirectResponse

from app.account import AccessTokens
from app.api.main import api_router, private_router
from app.core.config import Settings
from app.core.config import settings as default_settings
from app.core.http import NOT_CACHED, add_headers
from app.stations import StationService
from app.upstream import SignInRefused, UpstreamError, UpstreamTimeout
from bcn_bicing import AsyncBicingClient, BicingError


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    async with AsyncBicingClient() as client, httpx.AsyncClient(timeout=15) as http:
        app.state.station_service = StationService(client)
        app.state.http = http
        yield


async def bicing_failed(_: Request, __: Exception) -> JSONResponse:
    return JSONResponse({"detail": "Bicing data is unavailable"}, 503, headers=NOT_CACHED)


async def upstream_failed(_: Request, error: UpstreamError) -> JSONResponse:
    if isinstance(error, SignInRefused):
        return JSONResponse({"detail": str(error)}, 401, headers={"WWW-Authenticate": "Basic"})
    if error.status == 429:
        return JSONResponse({"detail": f"{error} Wait before trying again."}, 429)
    status = 504 if isinstance(error, UpstreamTimeout) else 502
    return JSONResponse({"detail": str(error)}, status)


async def redirect_to_docs() -> RedirectResponse:
    return RedirectResponse("/docs")


def create_app(settings: Settings) -> FastAPI:
    app = FastAPI(
        title=settings.PROJECT_NAME,
        description="API for Barcelona Bicing. Not affiliated with Bicing or SMOU.",
        openapi_url=f"{settings.API_V1_STR}/openapi.json",
        lifespan=lifespan,
    )
    app.state.settings = settings
    app.state.access_tokens = AccessTokens()
    app.middleware("http")(add_headers)
    app.exception_handler(BicingError)(bicing_failed)
    app.exception_handler(UpstreamError)(upstream_failed)
    # /docs lists routes in this order.
    if settings.has_private_routes:
        app.include_router(private_router, prefix=settings.API_V1_STR)
    app.include_router(api_router, prefix=settings.API_V1_STR)
    app.get("/", include_in_schema=False)(redirect_to_docs)
    return app


app = create_app(default_settings)
