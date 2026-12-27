"""Headers for the CDN and for browsers."""

from collections.abc import Awaitable, Callable
from datetime import timedelta

from fastapi import Request, Response

from app.core.config import settings

NOT_CACHED = {"Cache-Control": "no-store"}
ANY_ORIGIN = {"Access-Control-Allow-Origin": "*"}
# Never cached, and not readable by other websites. Add every new private route here.
PRIVATE_PATHS = (f"{settings.API_V1_STR}/me",)
PREFLIGHT = {"Access-Control-Allow-Methods": "GET", "Access-Control-Allow-Headers": "*"}


def cacheable(age: timedelta) -> dict[str, str]:
    """Let the CDN keep a response only for as long as our own cache would keep its data."""
    fresh = max(0, int((settings.STATUS_FRESH_FOR - age).total_seconds()))
    # stale-if-error starts counting when s-maxage ends.
    old = max(0, int((settings.SERVE_OLD_FOR - age).total_seconds()) - fresh)
    return {"Cache-Control": f"public, max-age=0, s-maxage={fresh}, stale-if-error={old}"}


def is_private_path(request: Request) -> bool:
    return any(f"{request.url.path}/".startswith(f"{path}/") for path in PRIVATE_PATHS)


async def add_headers(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    """Middleware that lets any website call the API, except the private routes.

    Starlette's CORSMiddleware adds "Vary: Origin", which would make the CDN keep a separate
    copy for every website. Our responses are the same for all of them.
    """
    if is_private_path(request):
        response = await call_next(request)
        response.headers.update(NOT_CACHED)
        return response
    is_preflight = "access-control-request-method" in request.headers
    if request.method == "OPTIONS" and is_preflight:
        return Response(status_code=204, headers=ANY_ORIGIN | PREFLIGHT)
    response = await call_next(request)
    response.headers.update(ANY_ORIGIN)
    return response
