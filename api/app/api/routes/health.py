from fastapi import APIRouter, Response

from app.core.http import NOT_CACHED
from app.models import Health

router = APIRouter(prefix="/health", tags=["health"])


@router.get("")
async def read_health(response: Response) -> Health:
    """Whether this API is running. Says nothing about Bicing."""
    response.headers.update(NOT_CACHED)
    return Health(status="ok")
