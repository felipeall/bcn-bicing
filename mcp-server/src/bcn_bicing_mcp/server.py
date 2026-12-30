"""The tools that an assistant can use."""

import asyncio
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from typing import Annotated, Literal

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp_types import ToolAnnotations
from pydantic import Field

from bcn_bicing import AsyncBicingClient, BicingError, bicing, build_stations, find_nearest

from .account import Account
from .models import AccountStatus, NearestStations, Reservation, RideStats, Trip

UNAVAILABLE = "Bicing is not answering properly, so there is no data. Try again later."
INSTRUCTIONS = """\
Live data from Barcelona's Bicing, and its owner's account. It is unofficial.
Counts are what Bicing reports: check is_renting, is_returning and last_reported before relying \
on them. Times are in UTC."""

_reads = ToolAnnotations(read_only_hint=True, open_world_hint=True)


def create_server(account: Account) -> MCPServer:
    server = MCPServer("bcn-bicing", instructions=INSTRUCTIONS)
    # At INFO, httpx writes every address, with the user's and trips' IDs in it.
    logging.getLogger("httpx").setLevel(logging.WARNING)

    @server.tool(annotations=_reads)
    async def nearest_stations(
        lat: Annotated[float, Field(ge=-90, le=90, description="Latitude, in degrees")],
        lon: Annotated[float, Field(ge=-180, le=180, description="Longitude, in degrees")],
        k: Annotated[int, Field(ge=1, le=50, description="How many stations to return")] = 5,
        status: Annotated[
            Literal["all", "in_service"],
            Field(description="in_service: only stations installed, renting and taking returns"),
        ] = "all",
    ) -> NearestStations:
        """Find the Bicing stations closest to a location, with their bikes and docks right now.

        Distances are in a straight line. The closest can be empty: ask for more to find one with
        the bikes or docks that are needed.
        """
        async with _explained(), AsyncBicingClient() as client:
            feeds = client.gbfs.v3
            fetched_at = datetime.now(UTC)
            stations = build_stations(
                *await asyncio.gather(
                    feeds.station_information(), feeds.station_status(), feeds.vehicle_types()
                )
            )
        return NearestStations(
            fetched_at=fetched_at,
            stations=find_nearest(
                stations, lat=lat, lon=lon, k=k, in_service=status == "in_service"
            ),
        )

    @server.tool(annotations=_reads)
    async def ride_stats() -> RideStats:
        """Get the owner's Bicing ride totals."""
        async with _explained(), account.client(needs_api_key=False) as client:
            return RideStats.model_validate(await client.smou.ride_stats())

    @server.tool(annotations=_reads)
    async def account_status() -> AccountStatus:
        """Get the owner's Bicing plan, and whether they can rent and reserve now."""
        async with _explained(), account.client() as client:
            return AccountStatus.model_validate(await client.bicing.profile())

    @server.tool(annotations=_reads)
    async def trips(
        period: bicing.TripPeriod = "all",
        page: Annotated[int, Field(ge=1, description="Up to 50 trips each")] = 1,
    ) -> list[Trip]:
        """List the owner's Bicing trips.

        Page 1 has the newest trips, but each page lists its own oldest first. A page past the end
        is empty.
        """
        async with _explained(), account.client() as client:
            found = await client.bicing.trips(period=period, page=page)
            return [Trip.model_validate(trip) for trip in found]

    @server.tool(annotations=_reads)
    async def open_trips() -> list[Trip]:
        """List the owner's rides in progress. One that began last month may be missing."""
        async with _explained(), account.client() as client:
            return [Trip.model_validate(trip) for trip in await client.bicing.open_trips()]

    @server.tool(annotations=_reads)
    async def reservations() -> list[Reservation]:
        """List the owner's current Bicing reservations."""
        async with _explained(), account.client() as client:
            found = await client.bicing.reservations()
            return [Reservation.model_validate(reservation) for reservation in found]

    return server


@asynccontextmanager
async def _explained() -> AsyncIterator[None]:
    """Turns a failure of Bicing or SMOU into a message for the assistant."""
    try:
        yield
    except BicingError as error:
        raise ToolError(UNAVAILABLE) from error
