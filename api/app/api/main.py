from fastapi import APIRouter

from app.api.routes import health, me, stations

api_router = APIRouter()
api_router.include_router(stations.router)
api_router.include_router(health.router)

# Only on servers where BICING_API_KEY is set.
private_router = APIRouter()
private_router.include_router(me.router)
